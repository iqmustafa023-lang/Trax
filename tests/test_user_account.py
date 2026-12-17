"""Tests for app/models/user_account.py."""

import pytest

from app.models import user_account


def test_create_user(fresh_database):
    user = user_account.create_user(
        "alice@example.com", "secret123"
    )

    assert user["email"] == "alice@example.com"
    assert "password_hash" not in user

    saved = user_account.find_user_by_email("alice@example.com")
    assert saved["password_hash"] != "secret123"


@pytest.mark.parametrize("password, expected", [
    ("secret123", True),
    ("wrongpassword", False),
])
def test_check_password(fresh_database, password, expected):
    user_account.create_user("alice@example.com", "secret123")

    assert user_account.check_password(
        "alice@example.com", password
    ) == expected


def test_duplicate_email(fresh_database):
    user_account.create_user("alice@example.com", "secret123")

    with pytest.raises(ValueError, match="Email already registered"):
        user_account.create_user("alice@example.com", "secret456")


def test_link_handle(fresh_database):
    user = user_account.create_user(
        "alice@example.com", "secret123"
    )

    user_account.link_handle(user["id"], "lichess", "alice")
    handles = user_account.find_handles(user["id"])

    assert len(handles) == 1
    assert handles[0]["platform"] == "lichess"
    assert handles[0]["username"] == "alice"


def test_unlink_handle(fresh_database):
    user = user_account.create_user(
        "alice@example.com", "secret123"
    )

    user_account.link_handle(user["id"], "lichess", "alice")
    user_account.unlink_handle(user["id"], "lichess", "alice")

    assert user_account.find_handles(user["id"]) == []
