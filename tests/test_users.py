"""Integration tests for the Docker User Management API."""

import os
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import SessionLocal
from app.main import app
from app.models import User

client = TestClient(app)

TEST_EMAILS = [
    "pytest.user1@example.com",
    "pytest.user2@example.com",
    "pytest.dup@example.com",
    "pytest.crud@example.com",
    "pytest.crud.updated@example.com",
]


@pytest.fixture(autouse=True)
def clean_test_users():
    """Remove only rows created by these tests before and after each test."""
    def _cleanup():
        db = SessionLocal()
        try:
            db.query(User).filter(User.email.in_(TEST_EMAILS)).delete(
                synchronize_session=False
            )
            db.commit()
        finally:
            db.close()

    _cleanup()
    yield
    _cleanup()


def test_register_and_list_users():
    payload = {
        "full_name": "Pytest User One",
        "email": "pytest.user1@example.com",
        "password": "securepassword123",
    }
    res = client.post("/users/register", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["full_name"] == "Pytest User One"
    assert data["email"] == "pytest.user1@example.com"
    assert "id" in data
    assert "hashed_password" not in data

    list_res = client.get("/users")
    assert list_res.status_code == 200
    emails = [u["email"] for u in list_res.json()]
    assert "pytest.user1@example.com" in emails


def test_duplicate_email():
    payload = {
        "full_name": "Duplicate User",
        "email": "pytest.dup@example.com",
        "password": "securepassword123",
    }
    first = client.post("/users/register", json=payload)
    assert first.status_code == 201

    second = client.post("/users/register", json=payload)
    assert second.status_code == 400
    assert second.json()["detail"] == "Email is already registered"


def test_invalid_email_and_short_password():
    bad_email = client.post(
        "/users/register",
        json={
            "full_name": "Bad Email",
            "email": "not-an-email",
            "password": "securepassword123",
        },
    )
    assert bad_email.status_code == 422

    short_pw = client.post(
        "/users/register",
        json={
            "full_name": "Short Password",
            "email": "pytest.user2@example.com",
            "password": "123",
        },
    )
    assert short_pw.status_code == 422


def test_get_update_delete_user():
    create_res = client.post(
        "/users/register",
        json={
            "full_name": "CRUD User",
            "email": "pytest.crud@example.com",
            "password": "securepassword123",
        },
    )
    assert create_res.status_code == 201
    user_id = create_res.json()["id"]

    get_res = client.get(f"/users/{user_id}")
    assert get_res.status_code == 200
    assert get_res.json()["email"] == "pytest.crud@example.com"

    update_res = client.put(
        f"/users/{user_id}",
        json={
            "full_name": "CRUD User Updated",
            "email": "pytest.crud.updated@example.com",
        },
    )
    assert update_res.status_code == 200
    assert update_res.json()["full_name"] == "CRUD User Updated"
    assert update_res.json()["email"] == "pytest.crud.updated@example.com"

    delete_res = client.delete(f"/users/{user_id}")
    assert delete_res.status_code == 200
    assert delete_res.json()["id"] == user_id

    verify_deleted = client.get(f"/users/{user_id}")
    assert verify_deleted.status_code == 404


def test_missing_user():
    assert client.get("/users/9999999").status_code == 404
    assert client.put("/users/9999999", json={"full_name": "Ghost"}).status_code == 404
    assert client.delete("/users/9999999").status_code == 404
