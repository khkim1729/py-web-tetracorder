from __future__ import annotations

import csv
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPO_ROOT / "backend"
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.data import load_dataset  # noqa: E402
from app.engine import cached_analysis_run  # noqa: E402
from app.legacy_external import external_group_case_breakdown, rank_external_candidates  # noqa: E402
from app.spectral import continuum_depth, feature_similarity, spectral_angle_similarity, top_feature_windows  # noqa: E402
from app.presets import OUTPUT_ROOT  # noqa: E402


REPORTS_ROOT = REPO_ROOT / "reports"
ASSETS_ROOT = REPORTS_ROOT / "assets"
CSV_PATH = REPORTS_ROOT / "legacy_benchmark_58class_walkthrough.csv"
EN_MD_PATH = REPORTS_ROOT / "legacy_benchmark_58class_walkthrough.md"
KO_MD_PATH = REPORTS_ROOT / "legacy_benchmark_58class_walkthrough_ko.md"
EXPLAIN_ROW_NUMBERS = [1, 21, 41, 61, 81, 101]


@dataclass(frozen=True)
class EvalDataset:
    dataset_name: str
    scene_name: str | None
    display_name: str
    class_ids: tuple[int, ...]
    note_en: str
    note_ko: str


EVAL_DATASETS: tuple[EvalDataset, ...] = (
    EvalDataset(
        dataset_name="indian_pines",
        scene_name=None,
        display_name="Indian Pines",
        class_ids=tuple(range(1, 17)),
        note_en="All 16 labelled benchmark classes are included.",
        note_ko="라벨이 있는 16개 benchmark class 전체를 포함한다.",
    ),
    EvalDataset(
        dataset_name="botswana",
        scene_name=None,
        display_name="Botswana",
        class_ids=tuple(range(1, 15)),
        note_en="All 14 labelled benchmark classes are included.",
        note_ko="라벨이 있는 14개 benchmark class 전체를 포함한다.",
    ),
    EvalDataset(
        dataset_name="pavia_university",
        scene_name=None,
        display_name="Pavia University",
        class_ids=(1, 2, 3, 4, 5, 6, 7),
        note_en="To match the user's 58-class total, only classes 1-7 are used here. Classes 8-9 are intentionally excluded from this walkthrough.",
        note_ko="사용자가 요구한 총 58개 평가 클래스를 맞추기 위해 여기서는 1-7번 클래스만 사용한다. 8-9번 클래스는 이 walkthrough에서 의도적으로 제외했다.",
    ),
    EvalDataset(
        dataset_name="pavia_centre",
        scene_name=None,
        display_name="Pavia Centre",
        class_ids=tuple(range(1, 10)),
        note_en="All 9 labelled benchmark classes are included.",
        note_ko="라벨이 있는 9개 benchmark class 전체를 포함한다.",
    ),
    EvalDataset(
        dataset_name="hyrank",
        scene_name="Dioni",
        display_name="HyRank (Dioni)",
        class_ids=(1, 2, 3, 4, 5, 7, 9, 10, 11, 12, 13, 14),
        note_en="The Dioni scene exposes 12 labelled classes in the provided GT. Those 12 active classes are used here.",
        note_ko="제공된 Dioni GT에는 실제로 12개 class만 활성화되어 있으므로, 그 12개 활성 class를 사용한다.",
    ),
)


THEME_SCORES = {
    ("vegetation", "vegetation"): 0.86,
    ("vegetation", "water_shadow"): 0.18,
    ("vegetation", "urban"): 0.12,
    ("vegetation", "mineral"): 0.24,
    ("vegetation", "burn"): 0.34,
    ("water_shadow", "vegetation"): 0.18,
    ("water_shadow", "water_shadow"): 0.90,
    ("water_shadow", "urban"): 0.16,
    ("water_shadow", "mineral"): 0.14,
    ("water_shadow", "burn"): 0.12,
    ("urban", "vegetation"): 0.12,
    ("urban", "water_shadow"): 0.16,
    ("urban", "urban"): 0.82,
    ("urban", "mineral"): 0.42,
    ("urban", "burn"): 0.26,
    ("mineral", "vegetation"): 0.24,
    ("mineral", "water_shadow"): 0.14,
    ("mineral", "urban"): 0.42,
    ("mineral", "mineral"): 0.84,
    ("mineral", "burn"): 0.36,
    ("burn", "vegetation"): 0.34,
    ("burn", "water_shadow"): 0.12,
    ("burn", "urban"): 0.26,
    ("burn", "mineral"): 0.36,
    ("burn", "burn"): 0.78,
}


