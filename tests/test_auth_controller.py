"""Tests for controllers/auth_controller.py. OWNER: Nahel.

Uses FastAPI's TestClient to act like a browser (cookies are kept between calls).
"""

import pytest
from fastapi.testclient import TestClient

from app.controllers import auth_controller
from app.main import app


@pytest.fixture
def client(fresh_database):
    return TestClient(app)


def register(client, email="a@b.com", password="secret123"):
    return client.post(
        "/register",
        data={"email": email, "password": password},
        follow_redirects=False,
    )


def test_validate_registration_rules():
    assert auth_controller.validate_registration("nope", "secret123") is not None
    assert auth_controller.validate_registration("a@b.com", "short") is not None
    assert auth_controller.validate_registration("a@b.com", "secret123") is None


def test_register_logs_in_and_redirects(client):
    response = register(client)

    assert response.status_code == 303
    assert response.headers["location"] == "/handles"
    assert "a@b.com" in client.get("/handles").text


def test_register_twice_shows_error(client):
    register(client)
    response = register(client)

    assert response.status_code == 400
    assert "already registered" in response.text


def test_register_with_short_password_shows_error(client):
    response = register(client, password="short")

    assert response.status_code == 400
    assert "at least 8" in response.text


def test_login_with_wrong_password_fails(client):
    register(client)
    client.get("/logout")
    response = client.post("/login", data={"email": "a@b.com", "password": "wrong-pass"})

    assert response.status_code == 401
    assert "Wrong email or password" in response.text


def test_login_with_right_password_works(client):
    register(client)
    client.get("/logout")
    response = client.post(
        "/login",
        data={"email": "a@b.com", "password": "secret123"},
        follow_redirects=False,
    )

    assert response.status_code == 303


def test_handles_page_needs_login(client):
    response = client.get("/handles", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/login"


def test_add_and_remove_handle(client):
    register(client)
    client.post("/handles/add", data={"platform": "lichess", "username": "Magnus"})
    assert "magnus" in client.get("/handles").text

    client.post("/handles/remove", data={"platform": "lichess", "username": "magnus"})
    assert "You have not linked any handle yet." in client.get("/handles").text


def test_add_handle_with_unknown_platform_is_rejected(client):
    register(client)
    response = client.post("/handles/add", data={"platform": "myspace", "username": "x"})

    assert response.status_code == 400
