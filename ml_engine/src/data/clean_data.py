"""Data cleaning utilities handling 'Select' placeholders, leakage removal, and outliers."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from ml_engine.src.data.load_data import load_config


LEAD_SOURCE_NORMALIZATION: dict[str, str] = {
    "google": "Google",
    "welearnblog_Home": "WeLearnBlog_Home",
    "blog": "Blog",
    "bing": "Bing",
    "youtubechannel": "YouTubeChannel",
    "testone": "TestOne",
}


def replace_select_placeholders(df: pd.DataFrame) -> pd.DataFrame:
    """Replace 'Select' form defaults and blank strings with NaN."""
    cleaned = df.copy()
    text_cols = cleaned.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        series = cleaned[col].astype("string").str.strip()
        cleaned[col] = series.replace({"Select": pd.NA, "": pd.NA, "nan": pd.NA, "None": pd.NA})
        cleaned[col] = cleaned[col].astype(object).where(cleaned[col].notna(), np.nan)
    return cleaned


def normalize_categorical_values(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize known casing anomalies in categorical columns."""
    cleaned = df.copy()
    if "Lead Source" in cleaned.columns:
        cleaned["Lead Source"] = cleaned["Lead Source"].replace(LEAD_SOURCE_NORMALIZATION)
    return cleaned


def compute_iqr_bounds(
    df: pd.DataFrame, numeric_cols: list[str], multiplier: float = 3.0
) -> dict[str, tuple[float, float]]:
    """Compute IQR upper/lower capping bounds on training data only."""
    bounds: dict[str, tuple[float, float]] = {}
    for col in numeric_cols:
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        if series.empty:
            continue
        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1
        lower = max(0.0, q1 - multiplier * iqr)
        upper = q3 + multiplier * iqr
        if upper <= lower:
            upper = float(series.quantile(0.99))
        bounds[col] = (lower, upper)
    return bounds


def apply_outlier_capping(
    df: pd.DataFrame, bounds: dict[str, tuple[float, float]]
) -> pd.DataFrame:
    """Clip numeric columns using pre-computed IQR bounds."""
    capped = df.copy()
    for col, (lower, upper) in bounds.items():
        if col in capped.columns:
            capped[col] = pd.to_numeric(capped[col], errors="coerce").clip(lower=lower, upper=upper)
    return capped


def get_excluded_columns(config: dict[str, Any] | None = None) -> list[str]:
    """Return identifier, zero-variance constant, and post-outcome leakage columns."""
    cfg = config or load_config()
    ds = cfg["dataset"]
    return list(
        dict.fromkeys(
            ds.get("identifier_columns", [])
            + ds.get("constant_columns", [])
            + ds.get("leakage_columns", [])
        )
    )


def clean_dataset(
    df: pd.DataFrame,
    drop_leakage_and_ids: bool = True,
    config: dict[str, Any] | None = None,
) -> pd.DataFrame:
    """Clean raw X Education dataset without fitting leakage-sensitive statistics."""
    cfg = config or load_config()
    cleaned = df.copy()
    cleaned.columns = [str(c).strip() for c in cleaned.columns]
    cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    cleaned = replace_select_placeholders(cleaned)
    cleaned = normalize_categorical_values(cleaned)

    for col in cfg["dataset"].get("numeric_columns", []):
        if col in cleaned.columns:
            cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")
            cleaned.loc[cleaned[col] < 0, col] = np.nan

    if drop_leakage_and_ids:
        cols_to_drop = [c for c in get_excluded_columns(cfg) if c in cleaned.columns]
        cleaned = cleaned.drop(columns=cols_to_drop)

    return cleaned
