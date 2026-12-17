"""Extra tests for app/models/user_account.py.  TEST PARTNER: Mohammed Ali.
(Written by Mohammed Ali about Nahel's module.)"""

from app.models import user_account


def test_login_email_is_case_insensitive(fresh_database):
    user_account.create_user("Bob@Example.com", "secret123")

    assert user_account.check_password("BOB@example.COM", "secret123") is True


def test_handles_belong_to_one_user_only(fresh_database):
    first = user_account.create_user("a@b.com", "secret123")
    second = user_account.create_user("c@d.com", "secret123")
    user_account.link_handle(first["id"], "lichess", "magnus")

    assert user_account.find_handles(second["id"]) == []


def test_same_username_on_two_platforms_is_two_handles(fresh_database):
    user = user_account.create_user("a@b.com", "secret123")
    user_account.link_handle(user["id"], "lichess", "magnus")
    user_account.link_handle(user["id"], "chesscom", "magnus")

    assert len(user_account.find_handles(user["id"])) == 2


def test_find_user_by_email_never_returns_the_hash(fresh_database):
    user_account.create_user("a@b.com", "secret123")

    assert "password_hash" not in user_account.find_user_by_email("a@b.com")
