from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import re

from .presets import LEGACY_ROOT


@dataclass(frozen=True)
class LegacyGroup:
    group_id: int
    short_name: str
    description: str
    directory: str | None


@dataclass(frozen=True)
class LegacyCase:
    case_id: int
    short_name: str
    description: str
    directory: str | None


def _safe_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(errors="ignore")


@lru_cache(maxsize=1)
def legacy_catalog() -> dict[str, object]:
    groups_path = LEGACY_ROOT / "tetracorder5.27" / "group.names.txt"
    cmds_path = LEGACY_ROOT / "cuprite95" / "test5.26e1" / "cmds.start.t5.26a"
    groups = _parse_groups(groups_path)
    cases = _parse_cases(groups_path, cmds_path)
    libraries = _parse_libraries(LEGACY_ROOT / "sl1" / "usgs" / "library06.conv")
    sources = _legacy_sources()
    legends = _rule_legends()
    return {
        "groups": [group.__dict__ for group in groups],
        "cases": [case.__dict__ for case in cases],
        "instrument_libraries": libraries,
        "sources": sources,
        "rule_legends": legends,
        "summary": {
            "group_count": len(groups),
            "case_count": len(cases),
            "instrument_library_count": len(libraries),
            "source_file_count": len(sources),
            "rule_legend_count": len(legends),
        },
    }


def _parse_groups(path: Path) -> list[LegacyGroup]:
    groups: list[LegacyGroup] = []
    for line in _safe_text(path).splitlines():
        match = re.match(r"groupname\s+(\d+)\s+(.+?)\s+\\#\s*(.*)$", line.strip())
        if not match:
            continue
        group_id = int(match.group(1))
        short_name = match.group(2).strip()
        description = match.group(3).strip() or short_name
        groups.append(
            LegacyGroup(
                group_id=group_id,
                short_name=short_name,
                description=description,
                directory=None,
            )
        )

    dir_map: dict[int, str] = {}
    cmds_text = _safe_text(LEGACY_ROOT / "cuprite95" / "test5.26e1" / "cmds.start.t5.26a")
    for line in cmds_text.splitlines():
        match = re.match(r"==\[DIRg(\d+)\](.+)/", line.strip())
        if match:
            dir_map[int(match.group(1))] = match.group(2).strip()

    return [
        LegacyGroup(
            group_id=group.group_id,
            short_name=group.short_name,
            description=group.description,
            directory=dir_map.get(group.group_id),
        )
        for group in groups
    ]


def _parse_cases(groups_path: Path, cmds_path: Path) -> list[LegacyCase]:
    cases: list[LegacyCase] = []
    for line in _safe_text(groups_path).splitlines():
        match = re.match(r"casename\s+(\d+)\s+(.+)$", line.strip())
        if not match:
            continue
        case_id = int(match.group(1))
        short_name = match.group(2).strip()
        cases.append(
            LegacyCase(
                case_id=case_id,
                short_name=short_name,
                description=short_name,
                directory=None,
            )
        )

    dir_map: dict[int, str] = {}
    for line in _safe_text(cmds_path).splitlines():
        match = re.match(r"==\[DIRc(\d+)\](.+)/", line.strip())
        if match:
            dir_map[int(match.group(1))] = match.group(2).strip()

    by_id = {case.case_id: case for case in cases}
    for case_id, directory in dir_map.items():
        if case_id not in by_id:
            inferred = directory.replace("case.", "").replace("group.", "").replace(".", " ").strip() or f"case {case_id}"
            by_id[case_id] = LegacyCase(
                case_id=case_id,
                short_name=inferred,
                description=inferred,
                directory=directory,
            )
        else:
            base = by_id[case_id]
            by_id[case_id] = LegacyCase(
                case_id=base.case_id,
                short_name=base.short_name,
                description=base.description,
                directory=directory,
            )

    return [by_id[key] for key in sorted(by_id)]


def _parse_libraries(root: Path) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    if not root.exists():
        return items
    for path in sorted(root.glob("conv.*.cmds")):
        items.append(
            {
                "library_id": path.stem,
                "file_name": path.name,
            }
        )
    return items


