"""Repository for Lead, Prediction, PredictionHistory, and ActivityLog queries."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from backend.app.database.models import (
    ActivityLog,
    Lead,
    Prediction,
    PredictionHistory,
)


class LeadRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, lead_id: int) -> Lead | None:
        return (
            self.db.query(Lead)
            .options(joinedload(Lead.latest_prediction))
            .filter(Lead.id == lead_id)
            .first()
        )

    def get_next_lead_number(self) -> int:
        max_num = self.db.query(func.max(Lead.lead_number)).scalar()
        return int(max_num or 660000) + 1

    def list_leads(
        self,
        search: str | None = None,
        lead_category: str | None = None,
        lead_source: str | None = None,
        sales_status: str | None = None,
        is_historical: bool | None = None,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = "score_desc",
    ) -> tuple[list[Lead], int]:
        query = self.db.query(Lead).options(joinedload(Lead.latest_prediction)).outerjoin(Prediction)

        if search:
            term = f"%{search.strip()}%"
            query = query.filter(
                or_(
                    Lead.prospect_id.ilike(term),
                    Lead.full_name.ilike(term),
                    Lead.email.ilike(term),
                    Lead.lead_source.ilike(term),
                    Lead.specialization.ilike(term),
                    Lead.city.ilike(term),
                )
            )
        if lead_category:
            query = query.filter(Prediction.lead_category == lead_category)
        if lead_source:
            query = query.filter(Lead.lead_source == lead_source)
        if sales_status:
            query = query.filter(Lead.sales_status == sales_status)
        if is_historical is not None:
            query = query.filter(Lead.is_historical == is_historical)

        total = query.count()

        if sort_by == "score_asc":
            query = query.order_by(Prediction.lead_score.asc().nullslast(), Lead.id.desc())
        elif sort_by == "newest":
            query = query.order_by(Lead.created_at.desc(), Lead.id.desc())
        else:
            query = query.order_by(Prediction.lead_score.desc().nullslast(), Lead.id.desc())

        offset = max(page - 1, 0) * page_size
        items = query.offset(offset).limit(page_size).all()
        return items, total

    def create(self, lead_data: dict[str, Any]) -> Lead:
        lead = Lead(**lead_data)
        self.db.add(lead)
        self.db.commit()
        self.db.refresh(lead)
        return lead

    def update(self, lead: Lead, updates: dict[str, Any]) -> Lead:
        for key, value in updates.items():
            setattr(lead, key, value)
        self.db.commit()
        self.db.refresh(lead)
        return lead

    def delete(self, lead: Lead) -> None:
        self.db.delete(lead)
        self.db.commit()

    def upsert_prediction(
        self,
        lead_id: int,
        model_version_id: int | None,
        conversion_probability: float,
        lead_score: int,
        lead_category: str,
        recommended_action: str,
        explanation_json: list[dict[str, Any]],
        trigger_source: str = "manual_form",
        triggered_by_id: int | None = None,
    ) -> Prediction:
        existing = self.db.query(Prediction).filter(Prediction.lead_id == lead_id).first()
        if existing:
            existing.model_version_id = model_version_id
            existing.conversion_probability = conversion_probability
            existing.lead_score = lead_score
            existing.lead_category = lead_category
            existing.recommended_action = recommended_action
            existing.explanation_json = explanation_json
            prediction = existing
        else:
            prediction = Prediction(
                lead_id=lead_id,
                model_version_id=model_version_id,
                conversion_probability=conversion_probability,
                lead_score=lead_score,
                lead_category=lead_category,
                recommended_action=recommended_action,
                explanation_json=explanation_json,
            )
            self.db.add(prediction)

        history = PredictionHistory(
            lead_id=lead_id,
            model_version_id=model_version_id,
            conversion_probability=conversion_probability,
            lead_score=lead_score,
            lead_category=lead_category,
            trigger_source=trigger_source,
            triggered_by_id=triggered_by_id,
        )
        self.db.add(history)
        self.db.commit()
        self.db.refresh(prediction)
        return prediction

    def add_activity(
        self,
        action_type: str,
        description: str,
        lead_id: int | None = None,
        user_id: int | None = None,
        metadata_json: dict[str, Any] | None = None,
    ) -> ActivityLog:
        entry = ActivityLog(
            lead_id=lead_id,
            user_id=user_id,
            action_type=action_type,
            description=description,
            metadata_json=metadata_json,
        )
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)
        return entry

    def get_lead_activities(self, lead_id: int) -> list[ActivityLog]:
        return (
            self.db.query(ActivityLog)
            .filter(ActivityLog.lead_id == lead_id)
            .order_by(ActivityLog.created_at.desc())
            .all()
        )
