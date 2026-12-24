"""Tests for email/password setup and sign-in endpoints."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app


def test_password_set_and_login_flow() -> None:
    client = TestClient(create_app())

    res_set = client.post(
        "/api/v1/auth/password/set",
        json={
            "email": "citizen@apepura.lk",
            "password": "StrongPassword123",
            "full_name": "Nimal Perera",
            "phone": "+94771234567",
        },
    )
    assert res_set.status_code == 200
    assert res_set.json()["status"] == "ok"

    res_bad = client.post(
        "/api/v1/auth/password/login",
        json={"email": "citizen@apepura.lk", "password": "WrongPassword999"},
    )
    assert res_bad.status_code == 401

    res_ok = client.post(
        "/api/v1/auth/password/login",
        json={"email": "citizen@apepura.lk", "password": "StrongPassword123"},
    )
    assert res_ok.status_code == 200
    body = res_ok.json()
    assert body["access_token"]
    assert body["refresh_token"]
    assert body["token_type"] == "bearer"
    assert body["user"]["display_name"] == "Nimal Perera"
