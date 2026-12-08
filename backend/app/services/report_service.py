"""Report generation and CSV export service."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session, joinedload

from backend.app.core.config import settings
from backend.app.database.models import Lead, Prediction, Report, User


class ReportService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def export_scored_leads_csv(
        self,
        lead_category: str | None = None,
        current_user: User | None = None,
    ) -> str:
        """Generate CSV string of leads with probabilities, scores, and categories."""
        query = self.db.query(Lead).options(joinedload(Lead.latest_prediction)).outerjoin(Prediction)
        if lead_category:
            query = query.filter(Prediction.lead_category == lead_category)

        leads = query.order_by(Prediction.lead_score.desc().nullslast(), Lead.id.asc()).all()

        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(
            [
                "Lead ID",
                "Lead Number",
                "Lead Source",
                "Website Visits",
                "Time Spent on Website",
                "Last Activity",
                "Conversion Probability",
                "Lead Score",
                "Lead Category",
                "Sales Status",
                "Actual Converted",
            ]
        )
        for lead in leads:
            pred = lead.latest_prediction
            writer.writerow(
                [
                    lead.id,
                    lead.lead_number,
                    lead.lead_source,
                    lead.total_visits,
                    lead.total_time_spent_on_website,
                    lead.last_activity or "",
                    pred.conversion_probability if pred else "",
                    pred.lead_score if pred else "",
                    pred.lead_category if pred else "Unscored",
                    lead.sales_status,
                    lead.converted if lead.converted is not None else "",
                ]
            )

        self.db.add(
            Report(
                report_name=f"Scored Leads Export ({lead_category or 'All'})",
                report_type="scored_leads_csv",
                row_count=len(leads),
                summary_json={"filter_category": lead_category},
                generated_by_id=current_user.id if current_user else None,
            )
        )
        self.db.commit()
        return buffer.getvalue()

    def get_analytics_report_payload(self, current_user: User | None = None) -> dict[str, Any]:
        """Compile downloadable JSON analytics & model evaluation report."""
        from backend.app.services.analytics_service import AnalyticsService

        analytics_svc = AnalyticsService(self.db)
        overview = analytics_svc.get_dashboard_overview()
        engagement = analytics_svc.get_engagement_analysis()
        evaluation = analytics_svc.load_evaluation_summary()

        payload = {
            "overview": overview,
            "engagement": engagement,
            "model_evaluation": evaluation,
        }
        self.db.add(
            Report(
                report_name="Analytics & Model Evaluation Report",
                report_type="analytics_json",
                row_count=overview["total_leads"],
                summary_json={"model_auc": overview["model_auc"]},
                generated_by_id=current_user.id if current_user else None,
            )
        )
        self.db.commit()
        return payload

    def list_generated_reports(self) -> list[Report]:
        return self.db.query(Report).order_by(Report.created_at.desc()).limit(30).all()

    def get_figure_path(self, figure_name: str) -> Path:
        safe_name = Path(figure_name).name
        return Path(settings.ML_REPORTS_DIR) / "figures" / safe_name

    def get_metrics_json_path(self) -> Path:
        return Path(settings.ML_REPORTS_DIR) / "metrics" / "evaluation_summary.json"
