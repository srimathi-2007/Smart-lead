"""Global feature importance extraction and visualization."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def extract_feature_importance(
    estimator: Any,
    feature_names: list[str],
    top_n: int = 20,
) -> list[dict[str, Any]]:
    """Extract normalized importance scores from tree or linear estimators."""
    if hasattr(estimator, "feature_importances_"):
        raw_scores = np.asarray(estimator.feature_importances_, dtype=float)
    elif hasattr(estimator, "coef_"):
        raw_scores = np.abs(np.asarray(estimator.coef_, dtype=float).ravel())
    else:
        return []

    n = min(len(raw_scores), len(feature_names))
    raw_scores = raw_scores[:n]
    names = feature_names[:n]
    total = float(np.sum(raw_scores)) or 1.0
    normalized = raw_scores / total

    pairs = sorted(
        zip(names, normalized, raw_scores),
        key=lambda x: x[1],
        reverse=True,
    )[:top_n]

    return [
        {
            "feature": name,
            "importance": round(float(norm_val), 5),
            "raw_importance": round(float(raw_val), 5),
        }
        for name, norm_val, raw_val in pairs
    ]


def save_feature_importance_plot(
    importances: list[dict[str, Any]],
    output_path: str | Path,
    top_n: int = 15,
) -> Path:
    """Save horizontal bar chart of top features."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    subset = list(reversed(importances[:top_n]))

    fig, ax = plt.subplots(figsize=(8, 6))
    labels = [item["feature"] for item in subset]
    values = [item["importance"] for item in subset]
    ax.barh(labels, values, color="#0d9488")
    ax.set_title(f"Top {len(subset)} Most Important Lead Features")
    ax.set_xlabel("Relative Importance")
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close(fig)
    return out
