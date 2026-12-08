"""SHAP global summary and local single-lead explanation utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def _unwrap_shap_values(shap_vals: Any) -> np.ndarray:
    """Normalize SHAP output across tree/linear explainers and binary classes."""
    if isinstance(shap_vals, list):
        arr = np.asarray(shap_vals[-1], dtype=float)
    else:
        arr = np.asarray(shap_vals, dtype=float)
    if arr.ndim == 3:
        arr = arr[:, :, -1]
    return arr


def _native_shap_matrix(estimator: Any, X_matrix: np.ndarray, X_background: np.ndarray) -> np.ndarray:
    """Compute exact TreeSHAP via XGBoost/LightGBM native APIs or LinearSHAP without numba."""
    if hasattr(estimator, "get_booster"):
        import xgboost as xgb

        dmat = xgb.DMatrix(X_matrix)
        contribs = estimator.get_booster().predict(dmat, pred_contribs=True)
        return np.asarray(contribs[:, :-1], dtype=float)

    if hasattr(estimator, "booster_"):
        contribs = estimator.booster_.predict(X_matrix, pred_contrib=True)
        contribs = np.asarray(contribs, dtype=float)
        if contribs.ndim == 2 and contribs.shape[1] == X_matrix.shape[1] + 1:
            return contribs[:, :-1]
        return contribs

    if hasattr(estimator, "coef_"):
        coef = np.asarray(estimator.coef_, dtype=float).ravel()
        bg_mean = np.mean(X_background, axis=0)
        return (X_matrix - bg_mean) * coef

    raise RuntimeError("No native SHAP fallback available for this estimator type.")


def _compute_shap_matrix(estimator: Any, X_matrix: np.ndarray, X_background: np.ndarray) -> np.ndarray:
    """Compute SHAP matrix preferring TreeSHAP/shap package with native fallback."""
    try:
        import shap

        bg = X_background[: min(200, len(X_background))]
        if hasattr(estimator, "feature_importances_"):
            explainer = shap.TreeExplainer(estimator)
            return _unwrap_shap_values(explainer.shap_values(X_matrix))
        if hasattr(estimator, "coef_"):
            explainer = shap.LinearExplainer(estimator, bg)
            return _unwrap_shap_values(explainer.shap_values(X_matrix))
        explainer = shap.KernelExplainer(lambda x: estimator.predict_proba(x)[:, 1], bg[:50])
        return _unwrap_shap_values(explainer.shap_values(X_matrix))
    except Exception:
        return _native_shap_matrix(estimator, X_matrix, X_background)


def compute_global_shap_summary(
    estimator: Any,
    X_sample: np.ndarray,
    feature_names: list[str],
    top_n: int = 15,
    figure_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    """Compute mean absolute SHAP impact per feature and optionally save summary figure."""
    sample = X_sample[: min(300, len(X_sample))]
    shap_matrix = _compute_shap_matrix(estimator, sample, sample)

    mean_abs = np.mean(np.abs(shap_matrix), axis=0)
    n = min(len(mean_abs), len(feature_names))
    ranked = sorted(
        zip(feature_names[:n], mean_abs[:n]),
        key=lambda item: float(item[1]),
        reverse=True,
    )[:top_n]

    if figure_path is not None:
        out = Path(figure_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        rev = list(reversed(ranked))
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.barh([r[0] for r in rev], [float(r[1]) for r in rev], color="#14b8a6")
        ax.set_title("Global SHAP Feature Impact (Mean |SHAP value|)")
        ax.set_xlabel("Mean |SHAP value|")
        plt.tight_layout()
        plt.savefig(out, dpi=150)
        plt.close(fig)

    return [
        {"feature": name, "mean_abs_shap": round(float(val), 5)}
        for name, val in ranked
    ]


def explain_single_prediction(
    estimator: Any,
    X_row: np.ndarray,
    feature_names: list[str],
    X_background: np.ndarray | None = None,
    top_k: int = 6,
) -> list[dict[str, Any]]:
    """Explain an individual lead prediction with top positive/negative SHAP drivers."""
    bg = X_background if X_background is not None else X_row
    try:
        shap_row = _compute_shap_matrix(estimator, X_row, bg)[0]
    except Exception:
        if hasattr(estimator, "coef_"):
            shap_row = estimator.coef_[0] * X_row[0]
        elif hasattr(estimator, "feature_importances_"):
            shap_row = estimator.feature_importances_ * np.sign(X_row[0])
        else:
            return []

    n = min(len(shap_row), len(feature_names))
    ordered = sorted(
        zip(feature_names[:n], shap_row[:n]),
        key=lambda x: abs(float(x[1])),
        reverse=True,
    )[:top_k]

    return [
        {
            "feature": name,
            "impact": round(float(val), 4),
            "direction": "increases_conversion" if float(val) >= 0 else "decreases_conversion",
        }
        for name, val in ordered
    ]
