"""Tests for app/services/stockfish_engine.py     OWNER: Mohammed Ali

Most tests use a FAKE engine (see FakeEngine) so they run fast and do not need
Stockfish installed. One test at the bottom uses the real Stockfish and is skipped
automatically when it is not installed.
"""

import os

import chess.engine
import pytest

from app import config
from app.services import stockfish_engine

SHORT_GAME = "1. e4 e5 2. Nf3 *"  # three moves: white, black, white


class FakeEngine:
    """Pretends to be Stockfish: gives back the scores we choose, one per position."""

    def __init__(self, white_scores):
        self.white_scores = list(white_scores)  # score for White in each position
        self.was_closed = False

    def analyse(self, board, limit):
        score = chess.engine.PovScore(chess.engine.Cp(self.white_scores.pop(0)), chess.WHITE)
        return {"score": score}

    def quit(self):
        self.was_closed = True


# ---- small helper functions ----------------------------------------------------
def test_win_chance_is_fifty_for_an_equal_position():
    assert stockfish_engine.win_chance(0) == 50


@pytest.mark.parametrize("centipawns", [100, 500, 1000])
def test_win_chance_grows_with_the_score(centipawns):
    assert stockfish_engine.win_chance(centipawns) > 50
    assert stockfish_engine.win_chance(-centipawns) < 50


def test_a_move_that_does_not_lose_chance_is_perfect():
    # approx: the formula gives 99.9999..., which is 100 for all practical purposes
    assert stockfish_engine.move_accuracy(60, 60) == pytest.approx(100, abs=0.01)
    assert stockfish_engine.move_accuracy(60, 70) == pytest.approx(100, abs=0.01)  # it got better


def test_a_move_that_throws_away_the_win_is_inaccurate():
    assert stockfish_engine.move_accuracy(90, 10) < 10


def test_reading_text_that_is_not_a_game_raises_value_error():
    with pytest.raises(ValueError):
        stockfish_engine.read_game("this is not a chess game")


# ---- evaluate_pgn with the fake engine -----------------------------------------
def test_perfect_play_gives_100_accuracy_and_no_blunders(monkeypatch):
    engine = FakeEngine([20, 20, 20, 20])  # the score never changes
    monkeypatch.setattr(stockfish_engine, "open_engine", lambda: engine)

    result = stockfish_engine.evaluate_pgn(SHORT_GAME, depth=1)

    assert result == {"accuracy_pct": 100.0, "blunders": 0}
    assert engine.was_closed is True


def test_a_big_score_drop_is_counted_as_a_blunder(monkeypatch):
    # White's first move drops the score from +20 to -400 for White: a blunder.
    engine = FakeEngine([20, -400, -400, -400])
    monkeypatch.setattr(stockfish_engine, "open_engine", lambda: engine)

    result = stockfish_engine.evaluate_pgn(SHORT_GAME, depth=1, color="white")

    assert result["blunders"] == 1
    assert result["accuracy_pct"] < 100


def test_only_the_chosen_colour_is_judged(monkeypatch):
    # The same drop is White's blunder, so judging Black alone finds none.
    engine = FakeEngine([20, -400, -400, -400])
    monkeypatch.setattr(stockfish_engine, "open_engine", lambda: engine)

    result = stockfish_engine.evaluate_pgn(SHORT_GAME, depth=1, color="black")

    assert result["blunders"] == 0


def test_a_missing_stockfish_raises_engine_unavailable(monkeypatch):
    monkeypatch.setattr(config, "STOCKFISH_PATH", "/no/such/stockfish")

    with pytest.raises(stockfish_engine.EngineUnavailableError):
        stockfish_engine.evaluate_pgn(SHORT_GAME, depth=1)


# ---- the real Stockfish (skipped when it is not installed) -----------------------
@pytest.mark.skipif(not os.path.exists(config.STOCKFISH_PATH), reason="Stockfish not installed")
def test_real_stockfish_finds_the_blunder_in_scholars_mate():
    pgn = "1. e4 e5 2. Qh5 Nc6 3. Bc4 Nf6 4. Qxf7# 1-0"

    white = stockfish_engine.evaluate_pgn(pgn, depth=8, color="white")
    black = stockfish_engine.evaluate_pgn(pgn, depth=8, color="black")

    assert white["blunders"] == 0
    assert black["blunders"] >= 1
