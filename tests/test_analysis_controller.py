"""Tests for app/controllers/analysis_controller.py     OWNER: Mohammed Ali

The pages are loaded with FastAPI's TestClient. The database and Stockfish are
replaced by fakes (monkeypatch), so these tests do not depend on anybody else's code.
"""

from fastapi.testclient import TestClient

from app.controllers import analysis_controller
from app.main import app
from app.services import stockfish_engine

client = TestClient(app)

MATCH = {"id": 7, "username": "alice", "platform": "lichess", "white": "Alice",
         "black": "Bob", "result": "win", "time_class": "blitz",
         "played_at": "2026-12-01T10:00:00+00:00", "pgn": "1. e4 e5"}


def use_fakes(monkeypatch, match, saved_analysis):
    """Replace the three database/engine lookups with fakes."""
    monkeypatch.setattr(analysis_controller.match_record, "find_match", lambda match_id: match)
    monkeypatch.setattr(analysis_controller.game_analysis, "find_analysis",
                        lambda match_id: saved_analysis)
    monkeypatch.setattr(analysis_controller.game_analysis, "save_analysis",
                        lambda match_id, analysis: dict(analysis))


def test_player_colour_is_white_when_the_player_has_the_white_pieces():
    assert analysis_controller.get_player_colour(MATCH) == "white"


def test_player_colour_is_black_otherwise():
    black_game = dict(MATCH, username="bob")

    assert analysis_controller.get_player_colour(black_game) == "black"


def test_unknown_game_gives_a_404_page(monkeypatch):
    use_fakes(monkeypatch, None, None)

    response = client.get("/analyze/999")

    assert response.status_code == 404
    assert "no saved game" in response.text


def test_saved_analysis_is_shown_without_running_stockfish(monkeypatch):
    use_fakes(monkeypatch, MATCH, {"accuracy_pct": 91.5, "blunders": 2})

    def stockfish_must_not_run(pgn, color=None):
        raise AssertionError("Stockfish should not run when an analysis is saved")

    monkeypatch.setattr(analysis_controller.stockfish_engine, "evaluate_pgn",
                        stockfish_must_not_run)

    response = client.get("/analyze/7")

    assert response.status_code == 200
    assert "91.5" in response.text
    assert "Loaded from the saved analysis" in response.text


def test_new_analysis_runs_stockfish_and_shows_the_result(monkeypatch):
    use_fakes(monkeypatch, MATCH, None)
    monkeypatch.setattr(analysis_controller.stockfish_engine, "evaluate_pgn",
                        lambda pgn, color=None: {"accuracy_pct": 77.7, "blunders": 3})

    response = client.get("/analyze/7")

    assert "77.7" in response.text
    assert "Loaded from the saved analysis" not in response.text


def test_missing_stockfish_shows_a_clear_message(monkeypatch):
    use_fakes(monkeypatch, MATCH, None)

    def no_engine(pgn, color=None):
        raise stockfish_engine.EngineUnavailableError("Could not start Stockfish")

    monkeypatch.setattr(analysis_controller.stockfish_engine, "evaluate_pgn", no_engine)

    response = client.get("/analyze/7")

    assert response.status_code == 200
    assert "Could not start Stockfish" in response.text


def test_game_without_a_pgn_cannot_be_analysed(monkeypatch):
    use_fakes(monkeypatch, dict(MATCH, pgn=None), None)

    response = client.get("/analyze/7")

    assert "no move record" in response.text
