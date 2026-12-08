"""Report generation, CSV export, and chart download endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user
from backend.app.database.models import User
from backend.app.database.session import get_db
from backend.app.services.report_service import ReportService


router = APIRouter()


@router.get("")
def list_reports(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    reports = ReportService(db).list_generated_reports()
    return [
        {
            "id": r.id,
            "report_name": r.report_name,
            "report_type": r.report_type,
            "row_count": r.row_count,
            "summary_json": r.summary_json,
            "created_at": r.created_at,
        }
        for r in reports
    ]


@router.get("/export-csv")
def export_scored_leads_csv(
    lead_category: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    csv_text = ReportService(db).export_scored_leads_csv(
        lead_category=lead_category, current_user=current_user
    )
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="smartlead_scored_leads.csv"'},
    )


@router.get("/analytics-json")
def export_analytics_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    payload = ReportService(db).get_analytics_report_payload(current_user=current_user)
    return JSONResponse(
        content=payload,
        headers={"Content-Disposition": 'attachment; filename="smartlead_analytics_report.json"'},
    )


@router.get("/metrics-json")
def download_model_metrics(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    path = ReportService(db).get_metrics_json_path()
    if not path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Metrics file not found.")
    return FileResponse(path, media_type="application/json", filename="model_evaluation_metrics.json")


@router.get("/figures/{figure_name}")
def download_chart_figure(
    figure_name: str,
    db: Session = Depends(get_db),
):
    path = ReportService(db).get_figure_path(figure_name)
    if not path.exists() or path.suffix.lower() != ".png":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chart figure not found.")
    return FileResponse(path, media_type="image/png", filename=path.name)
