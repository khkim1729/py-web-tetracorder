from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import re

import numpy as np

from .legacy_catalog import LEGACY_ROOT, legacy_catalog
from .library import case_name_for_class, group_name_for_class
from .spectral import top_feature_windows


@dataclass
class LegacyExternalEntry:
    title: str
    sensor_code: str
    band_count: int
    group_name: str
    case_name: str


ENTRY_RE = re.compile(r"^\s*(\d+)\s+(.+?)\s+(\d+)\s+\d{2}:\d{2}:\d{2}")
SENSOR_SUFFIX_RE = re.compile(r"\s+s06[a-z0-9]+(?:=[a-z]+)?$", re.IGNORECASE)


def _sensor_root() -> Path:
    return LEGACY_ROOT / "sl1" / "usgs" / "library06.conv"


@lru_cache(maxsize=1)
def external_entries() -> list[LegacyExternalEntry]:
    items: list[LegacyExternalEntry] = []
    root = _sensor_root()
    patterns = ("s06*.list", "s06*.list.txt", "s06*.list.ref.txt")
    seen: set[tuple[str, str]] = set()
    for pattern in patterns:
        for path in sorted(root.glob(pattern)):
            sensor_code = path.name.split(".")[0]
            for line in path.read_text(errors="ignore").splitlines():
                match = ENTRY_RE.match(line)
                if not match:
                    continue
                title = match.group(2).strip()
                band_count = int(match.group(3))
                key = (sensor_code, title)
                if key in seen or title.startswith("Wavelengths") or title.startswith("Resolution") or title.startswith("Data value"):
                    continue
                seen.add(key)
                items.append(
                    LegacyExternalEntry(
                        title=title,
                        sensor_code=sensor_code,
                        band_count=band_count,
                        group_name=group_name_for_class(title),
                        case_name=case_name_for_class(title),
                    )
                )
    return items


def choose_sensor_code(band_count: int) -> str:
    by_sensor: dict[str, int] = {}
    for entry in external_entries():
        by_sensor.setdefault(entry.sensor_code, entry.band_count)
    if not by_sensor:
        return "unknown"
    return min(by_sensor.items(), key=lambda item: abs(item[1] - band_count))[0]


def strip_sensor_suffix(title: str) -> str:
    return SENSOR_SUFFIX_RE.sub("", title).strip()


def material_label_for_title(title: str) -> str:
    cleaned = strip_sensor_suffix(title)
    first_token = cleaned.split()[0] if cleaned else title
    first_token = first_token.replace("_", " ")
    first_token = re.sub(r"\.\d+", "", first_token)
    first_token = first_token.replace("+", " + ")
    return re.sub(r"\s+", " ", first_token).strip()


def library_summary(band_count: int | None = None) -> dict[str, object]:
    entries = external_entries()
    sensor_counts: dict[str, int] = {}
    sensor_material_counts: dict[str, set[str]] = {}
    for entry in entries:
        sensor_counts[entry.sensor_code] = sensor_counts.get(entry.sensor_code, 0) + 1
        sensor_material_counts.setdefault(entry.sensor_code, set()).add(material_label_for_title(entry.title))

    summary: dict[str, object] = {
        "total_entries": len(entries),
        "sensor_family_count": len(sensor_counts),
        "total_material_labels": len({material_label_for_title(entry.title) for entry in entries}),
        "sensor_families": [
            {
                "sensor_code": code,
                "entry_count": count,
                "material_label_count": len(sensor_material_counts.get(code, set())),
            }
            for code, count in sorted(sensor_counts.items())
        ],
    }
    if band_count is not None:
        active_sensor_code = choose_sensor_code(band_count)
        active_entries = [entry for entry in entries if entry.sensor_code == active_sensor_code]
        summary.update(
            {
                "active_sensor_code": active_sensor_code,
                "active_entry_count": len(active_entries),
                "active_material_label_count": len({material_label_for_title(entry.title) for entry in active_entries}),
            }
        )
    return summary


def _keyword_tokens(text: str) -> list[str]:
    raw = re.findall(r"[a-zA-Z][a-zA-Z0-9_+-]{2,}", text.lower())
    stop = {"with", "from", "band", "bands", "class", "type", "cluster", "candidate", "mintill", "notill"}
    return [token for token in raw if token not in stop]


def _feature_token_score(spectrum: np.ndarray, hint_text: str = "") -> tuple[list[str], str, str]:
    windows = top_feature_windows(spectrum.astype(np.float32), feature_count=4)
    centers = [window.center for window in windows]
    tokens: list[str] = []
    for center in centers:
        if center < 30:
            tokens.extend(["iron", "oxide", "pyroxene", "olivine", "garnet"])
        elif center < 80:
            tokens.extend(["vegetation", "water", "ice"])
        elif center < 140:
            tokens.extend(["clay", "alunite", "muscovite", "illite", "kaolinite"])
        else:
            tokens.extend(["carbonate", "calcite", "dolomite", "chlorite", "epidote"])
    tokens.extend(_keyword_tokens(hint_text))
    inferred_group = group_name_for_class((hint_text or " ".join(tokens)) or "mineral")
    inferred_case = case_name_for_class((hint_text or " ".join(tokens)) or "mineral")
    return tokens, inferred_group, inferred_case


