"""Tests for app/services/chess_api_client.py     OWNER: Mustafa M.

These tests never use the internet. We replace the real download with a fake
one that returns data we choose, so the tests are fast and always give the
same result. (monkeypatch swaps something for the length of ONE test, then
puts the real thing back.)
"""

import pytest
import requests
from app import config
from app.services import chess_api_client

# A cut-down copy of what Lichess really sends back for a player.
LICHESS_SAMPLE = {
    "id": "alice",
    "username": "Alice",
    "perfs": {
        "bullet": {"games": 80, "rating": 1700},
        "blitz": {"games": 420, "rating": 1850},
        "puzzle": {"games": 900, "rating": 2100},
    },
    "count": {"all": 500, "win": 260, "loss": 200, "draw": 40},
}

# A cut-down copy of one Lichess game: Alice (white) beat Bob (black) by checkmate.
LICHESS_GAME = {
    "id": "abcd1234",
    "rated": True,
    "speed": "blitz",
    "status": "mate",
    "createdAt": 1700000000000,
    "players": {
        "white": {"user": {"name": "Alice", "id": "alice"}, "rating": 1850},
        "black": {"user": {"name": "Bob", "id": "bob"}, "rating": 1843},
    },
    "winner": "white",
    "opening": {"eco": "C50", "name": "Italian Game"},
    "pgn": "1. e4 e5 2. Nf3 Nc6",
}


# A cut-down copy of what Chess.com really sends back for /stats. This player
# has bullet and blitz ratings but never played rapid. "tactics" is something we ignore.
CHESSCOM_SAMPLE = {
    "chess_bullet": {
        "last": {"rating": 1700, "date": 1700000000},
        "record": {"win": 80, "loss": 50, "draw": 10},
    },
    "chess_blitz": {
        "last": {"rating": 1850, "date": 1700000000},
        "record": {"win": 100, "loss": 60, "draw": 20},
    },
    "tactics": {"highest": {"rating": 2400}},
}


# A cut-down copy of one Chess.com game: Alice (white) beat Bob (black) when he resigned.
CHESSCOM_GAME = {
    "url": "https://www.chess.com/game/live/111",
    "pgn": '[Event "Live Chess"]\n[ECO "B20"]\n\n1. e4 c5',
    "time_class": "blitz",
    "rules": "chess",
    "rated": True,
    "end_time": 1700000000,
    "white": {"username": "Alice", "rating": 1850, "result": "win"},
    "black": {"username": "Bob", "rating": 1843, "result": "resigned"},
}


class FakeResponse:
    """Pretends to be the reply of a website: a status code, JSON data and plain text."""

    def __init__(self, status_code, data=None, text=""):
        self.status_code = status_code
        self.data = data
        self.text = text

    def json(self):
        return self.data


# ---- Lichess profile ---------------------------------------------------------
def test_profile_reads_ratings_and_record(monkeypatch):
    def fake_get_json(url):
        return LICHESS_SAMPLE

    monkeypatch.setattr(chess_api_client, "get_json", fake_get_json)

    profile = chess_api_client.fetch_lichess_profile("alice")

    assert profile["platform"] == "lichess"
    assert profile["blitz_elo"] == 1850
    assert profile["wins"] == 260
    assert profile["draws"] == 40


def test_profile_rating_is_none_for_a_time_control_never_played(monkeypatch):
    def fake_get_json(url):
        return LICHESS_SAMPLE  # this player has no "rapid" rating

    monkeypatch.setattr(chess_api_client, "get_json", fake_get_json)

    profile = chess_api_client.fetch_lichess_profile("alice")

    assert profile["rapid_elo"] is None


# ---- Downloading -------------------------------------------------------------
def test_get_json_404_means_player_not_found(monkeypatch):
    def fake_get(url, headers, timeout):
        return FakeResponse(404)

    monkeypatch.setattr(requests, "get", fake_get)

    with pytest.raises(chess_api_client.PlayerNotFoundError):
        chess_api_client.get_json("https://example.com/user/ghost")


def test_get_json_429_means_api_unavailable(monkeypatch):
    def fake_get(url, headers, timeout):
        return FakeResponse(429)  # "too many requests"

    monkeypatch.setattr(requests, "get", fake_get)

    with pytest.raises(chess_api_client.ApiUnavailableError):
        chess_api_client.get_json("https://example.com/user/alice")


