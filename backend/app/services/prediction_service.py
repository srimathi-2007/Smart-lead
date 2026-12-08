"""Prediction service bridging FastAPI payloads and ML inference pipeline."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.database.models import Lead, ModelVersion, User
from backend.app.repositories.lead_repository import LeadRepository
from backend.app.schemas.prediction import PredictionRequest
from ml_engine.src.pipelines.prediction_pipeline import LeadPredictionPipeline


_PIPELINE_CACHE: LeadPredictionPipeline | None = None


def get_prediction_pipeline(force_reload: bool = False) -> LeadPredictionPipeline:
    """Return cached LeadPredictionPipeline instance."""
    global _PIPELINE_CACHE
    if _PIPELINE_CACHE is None or force_reload:
        _PIPELINE_CACHE = LeadPredictionPipeline(settings.ML_ARTIFACTS_DIR)
    return _PIPELINE_CACHE


def lead_to_ml_features(lead_obj_or_req: Lead | PredictionRequest | dict[str, Any]) -> dict[str, Any]:
    """Map database Lead or API PredictionRequest to exact X Education ML columns."""
    if isinstance(lead_obj_or_req, dict):
        get = lead_obj_or_req.get
    else:
        get = lambda k, d=None: getattr(lead_obj_or_req, k, d)

    return {
        "Lead Origin": get("lead_origin", "Landing Page Submission"),
        "Lead Source": get("lead_source", "Direct Traffic"),
        "Do Not Email": get("do_not_email", "No"),
        "Do Not Call": get("do_not_call", "No"),
        "TotalVisits": float(get("total_visits", 0.0) or 0.0),
        "Total Time Spent on Website": int(get("total_time_spent_on_website", 0) or 0),
        "Page Views Per Visit": float(get("page_views_per_visit", 0.0) or 0.0),
        "Last Activity": get("last_activity"),
        "Country": get("country"),
        "Specialization": get("specialization"),
        "How did you hear about X Education": get("how_did_you_hear"),
        "What is your current occupation": get("current_occupation"),
        "What matters most to you in choosing a course": get("what_matters_most"),
        "Search": "No",
        "Newspaper Article": "No",
        "X Education Forums": "No",
        "Newspaper": "No",
        "Digital Advertisement": "No",
        "Through Recommendations": "No",
        "City": get("city"),
        "A free copy of Mastering The Interview": get("free_copy_mastering_interview", "No"),
    }


class PredictionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = LeadRepository(db)

    def _get_active_model_version(self) -> ModelVersion | None:
        return (
            self.db.query(ModelVersion)
            .filter(ModelVersion.is_active.is_(True))
            .order_by(ModelVersion.trained_at.desc())
            .first()
        )

    def predict_from_request(
        self, request: PredictionRequest, current_user: User | None = None
    ) -> dict[str, Any]:
        pipeline = get_prediction_pipeline()
        features = lead_to_ml_features(request)
        result = pipeline.predict_single(features)
        saved_lead_id: int | None = None

        if request.save_to_crm:
            lead_num = self.repo.get_next_lead_number()
            lead = self.repo.create(
                {
                    "prospect_id": str(uuid.uuid4()),
                    "lead_number": lead_num,
                    "full_name": request.full_name or f"Website Enquiry #{lead_num}",
                    "email": request.email,
                    "phone": request.phone,
                    "lead_origin": request.lead_origin,
                    "lead_source": request.lead_source,
                    "do_not_email": request.do_not_email,
                    "do_not_call": request.do_not_call,
                    "total_visits": request.total_visits,
                    "total_time_spent_on_website": request.total_time_spent_on_website,
                    "page_views_per_visit": request.page_views_per_visit,
                    "last_activity": request.last_activity,
                    "country": request.country,
                    "specialization": request.specialization,
                    "how_did_you_hear": request.how_did_you_hear,
                    "current_occupation": request.current_occupation,
                    "what_matters_most": request.what_matters_most,
                    "city": request.city,
                    "free_copy_mastering_interview": request.free_copy_mastering_interview,
                    "is_historical": False,
                    "sales_status": "New",
                    "assigned_to_id": current_user.id if current_user else None,
                }
            )
            mv = self._get_active_model_version()
            self.repo.upsert_prediction(
                lead_id=lead.id,
                model_version_id=mv.id if mv else None,
                conversion_probability=result["conversion_probability"],
                lead_score=result["lead_score"],
                lead_category=result["lead_category"],
                recommended_action=result["recommended_action"],
                explanation_json=result["top_features"],
                trigger_source="live_enquiry",
                triggered_by_id=current_user.id if current_user else None,
            )
            self.repo.add_activity(
                action_type="live_enquiry_scored",
                description=(
                    f"Simulated website enquiry #{lead.lead_number} scored "
                    f"{result['lead_score']}/100 ({result['lead_category']})."
                ),
                lead_id=lead.id,
                user_id=current_user.id if current_user else None,
            )
            saved_lead_id = lead.id

        result["saved_lead_id"] = saved_lead_id
        return result

    def score_lead_record(
        self,
        lead: Lead,
        trigger_source: str = "manual_form",
        triggered_by_id: int | None = None,
    ):
        pipeline = get_prediction_pipeline()
        features = lead_to_ml_features(lead)
        result = pipeline.predict_single(features)
        mv = self._get_active_model_version()
        return self.repo.upsert_prediction(
            lead_id=lead.id,
            model_version_id=mv.id if mv else None,
            conversion_probability=result["conversion_probability"],
            lead_score=result["lead_score"],
            lead_category=result["lead_category"],
            recommended_action=result["recommended_action"],
            explanation_json=result["top_features"],
            trigger_source=trigger_source,
            triggered_by_id=triggered_by_id,
        )
