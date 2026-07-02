from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class FeatureWindow:
    center: int
    left: int
    right: int
    ref_depth: float


def normalize_rows(matrix: np.ndarray) -> np.ndarray:
    denom = np.linalg.norm(matrix, axis=1, keepdims=True) + 1e-8
    return matrix / denom


def continuum_depth(values: np.ndarray, left: int, center: int, right: int) -> np.ndarray:
    left_v = values[..., left]
    right_v = values[..., right]
    span = max(right - left, 1)
    weight = (center - left) / span
    continuum = left_v * (1.0 - weight) + right_v * weight
    return np.clip((continuum - values[..., center]) / (np.abs(continuum) + 1e-6), 0.0, None)


def top_feature_windows(reference: np.ndarray, feature_count: int = 6) -> list[FeatureWindow]:
    ref = reference.astype(np.float32)
    minima = []
    for center in range(4, ref.shape[0] - 4):
        if ref[center] <= ref[center - 1] and ref[center] <= ref[center + 1]:
            left = max(0, center - 3)
            right = min(ref.shape[0] - 1, center + 3)
            depth = float(continuum_depth(ref[np.newaxis, :], left, center, right)[0])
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


def spectral_angle_similarity(matrix: np.ndarray, references: np.ndarray) -> np.ndarray:
    cube_norm = normalize_rows(matrix)
    ref_norm = normalize_rows(references)
    cosine = np.clip(cube_norm @ ref_norm.T, -1.0, 1.0)
    return 1.0 - np.arccos(cosine) / np.pi


def feature_similarity(matrix: np.ndarray, references: np.ndarray) -> np.ndarray:
    scores = np.zeros((matrix.shape[0], references.shape[0]), dtype=np.float32)
    for ref_idx, reference in enumerate(references):
        windows = top_feature_windows(reference)
        parts = []
        for window in windows:
            pixel_depth = continuum_depth(matrix, window.left, window.center, window.right)
            depth_delta = np.abs(pixel_depth - window.ref_depth)
            parts.append(np.exp(-depth_delta / (window.ref_depth + 1e-4)))
        scores[:, ref_idx] = np.mean(parts, axis=0)
    return scores


def blended_similarity(matrix: np.ndarray, references: np.ndarray) -> np.ndarray:
    sam = spectral_angle_similarity(matrix, references)
    feat = feature_similarity(matrix, references)
    return 0.6 * sam + 0.4 * feat


def resample_spectrum(
    wavelengths_nm: np.ndarray,
    spectrum: np.ndarray,
    target_wavelengths_nm: np.ndarray,
) -> np.ndarray:
    source = np.asarray(wavelengths_nm, dtype=np.float32)
    values = np.asarray(spectrum, dtype=np.float32)
    target = np.asarray(target_wavelengths_nm, dtype=np.float32)
    return np.interp(target, source, values).astype(np.float32)