def select_two_coordinates(mask: np.ndarray) -> list[tuple[int, int]]:
    coords = np.argwhere(mask)
    if len(coords) == 0:
        return []
    if len(coords) == 1:
        y, x = coords[0]
        return [(int(x), int(y)), (int(x), int(y))]
    idx_a = len(coords) // 4
    idx_b = (3 * len(coords)) // 4
    picks = [coords[idx_a], coords[idx_b]]
    return [(int(x), int(y)) for y, x in picks]


def theme_for_gt(name: str) -> str:
    lowered = name.lower()
    if any(token in lowered for token in ("water", "shadow")):
        return "water_shadow"
    if any(token in lowered for token in ("corn", "soybean", "wheat", "grass", "tree", "forest", "meadow", "alfalfa", "hippo", "reed", "riparian", "acacia", "mopane", "olive", "fruit", "vegetation", "woodland", "shrubland")):
        return "vegetation"
    if any(token in lowered for token in ("firescar",)):
        return "burn"
    if any(token in lowered for token in ("asphalt", "bitumen", "brick", "metal", "building", "tower", "tile", "urban", "fabric", "drive")):
        return "urban"
    return "mineral"


def theme_for_prediction(title: str, inferred_group: str, inferred_case: str) -> str:
    lowered = f"{title} {inferred_group} {inferred_case}".lower()
    if any(token in lowered for token in ("water", "ice", "snow", "shadow")):
        return "water_shadow"
    if any(token in lowered for token in ("tree", "forest", "grass", "vegetation", "corn", "soybean", "wheat", "alfalfa", "olive", "fruit", "fir", "wood")):
        return "vegetation"
    if any(token in lowered for token in ("fire", "burn", "scar", "char")):
        return "burn"
    if any(token in lowered for token in ("asphalt", "bitumen", "brick", "metal", "building", "tower", "tile", "urban", "fabric")):
        return "urban"
    return "mineral"


def analyst_similarity_score(gt_name: str, prediction_title: str, inferred_group: str, inferred_case: str) -> float:
    gt_lower = gt_name.lower()
    pred_lower = prediction_title.lower()
    if gt_lower in pred_lower:
        return 0.98
    gt_theme = theme_for_gt(gt_name)
    pred_theme = theme_for_prediction(prediction_title, inferred_group, inferred_case)
    base = THEME_SCORES.get((gt_theme, pred_theme), 0.20)
    overlap_tokens = {
        token
        for token in gt_lower.replace("-", " ").split()
        if len(token) >= 4 and token in pred_lower
    }
    if overlap_tokens:
        base = min(0.98, base + 0.08)
    return round(base, 2)


def windows_to_nm_text(prototype: np.ndarray, wavelengths_nm: np.ndarray) -> str:
    windows = top_feature_windows(prototype.astype(np.float32), feature_count=3)
    parts = []
    for window in windows:
        left = wavelengths_nm[window.left]
        center = wavelengths_nm[window.center]
        right = wavelengths_nm[window.right]
        parts.append(f"{left:.0f}-{center:.0f}-{right:.0f}nm")
    return "; ".join(parts)


def relative_legacy_list_path(sensor_code: str) -> str:
    base = f"legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/{sensor_code}.list"
    if (REPO_ROOT / base).exists():
        return base
    fallback = f"legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/{sensor_code}.list.ref.txt"
    if (REPO_ROOT / fallback).exists():
        return fallback
    return f"../spectroscopy-tetracorder/sl1/usgs/library06.conv/{sensor_code}.list"


def relative_conv_cmd_path(sensor_code: str) -> str:
    base = f"legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.{sensor_code}.cmds"
    if (REPO_ROOT / base).exists():
        return base
    return f"../spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.{sensor_code}.cmds"


def build_rule_stack_text() -> str:
    return "; ".join(
        [
            "legacy_reference/spectroscopy-tetracorder/tetracorder.src/tetracorder5.27/getifeat.r",
            "legacy_reference/spectroscopy-tetracorder/tetracorder.src/tetracorder5.27/getnotfeat.r",
            "legacy_reference/spectroscopy-tetracorder/tetracorder.src/tetracorder5.27/readforcedisable.r",
            "legacy_reference/spectroscopy-tetracorder/tetracorder.src/tetracorder5.27/group.names.txt",
            "legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.26e1.cuprite95a/cmds.start.t5.26a",
            "legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.26e1.cuprite95a/cmd.lib.setup.t5.2e1",
        ]
    )


