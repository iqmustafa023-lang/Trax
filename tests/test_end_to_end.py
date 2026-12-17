"""End-to-end test: register -> search -> analyse, using the REAL functions of every
module. Only the website downloads are faked (so no internet is needed).
OWNER: Mustafa M.
"""

import os

import pytest
from fastapi.testclient import TestClient

from app import config
from app.main import app
from app.services import chess_api_client
from tests.test_chess_api_client import LICHESS_GAME, LICHESS_SAMPLE


@pytest.fixture
def client(fresh_database, monkeypatch):
    monkeypatch.setattr(config, "SECONDS_BETWEEN_API_REQUESTS", 0)
    monkeypatch.setattr(chess_api_client, "get_json", lambda url: LICHESS_SAMPLE)
    monkeypatch.setattr(chess_api_client, "get_json_lines", lambda url: [LICHESS_GAME])
    return TestClient(app)


def test_register_link_handle_and_search(client):
    client.post("/register", data={"email": "a@b.com", "password": "secret123"})
    client.post("/handles/add", data={"platform": "lichess", "username": "alice"})
    assert "alice" in client.get("/handles").text

    page = client.get("/search?username=alice&platform=lichess")

    assert page.status_code == 200
    assert "1850" in page.text      # profile rating
    assert "Bob" in page.text or "bob" in page.text  # opponent in the games table
    assert "C50" in page.text       # opening code


def test_compare_and_trends_use_the_searched_data(client):
    client.get("/search?username=alice&platform=lichess")

    trends = client.get("/trends?username=alice&platform=lichess&time_class=blitz")

    assert trends.status_code == 200
    assert "1850" in trends.text


@pytest.mark.skipif(not os.path.exists(config.STOCKFISH_PATH), reason="Stockfish not installed")
def test_search_then_analyse_a_game(client, monkeypatch):
    monkeypatch.setattr(config, "STOCKFISH_DEPTH", 8)
    client.get("/search?username=alice&platform=lichess")

    first = client.get("/analyze/1")
    second = client.get("/analyze/1")  # second time comes from the saved result

    assert first.status_code == 200
    assert "Accuracy" in first.text or "accuracy" in first.text
    assert second.status_code == 200
