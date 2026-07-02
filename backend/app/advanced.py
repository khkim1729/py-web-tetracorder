from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image

from .data import DatasetBundle
from .feature_matrix import FEATURE_MATRIX
from .legacy_catalog import legacy_catalog
from .legacy_external import external_group_case_breakdown, rank_external_candidates
from .library import LibraryEntry, cached_reference_library, score_library, search_library
from .mars_type_spectra import recommend_type_spectra
from .rules import evaluate_rules, make_rule_config
from .spectral import blended_similarity, feature_similarity, spectral_angle_similarity, top_feature_windows
from .unmixing import unmix_spectrum


def palette(class_count: int) -> np.ndarray:
    base = np.array(
        [
            [18, 64, 118],
            [29, 136, 123],
            [242, 180, 95],
            [219, 92, 68],
            [126, 87, 194],
            [66, 133, 244],
            [76, 175, 80],
            [255, 112, 67],
            [38, 198, 218],
            [141, 110, 99],
            [92, 107, 192],
            [255, 202, 40],
            [102, 187, 106],
            [239, 83, 80],
            [171, 71, 188],
            [0, 121, 107],
        ],
        dtype=np.uint8,
    )
    if class_count <= len(base):
        return base[:class_count]
    repeats = int(np.ceil(class_count / len(base)))
    return np.tile(base, (repeats, 1))[:class_count]


def write_png(array: np.ndarray, path: Path) -> None:
    Image.fromarray(array).save(path)


def build_prototypes(
    bundle: DatasetBundle,
    max_train_per_class: int,
    seed: int,
) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    cube_2d = bundle.cube.reshape(-1, bundle.cube.shape[-1])
    gt_flat = bundle.gt.reshape(-1)
    class_ids = np.unique(gt_flat[gt_flat > 0])
    prototypes = []
    prototype_ids = []
    for class_id in class_ids:
        indices = np.flatnonzero(gt_flat == class_id)
        sampled = rng.choice(indices, size=min(max_train_per_class, len(indices)), replace=False)
        class_samples = cube_2d[sampled]
        order = np.argsort(class_samples.mean(axis=1))
        for idx in order:
            prototypes.append(class_samples[idx])
            prototype_ids.append(class_id)
    return np.asarray(prototypes, dtype=np.float32), np.asarray(prototype_ids, dtype=np.int16)


