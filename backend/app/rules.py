from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .library import LibraryEntry
from .spectral import top_feature_windows


@dataclass
class RuleConfig:
    disabled_groups: set[str]
    disabled_cases: set[str]


def make_rule_config(disabled_groups: list[str] | None = None, disabled_cases: list[str] | None = None) -> RuleConfig:
    return RuleConfig(disabled_groups=set(disabled_groups or []), disabled_cases=set(disabled_cases or []))


def evaluate_rules(
    spectrum: np.ndarray,
    wavelengths_nm: np.ndarray,
    matches: list[dict[str, object]],
    entries: list[LibraryEntry],
    config: RuleConfig,
) -> dict[str, object]:
    accepted = []
    rejected = []
    entry_by_id = {entry.entry_id: entry for entry in entries}
    for match in matches:
        entry = entry_by_id[match["entry_id"]]
        if entry.group_name in config.disabled_groups:
            rejected.append({**match, "reason": "Group disabled"})
            continue
        if entry.case_name in config.disabled_cases:
            rejected.append({**match, "reason": "Case disabled"})
            continue
        windows = top_feature_windows(entry.spectrum, feature_count=2)
        wavelength_checks = []
        for window in windows:
            wavelength_checks.append(
                {
                    "center_nm": float(wavelengths_nm[window.center]),
                    "diagnostic_strength": float(window.ref_depth),
                }
            )
        accepted.append({**match, "rule_checks": wavelength_checks})
    best = accepted[0] if accepted else None
    return {
        "accepted_matches": accepted,
        "rejected_matches": rejected,
        "best_rule_match": best,
        "disabled_groups": sorted(config.disabled_groups),
        "disabled_cases": sorted(config.disabled_cases),
    }
