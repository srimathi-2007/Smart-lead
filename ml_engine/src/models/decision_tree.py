"""Decision Tree classifier builder for SmartLead AI."""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("smartlead.ml")


def build_decision_tree(params: dict[str, Any] | None = None, random_state: int = 42):
    """Create a Decision Tree estimator, falling back to single-tree XGBoost if OS policy blocks sklearn.tree."""
    cfg = dict(params or {})
    max_depth = int(cfg.get("max_depth", 6))
    min_samples_leaf = int(cfg.get("min_samples_leaf", 10))
    try:
        from sklearn.tree import DecisionTreeClassifier

        return DecisionTreeClassifier(
            max_depth=max_depth,
            min_samples_split=int(cfg.get("min_samples_split", 20)),
            min_samples_leaf=min_samples_leaf,
            class_weight=cfg.get("class_weight", "balanced"),
            random_state=random_state,
        )
    except ImportError as exc:
        logger.warning("sklearn.tree unavailable (%s); using single-tree XGBClassifier fallback.", exc)
        from xgboost import XGBClassifier

        return XGBClassifier(
            n_estimators=1,
            max_depth=max_depth,
            min_child_weight=min_samples_leaf,
            learning_rate=1.0,
            subsample=1.0,
            colsample_bytree=1.0,
            eval_metric="logloss",
            n_jobs=1,
            random_state=random_state,
        )
