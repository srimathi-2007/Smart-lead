"""AI Lead Scoring prediction endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user
from backend.app.database.models import PredictionHistory, User
from backend.app.database.session import get_db
from backend.app.schemas.prediction import PredictionRequest, PredictionResponse
from backend.app.services.prediction_service import PredictionService


router = APIRouter()


@router.post("/score", response_model=PredictionResponse)
def score_lead(
    payload: PredictionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Predict conversion probability, assign 0-100 score, classify segment, and return SHAP explanations."""
    return PredictionService(db).predict_from_request(payload, current_user=current_user)


@router.get("/history/{lead_id}")
def get_prediction_history(
    lead_id: int,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(PredictionHistory)
        .filter(PredictionHistory.lead_id == lead_id)
        .order_by(PredictionHistory.created_at.desc())
        .all()
    )
    return [
        {
            "id": r.id,
            "lead_id": r.lead_id,
            "conversion_probability": r.conversion_probability,
            "lead_score": r.lead_score,
            "lead_category": r.lead_category,
            "trigger_source": r.trigger_source,
            "created_at": r.created_at,
        }
        for r in rows
    ]
