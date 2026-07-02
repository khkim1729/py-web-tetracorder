from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .data import list_datasets
from .feature_matrix import FEATURE_MATRIX
from .engine import cached_analysis_run, load_result, pixel_report
from .legacy_catalog import legacy_catalog
from .presets import OUTPUT_ROOT
from .schemas import AnalysisRequest


app = FastAPI(title="py-tetracorder", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
app.mount("/outputs", StaticFiles(directory=OUTPUT_ROOT), name="outputs")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/datasets")
def datasets() -> list[dict[str, object]]:
    return list_datasets()


@app.get("/api/capabilities")
def capabilities() -> list[dict[str, object]]:
    return FEATURE_MATRIX


@app.get("/api/legacy/catalog")
def legacy() -> dict[str, object]:
    return legacy_catalog()


@app.post("/api/analyze")
def analyze(request: AnalysisRequest) -> dict[str, object]:
    try:
        run_id = cached_analysis_run(
            request.dataset_name,
            request.scene_name or "",
            request.analysis_mode,
            request.reference_source,
            request.force_unlabelled,
            max_train_per_class=request.max_train_per_class,
            seed=request.seed,
            disabled_groups=tuple(sorted(request.disabled_groups)),
            disabled_cases=tuple(sorted(request.disabled_cases)),
        )
        return load_result(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown dataset or scene: {exc}") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/results/{run_id}")
def result(run_id: str) -> dict[str, object]:
    try:
        return load_result(run_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Result not found") from exc


@app.get("/api/results/{run_id}/pixel")
def result_pixel(run_id: str, x: int, y: int) -> dict[str, object]:
    try:
        return pixel_report(run_id, x=x, y=y)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Result not found") from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
