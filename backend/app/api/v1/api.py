"""API v1 router aggregator."""

from __future__ import annotations

from fastapi import APIRouter

from backend.app.api.v1.endpoints import (
    analytics,
    auth,
    leads,
    model_management,
    predictions,
    reports,
)


api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(leads.router, prefix="/leads", tags=["Leads"])
api_router.include_router(predictions.router, prefix="/predictions", tags=["Predictions"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(reports.router, prefix="/reports", tags=["Reports"])
api_router.include_router(model_management.router, prefix="/models", tags=["Model Management"])
