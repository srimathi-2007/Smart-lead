"""End-to-end training pipeline: load, validate, split, preprocess, train, evaluate, persist."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from ml_engine.src.data.load_data import PROJECT_ROOT, load_config, load_raw_dataset
from ml_engine.src.data.transform_data import (
    build_preprocessing_pipeline,
    get_feature_names,
    split_dataset,
)
from ml_engine.src.data.validate_data import validate_dataset
from ml_engine.src.evaluation.confusion_matrix import (
    compute_confusion_matrix_data,
    save_confusion_matrix_plot,
)
from ml_engine.src.evaluation.feature_importance import (
    extract_feature_importance,
    save_feature_importance_plot,
)
from ml_engine.src.evaluation.metrics import compute_classification_metrics
from ml_engine.src.evaluation.roc_analysis import (
    compute_roc_and_pr_curves,
    save_roc_pr_plots,
)
from ml_engine.src.evaluation.shap_analysis import compute_global_shap_summary
from ml_engine.src.models.model_selector import select_best_model
from ml_engine.src.models.model_trainer import train_and_evaluate_candidates
from ml_engine.src.scoring.lead_segmenter import categorize_lead_score
from ml_engine.src.scoring.score_generator import probability_to_score


ARTIFACTS_DIR = PROJECT_ROOT / "ml_engine" / "artifacts"
REPORTS_DIR = PROJECT_ROOT / "ml_engine" / "reports"
PROCESSED_DIR = PROJECT_ROOT / "ml_engine" / "data" / "processed"


def run_training_pipeline(
    csv_path: str | Path | None = None,
    version_tag: str | None = None,
    config_path: str | Path | None = None,
) -> dict[str, Any]:
    """Execute full ML training, model selection, held-out test evaluation, and artifact saving."""
    cfg = load_config(config_path)
    df = load_raw_dataset(csv_path)
    validation = validate_dataset(df, require_target=True)
    if not validation.is_valid:
        raise ValueError(f"Dataset validation failed: {validation.errors}")

    splits = split_dataset(df, config=cfg)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    splits.X_train.assign(Converted=splits.y_train).to_csv(PROCESSED_DIR / "train.csv", index=False)
    splits.X_val.assign(Converted=splits.y_val).to_csv(PROCESSED_DIR / "val.csv", index=False)
    splits.X_test.assign(Converted=splits.y_test).to_csv(PROCESSED_DIR / "test.csv", index=False)

    preprocessor = build_preprocessing_pipeline(cfg)
    X_train_t = preprocessor.fit_transform(splits.X_train, splits.y_train)
    X_val_t = preprocessor.transform(splits.X_val)
    X_test_t = preprocessor.transform(splits.X_test)
    feature_names = get_feature_names(preprocessor)

    results = train_and_evaluate_candidates(
        X_train_t,
        splits.y_train.to_numpy(),
        X_val_t,
        splits.y_val.to_numpy(),
        config=cfg,
    )

    primary_metric = cfg["training"].get("primary_metric", "roc_auc")
    best = select_best_model(results, primary_metric=primary_metric)

    # Final held-out test evaluation ONLY on the selected best model
    y_test_np = splits.y_test.to_numpy()
    test_probs = best.estimator.predict_proba(X_test_t)[:, 1]
    test_preds = (test_probs >= 0.5).astype(int)
    test_metrics = compute_classification_metrics(y_test_np, test_preds, test_probs)
    cm_data = compute_confusion_matrix_data(y_test_np, test_preds)
    curve_data = compute_roc_and_pr_curves(y_test_np, test_probs)

    importances = extract_feature_importance(best.estimator, feature_names, top_n=20)
    shap_summary = compute_global_shap_summary(
        best.estimator,
        X_test_t,
        feature_names,
        top_n=15,
        figure_path=REPORTS_DIR / "figures" / "shap_summary.png",
    )

    # Save figures
    save_confusion_matrix_plot(
        y_test_np,
        test_preds,
        REPORTS_DIR / "figures" / "confusion_matrix.png",
        model_name=best.name,
    )
    save_roc_pr_plots(
        y_test_np,
        test_probs,
        REPORTS_DIR / "figures" / "roc_curve.png",
        REPORTS_DIR / "figures" / "pr_curve.png",
        model_name=best.name,
    )
    if importances:
        save_feature_importance_plot(
            importances, REPORTS_DIR / "figures" / "feature_importance.png", top_n=15
        )

    # Persist artifacts
    version = version_tag or datetime.now(timezone.utc).strftime("v%Y%m%d_%H%M%S")
    models_dir = ARTIFACTS_DIR / "models"
    prep_dir = ARTIFACTS_DIR / "preprocessors"
    meta_dir = ARTIFACTS_DIR / "metadata"
    metrics_dir = REPORTS_DIR / "metrics"
    scored_dir = REPORTS_DIR / "scored_leads"

    for d in (models_dir, prep_dir, meta_dir, metrics_dir, scored_dir):
        d.mkdir(parents=True, exist_ok=True)

    model_path = models_dir / "best_model.joblib"
    versioned_model_path = models_dir / f"model_{version}.joblib"
    prep_path = prep_dir / "preprocessor.joblib"
    bg_path = prep_dir / "shap_background.npy"

    joblib.dump(best.estimator, model_path)
    joblib.dump(best.estimator, versioned_model_path)
    joblib.dump(preprocessor, prep_path)
    np.save(bg_path, X_train_t[: min(200, len(X_train_t))])

    leaderboard = [
        {
            "model_name": r.name,
            "cv_metrics": r.cv_metrics,
            "validation_metrics": r.validation_metrics,
            "is_selected": r.name == best.name,
        }
        for r in sorted(
            results,
            key=lambda x: x.validation_metrics.get(primary_metric, 0.0),
            reverse=True,
        )
    ]

    trained_at = datetime.now(timezone.utc).isoformat()
    summary: dict[str, Any] = {
        "version": version,
        "trained_at": trained_at,
        "dataset_rows": validation.row_count,
        "dataset_columns": validation.column_count,
        "split_sizes": {
            "train": int(len(splits.X_train)),
            "validation": int(len(splits.X_val)),
            "test": int(len(splits.X_test)),
        },
        "feature_count": len(feature_names),
        "feature_names": feature_names,
        "best_model_name": best.name,
        "validation_leaderboard": leaderboard,
        "test_metrics": test_metrics,
        "confusion_matrix": cm_data,
        "curves": curve_data,
        "feature_importance": importances,
        "shap_summary": shap_summary,
        "artifact_paths": {
            "model": str(model_path),
            "versioned_model": str(versioned_model_path),
            "preprocessor": str(prep_path),
        },
    }

    with (meta_dir / "model_metadata.json").open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    with (metrics_dir / "evaluation_summary.json").open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    with (metrics_dir / "feature_importance.json").open("w", encoding="utf-8") as fh:
        json.dump(importances, fh, indent=2)

    # Score full original dataset and export reference scored CSV
    full_X = df.drop(columns=[cfg["dataset"]["target_column"]])
    full_X_t = preprocessor.transform(full_X)
    full_probs = np.clip(best.estimator.predict_proba(full_X_t)[:, 1], 0.0, 1.0)
    scored_df = pd.DataFrame(
        {
            "Prospect ID": df.get("Prospect ID", pd.Series(range(len(df)))),
            "Lead Number": df.get("Lead Number", pd.Series(range(len(df)))),
            "Lead Origin": df.get("Lead Origin"),
            "Lead Source": df.get("Lead Source"),
            "TotalVisits": df.get("TotalVisits"),
            "Total Time Spent on Website": df.get("Total Time Spent on Website"),
            "Last Activity": df.get("Last Activity"),
            "Converted": df.get("Converted"),
            "Conversion Probability": np.round(full_probs, 4),
            "Lead Score": [probability_to_score(p) for p in full_probs],
        }
    )
    scored_df["Lead Category"] = scored_df["Lead Score"].apply(categorize_lead_score)
    scored_df.to_csv(scored_dir / "scored_leads.csv", index=False)

    return summary
