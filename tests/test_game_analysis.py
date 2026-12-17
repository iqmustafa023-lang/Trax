"""Tests for app/models/game_analysis.py     OWNER: Mohammed Ali

Every test gets its own empty database from the `fresh_database` fixture.
"""

from app.models import game_analysis


def test_find_analysis_returns_none_for_a_game_never_analysed(fresh_database):
    assert game_analysis.find_analysis(1) is None


def test_save_then_find_returns_the_analysis(fresh_database):
    game_analysis.save_analysis(1, {"accuracy_pct": 91.5, "blunders": 2})

    found = game_analysis.find_analysis(1)

    assert found["accuracy_pct"] == 91.5
    assert found["blunders"] == 2


def test_save_analysis_returns_the_saved_analysis(fresh_database):
    saved = game_analysis.save_analysis(1, {"accuracy_pct": 80.0, "blunders": 4})

    assert saved["blunders"] == 4


def test_saving_again_replaces_the_old_analysis(fresh_database):
    game_analysis.save_analysis(1, {"accuracy_pct": 70.0, "blunders": 5})
    game_analysis.save_analysis(1, {"accuracy_pct": 95.0, "blunders": 0})

    found = game_analysis.find_analysis(1)

    assert found["accuracy_pct"] == 95.0
    assert found["blunders"] == 0


def test_analyses_of_different_games_do_not_mix(fresh_database):
    game_analysis.save_analysis(1, {"accuracy_pct": 70.0, "blunders": 5})
    game_analysis.save_analysis(2, {"accuracy_pct": 95.0, "blunders": 0})

    assert game_analysis.find_analysis(1)["blunders"] == 5
    assert game_analysis.find_analysis(2)["blunders"] == 0


def test_a_saved_analysis_has_a_time_stamp(fresh_database):
    game_analysis.save_analysis(1, {"accuracy_pct": 70.0, "blunders": 5})

    assert game_analysis.find_analysis(1)["analysed_at"] is not None
