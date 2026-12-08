"""Random Forest classifier builder for SmartLead AI."""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("smartlead.ml")


def build_random_forest(params: dict[str, Any] | None = None, random_state: int = 42):
    """Create a Random Forest estimator, falling back to XGBRFClassifier if OS policy blocks sklearn.ensemble."""
    cfg = dict(params or {})
    n_estimators = int(cfg.get("n_estimators", 200))
    max_depth = int(cfg.get("max_depth", 10))
    min_samples_leaf = int(cfg.get("min_samples_leaf", 5))
    try:
        from sklearn.ensemble import RandomForestClassifier

        return RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_samples_split=int(cfg.get("min_samples_split", 10)),
            min_samples_leaf=min_samples_leaf,
            class_weight=cfg.get("class_weight", "balanced"),
            n_jobs=1,
            random_state=random_state,
        )
    except ImportError as exc:
        logger.warning("sklearn.ensemble unavailable (%s); using XGBRFClassifier fallback.", exc)
        from xgboost import XGBRFClassifier

        return XGBRFClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_child_weight=min_samples_leaf,
            subsample=0.8,
            colsample_bynode=0.8,
            eval_metric="logloss",
            n_jobs=1,
            random_state=random_state,
        )