def test_get_json_network_failure_means_api_unavailable(monkeypatch):
    def fake_get(url, headers, timeout):
        raise requests.ConnectionError("no internet")

    monkeypatch.setattr(requests, "get", fake_get)

    with pytest.raises(chess_api_client.ApiUnavailableError):
        chess_api_client.get_json("https://example.com/user/alice")


def test_get_json_lines_reads_one_object_per_line(monkeypatch):
    def fake_get(url, headers, timeout):
        # Two games with an empty line in between, like a real reply can have.
        return FakeResponse(200, text='{"id": "g1"}\n\n{"id": "g2"}\n')

    monkeypatch.setattr(requests, "get", fake_get)

    items = chess_api_client.get_json_lines("https://example.com/games")

    assert items == [{"id": "g1"}, {"id": "g2"}]


# ---- Lichess games -----------------------------------------------------------
def test_result_is_win_when_our_player_is_white_and_white_wins():
    assert chess_api_client.lichess_result(LICHESS_GAME, "alice") == "win"


def test_result_is_loss_when_our_player_is_black_and_white_wins():
    assert chess_api_client.lichess_result(LICHESS_GAME, "bob") == "loss"


def test_result_is_draw_when_nobody_won():
    drawn_game = dict(LICHESS_GAME)
    del drawn_game["winner"]  # Lichess leaves "winner" out for a draw

    assert chess_api_client.lichess_result(drawn_game, "alice") == "draw"


def test_player_rating_belongs_to_our_player_not_the_opponent():
    as_black = chess_api_client.convert_lichess_game(LICHESS_GAME, "bob")

    assert as_black["player_rating"] == 1843


def test_player_rating_is_none_when_lichess_sends_no_rating():
    game = dict(LICHESS_GAME)
    game["players"] = {
        "white": {"user": {"name": "Alice", "id": "alice"}},  # no "rating" key
        "black": LICHESS_GAME["players"]["black"],
    }

    assert chess_api_client.convert_lichess_game(game, "alice")["player_rating"] is None


def test_convert_game_fills_every_field():
    match = chess_api_client.convert_lichess_game(LICHESS_GAME, "alice")

    assert match["game_id"] == "abcd1234"
    assert match["white"] == "Alice"
    assert match["black"] == "Bob"
    assert match["result"] == "win"
    assert match["time_class"] == "blitz"
    assert match["played_at"] == "2023-11-14T22:13:20+00:00"
    assert match["eco_code"] == "C50"
    assert match["pgn"] == "1. e4 e5 2. Nf3 Nc6"
    assert match["player_rating"] == 1850  # Alice's rating, not Bob's


def test_unfinished_games_are_skipped(monkeypatch):
    aborted_game = dict(LICHESS_GAME, id="zzzz9999", status="aborted")

    def fake_get_json_lines(url):
        return [LICHESS_GAME, aborted_game]

    monkeypatch.setattr(chess_api_client, "get_json_lines", fake_get_json_lines)

    matches = chess_api_client.fetch_lichess_games("alice")

    assert len(matches) == 1
    assert matches[0]["game_id"] == "abcd1234"


# ---- Chess.com profile -------------------------------------------------------
@pytest.mark.parametrize("time_control, expected", [
    ("bullet", 1700),
    ("blitz", 1850),
    ("rapid", None),  # never played
])
def test_chesscom_rating_for_each_time_control(time_control, expected):
    assert chess_api_client.get_chesscom_rating(CHESSCOM_SAMPLE, time_control) == expected


def test_add_up_records_adds_every_time_control():
    totals = chess_api_client.add_up_records(CHESSCOM_SAMPLE)

    assert totals == {"win": 180, "loss": 110, "draw": 30}


def test_add_up_records_is_all_zero_for_a_player_with_no_games():
    totals = chess_api_client.add_up_records({})

    assert totals == {"win": 0, "loss": 0, "draw": 0}


def test_chesscom_profile_has_the_shared_profile_shape(monkeypatch):
    def fake_get_json(url):
        assert url == "https://api.chess.com/pub/player/alice/stats"
        return CHESSCOM_SAMPLE

    monkeypatch.setattr(chess_api_client, "get_json", fake_get_json)

    profile = chess_api_client.fetch_chesscom_profile("alice")

    assert profile == {
        "username": "alice",
        "platform": "chesscom",
        "bullet_elo": 1700,
        "blitz_elo": 1850,
        "rapid_elo": None,
        "wins": 180,
        "losses": 110,
        "draws": 30,
    }


