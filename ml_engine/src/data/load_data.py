"""Dataset loading utilities for SmartLead AI."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "ml_engine" / "src" / "config" / "model_config.yaml"
DEFAULT_RAW_DATA_PATH = PROJECT_ROOT / "ml_engine" / "data" / "raw" / "Leads.csv"


class DatasetNotFoundError(FileNotFoundError):
    """Raised when the X Education Leads.csv dataset is missing."""


def load_config(config_path: str | Path | None = None) -> dict[str, Any]:
    """Load YAML configuration for the ML pipeline."""
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
    if not path.exists():
        raise FileNotFoundError(f"ML configuration file not found at: {path}")
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def resolve_dataset_path(csv_path: str | Path | None = None) -> Path:
    """Resolve the raw dataset path, checking common filenames if needed."""
    if csv_path is not None:
        return Path(csv_path)
    if DEFAULT_RAW_DATA_PATH.exists():
        return DEFAULT_RAW_DATA_PATH
    alt_path = DEFAULT_RAW_DATA_PATH.parent / "Lead Scoring.csv"
    if alt_path.exists():
        return alt_path
    return DEFAULT_RAW_DATA_PATH


def load_raw_dataset(csv_path: str | Path | None = None) -> pd.DataFrame:
    """Load the original X Education Lead Scoring CSV dataset.

    Raises DatasetNotFoundError with actionable instructions if the CSV is absent.
    Never generates synthetic replacement data.
    """
    resolved_path = resolve_dataset_path(csv_path)
    if not resolved_path.exists():
        raise DatasetNotFoundError(
            "X Education Lead Scoring CSV dataset was not found at "
            f"'{resolved_path}'. Please place the original 'Leads.csv' "
            "(9,240 records, 37 columns) into 'ml_engine/data/raw/Leads.csv' "
            "or upload it through the SmartLead AI Dataset Upload screen."
        )

    df = pd.read_csv(resolved_path, encoding="utf-8-sig")
    df.columns = [str(col).strip() for col in df.columns]
    return df
