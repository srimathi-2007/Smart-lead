"""Uploaded CSV dataset validation helpers."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

from ml_engine.src.data.validate_data import ValidationResult, validate_dataset


MAX_CSV_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB


def validate_uploaded_csv(file_path: Path, require_target: bool = True) -> ValidationResult:
    """Read and validate an uploaded CSV file against X Education schema rules."""
    if not file_path.exists():
        raise FileNotFoundError(f"Uploaded file not found: {file_path}")
    if file_path.stat().st_size == 0:
        raise ValueError("Uploaded CSV file is empty.")
    if file_path.stat().st_size > MAX_CSV_SIZE_BYTES:
        raise ValueError("Uploaded CSV file exceeds the 50 MB limit.")

    df = pd.read_csv(file_path, encoding="utf-8-sig")
    df.columns = [str(c).strip() for c in df.columns]
    result = validate_dataset(df, require_target=require_target)
    if not result.is_valid:
        raise ValueError(f"Invalid dataset format: {'; '.join(result.errors)}")
    return result
