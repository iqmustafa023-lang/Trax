"""Tests for app/services/chess_api_client.py     OWNER: Mustafa M.

These tests never use the internet. We replace the real download with a fake
one that returns data we choose, so the tests are fast and always give the
same result. (monkeypatch swaps something for the length of ONE test, then
puts the real thing back.)
"""

import pytest
import requests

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


class FakeResponse:
    """Pretends to be the reply of a website: it has a status code and some JSON."""

    def __init__(self, status_code, data=None):
        self.status_code = status_code
        self.data = data

    def json(self):
        return self.data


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


def test_get_json_404_means_player_not_found(monkeypatch):
    def fake_get(url, timeout):
        return FakeResponse(404)

    monkeypatch.setattr(requests, "get", fake_get)

    with pytest.raises(chess_api_client.PlayerNotFoundError):
        chess_api_client.get_json("https://example.com/user/ghost")


def test_get_json_429_means_api_unavailable(monkeypatch):
    def fake_get(url, timeout):
        return FakeResponse(429)  # "too many requests"

    monkeypatch.setattr(requests, "get", fake_get)

    with pytest.raises(chess_api_client.ApiUnavailableError):
        chess_api_client.get_json("https://example.com/user/alice")


def test_get_json_network_failure_means_api_unavailable(monkeypatch):
    def fake_get(url, timeout):
        raise requests.ConnectionError("no internet")

    monkeypatch.setattr(requests, "get", fake_get)

    with pytest.raises(chess_api_client.ApiUnavailableError):
        chess_api_client.get_json("https://example.com/user/alice")
