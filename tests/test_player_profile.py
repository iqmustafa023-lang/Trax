"""Tests for app/models/player_profile.py  (FINISHED EXAMPLE - read these as a pattern).

Every test has three parts:
    1. set up some data
    2. call the function we are testing
    3. `assert` that the result is what we expect
"""

from app.models import player_profile

SAMPLE_PROFILE = {
    "username": "Alice",
    "platform": "lichess",
    "bullet_elo": 1700,
    "blitz_elo": 1850,
    "rapid_elo": None,
    "wins": 260,
    "losses": 200,
    "draws": 40,
}


def test_find_cached_returns_none_when_nothing_saved(fresh_database):
    assert player_profile.find_cached("alice", "lichess") is None


def test_save_then_find_returns_the_profile(fresh_database):
    player_profile.save_profile(SAMPLE_PROFILE)

    found = player_profile.find_cached("alice", "lichess")

    assert found["blitz_elo"] == 1850
    assert found["wins"] == 260


def test_username_lookup_ignores_capital_letters(fresh_database):
    player_profile.save_profile(SAMPLE_PROFILE)  # saved as "Alice"

    assert player_profile.find_cached("ALICE", "lichess") is not None


def test_saving_twice_updates_instead_of_duplicating(fresh_database):
    player_profile.save_profile(SAMPLE_PROFILE)
    changed = dict(SAMPLE_PROFILE, blitz_elo=1900)  # same player, new rating

    player_profile.save_profile(changed)

    assert player_profile.find_cached("alice", "lichess")["blitz_elo"] == 1900


def test_same_name_on_two_platforms_is_two_profiles(fresh_database):
    player_profile.save_profile(SAMPLE_PROFILE)

    assert player_profile.find_cached("alice", "chesscom") is None
