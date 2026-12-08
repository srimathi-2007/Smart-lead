"""Idempotent database seeder for demo roles, active ML model metadata, and X Education leads."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.config import settings
from backend.app.core.security import get_password_hash
from backend.app.database.models import (
    ActivityLog,
    Lead,
    ModelVersion,
    Prediction,
    PredictionHistory,
    User,
)
from backend.app.database.session import SessionLocal, init_db
from ml_engine.src.data.clean_data import clean_dataset
from ml_engine.src.data.load_data import DatasetNotFoundError, load_raw_dataset
from ml_engine.src.pipelines.prediction_pipeline import (
    LeadPredictionPipeline,
    ModelArtifactsNotFoundError,
)


def _clean_str(val) -> str | None:
    if pd.isna(val):
        return None
    s = str(val).strip()
    return s if s else None


def seed_demo_users(db) -> dict[str, User]:
    """Create fictional demo user accounts for RBAC demonstration."""
    demo_password = os.getenv("SMARTLEAD_DEMO_PASSWORD", "DemoPass#2026")
    accounts = [
        ("Aarav Mehta (Demo Admin)", "admin@smartlead.demo", "admin"),
        ("Priya Nair (Demo Manager)", "manager@smartlead.demo", "manager"),
        ("Rohan Sharma (Demo Counselor)", "counselor@smartlead.demo", "sales_rep"),
    ]
    users: dict[str, User] = {}
    for full_name, email, role in accounts:
        existing = db.query(User).filter(User.email == email).first()
        if existing is None:
            existing = User(
                full_name=full_name,
                email=email,
                hashed_password=get_password_hash(demo_password),
                role=role,
                is_active=True,
            )
            db.add(existing)
            db.commit()
            db.refresh(existing)
        users[role] = existing
    return users


def sync_active_model_version(db, admin_user_id: int | None = None) -> ModelVersion | None:
    """Register the current trained model metadata into model_versions table."""
    meta_path = Path(settings.ML_ARTIFACTS_DIR) / "metadata" / "model_metadata.json"
    if not meta_path.exists():
        return None

    with meta_path.open("r", encoding="utf-8") as fh:
        meta = json.load(fh)

    version = meta["version"]
    existing = db.query(ModelVersion).filter(ModelVersion.version == version).first()
    if existing:
        return existing

    db.query(ModelVersion).update({ModelVersion.is_active: False})
    tm = meta["test_metrics"]
    mv = ModelVersion(
        version=version,
        algorithm=meta["best_model_name"],
        accuracy=float(tm["accuracy"]),
        precision_score=float(tm["precision"]),
        recall_score=float(tm["recall"]),
        f1_score=float(tm["f1_score"]),
        roc_auc=float(tm["roc_auc"]),
        pr_auc=float(tm["pr_auc"]),
        training_rows=int(meta["split_sizes"]["train"]),
        feature_count=int(meta["feature_count"]),
        metrics_json=meta,
        artifact_path=meta["artifact_paths"]["model"],
        is_active=True,
        trained_by_id=admin_user_id,
    )
    db.add(mv)
    db.commit()
    db.refresh(mv)
    return mv


def import_leads_from_csv(db, csv_path: str | Path | None = None, model_version: ModelVersion | None = None) -> int:
    """Import real X Education CSV leads and batch-score them if model artifacts exist."""
    existing_count = db.query(Lead).filter(Lead.is_historical.is_(True)).count()
    if existing_count > 0:
        return 0

    raw_df = load_raw_dataset(csv_path)
    cleaned_df = clean_dataset(raw_df, drop_leakage_and_ids=False)

    pipeline: LeadPredictionPipeline | None = None
    try:
        pipeline = LeadPredictionPipeline(settings.ML_ARTIFACTS_DIR)
        batch_scores = pipeline.predict_batch(raw_df.drop(columns=["Converted"], errors="ignore"))
    except ModelArtifactsNotFoundError:
        batch_scores = []

    leads_to_insert: list[Lead] = []
    for idx, row in cleaned_df.iterrows():
        converted_val = int(row["Converted"]) if pd.notna(row.get("Converted")) else None
        status = "Enrolled" if converted_val == 1 else "Lost"
        leads_to_insert.append(
            Lead(
                prospect_id=str(row.get("Prospect ID") or f"PROSPECT-{idx + 1}"),
                lead_number=int(row.get("Lead Number") or (660000 + idx + 1)),
                full_name=f"Lead #{int(row.get('Lead Number') or (idx + 1))}",
                lead_origin=_clean_str(row.get("Lead Origin")) or "Landing Page Submission",
                lead_source=_clean_str(row.get("Lead Source")) or "Direct Traffic",
                do_not_email=_clean_str(row.get("Do Not Email")) or "No",
                do_not_call=_clean_str(row.get("Do Not Call")) or "No",
                total_visits=float(row["TotalVisits"]) if pd.notna(row.get("TotalVisits")) else 0.0,
                total_time_spent_on_website=(
                    int(row["Total Time Spent on Website"])
                    if pd.notna(row.get("Total Time Spent on Website"))
                    else 0
                ),
                page_views_per_visit=(
                    float(row["Page Views Per Visit"])
                    if pd.notna(row.get("Page Views Per Visit"))
                    else 0.0
                ),
                last_activity=_clean_str(row.get("Last Activity")),
                country=_clean_str(row.get("Country")),
                specialization=_clean_str(row.get("Specialization")),
                how_did_you_hear=_clean_str(row.get("How did you hear about X Education")),
                current_occupation=_clean_str(row.get("What is your current occupation")),
                what_matters_most=_clean_str(row.get("What matters most to you in choosing a course")),
                city=_clean_str(row.get("City")),
                free_copy_mastering_interview=(
                    _clean_str(row.get("A free copy of Mastering The Interview")) or "No"
                ),
                converted=converted_val,
                is_historical=True,
                sales_status=status,
            )
        )

    db.bulk_save_objects(leads_to_insert, return_defaults=True)
    db.commit()

    if batch_scores:
        preds: list[Prediction] = []
        history: list[PredictionHistory] = []
        mv_id = model_version.id if model_version else None
        for lead_obj, score_info in zip(leads_to_insert, batch_scores):
            preds.append(
                Prediction(
                    lead_id=lead_obj.id,
                    model_version_id=mv_id,
                    conversion_probability=score_info["conversion_probability"],
                    lead_score=score_info["lead_score"],
                    lead_category=score_info["lead_category"],
                    recommended_action=score_info["recommended_action"],
                    explanation_json=[],
                )
            )
            history.append(
                PredictionHistory(
                    lead_id=lead_obj.id,
                    model_version_id=mv_id,
                    conversion_probability=score_info["conversion_probability"],
                    lead_score=score_info["lead_score"],
                    lead_category=score_info["lead_category"],
                    trigger_source="batch_import",
                )
            )
        db.bulk_save_objects(preds)
        db.bulk_save_objects(history)
        db.add(
            ActivityLog(
                action_type="dataset_import",
                description=f"Imported and scored {len(leads_to_insert)} historical X Education leads.",
                metadata_json={"count": len(leads_to_insert)},
            )
        )
        db.commit()

    return len(leads_to_insert)


def run_seed() -> None:
    init_db()
    db = SessionLocal()
    try:
        users = seed_demo_users(db)
        mv = sync_active_model_version(db, admin_user_id=users["admin"].id)
        try:
            inserted = import_leads_from_csv(db, model_version=mv)
            print(f"Seeded demo users, active model ({mv.version if mv else 'none'}), and {inserted} leads.")
        except DatasetNotFoundError as exc:
            print(f"Seeded demo users only (dataset absent): {exc}")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
