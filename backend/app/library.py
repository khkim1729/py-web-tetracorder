from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from .data import DatasetBundle
from .data import load_dataset
from .legacy_catalog import legacy_catalog
from .spectral import blended_similarity, top_feature_windows


@dataclass
class LibraryEntry:
    entry_id: str
    class_id: int
    class_name: str
    group_name: str
    case_name: str
    spectrum: np.ndarray


def group_name_for_class(class_name: str) -> str:
    catalog = legacy_catalog()
    group_by_id = {item["group_id"]: item["description"] for item in catalog["groups"]}
    lowered = class_name.lower()
    if any(token in lowered for token in ("water", "shadow", "snow", "ice")):
        return group_by_id.get(19, "1.9-2 micron water and ice")
    if any(token in lowered for token in ("tree", "forest", "grass", "vegetation", "olive", "fruit", "soybean", "corn", "wheat", "alfalfa", "meadows", "hay", "oats")):
        return group_by_id.get(3, "vegetation detection")
    if any(token in lowered for token in ("asphalt", "bitumen", "urban", "brick", "metal", "building", "tower", "tiles", "fabric")):
        return group_by_id.get(4, "broad absorptions in the 1.5-micron region")
    if any(token in lowered for token in ("iron", "oxide", "hematite", "goethite")):
        return group_by_id.get(1, "electronic absorptions 1-micron region")
    return group_by_id.get(2, "2 to 2.5-micron region narrow")


def case_name_for_class(class_name: str) -> str:
    catalog = legacy_catalog()
    case_by_id = {item["case_id"]: item["description"] for item in catalog["cases"]}
    lowered = class_name.lower()
    if any(token in lowered for token in ("water", "shadow")):
        return case_by_id.get(5, "veg 1.4um bd")
    if any(token in lowered for token in ("forest", "tree")):
        return case_by_id.get(1, "veg red-edge")
    if any(token in lowered for token in ("grass", "soybean", "corn", "olive", "fruit", "wheat", "alfalfa", "meadows", "hay", "oats")):
        return case_by_id.get(2, "veg type")
    if any(token in lowered for token in ("asphalt", "bitumen", "brick", "metal", "building", "tiles")):
        return case_by_id.get(7, "carbonate-2feat")
    return case_by_id.get(6, "ep-chlor-cal")


def build_reference_library(
    bundle: DatasetBundle,
    max_entries_per_class: int = 10,
    seed: int = 13,
) -> list[LibraryEntry]:
    rng = np.random.default_rng(seed)
    cube_2d = bundle.cube.reshape(-1, bundle.cube.shape[-1])
    gt_flat = bundle.gt.reshape(-1)
    entries: list[LibraryEntry] = []
    for class_id, class_name in bundle.class_names.items():
        indices = np.flatnonzero(gt_flat == class_id)
        if len(indices) == 0:
            continue
        sampled = rng.choice(indices, size=min(max_entries_per_class, len(indices)), replace=False)
        class_samples = cube_2d[sampled]
        order = np.argsort(class_samples.mean(axis=1))
        for idx, sample_idx in enumerate(order):
            entries.append(
                LibraryEntry(
                    entry_id=f"{class_id}-{idx + 1}",
                    class_id=class_id,
                    class_name=class_name,
                    group_name=group_name_for_class(class_name),
                    case_name=case_name_for_class(class_name),
                    spectrum=class_samples[sample_idx].astype(np.float32),
                )
            )
    return entries


@lru_cache(maxsize=32)
def cached_reference_library(
    dataset_name: str,
    scene_name: str,
    max_entries_per_class: int = 10,
    seed: int = 13,
) -> tuple[LibraryEntry, ...]:
    bundle = load_dataset(dataset_name, scene_name)
    return tuple(build_reference_library(bundle, max_entries_per_class=max_entries_per_class, seed=seed))


def library_matrix(entries: list[LibraryEntry]) -> np.ndarray:
    return np.asarray([entry.spectrum for entry in entries], dtype=np.float32)


def search_library(
    spectrum: np.ndarray,
    entries: list[LibraryEntry],
    top_k: int = 5,
) -> list[dict[str, object]]:
    scores = score_library(spectrum, entries)
    order = np.argsort(scores)[::-1][:top_k]
    results = []
    for rank, idx in enumerate(order, start=1):
        entry = entries[int(idx)]
        windows = top_feature_windows(entry.spectrum, feature_count=3)
        results.append(
            {
                "rank": rank,
                "entry_id": entry.entry_id,
                "class_id": entry.class_id,
                "class_name": entry.class_name,
                "group_name": entry.group_name,
                "case_name": entry.case_name,
                "score": float(scores[idx]),
                "feature_centers": [int(window.center) for window in windows],
            }
        )
    return results


def score_library(
    spectrum: np.ndarray,
    entries: list[LibraryEntry],
) -> np.ndarray:
    refs = library_matrix(entries)
    return blended_similarity(np.asarray([spectrum], dtype=np.float32), refs)[0]
