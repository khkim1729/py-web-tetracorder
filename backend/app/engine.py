from __future__ import annotations

from functools import lru_cache
from pathlib import Path
import json
import time
import uuid

import numpy as np
from PIL import Image
from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split

from .advanced import advanced_pixel_analysis, scene_feature_products
from .data import DatasetBundle, load_dataset
from .feature_matrix import FEATURE_MATRIX
from .legacy_external import external_entries, library_summary, rank_external_candidates
from .library import cached_reference_library
from .library import case_name_for_class, group_name_for_class
from .presets import OUTPUT_ROOT
from .spectral import FeatureWindow
from .spectral import feature_similarity, spectral_angle_similarity


def _normalize_rows(matrix: np.ndarray) -> np.ndarray:
    denom = np.linalg.norm(matrix, axis=1, keepdims=True) + 1e-8
    return matrix / denom


def _continuum_depth(values: np.ndarray, left: int, center: int, right: int) -> np.ndarray:
    left_v = values[..., left]
    right_v = values[..., right]
    span = max(right - left, 1)
    weight = (center - left) / span
    continuum = left_v * (1.0 - weight) + right_v * weight
    return np.clip((continuum - values[..., center]) / (np.abs(continuum) + 1e-6), 0.0, None)


def _top_feature_windows(reference: np.ndarray, feature_count: int = 6) -> list[FeatureWindow]:
    ref = reference.astype(np.float32)
    minima = []
    for center in range(4, ref.shape[0] - 4):
        if ref[center] <= ref[center - 1] and ref[center] <= ref[center + 1]:
            left = max(0, center - 3)
            right = min(ref.shape[0] - 1, center + 3)
            depth = float(_continuum_depth(ref[np.newaxis, :], left, center, right)[0])
            minima.append((depth, center, left, right))
    minima.sort(reverse=True)
    windows = [
        FeatureWindow(center=center, left=left, right=right, ref_depth=depth)
        for depth, center, left, right in minima[:feature_count]
        if depth > 0.002
    ]
    if not windows:
        center = ref.shape[0] // 2
        windows = [FeatureWindow(center=center, left=max(0, center - 3), right=min(ref.shape[0] - 1, center + 3), ref_depth=0.01)]
    return windows


def _prototype_library(
    cube_2d: np.ndarray,
    labels: np.ndarray,
    class_ids: np.ndarray,
    max_train_per_class: int,
    seed: int,
) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    prototypes = []
    prototype_ids = []
    for class_id in class_ids:
        class_indices = np.flatnonzero(labels == class_id)
        if len(class_indices) == 0:
            continue
        sample_size = min(max_train_per_class, len(class_indices))
        sampled = rng.choice(class_indices, size=sample_size, replace=False)
        class_samples = cube_2d[sampled]
        order = np.argsort(class_samples.mean(axis=1))
        for idx in order:
            prototypes.append(class_samples[idx])
            prototype_ids.append(class_id)
    return np.asarray(prototypes, dtype=np.float32), np.asarray(prototype_ids, dtype=np.int16)


def _unsupervised_library(
    cube_2d: np.ndarray,
    seed: int,
    cluster_count: int = 12,
    sample_size: int = 8000,
) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    if len(cube_2d) == 0:
        raise ValueError("Cannot build an unlabeled library from an empty scene.")
    train = cube_2d
    if len(cube_2d) > sample_size:
        train = cube_2d[rng.choice(len(cube_2d), size=sample_size, replace=False)]
    model = MiniBatchKMeans(n_clusters=min(cluster_count, len(train)), random_state=seed, batch_size=2048, n_init=5)
    model.fit(train)
    prototypes = model.cluster_centers_.astype(np.float32)
    prototype_ids = np.arange(1, len(prototypes) + 1, dtype=np.int16)
    return prototypes, prototype_ids


