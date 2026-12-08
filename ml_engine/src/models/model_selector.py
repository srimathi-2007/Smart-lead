"""Best model selection based strictly on validation performance."""

from __future__ import annotations

from ml_engine.src.models.model_trainer import TrainedModelResult


def select_best_model(
    results: list[TrainedModelResult],
    primary_metric: str = "roc_auc",
) -> TrainedModelResult:
    """Rank candidate models by validation primary_metric (tie-break by f1) and return winner."""
    if not results:
        raise ValueError("No trained models available for selection.")

    ranked = sorted(
        results,
        key=lambda r: (
            r.validation_metrics.get(primary_metric, 0.0),
            r.validation_metrics.get("f1_score", 0.0),
        ),
        reverse=True,
    )
    return ranked[0]
