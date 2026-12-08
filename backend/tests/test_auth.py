"""Tests for user registration, login, JWT authentication, and protected endpoints."""


def test_register_login_and_me(client):
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Counselor One",
            "email": "counselor1@smartlead.demo",
            "password": "SafePassword123",
            "role": "sales_rep",
        },
    )
    assert reg_res.status_code == 201
    assert reg_res.json()["email"] == "counselor1@smartlead.demo"

    # Duplicate email returns 409
    dup_res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Counselor Dup",
            "email": "counselor1@smartlead.demo",
            "password": "SafePassword123",
            "role": "sales_rep",
        },
    )
    assert dup_res.status_code == 409

    # Login succeeds
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "counselor1@smartlead.demo", "password": "SafePassword123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]

    me_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["role"] == "sales_rep"


def test_protected_endpoint_requires_token(client):
    res = client.get("/api/v1/leads")
    assert res.status_code == 401
