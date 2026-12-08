"""Gradient Boosting and XGBoost classifier builders."""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("smartlead.ml")


def build_gradient_boosting(params: dict[str, Any] | None = None, random_state: int = 42):
    """Create a Gradient Boosting estimator, falling back to LightGBM if OS policy blocks sklearn.ensemble."""
    cfg = dict(params or {})
    n_estimators = int(cfg.get("n_estimators", 150))
    learning_rate = float(cfg.get("learning_rate", 0.08))
    max_depth = int(cfg.get("max_depth", 4))
    subsample = float(cfg.get("subsample", 0.85))
    try:
        from sklearn.ensemble import GradientBoostingClassifier

        return GradientBoostingClassifier(
            n_estimators=n_estimators,
            learning_rate=learning_rate,
            max_depth=max_depth,
            subsample=subsample,
            random_state=random_state,
        )
    except ImportError as exc:
        logger.warning("sklearn.ensemble unavailable (%s); using LGBMClassifier fallback.", exc)
        from lightgbm import LGBMClassifier

        return LGBMClassifier(
            n_estimators=n_estimators,
            learning_rate=learning_rate,
            max_depth=max_depth,
            subsample=subsample,
            subsample_freq=1,
            n_jobs=1,
            verbose=-1,
            random_state=random_state,
        )


def build_xgboost(params: dict[str, Any] | None = None, random_state: int = 42):
    """Create an XGBClassifier if xgboost is installed; returns None otherwise."""
    try:
        from xgboost import XGBClassifier
    except ImportError:
        return None

    cfg = dict(params or {})
    return XGBClassifier(
        n_estimators=int(cfg.get("n_estimators", 200)),
        learning_rate=float(cfg.get("learning_rate", 0.07)),
        max_depth=int(cfg.get("max_depth", 4)),
        subsample=float(cfg.get("subsample", 0.85)),
        colsample_bytree=float(cfg.get("colsample_bytree", 0.85)),
        eval_metric=cfg.get("eval_metric", "logloss"),
        n_jobs=1,
        random_state=random_state,
    )
