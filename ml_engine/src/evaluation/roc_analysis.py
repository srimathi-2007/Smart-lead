"""ROC and Precision-Recall curve analysis and visualization."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    auc,
    precision_recall_curve,
    roc_curve,
)


def compute_roc_and_pr_curves(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    max_points: int = 80,
) -> dict[str, Any]:
    """Compute ROC and Precision-Recall curve points downsampled for UI charts."""
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    roc_auc = float(auc(fpr, tpr))

    precision, recall, _ = precision_recall_curve(y_true, y_prob)
    pr_auc = float(auc(recall, precision))

    roc_step = max(1, len(fpr) // max_points)
    pr_step = max(1, len(precision) // max_points)

    roc_points = [
        {"fpr": round(float(f), 4), "tpr": round(float(t), 4)}
        for f, t in zip(fpr[::roc_step], tpr[::roc_step])
    ]
    if roc_points[-1]["fpr"] != 1.0 or roc_points[-1]["tpr"] != 1.0:
        roc_points.append({"fpr": 1.0, "tpr": 1.0})

    pr_points = [
        {"recall": round(float(r), 4), "precision": round(float(p), 4)}
        for r, p in zip(recall[::pr_step], precision[::pr_step])
    ]

    return {
        "roc_auc": round(roc_auc, 4),
        "pr_auc": round(pr_auc, 4),
        "roc_curve": roc_points,
        "pr_curve": pr_points,
    }


def save_roc_pr_plots(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    roc_output_path: str | Path,
    pr_output_path: str | Path,
    model_name: str = "Best Model",
) -> tuple[Path, Path]:
    """Save ROC curve and Precision-Recall curve PNG plots."""
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    roc_auc = float(auc(fpr, tpr))

    roc_out = Path(roc_output_path)
    roc_out.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(fpr, tpr, color="#0d9488", lw=2.2, label=f"{model_name} (AUC = {roc_auc:.4f})")
    ax.plot([0, 1], [0, 1], color="#94a3b8", linestyle="--", lw=1.2, label="Random Baseline")
    ax.set_title("ROC Curve")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(roc_out, dpi=150)
    plt.close(fig)

    precision, recall, _ = precision_recall_curve(y_true, y_prob)
    pr_auc = float(auc(recall, precision))

    pr_out = Path(pr_output_path)
    pr_out.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(recall, precision, color="#0f766e", lw=2.2, label=f"PR-AUC = {pr_auc:.4f}")
    ax.set_title("Precision-Recall Curve")
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.legend(loc="lower left")
    ax.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(pr_out, dpi=150)
    plt.close(fig)

    return roc_out, pr_out
