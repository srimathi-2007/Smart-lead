"""Unified model training and cross-validation runner."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from sklearn.model_selection import StratifiedKFold, cross_validate

from ml_engine.src.data.load_data import load_config
from ml_engine.src.evaluation.metrics import compute_classification_metrics
from ml_engine.src.models.decision_tree import build_decision_tree
from ml_engine.src.models.gradient_boosting import build_gradient_boosting, build_xgboost
from ml_engine.src.models.logistic_regression import build_logistic_regression
from ml_engine.src.models.random_forest import build_random_forest


@dataclass
class TrainedModelResult:
    """Holds a fitted estimator alongside CV and validation metrics."""

    name: str
    estimator: Any
    cv_metrics: dict[str, float]
    validation_metrics: dict[str, float]


def get_candidate_models(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Instantiate all configured candidate models."""
    cfg = config or load_config()
    model_cfg = cfg["training"]["models"]
    random_state = int(cfg["splitting"].get("random_state", 42))

    candidates: dict[str, Any] = {
        "logistic_regression": build_logistic_regression(
            model_cfg.get("logistic_regression"), random_state=random_state
        ),
        "decision_tree": build_decision_tree(
            model_cfg.get("decision_tree"), random_state=random_state
        ),
        "random_forest": build_random_forest(
            model_cfg.get("random_forest"), random_state=random_state
        ),
        "gradient_boosting": build_gradient_boosting(
            model_cfg.get("gradient_boosting"), random_state=random_state
        ),
    }

    xgb = build_xgboost(model_cfg.get("xgboost"), random_state=random_state)
    if xgb is not None:
        candidates["xgboost"] = xgb

    return candidates


def train_and_evaluate_candidates(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    config: dict[str, Any] | None = None,
) -> list[TrainedModelResult]:
    """Train each candidate model, run stratified CV, and evaluate on validation set."""
    cfg = config or load_config()
    cv_folds = int(cfg["training"].get("cv_folds", 5))
    random_state = int(cfg["splitting"].get("random_state", 42))
    cv = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=random_state)

    candidates = get_candidate_models(cfg)
    results: list[TrainedModelResult] = []

    for name, estimator in candidates.items():
        cv_scores = cross_validate(
            estimator,
            X_train,
            y_train,
            cv=cv,
            scoring=["accuracy", "precision", "recall", "f1", "roc_auc"],
            n_jobs=1,
        )
        cv_summary = {
            "cv_accuracy_mean": float(np.mean(cv_scores["test_accuracy"])),
            "cv_precision_mean": float(np.mean(cv_scores["test_precision"])),
            "cv_recall_mean": float(np.mean(cv_scores["test_recall"])),
            "cv_f1_mean": float(np.mean(cv_scores["test_f1"])),
            "cv_roc_auc_mean": float(np.mean(cv_scores["test_roc_auc"])),
            "cv_roc_auc_std": float(np.std(cv_scores["test_roc_auc"])),
        }

        estimator.fit(X_train, y_train)
        val_probs = estimator.predict_proba(X_val)[:, 1]
        val_preds = (val_probs >= 0.5).astype(int)
        val_metrics = compute_classification_metrics(y_val, val_preds, val_probs)

        results.append(
            TrainedModelResult(
                name=name,
                estimator=estimator,
                cv_metrics=cv_summary,
                validation_metrics=val_metrics,
            )
        )

    return results
