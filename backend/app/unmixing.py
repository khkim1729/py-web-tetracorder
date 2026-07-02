from __future__ import annotations

import numpy as np
from scipy.optimize import nnls

from .library import LibraryEntry, library_matrix


def unmix_spectrum(
    spectrum: np.ndarray,
    entries: list[LibraryEntry],
    top_k: int = 4,
) -> dict[str, object]:
    refs = library_matrix(entries)
    mean_centered = refs - refs.mean(axis=1, keepdims=True)
    target = np.asarray(spectrum, dtype=np.float32)
    target_centered = target - target.mean()
    abundances, residual = nnls(mean_centered.T, target_centered)
    if abundances.sum() > 0:
        abundances = abundances / abundances.sum()
    order = np.argsort(abundances)[::-1]
    components = []
    for idx in order[:top_k]:
        if abundances[idx] <= 0:
            continue
        entry = entries[int(idx)]
        components.append(
            {
                "entry_id": entry.entry_id,
                "class_id": entry.class_id,
                "class_name": entry.class_name,
                "abundance": float(abundances[idx]),
                "group_name": entry.group_name,
            }
        )
    reconstruction = (abundances[:, None] * refs).sum(axis=0)
    return {
        "components": components,
        "residual": float(residual),
        "reconstruction": reconstruction.astype(float).round(4).tolist(),
    }