# ---- Chess.com games ---------------------------------------------------------
@pytest.mark.parametrize("result_word, expected", [
    ("win", "win"),
    ("resigned", "loss"),
    ("timeout", "loss"),
    ("checkmated", "loss"),
    ("agreed", "draw"),
    ("stalemate", "draw"),
])
def test_chesscom_result_words(result_word, expected):
    assert chess_api_client.chesscom_result({"result": result_word}) == expected


def test_chesscom_side_is_found_whatever_the_capital_letters():
    side = chess_api_client.get_chesscom_side(CHESSCOM_GAME, "bOB")

    assert side["rating"] == 1843


def test_pgn_header_is_read_and_missing_headers_are_none():
    pgn = CHESSCOM_GAME["pgn"]

    assert chess_api_client.get_pgn_header(pgn, "ECO") == "B20"
    assert chess_api_client.get_pgn_header(pgn, "Opening") is None
    assert chess_api_client.get_pgn_header(None, "ECO") is None


def test_convert_chesscom_game_fills_every_field():
    match = chess_api_client.convert_chesscom_game(CHESSCOM_GAME, "alice")

    assert match == {
        "game_id": "111",
        "white": "Alice",
        "black": "Bob",
        "result": "win",
        "time_class": "blitz",
        "played_at": "2023-11-14T22:13:20+00:00",
        "pgn": CHESSCOM_GAME["pgn"],
        "eco_code": "B20",
        "player_rating": 1850,
    }


def test_chesscom_loser_gets_loss_and_own_rating():
    match = chess_api_client.convert_chesscom_game(CHESSCOM_GAME, "bob")

    assert match["result"] == "loss"
    assert match["player_rating"] == 1843


def test_only_standard_rated_games_are_kept():
    daily = dict(CHESSCOM_GAME, time_class="daily")
    unrated = dict(CHESSCOM_GAME, rated=False)
    chess960 = dict(CHESSCOM_GAME, rules="chess960")

    assert chess_api_client.is_standard_rated_game(CHESSCOM_GAME) is True
    assert chess_api_client.is_standard_rated_game(daily) is False
    assert chess_api_client.is_standard_rated_game(unrated) is False
    assert chess_api_client.is_standard_rated_game(chess960) is False


def test_chesscom_games_come_newest_first_and_stop_at_the_limit(monkeypatch):
    def game(number):
        return dict(CHESSCOM_GAME, url="https://www.chess.com/game/live/" + str(number))

    archives = {
        "https://x/games/2026/10": {"games": [game(1), game(2)]},  # oldest first
        "https://x/games/2026/11": {"games": [game(3), game(4)]},
    }

    def fake_get_json(url):
        if url.endswith("/games/archives"):
            return {"archives": list(archives)}  # oldest month first
        return archives[url]

    monkeypatch.setattr(chess_api_client, "get_json", fake_get_json)
    monkeypatch.setattr(chess_api_client.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(config, "RECENT_GAMES_LIMIT", 3)

    matches = chess_api_client.fetch_chesscom_games("alice")

    assert [match["game_id"] for match in matches] == ["4", "3", "2"]


def test_chesscom_player_with_no_archives_has_no_games(monkeypatch):
    def fake_get_json(url):
        return {"archives": []}

    monkeypatch.setattr(chess_api_client, "get_json", fake_get_json)

    assert chess_api_client.fetch_chesscom_games("alice") == []


def test_fetch_stats_lichess_joins_profile_and_games(monkeypatch):
    monkeypatch.setattr(config, "SECONDS_BETWEEN_API_REQUESTS", 0)
    monkeypatch.setattr(chess_api_client, "fetch_lichess_profile", lambda u: {"p": u})
    monkeypatch.setattr(chess_api_client, "fetch_lichess_games", lambda u: [{"g": 1}])

    assert chess_api_client.fetch_stats("alice", "lichess") == {
        "profile": {"p": "alice"}, "matches": [{"g": 1}]
    }


def test_fetch_stats_chesscom_uses_chesscom_functions(monkeypatch):
    monkeypatch.setattr(config, "SECONDS_BETWEEN_API_REQUESTS", 0)
    monkeypatch.setattr(chess_api_client, "fetch_chesscom_profile", lambda u: {"p": u})
    monkeypatch.setattr(chess_api_client, "fetch_chesscom_games", lambda u: [])

    result = chess_api_client.fetch_stats("hikaru", "chesscom")

    assert result == {"profile": {"p": "hikaru"}, "matches": []}


def test_fetch_stats_unknown_platform_raises():
    with pytest.raises(ValueError):
        chess_api_client.fetch_stats("alice", "myspace")
