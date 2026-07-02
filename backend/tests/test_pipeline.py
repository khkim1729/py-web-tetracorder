from __future__ import annotations

from app.data import load_dataset
from app.engine import run_analysis


def test_indian_pines_pipeline() -> None:
    bundle = load_dataset("indian_pines")
    result = run_analysis(bundle, analysis_mode="modern_eval", max_train_per_class=12, seed=7)
    assert result["metrics"]["overall_accuracy"] > 0.42


def test_hyrank_pipeline() -> None:
    bundle = load_dataset("hyrank", "Dioni")
    result = run_analysis(bundle, analysis_mode="modern_eval", max_train_per_class=12, seed=7)
    assert result["metrics"]["overall_accuracy"] > 0.35
