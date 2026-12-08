"""Lead management, follow-up activity, and live website enquiry endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user
from backend.app.database.models import User
from backend.app.database.session import get_db
from backend.app.schemas.lead import (
    ActivityLogResponse,
    FollowUpActivityCreate,
    LeadCreate,
    LeadListResponse,
    LeadResponse,
    LeadUpdate,
)
from backend.app.schemas.prediction import PredictionRequest, PredictionResponse
from backend.app.services.lead_service import LeadService
from backend.app.services.prediction_service import PredictionService


router = APIRouter()


@router.get("", response_model=LeadListResponse)
def list_leads(
    search: str | None = Query(default=None),
    lead_category: str | None = Query(default=None),
    lead_source: str | None = Query(default=None),
    sales_status: str | None = Query(default=None),
    is_historical: bool | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    sort_by: str = Query(default="score_desc"),
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    return LeadService(db).list_leads(
        search=search,
        lead_category=lead_category,
        lead_source=lead_source,
        sales_status=sales_status,
        is_historical=is_historical,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
    )


@router.post("", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
def create_lead(
    payload: LeadCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return LeadService(db).create_lead(payload, current_user=current_user)


@router.post("/public-enquiry", response_model=PredictionResponse, status_code=status.HTTP_201_CREATED)
def submit_simulated_website_enquiry(
    payload: PredictionRequest,
    db: Session = Depends(get_db),
):
    """Simulated website enquiry form endpoint for the real-world student workflow demo."""
    req = payload.model_copy(update={"save_to_crm": True})
    return PredictionService(db).predict_from_request(req, current_user=None)


@router.get("/{lead_id}")
def get_lead_detail(
    lead_id: int,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    detail = LeadService(db).get_lead_detail(lead_id)
    return {
        "lead": LeadResponse.model_validate(detail["lead"]),
        "activities": [ActivityLogResponse.model_validate(a) for a in detail["activities"]],
    }


@router.put("/{lead_id}", response_model=LeadResponse)
def update_lead(
    lead_id: int,
    payload: LeadUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return LeadService(db).update_lead(lead_id, payload, current_user=current_user)


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    LeadService(db).delete_lead(lead_id, current_user=current_user)
    return None


@router.post("/{lead_id}/follow-up", response_model=LeadResponse)
def record_follow_up(
    lead_id: int,
    payload: FollowUpActivityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return LeadService(db).add_follow_up(lead_id, payload, current_user=current_user)