def red_edge_shift_products(
    cube: np.ndarray,
    wavelengths_nm: np.ndarray,
    valid_pixel_mask: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    if cube.shape[-1] < 8:
        zero = np.zeros(cube.shape[:2], dtype=np.float32)
        return zero, np.zeros((*cube.shape[:2], 3), dtype=np.uint8)

    red_window = np.flatnonzero((wavelengths_nm >= 670.0) & (wavelengths_nm <= 780.0))
    if len(red_window) < 4:
        zero = np.zeros(cube.shape[:2], dtype=np.float32)
        return zero, np.zeros((*cube.shape[:2], 3), dtype=np.uint8)

    subset = cube[..., red_window].astype(np.float32)
    diffs = np.diff(subset, axis=-1)
    peak_offset = diffs.argmax(axis=-1)
    peak_indices = red_window[np.clip(peak_offset + 1, 0, len(red_window) - 1)]
    peak_nm = wavelengths_nm[peak_indices]
    shift_nm = np.clip(740.0 - peak_nm, 0.0, 8.0).astype(np.float32)

    edge_strength = diffs.max(axis=-1)
    nir_idx = int(np.argmin(np.abs(wavelengths_nm - 800.0)))
    red_idx = int(np.argmin(np.abs(wavelengths_nm - 680.0)))
    ndvi_like = (cube[..., nir_idx] - cube[..., red_idx]) / (np.abs(cube[..., nir_idx] + cube[..., red_idx]) + 1e-6)
    strength_threshold = np.percentile(edge_strength[valid_pixel_mask], 70) if valid_pixel_mask.any() else 0.0
    vegetation_mask = (edge_strength > strength_threshold) & (ndvi_like > 0.08)
    shift_nm[~vegetation_mask] = 0.0
    shift_nm[~valid_pixel_mask] = 0.0

    anchors = np.asarray([0.0, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0], dtype=np.float32)
    colors = np.asarray(
        [
            [30, 110, 245],
            [35, 215, 235],
            [40, 255, 40],
            [180, 255, 0],
            [255, 245, 0],
            [255, 205, 0],
            [255, 128, 0],
            [255, 105, 105],
            [255, 0, 255],
            [255, 80, 20],
        ],
        dtype=np.float32,
    )
    rgb = np.zeros((*shift_nm.shape, 3), dtype=np.uint8)
    if vegetation_mask.any():
        valid_values = shift_nm[vegetation_mask]
        flat_rgb = np.stack(
            [np.interp(valid_values, anchors, colors[:, channel]) for channel in range(3)],
            axis=-1,
        )
        rgb[vegetation_mask] = np.clip(flat_rgb, 0, 255).astype(np.uint8)
    rgb[~valid_pixel_mask] = 0
    return shift_nm, rgb


def scene_feature_products(
    bundle: DatasetBundle,
    prototypes: np.ndarray,
    prototype_ids: np.ndarray,
    winner_map: np.ndarray,
    run_dir: Path,
) -> dict[str, str]:
    cube_2d = bundle.cube.reshape(-1, bundle.cube.shape[-1]).astype(np.float32)
    valid_pixel_mask = bundle.valid_pixel_mask if bundle.valid_pixel_mask is not None else np.ones(bundle.cube.shape[:2], dtype=bool)
    valid_flat = valid_pixel_mask.reshape(-1)
    fit_scores = spectral_angle_similarity(cube_2d, prototypes)
    feature_scores = feature_similarity(cube_2d, prototypes)
    winners = winner_map.reshape(-1)
    fit_map = fit_scores[np.arange(fit_scores.shape[0]), winners].reshape(bundle.cube.shape[:2])
    depth_map = feature_scores[np.arange(feature_scores.shape[0]), winners].reshape(bundle.cube.shape[:2])
    fd_map = fit_map * depth_map
    fit_map[~valid_pixel_mask] = 0.0
    depth_map[~valid_pixel_mask] = 0.0
    fd_map[~valid_pixel_mask] = 0.0
    for name, arr in {
        "fit": fit_map,
        "depth": depth_map,
        "fd": fd_map,
    }.items():
        normalized = np.uint8(np.clip(arr, 0.0, 1.0) * 255.0)
        write_png(normalized, run_dir / f"{name}.png")
    _, red_edge_rgb = red_edge_shift_products(
        bundle.cube,
        bundle.wavelengths_nm.astype(np.float32),
        valid_pixel_mask,
    )
    write_png(red_edge_rgb, run_dir / "red_edge_shift.png")
    return {
        "fit": "/fit.png",
        "depth": "/depth.png",
        "fd": "/fd.png",
        "red_edge_shift": "/red_edge_shift.png",
    }


def advanced_pixel_analysis(
    bundle: DatasetBundle,
    metadata: dict[str, object],
    spectrum: np.ndarray,
    disabled_groups: list[str] | None = None,
    disabled_cases: list[str] | None = None,
    seed: int = 13,
) -> dict[str, object]:
    if bundle.gt is not None and bundle.class_names:
        entries = list(cached_reference_library(bundle.dataset_name, bundle.scene_name, max_entries_per_class=8, seed=seed))
        matches = search_library(spectrum, entries, top_k=6)
        entry_scores = score_library(spectrum, entries)
        rules = evaluate_rules(
            spectrum=spectrum,
            wavelengths_nm=np.asarray(metadata["wavelengths_nm"], dtype=np.float32),
            matches=matches,
            entries=entries,
            config=make_rule_config(disabled_groups=disabled_groups, disabled_cases=disabled_cases),
        )
        unmix = unmix_spectrum(spectrum, entries, top_k=4)
    else:
        entries = []
        matches = []
        entry_scores = np.asarray([], dtype=np.float32)
        rules = {
            "accepted_matches": [],
            "rejected_matches": [],
            "best_rule_match": None,
            "disabled_groups": sorted(disabled_groups or []),
            "disabled_cases": sorted(disabled_cases or []),
        }
        unmix = {
            "components": [],
            "residual": None,
            "reconstruction": [],
        }
    best_entry_windows = []
    if matches:
        best_entry = next(entry for entry in entries if entry.entry_id == matches[0]["entry_id"])
        for window in top_feature_windows(best_entry.spectrum, feature_count=4):
            best_entry_windows.append(
                {
                    "left_nm": float(metadata["wavelengths_nm"][window.left]),
                    "center_nm": float(metadata["wavelengths_nm"][window.center]),
                    "right_nm": float(metadata["wavelengths_nm"][window.right]),
                    "reference_depth": float(window.ref_depth),
                }
            )
    hint_text = " ".join(match["class_name"] for match in matches[:4])
    legacy_candidates = (
        rank_external_candidates(
            spectrum,
            band_count=len(metadata["wavelengths_nm"]),
            top_k=6,
            hint_text=hint_text,
            disabled_groups=disabled_groups or [],
            disabled_cases=disabled_cases or [],
        )
        if metadata.get("reference_source") == "legacy_external_convolved"
        else None
    )
    breakdown = (
        external_group_case_breakdown(
            spectrum,
            band_count=len(metadata["wavelengths_nm"]),
            disabled_groups=disabled_groups or [],
            disabled_cases=disabled_cases or [],
            hint_text=hint_text,
        )
        if metadata.get("reference_source") == "legacy_external_convolved"
        else summarize_group_case_matches(
            entries=entries,
            scores=entry_scores,
            disabled_groups=disabled_groups or [],
            disabled_cases=disabled_cases or [],
        )
    )
    mars_ratio_suggestions = None
    if bundle.dataset_name == "mars_crism_sources" and legacy_candidates and legacy_candidates.get("matches"):
        mars_ratio_suggestions = recommend_type_spectra(
            top_legacy_title=legacy_candidates["matches"][0]["title"],
            inferred_group=legacy_candidates.get("inferred_group", ""),
            inferred_case=legacy_candidates.get("inferred_case", ""),
            sensor_code=legacy_candidates.get("sensor_code", "unknown"),
        )
    return {
        "top_matches": matches,
        "legacy_external_candidates": (
            legacy_candidates
        ),
        "mars_ratio_reference_suggestions": mars_ratio_suggestions,
        "legacy_group_case_breakdown": breakdown,
        "rule_based_interpretation": rules,
        "mixture_analysis": unmix,
        "feature_windows": best_entry_windows,
        "speech_text": (
            f"Prediction {matches[0]['class_name']} with score {matches[0]['score']:.2f}"
            if matches
            else (
                f"Legacy external candidate {legacy_candidates['matches'][0]['title']}"
                if legacy_candidates and legacy_candidates.get("matches")
                else "No spectral match found"
            )
        ),
        "feature_matrix": FEATURE_MATRIX,
    }


def summarize_group_case_matches(
    entries: list[LibraryEntry],
    scores: np.ndarray,
    disabled_groups: list[str],
    disabled_cases: list[str],
) -> dict[str, list[dict[str, object]]]:
    catalog = legacy_catalog()
    entry_records = []
    for entry, score in zip(entries, scores, strict=False):
        entry_records.append(
            {
                "entry_id": entry.entry_id,
                "class_name": entry.class_name,
                "group_name": entry.group_name,
                "case_name": entry.case_name,
                "score": float(score),
            }
        )

    group_rows = []
    for group in catalog["groups"]:
        mapped = [item for item in entry_records if item["group_name"] == group["description"]]
        best = max(mapped, key=lambda item: item["score"], default=None)
        group_rows.append(
            {
                "id": group["group_id"],
                "label": f"{group['group_id']}. {group['short_name']}",
                "description": group["description"],
                "disabled": group["description"] in disabled_groups,
                "mapped_entry_count": len(mapped),
                "top_match": best,
            }
        )

    case_rows = []
    for item in catalog["cases"]:
        mapped = [record for record in entry_records if record["case_name"] == item["description"]]
        best = max(mapped, key=lambda record: record["score"], default=None)
        case_rows.append(
            {
                "id": item["case_id"],
                "label": f"{item['case_id']}. {item['short_name']}",
                "description": item["description"],
                "disabled": item["description"] in disabled_cases,
                "mapped_entry_count": len(mapped),
                "top_match": best,
            }
        )

    return {"groups": group_rows, "cases": case_rows}
