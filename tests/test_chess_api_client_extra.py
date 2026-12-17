"""Extra tests for app/services/chess_api_client.py.  TEST PARTNER: Mustafa H.
(Written by Mustafa H. about Mustafa M.'s module.)"""

import pytest

from app.services import chess_api_client


def test_ms_to_text_turns_milliseconds_into_utc_text():
    assert chess_api_client.ms_to_text(0) == "1970-01-01T00:00:00+00:00"


def test_ms_to_text_one_day():
    assert chess_api_client.ms_to_text(86400 * 1000) == "1970-01-02T00:00:00+00:00"


@pytest.mark.parametrize("word", ["agreed", "repetition", "stalemate", "insufficient"])
def test_chesscom_draw_words_are_draws(word):
    assert chess_api_client.chesscom_result({"result": word}) == "draw"


@pytest.mark.parametrize("word", ["resigned", "timeout", "checkmated"])
def test_chesscom_losing_words_are_losses(word):
    assert chess_api_client.chesscom_result({"result": word}) == "loss"


def test_chesscom_win_word_is_a_win():
    assert chess_api_client.chesscom_result({"result": "win"}) == "win"


def test_lichess_game_without_winner_is_a_draw():
    game = {"players": {"white": {"user": {"name": "alice"}}, "black": {"user": {"name": "bob"}}}}

    assert chess_api_client.lichess_result(game, "alice") == "draw"
