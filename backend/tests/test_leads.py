"""Tests for Lead CRUD, follow-up activity logging, and CSV export."""


def test_lead_lifecycle_and_csv_export(client, auth_headers):
    # Create lead (auto-scores using trained ML pipeline)
    create_res = client.post(
        "/api/v1/leads",
        headers=auth_headers,
        json={
            "full_name": "Riya Kapoor",
            "email": "riya@example.edu",
            "lead_origin": "API",
            "lead_source": "Google",
            "total_visits": 6,
            "total_time_spent_on_website": 1150,
            "page_views_per_visit": 3.5,
            "last_activity": "Email Opened",
            "current_occupation": "Working Professional",
            "specialization": "Data Science",
        },
    )
    assert create_res.status_code == 201
    lead = create_res.json()
    lead_id = lead["id"]
    assert lead["latest_prediction"] is not None
    assert 0 <= lead["latest_prediction"]["lead_score"] <= 100

    # List & search
    list_res = client.get("/api/v1/leads?search=Riya", headers=auth_headers)
    assert list_res.status_code == 200
    assert list_res.json()["total"] >= 1

    # Update lead
    upd_res = client.put(
        f"/api/v1/leads/{lead_id}",
        headers=auth_headers,
        json={"total_time_spent_on_website": 1400, "sales_status": "Contacted"},
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["sales_status"] == "Contacted"

    # Follow-up activity
    fu_res = client.post(
        f"/api/v1/leads/{lead_id}/follow-up",
        headers=auth_headers,
        json={
            "action_type": "follow_up_call",
            "description": "Completed counseling call; interested in Data Science cohort.",
            "sales_status": "Qualified",
        },
    )
    assert fu_res.status_code == 200
    assert fu_res.json()["sales_status"] == "Qualified"

    # CSV export
    csv_res = client.get("/api/v1/reports/export-csv", headers=auth_headers)
    assert csv_res.status_code == 200
    assert "Lead ID,Lead Number,Lead Source" in csv_res.text
    assert "Google" in csv_res.text

    # Delete lead
    del_res = client.delete(f"/api/v1/leads/{lead_id}", headers=auth_headers)
    assert del_res.status_code == 204
