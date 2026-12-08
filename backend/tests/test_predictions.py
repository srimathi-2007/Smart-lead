"""Tests for ML scoring API, score banding, SHAP explanations, and dataset validation."""

from ml_engine.src.data.load_data import load_raw_dataset
from ml_engine.src.data.validate_data import validate_dataset
from ml_engine.src.scoring.lead_segmenter import categorize_lead_score
from ml_engine.src.scoring.score_generator import probability_to_score


def test_score_calculation_and_segmentation():
    assert probability_to_score(0.854) == 85
    assert categorize_lead_score(80) == "High Potential"
    assert categorize_lead_score(79) == "Medium Potential"
    assert categorize_lead_score(50) == "Medium Potential"
    assert categorize_lead_score(49) == "Low Potential"


def test_dataset_validation_real_csv():
    df = load_raw_dataset()
    result = validate_dataset(df, require_target=True)
    assert result.is_valid is True
    assert result.row_count == 9240
    assert result.column_count == 37


def test_prediction_api_with_shap_and_public_enquiry(client, auth_headers):
    res = client.post(
        "/api/v1/predictions/score",
        headers=auth_headers,
        json={
            "lead_origin": "API",
            "lead_source": "Google",
            "total_visits": 8,
            "total_time_spent_on_website": 1320,
            "page_views_per_visit": 4.0,
            "last_activity": "SMS Sent",
            "current_occupation": "Working Professional",
            "save_to_crm": True,
            "full_name": "Simulated Student",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert 0.0 <= body["conversion_probability"] <= 1.0
    assert 0 <= body["lead_score"] <= 100
    assert body["lead_category"] in {"High Potential", "Medium Potential", "Low Potential"}
    assert len(body["top_features"]) > 0
    assert body["saved_lead_id"] is not None

    hist = client.get(f"/api/v1/predictions/history/{body['saved_lead_id']}", headers=auth_headers)
    assert hist.status_code == 200
    assert len(hist.json()) >= 1
