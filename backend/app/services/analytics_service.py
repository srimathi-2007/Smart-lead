"""Analytics service computing dashboard KPIs, channel performance, and ML metrics."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sqlalchemy import case, func
from sqlalchemy.orm import Session, joinedload

from backend.app.core.config import settings
from backend.app.database.models import Lead, ModelVersion, Prediction
from ml_engine.src.data.load_data import resolve_dataset_path
from ml_engine.src.scoring.lead_segmenter import (
    HIGH_POTENTIAL,
    LOW_POTENTIAL,
    MEDIUM_POTENTIAL,
)


class AnalyticsService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def is_dataset_available(self) -> bool:
        raw_path = resolve_dataset_path(Path(settings.RAW_DATASET_PATH))
        has_db_leads = self.db.query(Lead.id).limit(1).first() is not None
        return raw_path.exists() or has_db_leads

    def is_model_available(self) -> bool:
        model_path = Path(settings.ML_ARTIFACTS_DIR) / "models" / "best_model.joblib"
        return model_path.exists()

    def load_evaluation_summary(self) -> dict[str, Any] | None:
        summary_path = Path(settings.ML_REPORTS_DIR) / "metrics" / "evaluation_summary.json"
        if not summary_path.exists():
            return None
        with summary_path.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def get_dashboard_overview(self) -> dict[str, Any]:
        dataset_present = self.is_dataset_available()
        model_present = self.is_model_available()

        total_leads = int(self.db.query(func.count(Lead.id)).scalar() or 0)
        high_cnt = int(
            self.db.query(func.count(Prediction.id))
            .filter(Prediction.lead_category == HIGH_POTENTIAL)
            .scalar()
            or 0
        )
        med_cnt = int(
            self.db.query(func.count(Prediction.id))
            .filter(Prediction.lead_category == MEDIUM_POTENTIAL)
            .scalar()
            or 0
        )
        low_cnt = int(
            self.db.query(func.count(Prediction.id))
            .filter(Prediction.lead_category == LOW_POTENTIAL)
            .scalar()
            or 0
        )

        hist_total = int(
            self.db.query(func.count(Lead.id))
            .filter(Lead.converted.isnot(None))
            .scalar()
            or 0
        )
        hist_converted = int(
            self.db.query(func.count(Lead.id))
            .filter(Lead.converted == 1)
            .scalar()
            or 0
        )
        conv_rate = round((hist_converted / hist_total) * 100, 2) if hist_total > 0 else 0.0

        active_model = (
            self.db.query(ModelVersion)
            .filter(ModelVersion.is_active.is_(True))
            .order_by(ModelVersion.trained_at.desc())
            .first()
        )
        eval_summary = self.load_evaluation_summary()
        model_auc = (
            round(float(active_model.roc_auc), 4)
            if active_model
            else (eval_summary["test_metrics"]["roc_auc"] if eval_summary else None)
        )

        source_rows = (
            self.db.query(
                Lead.lead_source,
                func.count(Lead.id).label("total"),
                func.sum(case((Lead.converted == 1, 1), else_=0)).label("converted_count"),
            )
            .group_by(Lead.lead_source)
            .order_by(func.count(Lead.id).desc())
            .limit(8)
            .all()
        )
        source_performance = [
            {
                "source": row.lead_source,
                "total": int(row.total),
                "converted": int(row.converted_count or 0),
                "conversion_rate": round(((row.converted_count or 0) / row.total) * 100, 1)
                if row.total
                else 0.0,
            }
            for row in source_rows
        ]

        score_distribution = [
            {"category": HIGH_POTENTIAL, "count": high_cnt, "range": "80-100"},
            {"category": MEDIUM_POTENTIAL, "count": med_cnt, "range": "50-79"},
            {"category": LOW_POTENTIAL, "count": low_cnt, "range": "0-49"},
        ]

        recent_objs = (
            self.db.query(Lead)
            .options(joinedload(Lead.latest_prediction))
            .order_by(Lead.created_at.desc(), Lead.id.desc())
            .limit(8)
            .all()
        )
        recent_leads = [
            {
                "id": lead.id,
                "lead_number": lead.lead_number,
                "full_name": lead.full_name or f"Lead #{lead.lead_number}",
                "lead_source": lead.lead_source,
                "total_visits": lead.total_visits,
                "time_spent": lead.total_time_spent_on_website,
                "last_activity": lead.last_activity,
                "sales_status": lead.sales_status,
                "is_historical": lead.is_historical,
                "lead_score": lead.latest_prediction.lead_score if lead.latest_prediction else None,
                "lead_category": lead.latest_prediction.lead_category if lead.latest_prediction else None,
                "conversion_probability": (
                    lead.latest_prediction.conversion_probability if lead.latest_prediction else None
                ),
            }
            for lead in recent_objs
        ]

        return {
            "dataset_present": dataset_present,
            "model_present": model_present,
            "total_leads": total_leads,
            "high_potential_leads": high_cnt,
            "medium_potential_leads": med_cnt,
            "low_potential_leads": low_cnt,
            "historical_conversion_rate": conv_rate,
            "model_auc": model_auc,
            "active_model_name": (
                active_model.algorithm
                if active_model
                else (eval_summary["best_model_name"] if eval_summary else None)
            ),
            "active_model_version": (
                active_model.version
                if active_model
                else (eval_summary["version"] if eval_summary else None)
            ),
            "score_distribution": score_distribution,
            "source_performance": source_performance,
            "recent_leads": recent_leads,
        }

    def get_engagement_analysis(self) -> dict[str, Any]:
        """Compute engagement breakdowns across time buckets, origin, and occupation."""
        origin_rows = (
            self.db.query(
                Lead.lead_origin,
                func.count(Lead.id).label("total"),
                func.sum(case((Lead.converted == 1, 1), else_=0)).label("converted_count"),
            )
            .group_by(Lead.lead_origin)
            .order_by(func.count(Lead.id).desc())
            .all()
        )
        occupation_rows = (
            self.db.query(
                func.coalesce(Lead.current_occupation, "Unspecified").label("occupation"),
                func.count(Lead.id).label("total"),
                func.sum(case((Lead.converted == 1, 1), else_=0)).label("converted_count"),
            )
            .group_by(func.coalesce(Lead.current_occupation, "Unspecified"))
            .order_by(func.count(Lead.id).desc())
            .limit(8)
            .all()
        )
        time_buckets = (
            self.db.query(
                case(
                    (Lead.total_time_spent_on_website < 300, "0-5 min"),
                    (Lead.total_time_spent_on_website < 900, "5-15 min"),
                    (Lead.total_time_spent_on_website < 1500, "15-25 min"),
                    else_="25+ min",
                ).label("bucket"),
                func.count(Lead.id).label("total"),
                func.sum(case((Lead.converted == 1, 1), else_=0)).label("converted_count"),
            )
            .group_by("bucket")
            .all()
        )

        def _fmt(rows, key_attr: str, label_name: str):
            return [
                {
                    label_name: getattr(r, key_attr),
                    "total": int(r.total),
                    "converted": int(r.converted_count or 0),
                    "conversion_rate": round(((r.converted_count or 0) / r.total) * 100, 1)
                    if r.total
                    else 0.0,
                }
                for r in rows
            ]

        return {
            "by_origin": _fmt(origin_rows, "lead_origin", "origin"),
            "by_occupation": _fmt(occupation_rows, "occupation", "occupation"),
            "by_time_spent": _fmt(time_buckets, "bucket", "bucket"),
        }
