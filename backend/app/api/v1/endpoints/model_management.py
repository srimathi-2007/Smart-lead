"""Dataset upload, model version history, and retraining workflow endpoints."""

from __future__ import annotations

from pathlib import Path
import tempfile

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.security import get_current_user, require_roles
from backend.app.database.models import ActivityLog, ModelVersion, User
from backend.app.database.session import get_db
from backend.app.schemas.analytics import ModelVersionResponse
from backend.app.services.prediction_service import get_prediction_pipeline
from backend.app.utils.csv_validator import validate_uploaded_csv
from backend.app.utils.file_handler import save_uploaded_csv
from database.seed_data import import_leads_from_csv, sync_active_model_version
from ml_engine.src.pipelines.training_pipeline import run_training_pipeline


router = APIRouter()


@router.get("", response_model=list[ModelVersionResponse])
def list_model_versions(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    return db.query(ModelVersion).order_by(ModelVersion.trained_at.desc()).all()


@router.post("/upload-dataset")
async def upload_dataset(
    file: UploadFile = File(...),
    auto_train: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload X Education Leads.csv, validate schema safely before replacing active dataset."""
    dest_path = Path(settings.RAW_DATASET_PATH)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        dir=dest_path.parent, suffix=".tmp.csv", delete=False
    ) as tmp:
        tmp_path = Path(tmp.name)

    try:
        await save_uploaded_csv(file, tmp_path)
        validation = validate_uploaded_csv(tmp_path, require_target=True)
        tmp_path.replace(dest_path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)

    training_summary = None
    imported_count = 0
    if auto_train:
        training_summary = run_training_pipeline(csv_path=dest_path)
        get_prediction_pipeline(force_reload=True)
        mv = sync_active_model_version(db, admin_user_id=current_user.id)
        imported_count = import_leads_from_csv(db, csv_path=dest_path, model_version=mv)

    db.add(
        ActivityLog(
            user_id=current_user.id,
            action_type="dataset_uploaded",
            description=f"Uploaded dataset '{file.filename}' ({validation.row_count} rows, {validation.column_count} cols).",
            metadata_json={"imported_leads": imported_count, "auto_trained": auto_train},
        )
    )
    db.commit()

    return {
        "message": "Dataset validated and processed successfully.",
        "validation": validation.to_dict(),
        "imported_leads": imported_count,
        "training_summary": (
            {
                "version": training_summary["version"],
                "best_model_name": training_summary["best_model_name"],
                "test_metrics": training_summary["test_metrics"],
            }
            if training_summary
            else None
        ),
    }


@router.post("/retrain")
def retrain_model(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    """Retrain ML models on the active dataset and register a new ModelVersion."""
    summary = run_training_pipeline(csv_path=Path(settings.RAW_DATASET_PATH))
    get_prediction_pipeline(force_reload=True)
    mv = sync_active_model_version(db, admin_user_id=current_user.id)

    db.add(
        ActivityLog(
            user_id=current_user.id,
            action_type="model_retrained",
            description=f"Retrained model -> {summary['best_model_name']} ({summary['version']}), Test AUC={summary['test_metrics']['roc_auc']}.",
            metadata_json={"version": summary["version"], "test_metrics": summary["test_metrics"]},
        )
    )
    db.commit()

    return {
        "message": "Model retrained and activated successfully.",
        "model_version": ModelVersionResponse.model_validate(mv) if mv else None,
        "validation_leaderboard": summary["validation_leaderboard"],
        "test_metrics": summary["test_metrics"],
    }
