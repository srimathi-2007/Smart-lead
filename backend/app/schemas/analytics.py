"""Pydantic schemas for dashboard overview, analytics, and model management."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict


class DashboardOverviewResponse(BaseModel):
    dataset_present: bool
    model_present: bool
    total_leads: int
    high_potential_leads: int
    medium_potential_leads: int
    low_potential_leads: int
    historical_conversion_rate: float
    model_auc: float | None
    active_model_name: str | None
    active_model_version: str | None
    score_distribution: list[dict[str, Any]]
    source_performance: list[dict[str, Any]]
    recent_leads: list[dict[str, Any]]


class ModelVersionResponse(BaseModel):
    id: int
    version: str
    algorithm: str
    accuracy: float
    precision_score: float
    recall_score: float
    f1_score: float
    roc_auc: float
    pr_auc: float
    training_rows: int
    feature_count: int
    is_active: bool
    trained_at: datetime

    model_config = ConfigDict(from_attributes=True)
