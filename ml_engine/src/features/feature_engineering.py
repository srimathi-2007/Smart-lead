"""Domain-driven feature engineering for lead conversion prediction."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

from ml_engine.src.data.clean_data import (
    apply_outlier_capping,
    compute_iqr_bounds,
    normalize_categorical_values,
    replace_select_placeholders,
)


ENGINEERED_NUMERIC_FEATURES: list[str] = [
    "avg_time_per_visit",
    "pages_x_visits",
    "engagement_intensity",
    "contactable_flag",
    "has_specialization",
    "is_working_professional",
    "country_india_flag",
]


class LeadFeatureEngineer(BaseEstimator, TransformerMixin):
    """Scikit-learn transformer creating leakage-free enquiry behavior features."""

    def __init__(
        self,
        base_numeric_cols: list[str] | None = None,
        iqr_multiplier: float = 3.0,
    ) -> None:
        self.base_numeric_cols = base_numeric_cols or [
            "TotalVisits",
            "Total Time Spent on Website",
            "Page Views Per Visit",
        ]
        self.iqr_multiplier = iqr_multiplier
        self.outlier_bounds_: dict[str, tuple[float, float]] = {}

    def fit(self, X: pd.DataFrame, y=None) -> "LeadFeatureEngineer":
        df = self._prepare_base(X)
        self.outlier_bounds_ = compute_iqr_bounds(
            df, self.base_numeric_cols, multiplier=self.iqr_multiplier
        )
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        df = self._prepare_base(X)
        if self.outlier_bounds_:
            df = apply_outlier_capping(df, self.outlier_bounds_)

        visits = pd.to_numeric(df.get("TotalVisits", 0), errors="coerce").fillna(0.0).clip(lower=0.0)
        time_spent = (
            pd.to_numeric(df.get("Total Time Spent on Website", 0), errors="coerce")
            .fillna(0.0)
            .clip(lower=0.0)
        )
        page_views = (
            pd.to_numeric(df.get("Page Views Per Visit", 0), errors="coerce")
            .fillna(0.0)
            .clip(lower=0.0)
        )

        df["avg_time_per_visit"] = time_spent / (visits + 1.0)
        df["pages_x_visits"] = visits * page_views
        df["engagement_intensity"] = np.log1p(time_spent) * np.log1p(visits)

        do_not_email = df.get("Do Not Email", pd.Series("No", index=df.index)).fillna("No")
        do_not_call = df.get("Do Not Call", pd.Series("No", index=df.index)).fillna("No")
        df["contactable_flag"] = ((do_not_email != "Yes") & (do_not_call != "Yes")).astype(float)

        spec = df.get("Specialization", pd.Series(np.nan, index=df.index))
        df["has_specialization"] = spec.notna().astype(float)

        occ = df.get("What is your current occupation", pd.Series("", index=df.index)).fillna("")
        df["is_working_professional"] = (occ == "Working Professional").astype(float)

        country = df.get("Country", pd.Series("", index=df.index)).fillna("")
        df["country_india_flag"] = (country == "India").astype(float)

        return df

    @staticmethod
    def _prepare_base(X: pd.DataFrame) -> pd.DataFrame:
        df = X.copy() if isinstance(X, pd.DataFrame) else pd.DataFrame(X)
        df = replace_select_placeholders(df)
        df = normalize_categorical_values(df)
        return df
