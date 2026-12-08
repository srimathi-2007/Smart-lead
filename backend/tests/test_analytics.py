"""Tests for dashboard overview, engagement analytics, model evaluation, and CSV upload validation."""

from io import BytesIO


def test_analytics_endpoints(client, auth_headers):
    ov = client.get("/api/v1/analytics/overview", headers=auth_headers)
    assert ov.status_code == 200
    data = ov.json()
    assert "total_leads" in data
    assert "dataset_present" in data

    eng = client.get("/api/v1/analytics/engagement", headers=auth_headers)
    assert eng.status_code == 200
    assert "by_origin" in eng.json()

    eval_res = client.get("/api/v1/analytics/model-evaluation", headers=auth_headers)
    assert eval_res.status_code == 200
    assert "test_metrics" in eval_res.json()
    assert eval_res.json()["test_metrics"]["roc_auc"] > 0.5


def test_csv_upload_rejects_invalid_schema(client, auth_headers):
    bad_csv = BytesIO(b"col_a,col_b\n1,2\n")
    res = client.post(
        "/api/v1/models/upload-dataset?auto_train=false",
        headers=auth_headers,
        files={"file": ("invalid.csv", bad_csv, "text/csv")},
    )
    assert res.status_code == 400
