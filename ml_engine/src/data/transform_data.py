"""Train-validation-test splitting and reusable preprocessing pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, RobustScaler

from ml_engine.src.data.clean_data import clean_dataset
from ml_engine.src.data.load_data import load_config
from ml_engine.src.features.feature_engineering import (
    ENGINEERED_NUMERIC_FEATURES,
    LeadFeatureEngineer,
)
from ml_engine.src.features.feature_selection import RareCategoryGrouper


@dataclass
class DatasetSplits:
    """Container holding strictly separated train, validation, and test splits."""

    X_train: pd.DataFrame
    X_val: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_val: pd.Series
    y_test: pd.Series


def split_dataset(
    df: pd.DataFrame,
    config: dict[str, Any] | None = None,
) -> DatasetSplits:
    """Clean dataset and split into stratified train / validation / test sets.

    The final test set is kept strictly separate until final evaluation.
    """
    cfg = config or load_config()
    target_col = cfg["dataset"]["target_column"]
    split_cfg = cfg["splitting"]
    random_state = int(split_cfg.get("random_state", 42))
    test_size = float(split_cfg.get("test_size", 0.15))
    val_size = float(split_cfg.get("val_size", 0.15))

    cleaned = clean_dataset(df, drop_leakage_and_ids=True, config=cfg)
    if target_col not in cleaned.columns:
        raise ValueError(f"Target column '{target_col}' not found after cleaning.")

    X = cleaned.drop(columns=[target_col])
    y = cleaned[target_col].astype(int)

    stratify_arg = y if split_cfg.get("stratify", True) else None
    X_temp, X_test, y_temp, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=stratify_arg
    )

    val_relative = val_size / (1.0 - test_size)
    stratify_temp = y_temp if split_cfg.get("stratify", True) else None
    X_train, X_val, y_train, y_val = train_test_split(
        X_temp,
        y_temp,
        test_size=val_relative,
        random_state=random_state,
        stratify=stratify_temp,
    )

    return DatasetSplits(
        X_train=X_train.reset_index(drop=True),
        X_val=X_val.reset_index(drop=True),
        X_test=X_test.reset_index(drop=True),
        y_train=y_train.reset_index(drop=True),
        y_val=y_val.reset_index(drop=True),
        y_test=y_test.reset_index(drop=True),
    )


def build_preprocessing_pipeline(config: dict[str, Any] | None = None) -> Pipeline:
    """Create the reusable scikit-learn preprocessing & feature engineering pipeline."""
    cfg = config or load_config()
    ds_cfg = cfg["dataset"]
    prep_cfg = cfg["preprocessing"]

    base_numeric_cols: list[str] = list(ds_cfg["numeric_columns"])
    all_numeric_cols: list[str] = base_numeric_cols + list(ENGINEERED_NUMERIC_FEATURES)
    categorical_cols: list[str] = list(ds_cfg["categorical_columns"])

    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", RobustScaler()),
        ]
    )

    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="constant", fill_value="Missing")),
            ("rare_grouper", RareCategoryGrouper(min_freq=float(prep_cfg.get("rare_category_min_freq", 0.01)))),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )

    column_transformer = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, all_numeric_cols),
            ("cat", categorical_transformer, categorical_cols),
        ],
        remainder="drop",
        verbose_feature_names_out=True,
    )

    return Pipeline(
        steps=[
            (
                "feature_engineer",
                LeadFeatureEngineer(
                    base_numeric_cols=base_numeric_cols,
                    iqr_multiplier=float(prep_cfg.get("outlier_iqr_multiplier", 3.0)),
                ),
            ),
            ("column_transformer", column_transformer),
        ]
    )


def get_feature_names(preprocessor: Pipeline) -> list[str]:
    """Extract clean human-readable feature names from a fitted preprocessing pipeline."""
    ct = preprocessor.named_steps["column_transformer"]
    try:
        names = list(ct.get_feature_names_out())
        return [n.replace("num__", "").replace("cat__", "") for n in names]
    except Exception:
        return []
