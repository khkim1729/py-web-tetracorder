from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import math
from pathlib import Path

import numpy as np
import scipy.io as sio
import tifffile
import yaml

from .presets import DATASET_PRESETS


@dataclass
class DatasetBundle:
    dataset_name: str
    display_name: str
    scene_name: str
    cube: np.ndarray
    gt: np.ndarray | None
    wavelengths_nm: np.ndarray
    class_names: dict[int, str]
    valid_pixel_mask: np.ndarray | None = None
    source_name: str | None = None
    source_url: str | None = None
    source_note: str | None = None
    product_id: str | None = None
    scene_meta: dict[str, object] | None = None


def _load_mat(path: Path, key: str) -> np.ndarray:
    payload = sio.loadmat(path)
    return np.asarray(payload[key])


def _load_wavelengths_from_yaml(path: Path) -> np.ndarray:
    payload = yaml.safe_load(path.read_text())
    wavelengths_um = payload["info"]["wavelengths"]
    return np.asarray(wavelengths_um, dtype=np.float32) * 1000.0


def _parse_envi_header(path: Path) -> dict[str, object]:
    result: dict[str, object] = {}
    lines = path.read_text(errors="ignore").splitlines()
    index = 0
    while index < len(lines):
        raw = lines[index].strip()
        index += 1
        if not raw or raw.upper() == "ENVI" or "=" not in raw:
            continue
        key, value = raw.split("=", 1)
        key = key.strip().lower()
        value = value.strip()
        if value.startswith("{") and not value.endswith("}"):
            parts = [value[1:].strip()]
            while index < len(lines):
                nxt = lines[index].strip()
                index += 1
                if nxt.endswith("}"):
                    parts.append(nxt[:-1].strip())
                    break
                parts.append(nxt)
            value = " ".join(parts)
        elif value.startswith("{") and value.endswith("}"):
            value = value[1:-1].strip()

        if key == "wavelength":
            numbers = [float(item.strip()) for item in value.replace("\n", " ").split(",") if item.strip()]
            result[key] = numbers
        else:
            result[key] = value
    return result


def _parse_brace_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in str(value).split(",") if item.strip()]


def _mars_center_from_header(header: dict[str, object]) -> dict[str, object]:
    map_info = _parse_brace_csv(header.get("map info"))
    proj_info = _parse_brace_csv(header.get("projection info"))
    if len(map_info) < 7 or len(proj_info) < 4:
        return {}
    try:
        samples = int(header["samples"])
        lines = int(header["lines"])
        radius_m = float(proj_info[1])
        std_parallel_deg = float(proj_info[2])
        central_meridian_deg = float(proj_info[3])
        x_origin = float(map_info[3])
        y_origin = float(map_info[4])
        pixel_x = float(map_info[5])
        pixel_y = float(map_info[6])
    except (TypeError, ValueError, KeyError):
        return {}

    center_x = x_origin + ((samples - 1) / 2.0) * pixel_x
    center_y = y_origin - ((lines - 1) / 2.0) * pixel_y
    cos_std = max(math.cos(math.radians(std_parallel_deg)), 1e-6)
    center_lat = math.degrees(center_y / radius_m)
    center_lon = central_meridian_deg + math.degrees(center_x / (radius_m * cos_std))
    center_lon = center_lon % 360.0
    lat_text = f"{abs(center_lat):.2f}°{'N' if center_lat >= 0 else 'S'}"
    lon_text = f"{center_lon:.2f}°E"
    return {
        "projection_name": map_info[0],
        "standard_parallel_deg": std_parallel_deg,
        "central_meridian_deg": central_meridian_deg,
        "center_lat_deg": round(center_lat, 4),
        "center_lon_deg": round(center_lon, 4),
        "pixel_size_m": round(pixel_x, 4),
        "location_label": f"{lat_text}, {lon_text}",
    }


def _envi_dtype(data_type: int, byte_order: int) -> np.dtype:
    mapping = {
        1: np.uint8,
        2: np.int16,
        3: np.int32,
        4: np.float32,
        5: np.float64,
        12: np.uint16,
        13: np.uint32,
        14: np.int64,
        15: np.uint64,
    }
    base = mapping[data_type]
    dtype = np.dtype(base)
    if dtype.itemsize > 1:
        dtype = dtype.newbyteorder("<" if byte_order == 0 else ">")
    return dtype


