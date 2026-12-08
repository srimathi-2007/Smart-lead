"""Dataset schema and quality validation for X Education Lead Scoring data."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd


EXPECTED_COLUMNS: list[str] = [
    "Prospect ID",
    "Lead Number",
    "Lead Origin",
    "Lead Source",
    "Do Not Email",
    "Do Not Call",
    "Converted",
    "TotalVisits",
    "Total Time Spent on Website",
    "Page Views Per Visit",
    "Last Activity",
    "Country",
    "Specialization",
    "How did you hear about X Education",
    "What is your current occupation",
    "What matters most to you in choosing a course",
    "Search",
    "Magazine",
    "Newspaper Article",
    "X Education Forums",
    "Newspaper",
    "Digital Advertisement",
    "Through Recommendations",
    "Receive More Updates About Our Courses",
    "Tags",
    "Lead Quality",
    "Update me on Supply Chain Content",
    "Get updates on DM Content",
    "Lead Profile",
    "City",
    "Asymmetrique Activity Index",
    "Asymmetrique Profile Index",
    "Asymmetrique Activity Score",
    "Asymmetrique Profile Score",
    "I agree to pay the amount through cheque",
    "A free copy of Mastering The Interview",
    "Last Notable Activity",
]

REQUIRED_INFERENCE_COLUMNS: list[str] = [
    "Lead Origin",
    "Lead Source",
    "TotalVisits",
    "Total Time Spent on Website",
    "Page Views Per Visit",
    "Last Activity",
]


@dataclass
class ValidationResult:
    """Structured validation outcome for dataset ingestion and training."""

    is_valid: bool
    row_count: int
    column_count: int
    missing_columns: list[str] = field(default_factory=list)
    extra_columns: list[str] = field(default_factory=list)
    duplicate_rows: int = 0
    duplicate_prospect_ids: int = 0
    duplicate_lead_numbers: int = 0
    missing_value_counts: dict[str, int] = field(default_factory=dict)
    select_placeholder_counts: dict[str, int] = field(default_factory=dict)
    target_distribution: dict[str, int] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Convert validation summary to a JSON-serializable dictionary."""
        return {
            "is_valid": self.is_valid,
            "row_count": self.row_count,
            "column_count": self.column_count,
            "missing_columns": self.missing_columns,
            "extra_columns": self.extra_columns,
            "duplicate_rows": self.duplicate_rows,
            "duplicate_prospect_ids": self.duplicate_prospect_ids,
            "duplicate_lead_numbers": self.duplicate_lead_numbers,
            "missing_value_counts": self.missing_value_counts,
            "select_placeholder_counts": self.select_placeholder_counts,
            "target_distribution": self.target_distribution,
            "errors": self.errors,
            "warnings": self.warnings,
        }


def validate_dataset(df: pd.DataFrame, require_target: bool = True) -> ValidationResult:
    """Validate structure, duplicates, target values, and numeric ranges."""
    errors: list[str] = []
    warnings: list[str] = []

    if df.empty:
        errors.append("Dataset contains zero rows.")

    expected = EXPECTED_COLUMNS if require_target else REQUIRED_INFERENCE_COLUMNS
    missing_cols = [c for c in expected if c not in df.columns]
    extra_cols = [c for c in df.columns if c not in EXPECTED_COLUMNS]

    if missing_cols:
        errors.append(f"Missing required columns: {missing_cols}")
    if extra_cols:
        warnings.append(f"Unexpected columns detected: {extra_cols}")

    dup_rows = int(df.duplicated().sum())
    dup_prospect = int(df["Prospect ID"].duplicated().sum()) if "Prospect ID" in df.columns else 0
    dup_lead_num = int(df["Lead Number"].duplicated().sum()) if "Lead Number" in df.columns else 0

    if dup_rows > 0:
        warnings.append(f"Found {dup_rows} exact duplicate rows.")
    if dup_prospect > 0:
        warnings.append(f"Found {dup_prospect} duplicate Prospect ID values.")

    target_dist: dict[str, int] = {}
    if require_target:
        if "Converted" not in df.columns:
            errors.append("Target column 'Converted' is missing.")
        else:
            non_null_target = df["Converted"].dropna()
            invalid_targets = set(non_null_target.unique()) - {0, 1, 0.0, 1.0}
            if invalid_targets:
                errors.append(f"Invalid target values in 'Converted': {sorted(invalid_targets)}")
            if df["Converted"].isna().any():
                errors.append("Target column 'Converted' contains missing values.")
            target_dist = {str(int(k)): int(v) for k, v in non_null_target.value_counts().items()}

    for col in ("TotalVisits", "Total Time Spent on Website", "Page Views Per Visit"):
        if col in df.columns:
            numeric_series = pd.to_numeric(df[col], errors="coerce")
            if (numeric_series < 0).any():
                errors.append(f"Column '{col}' contains negative values.")

    missing_counts = {
        col: int(cnt) for col, cnt in df.isna().sum().items() if int(cnt) > 0
    }
    select_counts: dict[str, int] = {}
    for col in df.select_dtypes(include=["object", "string"]).columns:
        cnt = int((df[col].astype("string").str.strip() == "Select").sum())
        if cnt > 0:
            select_counts[col] = cnt

    if select_counts:
        warnings.append(
            f"'Select' placeholder strings found in columns: {list(select_counts.keys())}"
        )

    return ValidationResult(
        is_valid=len(errors) == 0,
        row_count=int(len(df)),
        column_count=int(len(df.columns)),
        missing_columns=missing_cols,
        extra_columns=extra_cols,
        duplicate_rows=dup_rows,
        duplicate_prospect_ids=dup_prospect,
        duplicate_lead_numbers=dup_lead_num,
        missing_value_counts=missing_counts,
        select_placeholder_counts=select_counts,
        target_distribution=target_dist,
        errors=errors,
        warnings=warnings,
    )
