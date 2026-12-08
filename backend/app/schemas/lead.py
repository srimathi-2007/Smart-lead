"""Pydantic schemas for leads, filtering, and CRM workflow updates."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LeadBase(BaseModel):
    full_name: str | None = Field(default=None, max_length=150)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=40)
    lead_origin: str = Field(default="Landing Page Submission", max_length=100)
    lead_source: str = Field(default="Direct Traffic", max_length=100)
    do_not_email: str = Field(default="No", pattern="^(Yes|No)$")
    do_not_call: str = Field(default="No", pattern="^(Yes|No)$")
    total_visits: float = Field(default=0.0, ge=0)
    total_time_spent_on_website: int = Field(default=0, ge=0)
    page_views_per_visit: float = Field(default=0.0, ge=0)
    last_activity: str | None = Field(default="Email Opened", max_length=120)
    country: str | None = Field(default="India", max_length=100)
    specialization: str | None = Field(default=None, max_length=120)
    how_did_you_hear: str | None = Field(default=None, max_length=120)
    current_occupation: str | None = Field(default="Unemployed", max_length=120)
    what_matters_most: str | None = Field(default="Better Career Prospects", max_length=150)
    city: str | None = Field(default=None, max_length=100)
    free_copy_mastering_interview: str = Field(default="No", pattern="^(Yes|No)$")
    notes: str | None = None


class LeadCreate(LeadBase):
    sales_status: str = Field(default="New", max_length=40)
    converted: int | None = Field(default=None, ge=0, le=1)
    is_historical: bool = False


class LeadUpdate(BaseModel):
    full_name: str | None = Field(default=None, max_length=150)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=40)
    lead_origin: str | None = Field(default=None, max_length=100)
    lead_source: str | None = Field(default=None, max_length=100)
    do_not_email: str | None = Field(default=None, pattern="^(Yes|No)$")
    do_not_call: str | None = Field(default=None, pattern="^(Yes|No)$")
    total_visits: float | None = Field(default=None, ge=0)
    total_time_spent_on_website: int | None = Field(default=None, ge=0)
    page_views_per_visit: float | None = Field(default=None, ge=0)
    last_activity: str | None = Field(default=None, max_length=120)
    country: str | None = Field(default=None, max_length=100)
    specialization: str | None = Field(default=None, max_length=120)
    how_did_you_hear: str | None = Field(default=None, max_length=120)
    current_occupation: str | None = Field(default=None, max_length=120)
    what_matters_most: str | None = Field(default=None, max_length=150)
    city: str | None = Field(default=None, max_length=100)
    free_copy_mastering_interview: str | None = Field(default=None, pattern="^(Yes|No)$")
    sales_status: str | None = Field(default=None, max_length=40)
    converted: int | None = Field(default=None, ge=0, le=1)
    notes: str | None = None


class LeadPredictionSummary(BaseModel):
    conversion_probability: float
    lead_score: int
    lead_category: str
    recommended_action: str | None = None
    explanation_json: list[dict[str, Any]] | None = None

    model_config = ConfigDict(from_attributes=True)


class LeadResponse(LeadBase):
    id: int
    prospect_id: str
    lead_number: int
    converted: int | None
    is_historical: bool
    sales_status: str
    assigned_to_id: int | None
    created_at: datetime
    updated_at: datetime
    latest_prediction: LeadPredictionSummary | None = None

    model_config = ConfigDict(from_attributes=True)


class LeadListResponse(BaseModel):
    items: list[LeadResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class FollowUpActivityCreate(BaseModel):
    action_type: str = Field(default="follow_up_call", max_length=64)
    description: str = Field(..., min_length=2, max_length=1000)
    sales_status: str | None = Field(default=None, max_length=40)
    converted: int | None = Field(default=None, ge=0, le=1)


class ActivityLogResponse(BaseModel):
    id: int
    lead_id: int | None
    user_id: int | None
    action_type: str
    description: str
    metadata_json: dict[str, Any] | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