def rank_external_candidates(
    spectrum: np.ndarray,
    band_count: int,
    top_k: int = 6,
    hint_text: str = "",
    disabled_groups: list[str] | None = None,
    disabled_cases: list[str] | None = None,
) -> dict[str, object]:
    sensor_code = choose_sensor_code(band_count)
    tokens, inferred_group, inferred_case = _feature_token_score(spectrum, hint_text=hint_text)
    disabled_group_set = set(disabled_groups or [])
    disabled_case_set = set(disabled_cases or [])
    candidates = [
        entry
        for entry in external_entries()
        if entry.sensor_code == sensor_code
        and entry.group_name not in disabled_group_set
        and entry.case_name not in disabled_case_set
    ]
    if not candidates:
        return {
            "sensor_code": sensor_code,
            "inferred_group": inferred_group,
            "inferred_case": inferred_case,
            "matches": [],
            "rationale": ["No parsed legacy external entries were available for this sensor code."],
        }

    ranked = _ranked_entries(candidates, tokens, inferred_group, inferred_case, hint_text)
    ranked.sort(key=lambda item: (-item["score"], item["title"]))
    return {
        "sensor_code": sensor_code,
        "inferred_group": inferred_group,
        "inferred_case": inferred_case,
        "matches": ranked[:top_k],
        "rationale": [
            "Candidates are drawn from the parsed historical convolved-library list files for the nearest sensor/band-count family.",
            "Ranking uses inferred diagnostic-feature family, inferred group/case, and keyword overlap between both the pixel feature family and the current top internal spectral matches against legacy material titles.",
            "This is a Python external-library candidate path. It is not yet a byte-for-byte specpr spectral-vector execution path.",
        ],
    }


def external_group_case_breakdown(
    spectrum: np.ndarray,
    band_count: int,
    disabled_groups: list[str] | None = None,
    disabled_cases: list[str] | None = None,
    hint_text: str = "",
) -> dict[str, object]:
    sensor_code = choose_sensor_code(band_count)
    tokens, inferred_group, inferred_case = _feature_token_score(spectrum, hint_text=hint_text)
    disabled_group_set = set(disabled_groups or [])
    disabled_case_set = set(disabled_cases or [])
    candidates = [
        entry
        for entry in external_entries()
        if entry.sensor_code == sensor_code
        and entry.group_name not in disabled_group_set
        and entry.case_name not in disabled_case_set
    ]
    ranked = _ranked_entries(candidates, tokens, inferred_group, inferred_case, hint_text)
    catalog = legacy_catalog()

    group_rows = []
    for group in catalog["groups"]:
        group_name = group["description"]
        mapped = [item for item in ranked if item["group_name"] == group_name]
        best = max(mapped, key=lambda item: item["score"], default=None)
        reason = None
        if not best:
            if not candidates:
                reason = "No legacy external entries were available for the inferred sensor family."
            else:
                reason = "No external library title in this sensor family mapped to this group after keyword and feature-based ranking."
        group_rows.append(
            {
                "id": group["group_id"],
                "label": f"{group['group_id']}. {group['short_name']}",
                "description": group_name,
                "disabled": group_name in disabled_group_set,
                "expected": group_name == inferred_group,
                "top_match": best,
                "empty_reason": reason,
            }
        )

    case_rows = []
    for item in catalog["cases"]:
        case_name = item["description"]
        mapped = [record for record in ranked if record["case_name"] == case_name]
        best = max(mapped, key=lambda record: record["score"], default=None)
        reason = None
        if not best:
            if not candidates:
                reason = "No legacy external entries were available for the inferred sensor family."
            else:
                reason = "No external library title in this sensor family mapped to this case after keyword and feature-based ranking."
        case_rows.append(
            {
                "id": item["case_id"],
                "label": f"{item['case_id']}. {item['short_name']}",
                "description": case_name,
                "disabled": case_name in disabled_case_set,
                "expected": case_name == inferred_case,
                "top_match": best,
                "empty_reason": reason,
            }
        )

    return {
        "sensor_code": sensor_code,
        "inferred_group": inferred_group,
        "inferred_case": inferred_case,
        "groups": group_rows,
        "cases": case_rows,
        "score_explanation": [
            "Each score is a heuristic legacy-external compatibility score, not a calibrated probability.",
            "The score combines diagnostic-feature token overlap from the clicked pixel, keyword overlap from the current top internal scene matches, and bonuses for matching the inferred legacy group/case.",
            "Formula: score = token_hits + 1.5 * hint_hits + group_bonus + case_bonus.",
            "A score of 0.000 means the title is still the top-ranked entry inside that bucket, but it had no positive token overlap and no inferred-group/case bonus.",
            "A score of 3.000 often means group_bonus 2 plus case_bonus 1, even when token_hits and hint_hits are both zero.",
            "This breakdown is intended to rank the most plausible external-library material title inside each group and case bucket for the clicked pixel.",
        ],
    }


def _ranked_entries(
    candidates: list[LegacyExternalEntry],
    tokens: list[str],
    inferred_group: str,
    inferred_case: str,
    hint_text: str,
) -> list[dict[str, object]]:
    ranked: list[dict[str, object]] = []
    token_set = {token.lower() for token in tokens}
    hint_tokens = set(_keyword_tokens(hint_text))
    for entry in candidates:
        title_lower = entry.title.lower()
        token_hits = sum(1 for token in token_set if token in title_lower)
        hint_hits = sum(1 for token in hint_tokens if token in title_lower)
        group_bonus = 2 if entry.group_name == inferred_group else 0
        case_bonus = 1 if entry.case_name == inferred_case else 0
        score = token_hits + (1.5 * hint_hits) + group_bonus + case_bonus
        ranked.append(
            {
                "title": entry.title,
                "material_label": material_label_for_title(entry.title),
                "sensor_code": entry.sensor_code,
                "band_count": entry.band_count,
                "group_name": entry.group_name,
                "case_name": entry.case_name,
                "score": float(score),
                "token_hits": token_hits,
                "hint_hits": hint_hits,
                "group_bonus": group_bonus,
                "case_bonus": case_bonus,
            }
        )
    return ranked