def _score_pixels(cube_2d: np.ndarray, prototypes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    cube_norm = _normalize_rows(cube_2d)
    proto_norm = _normalize_rows(prototypes)
    cosine = np.clip(cube_norm @ proto_norm.T, -1.0, 1.0)
    sam = 1.0 - np.arccos(cosine) / np.pi

    feature_scores = np.zeros_like(sam, dtype=np.float32)
    for proto_idx, prototype in enumerate(prototypes):
        windows = _top_feature_windows(prototype)
        parts = []
        for window in windows:
            pixel_depth = _continuum_depth(cube_2d, window.left, window.center, window.right)
            depth_delta = np.abs(pixel_depth - window.ref_depth)
            depth_score = np.exp(-depth_delta / (window.ref_depth + 1e-4))
            parts.append(depth_score)
        feature_scores[:, proto_idx] = np.mean(parts, axis=0)

    blended = 0.6 * sam + 0.4 * feature_scores
    winners = blended.argmax(axis=1)
    confidence = blended[np.arange(blended.shape[0]), winners]
    return winners, confidence


def _palette(class_count: int) -> np.ndarray:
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


def _representative_legacy_materials(
    prototypes: np.ndarray,
    exemplar_class_ids: np.ndarray,
    class_name_map: dict[int, str],
    band_count: int,
    disabled_groups: list[str],
    disabled_cases: list[str],
) -> dict[int, dict[str, object]]:
    representatives: dict[int, dict[str, object]] = {}
    if band_count <= 0 or len(prototypes) == 0:
        return representatives
    for class_id in np.unique(exemplar_class_ids):
        class_mask = exemplar_class_ids == class_id
        class_prototypes = prototypes[class_mask]
        if len(class_prototypes) == 0:
            continue
        reference = class_prototypes.mean(axis=0).astype(np.float32)
        class_name = class_name_map.get(int(class_id), f"Class {int(class_id)}")
        ranked = rank_external_candidates(
            reference,
            band_count=band_count,
            top_k=1,
            hint_text=class_name,
            disabled_groups=disabled_groups,
            disabled_cases=disabled_cases,
        )
        top_match = ranked.get("matches", [None])[0]
        representatives[int(class_id)] = {
            "sensor_code": ranked.get("sensor_code"),
            "inferred_group": ranked.get("inferred_group"),
            "inferred_case": ranked.get("inferred_case"),
            "top_match": top_match,
        }
    return representatives


def _rgb_quicklook(cube: np.ndarray, valid_pixel_mask: np.ndarray | None = None) -> np.ndarray:
    band_count = cube.shape[-1]
    band_ids = [min(band_count - 1, idx) for idx in (band_count * 3 // 4, band_count // 2, band_count // 4)]
    rgb = cube[..., band_ids].astype(np.float32)
    if valid_pixel_mask is not None and valid_pixel_mask.any():
        sample = rgb[valid_pixel_mask]
        lo = np.percentile(sample, 2, axis=0, keepdims=True).reshape(1, 1, 3)
        hi = np.percentile(sample, 98, axis=0, keepdims=True).reshape(1, 1, 3)
    else:
        lo = np.percentile(rgb, 2, axis=(0, 1), keepdims=True)
        hi = np.percentile(rgb, 98, axis=(0, 1), keepdims=True)
    rgb = np.clip((rgb - lo) / (hi - lo + 1e-6), 0.0, 1.0)
    if valid_pixel_mask is not None:
        rgb[~valid_pixel_mask] = 0.0
    return (rgb * 255).astype(np.uint8)


def _write_png(array: np.ndarray, path: Path) -> None:
    Image.fromarray(array).save(path)


def run_analysis(
    bundle: DatasetBundle,
    analysis_mode: str = "legacy",
    reference_source: str = "scene_local_prototype",
    force_unlabelled: bool = False,
    max_train_per_class: int = 30,
    seed: int = 13,
    disabled_groups: list[str] | None = None,
    disabled_cases: list[str] | None = None,
) -> dict[str, object]:
    started = time.perf_counter()
    cube = bundle.cube.astype(np.float32)
    height, width, bands = cube.shape
    cube_2d = cube.reshape(-1, bands)
    valid_pixel_mask = bundle.valid_pixel_mask if bundle.valid_pixel_mask is not None else np.ones((height, width), dtype=bool)
    valid_flat = valid_pixel_mask.reshape(-1)
    working_cube_2d = cube_2d[valid_flat]
    gt_flat = bundle.gt.reshape(-1) if bundle.gt is not None else None

    unlabeled_mode = bool(force_unlabelled or gt_flat is None)
    if gt_flat is None and reference_source != "legacy_external_convolved":
        raise ValueError("This initial Python port requires ground truth for prototype construction.")

    if gt_flat is not None:
        labelled_mask = gt_flat > 0
        labelled_indices = np.flatnonzero(labelled_mask)
        class_ids = np.unique(gt_flat[labelled_mask])
    else:
        labelled_mask = np.zeros(cube_2d.shape[0], dtype=bool)
        labelled_indices = np.asarray([], dtype=np.int64)
        class_ids = np.asarray([], dtype=np.int16)

    if unlabeled_mode and reference_source == "legacy_external_convolved":
        train_idx = np.asarray([], dtype=np.int64)
        test_idx = np.asarray([], dtype=np.int64)
        prototype_source_idx = np.asarray([], dtype=np.int64)
        prototypes, exemplar_class_ids = _unsupervised_library(working_cube_2d, seed=seed)
        class_name_map = {int(class_id): f"Legacy candidate cluster {int(class_id)}" for class_id in exemplar_class_ids}
    else:
        if analysis_mode == "modern_eval":
            train_idx, test_idx = train_test_split(
                labelled_indices,
                test_size=0.7,
                random_state=seed,
                stratify=gt_flat[labelled_indices],
            )
            prototype_source_idx = train_idx
        elif analysis_mode == "legacy":
            train_idx = labelled_indices
            test_idx = np.asarray([], dtype=np.int64)
            prototype_source_idx = labelled_indices
        else:
            raise ValueError(f"Unsupported analysis mode: {analysis_mode}")

        prototypes, exemplar_class_ids = _prototype_library(
            cube_2d[prototype_source_idx],
            gt_flat[prototype_source_idx],
            class_ids,
            max_train_per_class=max_train_per_class,
            seed=seed,
        )
        class_name_map = bundle.class_names
    disabled_groups = disabled_groups or []
    disabled_cases = disabled_cases or []
    keep_mask = np.ones(len(exemplar_class_ids), dtype=bool)
    for idx, class_id in enumerate(exemplar_class_ids):
        class_name = class_name_map[int(class_id)]
        if group_name_for_class(class_name) in disabled_groups or case_name_for_class(class_name) in disabled_cases:
            keep_mask[idx] = False
    if not keep_mask.any():
        raise ValueError("All groups/cases were disabled. Enable at least one group or case.")
    prototypes = prototypes[keep_mask]
    exemplar_class_ids = exemplar_class_ids[keep_mask]
    winners = np.zeros(cube_2d.shape[0], dtype=np.int32)
    confidence = np.zeros(cube_2d.shape[0], dtype=np.float32)
    predicted = np.zeros(cube_2d.shape[0], dtype=exemplar_class_ids.dtype)
    valid_winners, valid_confidence = _score_pixels(working_cube_2d, prototypes)
    winners[valid_flat] = valid_winners
    confidence[valid_flat] = valid_confidence
    predicted[valid_flat] = exemplar_class_ids[valid_winners]
    predicted_map = predicted.reshape(height, width)
    confidence_map = confidence.reshape(height, width)
    winner_map = winners.reshape(height, width)

    metrics = {
        "analysis_mode": analysis_mode,
        "reference_source": reference_source,
        "force_unlabelled": force_unlabelled,
        "unlabelled_execution": unlabeled_mode,
        "labelled_pixels": int(labelled_mask.sum()),
        "annotated_classes": int(len(class_ids)),
        "prototype_pixels": int(len(prototype_source_idx)),
        "prototype_count": int(len(exemplar_class_ids)),
        "valid_pixels": int(valid_flat.sum()),
    }
    if analysis_mode == "modern_eval" and not unlabeled_mode:
        test_truth = gt_flat[test_idx]
        test_pred = predicted[test_idx]
        metrics.update(
            {
                "overall_accuracy": float(accuracy_score(test_truth, test_pred)),
                "weighted_f1": float(f1_score(test_truth, test_pred, average="weighted", zero_division=0)),
                "macro_f1": float(f1_score(test_truth, test_pred, average="macro", zero_division=0)),
                "train_pixels": int(len(train_idx)),
                "test_pixels": int(len(test_idx)),
                "class_report": classification_report(
                    test_truth,
                    test_pred,
                    labels=class_ids.tolist(),
                    target_names=[bundle.class_names[int(class_id)] for class_id in class_ids],
                    output_dict=True,
                    zero_division=0,
                ),
            }
        )

    run_id = f"{bundle.dataset_name}-{bundle.scene_name.lower()}-{uuid.uuid4().hex[:8]}"
    run_dir = OUTPUT_ROOT / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    visual_class_ids = np.unique(exemplar_class_ids) if unlabeled_mode else (class_ids if len(class_ids) else np.unique(exemplar_class_ids))
    palette = _palette(len(visual_class_ids))
    gt_palette = _palette(len(class_ids)) if len(class_ids) else palette
    legacy_material_map = (
        _representative_legacy_materials(
            prototypes,
            exemplar_class_ids,
            class_name_map,
            band_count=bands,
            disabled_groups=disabled_groups,
            disabled_cases=disabled_cases,
        )
        if reference_source == "legacy_external_convolved"
        else {}
    )
    legacy_library_stats = library_summary(bands) if reference_source == "legacy_external_convolved" else None
    class_legend = []
    color_map = np.zeros((height, width, 3), dtype=np.uint8)
    for palette_idx, class_id in enumerate(visual_class_ids):
        if int(class_id) == 0:
            continue
        color_map[predicted_map == class_id] = palette[palette_idx]
        legacy_material = legacy_material_map.get(int(class_id), {})
        top_legacy_match = legacy_material.get("top_match") if legacy_material else None
        class_legend.append(
            {
                "class_id": int(class_id),
                "label": class_name_map[int(class_id)],
                "color": "#{:02x}{:02x}{:02x}".format(*palette[palette_idx].tolist()),
                "pixel_count": int((predicted_map == class_id).sum()),
                "legacy_material_label": top_legacy_match.get("material_label") if top_legacy_match else None,
                "legacy_material_title": top_legacy_match.get("title") if top_legacy_match else None,
                "legacy_group_name": (legacy_material.get("inferred_group") if legacy_material else None) or (top_legacy_match.get("group_name") if top_legacy_match else None),
                "legacy_case_name": (legacy_material.get("inferred_case") if legacy_material else None) or (top_legacy_match.get("case_name") if top_legacy_match else None),
                "legacy_sensor_code": (legacy_material.get("sensor_code") if legacy_material else None) or (top_legacy_match.get("sensor_code") if top_legacy_match else None),
            }
        )
    color_map[~valid_pixel_mask] = 0
    gt_color_map = np.zeros((height, width, 3), dtype=np.uint8)
    if bundle.gt is not None:
        for palette_idx, class_id in enumerate(class_ids):
            gt_color_map[bundle.gt == class_id] = gt_palette[palette_idx]

    rgb = _rgb_quicklook(cube, valid_pixel_mask=valid_pixel_mask)
    confidence_img = np.uint8(np.clip(confidence_map, 0.0, 1.0) * 255.0)
    confidence_img[~valid_pixel_mask] = 0

    _write_png(rgb, run_dir / "quicklook.png")
    _write_png(gt_color_map, run_dir / "gt_segmentation.png")
    _write_png(color_map, run_dir / "classification.png")
    _write_png(confidence_img, run_dir / "confidence.png")
    scene_feature_products(bundle, prototypes, exemplar_class_ids, winner_map, run_dir)
    np.savez_compressed(
        run_dir / "analysis_arrays.npz",
        predicted_map=predicted_map,
        confidence_map=confidence_map,
        winner_map=winner_map,
        prototype_ids=exemplar_class_ids,
        prototypes=prototypes,
    )

    metadata = {
        "run_id": run_id,
        "dataset_name": bundle.dataset_name,
        "display_name": bundle.display_name,
        "scene_name": bundle.scene_name,
        "source_name": bundle.source_name,
        "source_url": bundle.source_url,
        "source_note": bundle.source_note,
        "product_id": bundle.product_id,
        "scene_meta": bundle.scene_meta or {},
        "analysis_mode": analysis_mode,
        "reference_source": reference_source,
        "force_unlabelled": force_unlabelled,
        "unlabelled_execution": unlabeled_mode,
        "shape": [height, width, bands],
        "wavelengths_nm": bundle.wavelengths_nm.astype(float).round(4).tolist(),
        "class_names": {str(int(k)): v for k, v in class_name_map.items()},
        "prototype_ids": [int(x) for x in exemplar_class_ids],
        "disabled_groups": disabled_groups,
        "disabled_cases": disabled_cases,
        "feature_matrix": FEATURE_MATRIX,
        "class_legend": class_legend,
        "legacy_library_summary": legacy_library_stats,
        "metrics": metrics,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
    }
    if bundle.gt is not None and bundle.class_names:
        cached_reference_library(bundle.dataset_name, bundle.scene_name, max_entries_per_class=8, seed=seed)
    (run_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    _load_result_cached(run_id)
    _load_arrays_cached(run_id)
    if reference_source == "legacy_external_convolved":
        external_entries()
    return metadata


@lru_cache(maxsize=24)
def cached_analysis_run(
    dataset_name: str,
    scene_name: str,
    analysis_mode: str,
    reference_source: str,
    force_unlabelled: bool,
    max_train_per_class: int,
    seed: int,
    disabled_groups: tuple[str, ...],
    disabled_cases: tuple[str, ...],
) -> str:
    bundle = load_dataset(dataset_name, scene_name)
    metadata = run_analysis(
        bundle,
        analysis_mode=analysis_mode,
        reference_source=reference_source,
        force_unlabelled=force_unlabelled,
        max_train_per_class=max_train_per_class,
        seed=seed,
        disabled_groups=list(disabled_groups),
        disabled_cases=list(disabled_cases),
    )
    return metadata["run_id"]


def load_result(run_id: str) -> dict[str, object]:
    run_dir = OUTPUT_ROOT / run_id
    metadata = json.loads((run_dir / "metadata.json").read_text())
    metadata["artifacts"] = {
        "quicklook": f"/outputs/{run_id}/quicklook.png",
        "gt_segmentation": f"/outputs/{run_id}/gt_segmentation.png",
        "classification": f"/outputs/{run_id}/classification.png",
        "confidence": f"/outputs/{run_id}/confidence.png",
        "fit": f"/outputs/{run_id}/fit.png",
        "depth": f"/outputs/{run_id}/depth.png",
        "fd": f"/outputs/{run_id}/fd.png",
        "red_edge_shift": f"/outputs/{run_id}/red_edge_shift.png",
    }
    return metadata


@lru_cache(maxsize=48)
def _load_result_cached(run_id: str) -> dict[str, object]:
    return load_result(run_id)


@lru_cache(maxsize=48)
def _load_arrays_cached(run_id: str) -> dict[str, np.ndarray]:
    run_dir = OUTPUT_ROOT / run_id
    with np.load(run_dir / "analysis_arrays.npz") as arrays:
        return {
            "predicted_map": arrays["predicted_map"],
            "confidence_map": arrays["confidence_map"],
            "winner_map": arrays["winner_map"],
            "prototype_ids": arrays["prototype_ids"],
            "prototypes": arrays["prototypes"],
        }


def pixel_report(run_id: str, x: int, y: int) -> dict[str, object]:
    return _pixel_report_cached(run_id, x, y)


@lru_cache(maxsize=512)
def _pixel_report_cached(run_id: str, x: int, y: int) -> dict[str, object]:
    metadata = _load_result_cached(run_id)
    arrays = _load_arrays_cached(run_id)
    predicted_map = arrays["predicted_map"]
    confidence_map = arrays["confidence_map"]
    winner_map = arrays["winner_map"]
    prototype_ids = arrays["prototype_ids"]
    prototypes = arrays["prototypes"]
    bundle = load_dataset(metadata["dataset_name"], metadata["scene_name"])
    height, width, _ = bundle.cube.shape
    if x < 0 or y < 0 or x >= width or y >= height:
        raise ValueError(f"Pixel ({x}, {y}) is outside image bounds {width}x{height}")
    class_id = int(predicted_map[y, x])
    proto_idx = int(winner_map[y, x])
    prototype = prototypes[proto_idx]
    spectrum_array = bundle.cube[y, x].astype(np.float32)
    fit_value = float(spectral_angle_similarity(np.asarray([spectrum_array], dtype=np.float32), np.asarray([prototype], dtype=np.float32))[0, 0])
    depth_value = float(feature_similarity(np.asarray([spectrum_array], dtype=np.float32), np.asarray([prototype], dtype=np.float32))[0, 0])
    fd_value = float(fit_value * depth_value)
    wavelengths = np.asarray(metadata["wavelengths_nm"], dtype=np.float32)
    red_edge_window = np.flatnonzero((wavelengths >= 670.0) & (wavelengths <= 780.0))
    red_edge_position_nm = None
    red_edge_shift_nm = None
    if len(red_edge_window) >= 4:
        local = spectrum_array[red_edge_window]
        diffs = np.diff(local)
        peak_idx = int(diffs.argmax()) + 1
        red_edge_position_nm = float(wavelengths[red_edge_window[peak_idx]])
        red_edge_shift_nm = float(np.clip(740.0 - red_edge_position_nm, 0.0, 8.0))
    feature_diagnostics = []
    for window in _top_feature_windows(prototype, feature_count=5):
        pixel_depth = float(_continuum_depth(np.asarray([spectrum_array], dtype=np.float32), window.left, window.center, window.right)[0])
        ref_depth = float(window.ref_depth)
        depth_score = float(np.exp(-abs(pixel_depth - ref_depth) / (ref_depth + 1e-4)))
        pixel_segment = spectrum_array[window.left:window.right + 1]
        proto_segment = prototype[window.left:window.right + 1]
        local_fit = float(
            spectral_angle_similarity(
                np.asarray([pixel_segment], dtype=np.float32),
                np.asarray([proto_segment], dtype=np.float32),
            )[0, 0]
        )
        local_fd = float(local_fit * depth_score)
        feature_diagnostics.append(
            {
                "left_nm": float(wavelengths[window.left]),
                "center_nm": float(wavelengths[window.center]),
                "right_nm": float(wavelengths[window.right]),
                "reference_depth": ref_depth,
                "observed_depth": pixel_depth,
                "depth_score": depth_score,
                "local_fit": local_fit,
                "local_fd": local_fd,
            }
        )
    spectrum = bundle.cube[y, x].astype(float).round(4).tolist()
    gt_class_id = int(bundle.gt[y, x]) if bundle.gt is not None else None
    gt_class_name = bundle.class_names.get(gt_class_id, "Unlabelled") if gt_class_id else None
    advanced = advanced_pixel_analysis(
        bundle=bundle,
        metadata=metadata,
        spectrum=spectrum_array,
        disabled_groups=metadata.get("disabled_groups", []),
        disabled_cases=metadata.get("disabled_cases", []),
    )
    return {
        "x": x,
        "y": y,
        "wavelengths_nm": metadata["wavelengths_nm"],
        "predicted_class_id": class_id,
        "predicted_class_name": metadata["class_names"][str(class_id)],
        "gt_class_id": gt_class_id,
        "gt_class_name": gt_class_name,
        "confidence": float(confidence_map[y, x]),
        "fit_value": fit_value,
        "depth_value": depth_value,
        "fd_value": fd_value,
        "red_edge_position_nm": red_edge_position_nm,
        "red_edge_shift_nm": red_edge_shift_nm,
        "feature_diagnostics": feature_diagnostics,
        "prototype_preview": prototype.astype(float).round(4).tolist(),
        "spectrum": spectrum,
        **advanced,
    }