def _load_envi_cube(hdr_path: Path, image_path: Path) -> tuple[np.ndarray, np.ndarray, float | None]:
    header = _parse_envi_header(hdr_path)
    samples = int(header["samples"])
    lines = int(header["lines"])
    bands = int(header["bands"])
    header_offset = int(header.get("header offset", 0))
    interleave = str(header.get("interleave", "bsq")).lower()
    dtype = _envi_dtype(int(header["data type"]), int(header.get("byte order", 0)))
    wavelength_values = np.asarray(header.get("wavelength", []), dtype=np.float32)
    wavelength_units = str(header.get("wavelength units", "")).strip().lower()
    if wavelength_units.startswith("nano"):
        wavelengths_nm = wavelength_values
    elif wavelength_units.startswith("micro") or wavelength_units in {"um", "micrometers", "micrometer"}:
        wavelengths_nm = wavelength_values * 1000.0
    else:
        wavelengths_nm = wavelength_values * 1000.0 if wavelength_values.size and float(wavelength_values.max()) < 100.0 else wavelength_values

    if interleave == "bil":
        raw = np.memmap(image_path, dtype=dtype, mode="r", offset=header_offset, shape=(lines, bands, samples))
        cube = np.transpose(raw, (0, 2, 1))
    elif interleave == "bsq":
        raw = np.memmap(image_path, dtype=dtype, mode="r", offset=header_offset, shape=(bands, lines, samples))
        cube = np.transpose(raw, (1, 2, 0))
    elif interleave == "bip":
        cube = np.memmap(image_path, dtype=dtype, mode="r", offset=header_offset, shape=(lines, samples, bands))
    else:
        raise ValueError(f"Unsupported ENVI interleave: {interleave}")

    ignore_value = header.get("data ignore value")
    return np.asarray(cube, dtype=np.float32), wavelengths_nm, (float(ignore_value) if ignore_value is not None else None)


def _sanitize_envi_cube(cube: np.ndarray, ignore_value: float | None) -> tuple[np.ndarray, np.ndarray]:
    sanitized = np.asarray(cube, dtype=np.float32).copy()
    invalid = ~np.isfinite(sanitized)
    if ignore_value is not None:
        invalid |= sanitized >= (ignore_value * 0.5)
    invalid |= sanitized > 10_000.0
    sanitized[invalid] = np.nan

    per_pixel_invalid = np.mean(np.isnan(sanitized), axis=2)
    valid_pixel_mask = per_pixel_invalid <= 0.1

    band_fill = np.nanmedian(sanitized[valid_pixel_mask], axis=0) if valid_pixel_mask.any() else np.nanmedian(sanitized.reshape(-1, sanitized.shape[-1]), axis=0)
    band_fill = np.where(np.isfinite(band_fill), band_fill, 0.0).astype(np.float32)
    nan_positions = np.isnan(sanitized)
    if nan_positions.any():
        sanitized[nan_positions] = np.take(band_fill, np.where(nan_positions)[2])
    return sanitized, valid_pixel_mask


def _resolve_scene_config(preset: dict[str, object], scene_name: str | None) -> tuple[str, dict[str, object]]:
    scenes = preset.get("scenes") or {}
    if scenes:
        resolved_scene_name = scene_name or next(iter(scenes))
        scene = scenes[resolved_scene_name]
        return resolved_scene_name, scene
    return scene_name or preset["display_name"], preset


def _scene_meta_from_config(scene: dict[str, object]) -> dict[str, object]:
    meta = {
        "source_name": scene.get("source_name"),
        "source_url": scene.get("source_url"),
        "source_note": scene.get("source_note"),
        "product_id": scene.get("product_id"),
        "region_name": scene.get("region_name"),
    }
    hdr_path = scene.get("hdr_path")
    if hdr_path and Path(hdr_path).exists():
        header = _parse_envi_header(Path(hdr_path))
        meta.update(_mars_center_from_header(header))
    return meta


