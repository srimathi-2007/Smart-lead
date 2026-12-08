"""Feature selection and rare-category grouping transformers."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_selection import mutual_info_classif


class RareCategoryGrouper(BaseEstimator, TransformerMixin):
    """Group infrequent categorical levels into 'Other' based on training frequencies."""

    def __init__(self, min_freq: float = 0.01, other_label: str = "Other") -> None:
        self.min_freq = min_freq
        self.other_label = other_label
        self.frequent_categories_: dict[int, set[str]] = {}

    def fit(self, X, y=None) -> "RareCategoryGrouper":
        arr = np.asarray(X, dtype=object)
        if arr.ndim == 1:
            arr = arr.reshape(-1, 1)
        n_rows = max(arr.shape[0], 1)
        self.frequent_categories_ = {}
        for col_idx in range(arr.shape[1]):
            series = pd.Series(arr[:, col_idx]).fillna("Missing").astype(str)
            freqs = series.value_counts(dropna=False) / n_rows
            self.frequent_categories_[col_idx] = set(freqs[freqs >= self.min_freq].index)
        return self

    def transform(self, X):
        arr = np.asarray(X, dtype=object).copy()
        if arr.ndim == 1:
            arr = arr.reshape(-1, 1)
        for col_idx in range(arr.shape[1]):
            allowed = self.frequent_categories_.get(col_idx, set())
            col_vals = pd.Series(arr[:, col_idx]).fillna("Missing").astype(str)
            arr[:, col_idx] = np.where(col_vals.isin(allowed), col_vals, self.other_label)
        return arr

    def get_feature_names_out(self, input_features=None):
        """Return input feature names unchanged for scikit-learn pipeline compatibility."""
        if input_features is not None:
            return np.asarray(input_features, dtype=object)
        return np.asarray([f"x{i}" for i in range(len(self.frequent_categories_))], dtype=object)


def rank_features_by_mutual_info(
    X_transformed: np.ndarray,
    y: np.ndarray,
    feature_names: list[str],
    random_state: int = 42,
) -> pd.DataFrame:
    """Compute mutual information scores for transformed features."""
    scores = mutual_info_classif(X_transformed, y, random_state=random_state)
    ranking = pd.DataFrame(
        {"feature": feature_names, "mutual_info": scores}
    ).sort_values("mutual_info", ascending=False)
    return ranking.reset_index(drop=True)
