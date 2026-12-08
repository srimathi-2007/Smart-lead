"""Conversion probability calculation from fitted preprocessor and estimator."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def calculate_conversion_probabilities(
    estimator: Any,
    preprocessor: Any,
    leads_df: pd.DataFrame,
) -> tuple[np.ndarray, np.ndarray]:
    """Transform lead rows and return (probabilities, transformed_matrix)."""
    transformed = preprocessor.transform(leads_df)
    probs = estimator.predict_proba(transformed)[:, 1]
    probs = np.clip(np.asarray(probs, dtype=float), 0.0, 1.0)
    return probs, transformed