def _scene_files_ready(scene: dict[str, object]) -> bool:
    cube_path = Path(scene["cube_path"])
    if not cube_path.exists():
        return False
    hdr_path = scene.get("hdr_path")
    if hdr_path:
        hdr = Path(hdr_path)
        if not hdr.exists():
            return False
        header = _parse_envi_header(hdr)
        try:
            lines = int(header["lines"])
            samples = int(header["samples"])
            bands = int(header["bands"])
            header_offset = int(header.get("header offset", 0))
            dtype = _envi_dtype(int(header["data type"]), int(header.get("byte order", 0)))
            expected_bytes = header_offset + (lines * samples * bands * dtype.itemsize)
            if cube_path.stat().st_size < expected_bytes:
                return False
        except (KeyError, TypeError, ValueError):
            return False
    return True


@lru_cache(maxsize=16)
def load_dataset(dataset_name: str, scene_name: str | None = None) -> DatasetBundle:
    preset = DATASET_PRESETS[dataset_name]
    display_name = preset["display_name"]
    resolved_scene_name, scene = _resolve_scene_config(preset, scene_name)

    if dataset_name == "hyrank":
        cube = tifffile.imread(scene["cube_path"]).astype(np.float32)
        gt_path = scene.get("gt_path")
        gt = tifffile.imread(gt_path).astype(np.int16) if gt_path else None
        wavelengths_nm = _load_wavelengths_from_yaml(preset["wavelength_yaml"])
        return DatasetBundle(
            dataset_name=dataset_name,
            display_name=display_name,
            scene_name=resolved_scene_name,
            cube=cube,
            gt=gt,
            wavelengths_nm=wavelengths_nm,
            class_names=preset["class_names"],
            valid_pixel_mask=np.ones(cube.shape[:2], dtype=bool),
            source_name=scene.get("source_name"),
            source_url=scene.get("source_url"),
            source_note=scene.get("source_note"),
            product_id=scene.get("product_id"),
            scene_meta=_scene_meta_from_config(scene),
        )

    if scene.get("format", preset.get("format")) == "envi":
        raw_cube, wavelengths_nm, ignore_value = _load_envi_cube(scene["hdr_path"], scene["cube_path"])
        cube, valid_pixel_mask = _sanitize_envi_cube(raw_cube, ignore_value)
        return DatasetBundle(
            dataset_name=dataset_name,
            display_name=display_name,
            scene_name=resolved_scene_name,
            cube=cube,
            gt=None,
            wavelengths_nm=wavelengths_nm,
            class_names=scene.get("class_names", preset["class_names"]),
            valid_pixel_mask=valid_pixel_mask,
            source_name=scene.get("source_name"),
            source_url=scene.get("source_url"),
            source_note=scene.get("source_note"),
            product_id=scene.get("product_id"),
            scene_meta=_scene_meta_from_config(scene),
        )

    cube = _load_mat(scene["cube_path"], scene.get("cube_key", preset["cube_key"])).astype(np.float32)
    gt = _load_mat(scene["gt_path"], scene.get("gt_key", preset["gt_key"])).astype(np.int16)
    return DatasetBundle(
        dataset_name=dataset_name,
        display_name=display_name,
        scene_name=resolved_scene_name,
        cube=cube,
        gt=gt,
        wavelengths_nm=np.asarray(scene.get("wavelengths_nm", preset["wavelengths_nm"]), dtype=np.float32),
        class_names=scene.get("class_names", preset["class_names"]),
        valid_pixel_mask=np.ones(cube.shape[:2], dtype=bool),
        source_name=scene.get("source_name"),
        source_url=scene.get("source_url"),
        source_note=scene.get("source_note"),
        product_id=scene.get("product_id"),
        scene_meta=_scene_meta_from_config(scene),
    )


def list_datasets() -> list[dict[str, object]]:
    items: list[dict[str, object]] = []
    for dataset_name, preset in DATASET_PRESETS.items():
        available_scenes = {
            scene_name: scene
            for scene_name, scene in preset.get("scenes", {}).items()
            if _scene_files_ready(scene)
        }
        scenes = sorted(available_scenes.keys()) or [preset["display_name"]]
        items.append(
            {
                "name": dataset_name,
                "display_name": preset["display_name"],
                "scenes": scenes,
                "classes": len(preset["class_names"]),
                "source_name": preset.get("source_name"),
                "source_url": preset.get("source_url"),
                "scene_details": {
                    scene_name: {
                        **_scene_meta_from_config(scene),
                    }
                    for scene_name, scene in available_scenes.items()
                },
                "has_ground_truth": bool(
                    preset.get("gt_path")
                    or any(scene.get("gt_path") for scene in available_scenes.values())
                ),
            }
        )
    return items
