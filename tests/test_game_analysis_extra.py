"""Extra tests for app/models/game_analysis.py.  TEST PARTNER: Nahel.
(Written by Nahel about Mohammed Ali's module.)"""

from app.models import game_analysis


def test_two_games_keep_separate_analyses(fresh_database):
    game_analysis.save_analysis(1, {"accuracy_pct": 90.0, "blunders": 1})
    game_analysis.save_analysis(2, {"accuracy_pct": 60.0, "blunders": 7})

    assert game_analysis.find_analysis(1)["blunders"] == 1
    assert game_analysis.find_analysis(2)["blunders"] == 7


def test_saved_analysis_has_a_time(fresh_database):
    game_analysis.save_analysis(1, {"accuracy_pct": 90.0, "blunders": 1})

    assert game_analysis.find_analysis(1)["analysed_at"] != ""


def test_zero_blunders_is_saved_as_zero_not_none(fresh_database):
    game_analysis.save_analysis(1, {"accuracy_pct": 99.0, "blunders": 0})

    assert game_analysis.find_analysis(1)["blunders"] == 0
