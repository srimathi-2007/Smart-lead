"""Dashboard KPIs, engagement analytics, and ML model evaluation endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user
from backend.app.database.models import User
from backend.app.database.session import get_db
from backend.app.schemas.analytics import DashboardOverviewResponse
from backend.app.services.analytics_service import AnalyticsService


router = APIRouter()


@router.get("/overview", response_model=DashboardOverviewResponse)
def get_overview(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    return AnalyticsService(db).get_dashboard_overview()


@router.get("/engagement")
def get_engagement(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    return AnalyticsService(db).get_engagement_analysis()


@router.get("/model-evaluation")
def get_model_evaluation(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    summary = AnalyticsService(db).load_evaluation_summary()
    if summary is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Model evaluation metrics are not available yet. Please upload the dataset and train the model.",
        )
    return summary