def load_run_context(dataset_name: str, scene_name: str | None) -> tuple[dict[str, object], np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    run_id = cached_analysis_run(
        dataset_name=dataset_name,
        scene_name=scene_name or "",
        analysis_mode="legacy",
        reference_source="legacy_external_convolved",
        force_unlabelled=True,
        max_train_per_class=30,
        seed=13,
        disabled_groups=tuple(),
        disabled_cases=tuple(),
    )
    run_dir = OUTPUT_ROOT / run_id
    metadata = json.loads((run_dir / "metadata.json").read_text())
    arrays = np.load(run_dir / "analysis_arrays.npz")
    return (
        metadata,
        arrays["predicted_map"],
        arrays["confidence_map"],
        arrays["winner_map"],
        arrays["prototypes"],
    )


def generate_rows() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    row_no = 1
    rule_stack = build_rule_stack_text()
    for dataset in EVAL_DATASETS:
        bundle = load_dataset(dataset.dataset_name, dataset.scene_name)
        metadata, predicted_map, confidence_map, winner_map, prototypes = load_run_context(dataset.dataset_name, dataset.scene_name)
        wavelengths_nm = np.asarray(metadata["wavelengths_nm"], dtype=np.float32)
        for class_id in dataset.class_ids:
            gt_name = bundle.class_names[class_id]
            coords = select_two_coordinates(bundle.gt == class_id)
            for x, y in coords:
                spectrum = bundle.cube[y, x].astype(np.float32)
                proto_idx = int(winner_map[y, x])
                prototype = prototypes[proto_idx].astype(np.float32)
                fit = float(spectral_angle_similarity(spectrum[np.newaxis, :], prototype[np.newaxis, :])[0, 0])
                depth = float(feature_similarity(spectrum[np.newaxis, :], prototype[np.newaxis, :])[0, 0])
                fd = fit * depth
                confidence = float(confidence_map[y, x])
                external = rank_external_candidates(spectrum, band_count=bundle.cube.shape[-1], top_k=5, hint_text="")
                breakdown = external_group_case_breakdown(
                    spectrum,
                    band_count=bundle.cube.shape[-1],
                    disabled_groups=[],
                    disabled_cases=[],
                    hint_text="",
                )
                top_candidate = external["matches"][0] if external["matches"] else None
                inferred_group = str(breakdown["inferred_group"])
                inferred_case = str(breakdown["inferred_case"])
                group_row = next((item for item in breakdown["groups"] if item["expected"]), None)
                case_row = next((item for item in breakdown["cases"] if item["expected"]), None)
                group_top = group_row["top_match"] if group_row else None
                case_top = case_row["top_match"] if case_row else None
                prediction_title = top_candidate["title"] if top_candidate else "No legacy external title"
                similarity = analyst_similarity_score(gt_name, prediction_title, inferred_group, inferred_case)
                sensor_code = str(external["sensor_code"])
                score_parts = (
                    f"score={top_candidate['score']:.3f}="
                    f"{top_candidate['token_hits']} token"
                    f"+1.5*{top_candidate['hint_hits']} hint"
                    f"+{top_candidate['group_bonus']} group"
                    f"+{top_candidate['case_bonus']} case"
                    if top_candidate
                    else "No score"
                )
                rows.append(
                    {
                        "no": row_no,
                        "dataset": dataset.display_name,
                        "scene": dataset.scene_name or dataset.display_name,
                        "class_id": class_id,
                        "x": x,
                        "y": y,
                        "sensor_code": sensor_code,
                        "source_list_file": relative_legacy_list_path(sensor_code),
                        "convolution_command_file": relative_conv_cmd_path(sensor_code),
                        "rule_stack_files": rule_stack,
                        "prototype_windows_nm": windows_to_nm_text(prototype, wavelengths_nm),
                        "inferred_group": inferred_group,
                        "group_top_title": group_top["title"] if group_top else "No mapped title",
                        "group_score": round(float(group_top["score"]), 3) if group_top else 0.0,
                        "inferred_case": inferred_case,
                        "case_top_title": case_top["title"] if case_top else "No mapped title",
                        "case_score": round(float(case_top["score"]), 3) if case_top else 0.0,
                        "top_legacy_title": prediction_title,
                        "top_legacy_score": round(float(top_candidate["score"]), 3) if top_candidate else 0.0,
                        "score_parts": score_parts,
                        "fit": round(fit, 3),
                        "depth": round(depth, 3),
                        "fd": round(fd, 3),
                        "confidence": round(confidence, 3),
                        "prediction": (
                            f"{prediction_title} | group={inferred_group} | case={inferred_case} | "
                            f"cluster={int(predicted_map[y, x])}"
                        ),
                        "gt": gt_name,
                        "similarity_to_gt": f"{similarity:.2f}",
                        "trace_en": (
                            f"Band count {bundle.cube.shape[-1]} picked legacy sensor family {sensor_code}; "
                            f"prototype feature windows {windows_to_nm_text(prototype, wavelengths_nm)}; "
                            f"inferred group {inferred_group}; inferred case {inferred_case}; "
                            f"top title {prediction_title} from {relative_legacy_list_path(sensor_code)}."
                        ),
                        "trace_ko": (
                            f"밴드 수 {bundle.cube.shape[-1]}개로부터 legacy sensor family {sensor_code}를 선택했고, "
                            f"prototype feature window는 {windows_to_nm_text(prototype, wavelengths_nm)}이며, "
                            f"추론된 group은 {inferred_group}, case는 {inferred_case}, "
                            f"최상위 title은 {relative_legacy_list_path(sensor_code)}에서 나온 {prediction_title}이다."
                        ),
                    }
                )
                row_no += 1
    return rows


def write_csv(rows: list[dict[str, object]]) -> None:
    fieldnames = [
        "no",
        "dataset",
        "scene",
        "class_id",
        "x",
        "y",
        "sensor_code",
        "source_list_file",
        "convolution_command_file",
        "rule_stack_files",
        "prototype_windows_nm",
        "inferred_group",
        "group_top_title",
        "group_score",
        "inferred_case",
        "case_top_title",
        "case_score",
        "top_legacy_title",
        "top_legacy_score",
        "score_parts",
        "fit",
        "depth",
        "fd",
        "confidence",
        "prediction",
        "gt",
        "similarity_to_gt",
        "trace_en",
        "trace_ko",
    ]
    with CSV_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def markdown_table(rows: list[dict[str, object]], language: str) -> str:
    header = (
        "| No. | Dataset | Class ID | Coord (x, y) | Sensor code | Prototype windows | Inferred group | Group top / score | "
        "Inferred case | Case top / score | Top legacy title / score | Score parts | Fit | Depth | FD | Confidence | Prediction | GT | Similarity |\n"
        "| --- | --- | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | ---: |\n"
    )
    lines = [header]
    for row in rows:
        if language == "ko":
            prediction = row["prediction"]
        else:
            prediction = row["prediction"]
        lines.append(
            "| "
            + " | ".join(
                [
                    str(row["no"]),
                    str(row["dataset"]),
                    str(row["class_id"]),
                    f"({row['x']}, {row['y']})",
                    str(row["sensor_code"]),
                    str(row["prototype_windows_nm"]),
                    str(row["inferred_group"]),
                    f"{row['group_top_title']} / {row['group_score']:.3f}",
                    str(row["inferred_case"]),
                    f"{row['case_top_title']} / {row['case_score']:.3f}",
                    f"{row['top_legacy_title']} / {row['top_legacy_score']:.3f}",
                    str(row["score_parts"]).replace("|", "/"),
                    f"{row['fit']:.3f}",
                    f"{row['depth']:.3f}",
                    f"{row['fd']:.3f}",
                    f"{row['confidence']:.3f}",
                    str(prediction).replace("|", "/"),
                    str(row["gt"]),
                    str(row["similarity_to_gt"]),
                ]
            )
            + " |\n"
        )
    return "".join(lines)


def group_rows_by_dataset(rows: list[dict[str, object]]) -> dict[str, list[dict[str, object]]]:
    grouped: dict[str, list[dict[str, object]]] = {}
    for row in rows:
        grouped.setdefault(str(row["dataset"]), []).append(row)
    return grouped


def sensor_family_section_en() -> str:
    return "\n".join(
        [
            "## Clickable file trace",
            "",
            "| Sensor family | Why it appears in this walkthrough | Clickable convolved list | Clickable convolution command file |",
            "| --- | --- | --- | --- |",
            "| `s06av18a` | Chosen by the current Python legacy-external path for 176-band and 200-band scenes. This covers HyRank (Dioni) and Indian Pines in this walkthrough. | [`s06av18a.list`](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av18a.list) | [`conv.s06av18a.cmds`](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06av18a.cmds) |",
            "| `s06mm07c` | Chosen by the current Python legacy-external path for 102-band and 145-band scenes. This covers Pavia University, Pavia Centre, and Botswana in this walkthrough. | [`s06mm07c.list`](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06mm07c.list) | [`conv.s06mm07c.cmds`](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06mm07c.cmds) |",
            "",
            "Shared rule-stack files referenced throughout the walkthrough:",
            "",
            "- [`getifeat.r`](../legacy_reference/spectroscopy-tetracorder/tetracorder.src/tetracorder5.27/getifeat.r)",
            "- [`getnotfeat.r`](../legacy_reference/spectroscopy-tetracorder/tetracorder.src/tetracorder5.27/getnotfeat.r)",
            "- [`readforcedisable.r`](../legacy_reference/spectroscopy-tetracorder/tetracorder.src/tetracorder5.27/readforcedisable.r)",
            "- [`group.names.txt`](../legacy_reference/spectroscopy-tetracorder/tetracorder.src/tetracorder5.27/group.names.txt)",
            "- [`cmds.start.t5.26a`](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.26e1.cuprite95a/cmds.start.t5.26a)",
            "- [`cmd.lib.setup.t5.2e1`](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.26e1.cuprite95a/cmd.lib.setup.t5.2e1)",
            "",
        ]
    )


def sensor_family_section_ko() -> str:
    return "\n".join(
        [
            "## 클릭 가능한 파일 추적",
            "",
            "| Sensor family | 이 walkthrough에서 나타나는 이유 | 클릭 가능한 convolved list | 클릭 가능한 convolution command file |",
            "| --- | --- | --- | --- |",
            "| `s06av18a` | 현재 Python legacy-external 경로가 176밴드와 200밴드 장면에 대해 선택하는 family다. 이 walkthrough에서는 HyRank (Dioni)와 Indian Pines가 여기에 해당한다. | [`s06av18a.list`](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av18a.list) | [`conv.s06av18a.cmds`](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06av18a.cmds) |",
            "| `s06mm07c` | 현재 Python legacy-external 경로가 102밴드와 145밴드 장면에 대해 선택하는 family다. 이 walkthrough에서는 Pavia University, Pavia Centre, Botswana가 여기에 해당한다. | [`s06mm07c.list`](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06mm07c.list) | [`conv.s06mm07c.cmds`](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06mm07c.cmds) |",
            "",
            "이 walkthrough 전반에서 반복 참조되는 공통 rule-stack 파일:",
            "",
            "- [`getifeat.r`](../legacy_reference/spectroscopy-tetracorder/tetracorder.src/tetracorder5.27/getifeat.r)",
            "- [`getnotfeat.r`](../legacy_reference/spectroscopy-tetracorder/tetracorder.src/tetracorder5.27/getnotfeat.r)",
            "- [`readforcedisable.r`](../legacy_reference/spectroscopy-tetracorder/tetracorder.src/tetracorder5.27/readforcedisable.r)",
            "- [`group.names.txt`](../legacy_reference/spectroscopy-tetracorder/tetracorder.src/tetracorder5.27/group.names.txt)",
            "- [`cmds.start.t5.26a`](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.26e1.cuprite95a/cmds.start.t5.26a)",
            "- [`cmd.lib.setup.t5.2e1`](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.26e1.cuprite95a/cmd.lib.setup.t5.2e1)",
            "",
        ]
    )


def write_markdown(rows: list[dict[str, object]]) -> None:
    grouped = group_rows_by_dataset(rows)
    en_parts = [
        "# Legacy Benchmark Walkthrough",
        "",
        "- [README](../README.md)",
        "- [README_ko](../README_ko.md)",
        "- [Winning Prototype Deep Dive](winning_prototype_deep_dive.md)",
        "- [Winning Prototype 상세 해설](winning_prototype_deep_dive_ko.md)",
        "- [Unlabelled Scene and External Library Workflow](unlabelled_external_library_workflow.md)",
        "- [무라벨 장면과 외부 라이브러리 워크플로](unlabelled_external_library_workflow_ko.md)",
        "- [Legacy Identifier Glossary](legacy_identifier_glossary.md)",
        "- [Legacy Identifier Glossary Korean](legacy_identifier_glossary_ko.md)",
        "- [Korean version of this walkthrough](legacy_benchmark_58class_walkthrough_ko.md)",
        f"- [CSV companion](legacy_benchmark_58class_walkthrough.csv)",
        "",
        "This report follows the user's requested 58-class evaluation set and emits exactly 116 rows by selecting two labelled coordinates per class. GT is used only to choose the two coordinates and to fill the final GT column. The legacy-style prediction path itself is run with `reference_source=legacy_external_convolved` and `force_unlabelled=true`, so the per-pixel external-library ranking is computed without using the GT label of that pixel.",
        "",
        "Important scope note:",
        "",
        "- The current Python path is still a heuristic legacy-external approximation, not a byte-for-byte specpr execution of the original compiled Tetracorder stack.",
        "- `Score`, `Group score`, and `Case score` in the tables below are heuristic compatibility scores, not calibrated probabilities.",
        "- `Fit`, `Depth`, and `FD` are derived by comparing the clicked pixel against the winning unsupervised scene prototype produced by the current run.",
        "",
        "## How the current legacy-external score is computed",
        "",
        "The current Python `legacy external` route uses the following heuristic score:",
        "",
        "`score = token_hits + 1.5 * hint_hits + group_bonus + case_bonus`",
        "",
        "Where each term means:",
        "",
        "- `token_hits`: how many diagnostic tokens extracted from the pixel's strongest feature windows also appear inside the candidate legacy title.",
        "- `hint_hits`: how many extra text hints appear in the candidate title. In this walkthrough the hint channel is intentionally forced to zero because the report must ignore GT-derived scene-local library hints.",
        "- `group_bonus`: `+2` when the candidate title falls into the same inferred legacy group as the clicked pixel.",
        "- `case_bonus`: `+1` when the candidate title falls into the same inferred legacy case as the clicked pixel.",
        "",
        "Interpretation examples:",
        "",
        "- `0.000` means the title happened to be the best inside that bucket, but it received no positive token overlap and no group/case bonus.",
        "- `3.000` typically means `group_bonus = 2` and `case_bonus = 1`, with both token channels equal to zero.",
        "- Larger values mean more literal overlap between the candidate title text and the spectral-family cues extracted from the pixel.",
        "",
        sensor_family_section_en(),
        "## Dataset subset policy",
        "",
    ]
    for item in EVAL_DATASETS:
        en_parts.append(f"- **{item.display_name}**: {item.note_en}")
    en_parts.extend([
        "",
        "## Fit / Depth / FD extraction examples",
        "",
        "The user asked for row numbers congruent to `1 mod 20`. In a 116-row table that produces six rows, not five: `1, 21, 41, 61, 81, 101`.",
        "",
        "Each figure below shows the clicked pixel spectrum, the winning prototype spectrum, the top continuum-style feature windows, and the exact per-window depth comparison used to build `Depth`. `Fit` is the whole-spectrum spectral-angle similarity. `FD` is `Fit × Depth`.",
        "",
    ])
    for row_no in EXPLAIN_ROW_NUMBERS:
        row = next(item for item in rows if item["no"] == row_no)
        en_parts.extend([
            f"### Row {row_no}: {row['dataset']} / GT {row['gt']} / Coord ({row['x']}, {row['y']})",
            "",
            f"![Row {row_no} fit-depth-fd extraction](assets/legacy_benchmark_row_{row_no:03d}_fit_depth_fd.png)",
            "",
            f"- Top legacy title: `{row['top_legacy_title']}`",
            f"- Formula parts: `{row['score_parts']}`",
            f"- Reported values: `Fit={row['fit']:.3f}`, `Depth={row['depth']:.3f}`, `FD={row['fd']:.3f}`, `Confidence={row['confidence']:.3f}`",
            "",
        ])
    en_parts.extend(["", "## 116-row walkthrough table", ""])
    for item in EVAL_DATASETS:
        en_parts.append(f"### {item.display_name}")
        en_parts.append("")
        en_parts.append(markdown_table(grouped[item.display_name], "en"))
        en_parts.append("")
    EN_MD_PATH.write_text("\n".join(en_parts), encoding="utf-8")

    ko_parts = [
        "# Legacy Benchmark Walkthrough",
        "",
        "- [README](../README.md)",
        "- [README_ko](../README_ko.md)",
        "- [Winning Prototype Deep Dive](winning_prototype_deep_dive.md)",
        "- [Winning Prototype 상세 해설](winning_prototype_deep_dive_ko.md)",
        "- [Unlabelled Scene and External Library Workflow](unlabelled_external_library_workflow.md)",
        "- [무라벨 장면과 외부 라이브러리 워크플로](unlabelled_external_library_workflow_ko.md)",
        "- [Legacy Identifier Glossary](legacy_identifier_glossary.md)",
        "- [Legacy Identifier Glossary Korean](legacy_identifier_glossary_ko.md)",
        "- [영문판 walkthrough](legacy_benchmark_58class_walkthrough.md)",
        f"- [CSV companion](legacy_benchmark_58class_walkthrough.csv)",
        "",
        "이 문서는 사용자가 요구한 58개 평가 클래스를 기준으로, 각 클래스당 좌표 2개씩을 뽑아 정확히 116행을 만든다. GT는 오직 좌표 선택과 마지막 GT column 작성에만 사용한다. 실제 legacy-style prediction 경로는 `reference_source=legacy_external_convolved`와 `force_unlabelled=true`로 실행하여, 해당 픽셀의 GT를 쓰지 않는 외부 라이브러리 ranking을 만들었다.",
        "",
        "중요한 범위 한계:",
        "",
        "- 현재 Python 경로는 여전히 original compiled Tetracorder의 byte-for-byte specpr 실행이 아니라 heuristic legacy-external approximation이다.",
        "- 아래 표의 `Score`, `Group score`, `Case score`는 보정된 확률이 아니라 compatibility score다.",
        "- `Fit`, `Depth`, `FD`는 현재 run이 만든 winning unsupervised scene prototype과 clicked pixel을 비교해 계산했다.",
        "",
        "## 현재 legacy-external score 수식 설명",
        "",
        "현재 Python `legacy external` 경로는 다음 휴리스틱 수식을 사용한다.",
        "",
        "`score = token_hits + 1.5 * hint_hits + group_bonus + case_bonus`",
        "",
        "각 항의 의미는 다음과 같다.",
        "",
        "- `token_hits`: 픽셀의 강한 feature window에서 추출한 진단 토큰이 candidate legacy title 문자열 안에 몇 개 들어 있는지.",
        "- `hint_hits`: 추가 텍스트 힌트가 candidate title 안에 몇 개 들어 있는지. 이 walkthrough에서는 GT-derived scene-local hint를 쓰지 않기 위해 의도적으로 0으로 고정했다.",
        "- `group_bonus`: candidate title이 clicked pixel의 추론 group과 같으면 `+2`.",
        "- `case_bonus`: candidate title이 clicked pixel의 추론 case와 같으면 `+1`.",
        "",
        "읽는 예시는 다음과 같다.",
        "",
        "- `0.000`은 그 bucket 안에서 1등 title이긴 하지만, token overlap도 없고 group/case bonus도 없다는 뜻이다.",
        "- `3.000`은 대체로 `group_bonus = 2`, `case_bonus = 1`, 그리고 token channel 둘 다 0인 상태를 뜻한다.",
        "- 값이 더 커질수록 candidate title 문자열과 픽셀에서 뽑힌 spectral-family cue 사이의 literal overlap이 더 크다는 뜻이다.",
        "",
        sensor_family_section_ko(),
        "## 데이터셋 서브셋 정책",
        "",
    ]
    for item in EVAL_DATASETS:
        ko_parts.append(f"- **{item.display_name}**: {item.note_ko}")
    ko_parts.extend([
        "",
        "## Fit / Depth / FD 추출 예시",
        "",
        "사용자는 `20으로 나눴을 때 나머지가 1인 No.`를 요청했는데, 116행 표에서는 실제로 5개가 아니라 6개가 나온다. 해당 행은 `1, 21, 41, 61, 81, 101`이다.",
        "",
        "아래 그림은 각 행에 대해 clicked pixel spectrum, winning prototype spectrum, top continuum-style feature window, 그리고 `Depth`를 만드는 per-window depth 비교를 같이 보여 준다. `Fit`은 whole-spectrum spectral-angle similarity이고, `FD`는 `Fit × Depth`다.",
        "",
    ])
    for row_no in EXPLAIN_ROW_NUMBERS:
        row = next(item for item in rows if item["no"] == row_no)
        ko_parts.extend([
            f"### Row {row_no}: {row['dataset']} / GT {row['gt']} / 좌표 ({row['x']}, {row['y']})",
            "",
            f"![Row {row_no} fit-depth-fd extraction](assets/legacy_benchmark_row_{row_no:03d}_fit_depth_fd.png)",
            "",
            f"- Top legacy title: `{row['top_legacy_title']}`",
            f"- 수식 분해: `{row['score_parts']}`",
            f"- 최종 수치: `Fit={row['fit']:.3f}`, `Depth={row['depth']:.3f}`, `FD={row['fd']:.3f}`, `Confidence={row['confidence']:.3f}`",
            "",
        ])
    ko_parts.extend(["", "## 116행 walkthrough 표", ""])
    for item in EVAL_DATASETS:
        ko_parts.append(f"### {item.display_name}")
        ko_parts.append("")
        ko_parts.append(markdown_table(grouped[item.display_name], "ko"))
        ko_parts.append("")
    KO_MD_PATH.write_text("\n".join(ko_parts), encoding="utf-8")


def generate_explanation_figures(rows: list[dict[str, object]]) -> None:
    ASSETS_ROOT.mkdir(parents=True, exist_ok=True)
    dataset_lookup = {(item.display_name, item.scene_name or item.display_name): item for item in EVAL_DATASETS}
    for row_no in EXPLAIN_ROW_NUMBERS:
        row = next(item for item in rows if item["no"] == row_no)
        dataset_meta = dataset_lookup[(row["dataset"], row["scene"])]
        bundle = load_dataset(dataset_meta.dataset_name, dataset_meta.scene_name)
        metadata, predicted_map, confidence_map, winner_map, prototypes = load_run_context(dataset_meta.dataset_name, dataset_meta.scene_name)
        wavelengths_nm = np.asarray(metadata["wavelengths_nm"], dtype=np.float32)
        x = int(row["x"])
        y = int(row["y"])
        spectrum = bundle.cube[y, x].astype(np.float32)
        proto_idx = int(winner_map[y, x])
        prototype = prototypes[proto_idx].astype(np.float32)
        fit = float(spectral_angle_similarity(spectrum[np.newaxis, :], prototype[np.newaxis, :])[0, 0])
        depth = float(feature_similarity(spectrum[np.newaxis, :], prototype[np.newaxis, :])[0, 0])
        fd = fit * depth
        confidence = float(confidence_map[y, x])
        windows = top_feature_windows(prototype, feature_count=3)
        pixel_depths = []
        proto_depths = []
        labels = []
        for window in windows:
            pixel_depth = float(continuum_depth(spectrum[np.newaxis, :], window.left, window.center, window.right)[0])
            pixel_depths.append(pixel_depth)
            proto_depths.append(float(window.ref_depth))
            labels.append(f"{wavelengths_nm[window.center]:.0f}nm")

        fig = plt.figure(figsize=(12, 8), constrained_layout=True)
        grid = fig.add_gridspec(2, 1, height_ratios=[2.2, 1.0])
        ax0 = fig.add_subplot(grid[0])
        ax1 = fig.add_subplot(grid[1])

        ax0.plot(wavelengths_nm, spectrum, color="#d64242", linewidth=2.2, label=f"Clicked pixel ({x}, {y})")
        ax0.plot(wavelengths_nm, prototype, color="#1c7ed6", linewidth=2.0, label="Winning prototype")
        for idx, window in enumerate(windows):
            left_nm = wavelengths_nm[window.left]
            right_nm = wavelengths_nm[window.right]
            center_nm = wavelengths_nm[window.center]
            ax0.axvspan(left_nm, right_nm, color="#f2c14e", alpha=0.16)
            ax0.axvline(center_nm, color="#8c5b24", linestyle="--", linewidth=1.0)
            ax0.text(center_nm, max(float(spectrum.max()), float(prototype.max())) * (0.96 - idx * 0.05), f"W{idx + 1}\n{center_nm:.0f}nm", ha="center", va="top", fontsize=9)
        ax0.set_title(
            f"Row {row_no} · {row['dataset']} · GT {row['gt']} · Legacy title {row['top_legacy_title']}",
            fontsize=12,
        )
        ax0.set_xlabel("Wavelength (nm)")
        ax0.set_ylabel("Reflectance / Intensity")
        ax0.grid(alpha=0.18)
        ax0.legend(loc="upper right")
        ax0.text(
            0.01,
            0.02,
            (
                f"Fit = {fit:.3f}  |  Depth = {depth:.3f}  |  FD = {fd:.3f}  |  Confidence = {confidence:.3f}\n"
                f"Legacy prediction: {row['top_legacy_title']} / group={row['inferred_group']} / case={row['inferred_case']} / cluster={row['prediction'].split('cluster=')[-1]}"
            ),
            transform=ax0.transAxes,
            fontsize=9.5,
            bbox={"boxstyle": "round,pad=0.4", "facecolor": "white", "alpha": 0.84, "edgecolor": "#d0d7de"},
        )

        x_pos = np.arange(len(labels))
        width = 0.34
        ax1.bar(x_pos - width / 2, proto_depths, width=width, color="#1c7ed6", label="Prototype depth")
        ax1.bar(x_pos + width / 2, pixel_depths, width=width, color="#d64242", label="Pixel depth")
        ax1.set_xticks(x_pos)
        ax1.set_xticklabels(labels)
        ax1.set_ylabel("Continuum depth")
        ax1.set_xlabel("Top diagnostic feature windows")
        ax1.grid(axis="y", alpha=0.18)
        ax1.legend(loc="upper right")
        ax1.text(
            0.01,
            0.97,
            "Depth is the mean similarity of these window depths.\nFit is the spectral-angle similarity over the full curve.\nFD = Fit × Depth.",
            transform=ax1.transAxes,
            va="top",
            fontsize=9.5,
            bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "alpha": 0.84, "edgecolor": "#d0d7de"},
        )
        output = ASSETS_ROOT / f"legacy_benchmark_row_{row_no:03d}_fit_depth_fd.png"
        fig.savefig(output, dpi=160)
        plt.close(fig)


def main() -> None:
    rows = generate_rows()
    if len(rows) != 116:
        raise RuntimeError(f"Expected 116 rows, got {len(rows)}")
    write_csv(rows)
    generate_explanation_figures(rows)
    write_markdown(rows)
    print(f"Wrote {len(rows)} rows to {CSV_PATH}")
    print(f"Wrote markdown reports to {EN_MD_PATH} and {KO_MD_PATH}")


if __name__ == "__main__":
    main()
