"""Inference pipeline for single and batch lead scoring with SHAP explanations."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from ml_engine.src.data.load_data import PROJECT_ROOT
from ml_engine.src.data.transform_data import get_feature_names
from ml_engine.src.evaluation.shap_analysis import explain_single_prediction
from ml_engine.src.scoring.lead_segmenter import (
    categorize_lead_score,
    recommended_action_for_category,
)
from ml_engine.src.scoring.probability_calculator import calculate_conversion_probabilities
from ml_engine.src.scoring.score_generator import probability_to_score


ARTIFACTS_DIR = PROJECT_ROOT / "ml_engine" / "artifacts"


class ModelArtifactsNotFoundError(FileNotFoundError):
    """Raised when trained model or preprocessor artifacts do not exist yet."""


class LeadPredictionPipeline:
    """Loads saved ML artifacts and produces probabilities, scores, segments, and explanations."""

    def __init__(self, artifacts_dir: str | Path | None = None) -> None:
        self.artifacts_dir = Path(artifacts_dir) if artifacts_dir else ARTIFACTS_DIR
        self.model = None
        self.preprocessor = None
        self.background = None
        self.feature_names: list[str] = []
        self.metadata: dict[str, Any] = {}
        self.load_artifacts()

    def load_artifacts(self) -> None:
        """Load serialized estimator, preprocessor, background array, and metadata."""
        model_path = self.artifacts_dir / "models" / "best_model.joblib"
        prep_path = self.artifacts_dir / "preprocessors" / "preprocessor.joblib"
        bg_path = self.artifacts_dir / "preprocessors" / "shap_background.npy"
        meta_path = self.artifacts_dir / "metadata" / "model_metadata.json"

        if not model_path.exists() or not prep_path.exists():
            raise ModelArtifactsNotFoundError(
                "Trained model artifacts were not found. Run scripts/train_model.py or "
                "trigger model training from the Model Management page."
            )

        self.model = joblib.load(model_path)
        self.preprocessor = joblib.load(prep_path)
        self.feature_names = get_feature_names(self.preprocessor)
        self.background = np.load(bg_path) if bg_path.exists() else None
        if meta_path.exists():
            with meta_path.open("r", encoding="utf-8") as fh:
                self.metadata = json.load(fh)

    def predict_single(self, lead_payload: dict[str, Any]) -> dict[str, Any]:
        """Score a single lead and explain the top contributing features."""
        df = pd.DataFrame([lead_payload])
        probs, transformed = calculate_conversion_probabilities(self.model, self.preprocessor, df)
        prob = round(float(probs[0]), 4)
        score = probability_to_score(prob)
        category = categorize_lead_score(score)
        explanations = explain_single_prediction(
            self.model,
            transformed,
            self.feature_names,
            X_background=self.background,
            top_k=6,
        )

        return {
            "conversion_probability": prob,
            "lead_score": score,
            "lead_category": category,
            "recommended_action": recommended_action_for_category(category),
            "model_version": self.metadata.get("version", "unknown"),
            "model_name": self.metadata.get("best_model_name", "unknown"),
            "top_features": explanations,
        }

    def predict_batch(self, leads_df: pd.DataFrame) -> list[dict[str, Any]]:
        """Score a DataFrame of leads efficiently."""
        probs, _ = calculate_conversion_probabilities(self.model, self.preprocessor, leads_df)
        results: list[dict[str, Any]] = []
        for prob_val in probs:
            prob = round(float(prob_val), 4)
            score = probability_to_score(prob)
            category = categorize_lead_score(score)
            results.append(
                {
                    "conversion_probability": prob,
                    "lead_score": score,
                    "lead_category": category,
                    "recommended_action": recommended_action_for_category(category),
                }
            )
        return results