def _legacy_sources() -> list[dict[str, object]]:
    files = [
        {
            "label": "Group / case catalog",
            "path": LEGACY_ROOT / "tetracorder5.27" / "group.names.txt",
            "role": "Defines the historical groupname and casename catalog consumed by Tetracorder.",
            "kind": "catalog",
            "patterns": ["groupname", "casename"],
        },
        {
            "label": "Command start file",
            "path": LEGACY_ROOT / "cuprite95" / "test5.26e1" / "cmds.start.t5.26a",
            "role": "Declares DIRg and DIRc mappings and the startup command context for the legacy run.",
            "kind": "command",
            "patterns": ["==[DIRg", "==[DIRc", "diagnostic"],
        },
        {
            "label": "Feature parser",
            "path": LEGACY_ROOT / "tetracorder5.27" / "getifeat.r",
            "role": "RATFOR routine that parses regular feature entries and feature constraints.",
            "kind": "ratfor",
            "patterns": ["subroutine getifeat", "feature", "constraint"],
        },
        {
            "label": "NOT-feature parser",
            "path": LEGACY_ROOT / "tetracorder5.27" / "getnotfeat.r",
            "role": "RATFOR routine that parses exclusionary NOT features and their thresholds.",
            "kind": "ratfor",
            "patterns": ["subroutine getnotfeat", "NOT", "threshold"],
        },
        {
            "label": "Force-disable parser",
            "path": LEGACY_ROOT / "tetracorder5.27" / "readforcedisable.r",
            "role": "RATFOR routine that reads DISABLE/force-disable.txt and masks groups and cases.",
            "kind": "ratfor",
            "patterns": ["subroutine readforcedisable", "DISABLE/force-disable.txt", "groupfdisable", "casefdisable"],
        },
        {
            "label": "Feature setup driver",
            "path": LEGACY_ROOT / "tetracorder5.27" / "reflsetup.r",
            "role": "Interactive/setup-time feature-definition driver that explains D/M/O/W and dispatches getifeat/getnotfeat.",
            "kind": "ratfor",
            "patterns": ["D  =  Diagnostic feature", "M  =  Must have diagnostic", "call getifeat", "call getnotfeat", "NOT Features:"],
        },
        {
            "label": "Command library setup reference",
            "path": LEGACY_ROOT / "tetracorder.cmds" / "tetracorder5.26e.cmds" / "cmd.lib.setup.t5.2e1",
            "role": "Historical command-library specification with diagnostic, optional, and must-have rule semantics.",
            "kind": "command",
            "patterns": ["D  =  Diagnostic feature", "Must have diagnostic", "degrades to case", "diagnostic features"],
        },
    ]
    return [_source_record(item) for item in files if item["path"].exists()]


def _source_record(item: dict[str, object]) -> dict[str, object]:
    path = item["path"]
    patterns = item["patterns"]
    snippets = _snippet_matches(path, patterns)
    return {
        "label": item["label"],
        "role": item["role"],
        "kind": item["kind"],
        "path": str(path.relative_to(LEGACY_ROOT.parent)),
        "file_name": path.name,
        "snippets": snippets,
    }


def _snippet_matches(path: Path, patterns: list[str], limit: int = 6) -> list[dict[str, object]]:
    text = _safe_text(path).splitlines()
    results: list[dict[str, object]] = []
    seen: set[int] = set()
    for pattern in patterns:
        needle = pattern.lower()
        for line_no, line in enumerate(text, 1):
            if needle in line.lower() and line_no not in seen:
                seen.add(line_no)
                results.append(
                    {
                        "line": line_no,
                        "text": line.strip()[:240],
                    }
                )
                if len(results) >= limit:
                    return results
    return results


def _rule_legends() -> list[dict[str, object]]:
    return [
        {
            "name": "Diagnostic feature",
            "code": "D",
            "meaning": "A diagnostic feature must be present for the material interpretation to remain valid.",
            "source_path": "spectroscopy-tetracorder/tetracorder5.27/reflsetup.r",
            "source_line": 300,
        },
        {
            "name": "Must-have diagnostic",
            "code": "M",
            "meaning": "An unconditional must-have diagnostic. The legacy setup text treats it as stricter than a normal diagnostic feature.",
            "source_path": "spectroscopy-tetracorder/tetracorder5.27/reflsetup.r",
            "source_line": 300,
        },
        {
            "name": "Optional feature",
            "code": "O",
            "meaning": "An optional supporting feature. It helps the interpretation but is not mandatory for acceptance.",
            "source_path": "spectroscopy-tetracorder/tetracorder5.27/reflsetup.r",
            "source_line": 300,
        },
        {
            "name": "Weak feature",
            "code": "W",
            "meaning": "A weak feature that can be tracked, but the setup recomputes non-weak enabled features separately.",
            "source_path": "spectroscopy-tetracorder/tetracorder5.27/reflsetup.r",
            "source_line": 300,
        },
        {
            "name": "NOT feature",
            "code": "NOT",
            "meaning": "An exclusionary feature. If the NOT condition is observed above threshold, that material can be rejected.",
            "source_path": "spectroscopy-tetracorder/tetracorder5.27/reflsetup.r",
            "source_line": 305,
        },
        {
            "name": "Force-disable",
            "code": "groupfdisable / casefdisable",
            "meaning": "Legacy mask arrays loaded from DISABLE/force-disable.txt. Final enablement is the product of normal enable and force-disable state.",
            "source_path": "spectroscopy-tetracorder/tetracorder5.27/readforcedisable.r",
            "source_line": 70,
        },
    ]
