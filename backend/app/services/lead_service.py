"""Business logic for Lead CRUD, CRM follow-ups, and automatic re-scoring."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database.models import Lead, User
from backend.app.repositories.lead_repository import LeadRepository
from backend.app.schemas.lead import FollowUpActivityCreate, LeadCreate, LeadUpdate
from backend.app.services.prediction_service import PredictionService


class LeadService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = LeadRepository(db)
        self.prediction_service = PredictionService(db)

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
    ) -> dict[str, Any]:
        items, total = self.repo.list_leads(
            search=search,
            lead_category=lead_category,
            lead_source=lead_source,
            sales_status=sales_status,
            is_historical=is_historical,
            page=page,
            page_size=page_size,
            sort_by=sort_by,
        )
        total_pages = max(1, (total + page_size - 1) // page_size)
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }

    def get_lead_detail(self, lead_id: int) -> dict[str, Any]:
        lead = self.repo.get_by_id(lead_id)
        if not lead:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found.")

        # Compute on-demand SHAP explanation if missing on historical lead
        if lead.latest_prediction and not lead.latest_prediction.explanation_json:
            try:
                pred = self.prediction_service.score_lead_record(
                    lead, trigger_source="detail_view", triggered_by_id=None
                )
                self.db.refresh(lead)
                _ = pred
            except Exception:
                pass

        activities = self.repo.get_lead_activities(lead.id)
        return {"lead": lead, "activities": activities}

    def create_lead(self, payload: LeadCreate, current_user: User | None = None) -> Lead:
        lead_num = self.repo.get_next_lead_number()
        data = payload.model_dump()
        data["prospect_id"] = str(uuid.uuid4())
        data["lead_number"] = lead_num
        if current_user and not data.get("assigned_to_id"):
            data["assigned_to_id"] = current_user.id

        lead = self.repo.create(data)
        self.repo.add_activity(
            action_type="lead_created",
            description=f"Created lead #{lead.lead_number} from {lead.lead_source} ({lead.lead_origin}).",
            lead_id=lead.id,
            user_id=current_user.id if current_user else None,
        )
        try:
            self.prediction_service.score_lead_record(
                lead,
                trigger_source="live_enquiry" if not lead.is_historical else "manual_form",
                triggered_by_id=current_user.id if current_user else None,
            )
            self.db.refresh(lead)
        except Exception:
            pass
        return lead

    def update_lead(self, lead_id: int, payload: LeadUpdate, current_user: User | None = None) -> Lead:
        lead = self.repo.get_by_id(lead_id)
        if not lead:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found.")

        updates = payload.model_dump(exclude_unset=True)
        lead = self.repo.update(lead, updates)
        self.repo.add_activity(
            action_type="lead_updated",
            description=f"Updated lead #{lead.lead_number} fields: {', '.join(updates.keys()) or 'none'}.",
            lead_id=lead.id,
            user_id=current_user.id if current_user else None,
        )
        try:
            self.prediction_service.score_lead_record(
                lead,
                trigger_source="lead_update",
                triggered_by_id=current_user.id if current_user else None,
            )
            self.db.refresh(lead)
        except Exception:
            pass
        return lead

    def delete_lead(self, lead_id: int, current_user: User | None = None) -> None:
        lead = self.repo.get_by_id(lead_id)
        if not lead:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found.")
        lead_num = lead.lead_number
        self.repo.delete(lead)
        self.repo.add_activity(
            action_type="lead_deleted",
            description=f"Deleted lead #{lead_num}.",
            lead_id=None,
            user_id=current_user.id if current_user else None,
        )

    def add_follow_up(
        self, lead_id: int, payload: FollowUpActivityCreate, current_user: User | None = None
    ) -> Lead:
        lead = self.repo.get_by_id(lead_id)
        if not lead:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found.")

        updates: dict[str, Any] = {}
        if payload.sales_status:
            updates["sales_status"] = payload.sales_status
        if payload.converted is not None:
            updates["converted"] = payload.converted
        if updates:
            lead = self.repo.update(lead, updates)

        self.repo.add_activity(
            action_type=payload.action_type,
            description=payload.description,
            lead_id=lead.id,
            user_id=current_user.id if current_user else None,
            metadata_json=updates or None,
        )
        self.db.refresh(lead)
        return lead
