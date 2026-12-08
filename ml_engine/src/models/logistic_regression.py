"""Logistic Regression classifier builder for SmartLead AI."""

from __future__ import annotations

from typing import Any

from sklearn.linear_model import LogisticRegression


def build_logistic_regression(params: dict[str, Any] | None = None, random_state: int = 42) -> LogisticRegression:
    """Create a configured LogisticRegression estimator."""
    cfg = dict(params or {})
    return LogisticRegression(
        max_iter=int(cfg.get("max_iter", 1000)),
        C=float(cfg.get("C", 1.0)),
        class_weight=cfg.get("class_weight", "balanced"),
        random_state=random_state,
    )
