from __future__ import annotations

from pydantic import BaseModel, Field


class AnalysisRequest(BaseModel):
    dataset_name: str
    scene_name: str | None = None
    analysis_mode: str = Field(default="legacy", pattern="^(legacy|modern_eval)$")
    reference_source: str = Field(default="scene_local_prototype", pattern="^(scene_local_prototype|legacy_external_convolved)$")
    force_unlabelled: bool = False
    max_train_per_class: int = Field(default=30, ge=5, le=200)
    seed: int = Field(default=13, ge=1, le=99999)
    disabled_groups: list[str] = Field(default_factory=list)
    disabled_cases: list[str] = Field(default_factory=list)
