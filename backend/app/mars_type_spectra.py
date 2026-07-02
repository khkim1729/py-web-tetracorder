from __future__ import annotations

from functools import lru_cache
import json
import re
from pathlib import Path


_INDEX_PATH = Path(__file__).with_name("mars_type_spectra_index.json")


def _tokens(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-zA-Z][a-zA-Z0-9+-]{2,}", text.lower())
        if token not in {"legacy", "candidate", "cluster", "region", "broad", "narrow", "detection"}
    }


def _category_bonus(category: str, inferred_group: str, inferred_case: str) -> float:
    category_l = category.lower()
    hint = f"{inferred_group} {inferred_case}".lower()
    if "ice" in category_l and any(token in hint for token in ("water", "ice")):
        return 2.5
    if "phyllosilicate" in category_l and any(token in hint for token in ("clay", "al", "fe", "mg", "chlor")):
        return 2.0
    if "carbonate" in category_l and any(token in hint for token in ("carbonate", "calcite", "dolomite")):
        return 2.0
    if "sulfate" in category_l and any(token in hint for token in ("alunite", "sulfate", "jarosite", "gypsum")):
        return 2.0
    if "iron oxide" in category_l and any(token in hint for token in ("iron", "oxide", "hematite", "olivine", "pyroxene")):
        return 1.75
    return 0.0


@lru_cache(maxsize=1)
def type_spectra_index() -> list[dict[str, str]]:
    return json.loads(_INDEX_PATH.read_text())


def recommend_type_spectra(
    top_legacy_title: str,
    inferred_group: str,
    inferred_case: str,
    sensor_code: str,
    top_k: int = 4,
) -> dict[str, object]:
    query_tokens = _tokens(f"{top_legacy_title} {inferred_group} {inferred_case}")
    scored: list[dict[str, object]] = []
    entries = type_spectra_index()
    used_fallback = False
    for entry in entries:
        entry_tokens = _tokens(f"{entry['name']} {entry['category']}")
        token_hits = len(query_tokens & entry_tokens)
        score = token_hits + _category_bonus(entry["category"], inferred_group, inferred_case)
        if "water" in query_tokens and "ice" in entry_tokens:
            score += 0.5
        scored.append(
            {
                **entry,
                "score": round(score, 3),
                "token_hits": token_hits,
                "sensor_code": sensor_code,
            }
        )
    scored.sort(key=lambda item: (-item["score"], item["name"]))
    top = [item for item in scored if item["score"] > 0][:top_k]
    if not top:
        used_fallback = True
        hint = f"{top_legacy_title} {inferred_group} {inferred_case}".lower()
        fallback_order = []
        if any(token in hint for token in ("water", "ice")):
            fallback_order = ["H2O Ice", "CO2 Ice", "Gypsum", "Bassanite"]
        elif any(token in hint for token in ("calcite", "dolomite", "carbonate", "chlor", "ep")):
            fallback_order = ["Calcite", "Mg-Carbonate", "Dolomite", "Chlorite"]
        elif any(token in hint for token in ("iron", "oxide", "olivine", "pyroxene", "hematite")):
            fallback_order = ["Hematite", "Mg-Olivine", "Fe-Olivine", "Low-Ca Pyroxene"]
        else:
            fallback_order = ["Fe/Mg Smectite", "Al-Smectite", "Kaolinite", "Monohydrated sulfate"]
        fallback_map = {item["name"]: item for item in scored}
        top = []
        fallback_scores = [1.25, 1.0, 0.85, 0.7]
        for index, name in enumerate(fallback_order):
            if name not in fallback_map:
                continue
            item = dict(fallback_map[name])
            item["score"] = fallback_scores[min(index, len(fallback_scores) - 1)]
            item["fallback_reason"] = "category-guided fallback"
            top.append(item)
            if len(top) >= top_k:
                break
    else:
        top = top[:top_k]
    return {
        "reference_model": "MRO CRISM Type Spectra Library (MICA)",
        "sensor_code": sensor_code,
        "used_fallback": used_fallback,
        "rationale": [
            "Type spectra suggestions are ranked from token overlap between the clicked-pixel legacy title and the MICA type spectrum name/category.",
            "Category bonuses are added when the inferred legacy group/case points toward water-ice, carbonates, sulfates, phyllosilicates, or iron-oxide families.",
            "In the CRISM Type Spectra Library, the denominator spectrum is a spectrally bland local unit chosen from the same CRISM observation and the same detector column.",
            "If no strong lexical match exists, the UI falls back to category-guided CRISM type spectra so Mars users still get denominator-aware ratio references to inspect.",
        ],
        "matches": top,
    }
