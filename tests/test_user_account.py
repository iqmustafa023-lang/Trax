"""Tests for models/user_account.py. OWNER: Nahel."""

import pytest

from app.models import user_account


def test_create_user_returns_user_without_password(fresh_database):
    user = user_account.create_user("Alice@Example.com", "secret123")

    assert user["email"] == "alice@example.com"
    assert "password_hash" not in user
    assert "password" not in user


def test_duplicate_email_is_rejected(fresh_database):
    user_account.create_user("a@b.com", "secret123")

    with pytest.raises(ValueError, match="Email already registered"):
        user_account.create_user("A@B.com", "other-pass1")


def test_password_is_not_stored_as_plain_text(fresh_database):
    from app.database import get_connection

    user_account.create_user("a@b.com", "secret123")
    conn = get_connection()
    saved = conn.execute("SELECT password_hash FROM users").fetchone()[0]
    conn.close()

    assert saved != "secret123"


def test_check_password_accepts_right_and_rejects_wrong(fresh_database):
    user_account.create_user("a@b.com", "secret123")

    assert user_account.check_password("a@b.com", "secret123") is True
    assert user_account.check_password("a@b.com", "wrong-pass") is False
    assert user_account.check_password("nobody@b.com", "secret123") is False


def test_find_user_by_email_unknown_returns_none(fresh_database):
    assert user_account.find_user_by_email("nobody@b.com") is None


def test_link_and_find_handles(fresh_database):
    user = user_account.create_user("a@b.com", "secret123")
    user_account.link_handle(user["id"], "lichess", "Magnus")
    user_account.link_handle(user["id"], "lichess", "magnus")  # same handle again

    assert user_account.find_handles(user["id"]) == [
        {"platform": "lichess", "username": "magnus"}
    ]


def test_unlink_handle_removes_it(fresh_database):
    user = user_account.create_user("a@b.com", "secret123")
    user_account.link_handle(user["id"], "chesscom", "hikaru")
    user_account.unlink_handle(user["id"], "chesscom", "hikaru")

    assert user_account.find_handles(user["id"]) == []
