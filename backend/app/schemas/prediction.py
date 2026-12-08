"""Pydantic schemas for ML prediction requests and responses."""

from __future__ import annotations

from typing import Any
from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    lead_origin: str = Field(default="API", max_length=100)
    lead_source: str = Field(default="Google", max_length=100)
    do_not_email: str = Field(default="No", pattern="^(Yes|No)$")
    do_not_call: str = Field(default="No", pattern="^(Yes|No)$")
    total_visits: float = Field(default=4.0, ge=0)
    total_time_spent_on_website: int = Field(default=650, ge=0)
    page_views_per_visit: float = Field(default=3.0, ge=0)
    last_activity: str | None = Field(default="Email Opened", max_length=120)
    country: str | None = Field(default="India", max_length=100)
    specialization: str | None = Field(default="Marketing Management", max_length=120)
    how_did_you_hear: str | None = Field(default=None, max_length=120)
    current_occupation: str | None = Field(default="Working Professional", max_length=120)
    what_matters_most: str | None = Field(default="Better Career Prospects", max_length=150)
    city: str | None = Field(default="Mumbai", max_length=100)
    free_copy_mastering_interview: str = Field(default="No", pattern="^(Yes|No)$")

    # Optional CRM capture fields when simulating live website enquiry
    save_to_crm: bool = False
    full_name: str | None = None
    email: str | None = None
    phone: str | None = None


class FeatureContribution(BaseModel):
    feature: str
    impact: float
    direction: str


class PredictionResponse(BaseModel):
    conversion_probability: float
    lead_score: int
    lead_category: str
    recommended_action: str
    model_version: str
    model_name: str
    top_features: list[FeatureContribution]
    saved_lead_id: int | None = None
    meta: dict[str, Any] | None = None
