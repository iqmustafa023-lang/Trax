"""ChessApiClient: gets player data from the Chess.com and Lichess web APIs.

OWNER: Mustafa M.      Stories: US-01 (search a player), US-07 (API failure)

This is the ONLY file that talks to the chess websites (Part A, NFR-05 / R-04).
If an API changes, only this file changes.

The two APIs (free, no key needed):
    Chess.com:  https://api.chess.com/pub/player/<username>/stats
                https://api.chess.com/pub/player/<username>/games/<YYYY>/<MM>
    Lichess:    https://lichess.org/api/user/<username>
                https://lichess.org/api/games/user/<username>?max=20

PROGRESS
    [x] get_json                 download one URL, turn failures into our own errors
    [x] fetch_lichess_profile    Lichess ratings and win/loss/draw totals
    [ ] fetch_lichess_games      TODO (next piece)
    [ ] fetch_chesscom_profile   TODO
    [ ] fetch_chesscom_games     TODO
    [ ] fetch_stats              TODO (picks the platform and joins profile + games)
"""

import requests

from app import config

LICHESS_API = "https://lichess.org/api"


class PlayerNotFoundError(Exception):
    """The username does not exist on that platform (US-01: 'Player not found')."""


class ApiUnavailableError(Exception):
    """The API timed out or refused us (HTTP 429). TrackerController then uses the cache (US-07)."""


def get_json(url):
    """Download one URL and return its JSON data (a dictionary or a list).

    Raises PlayerNotFoundError if the website says 404 (no such player).
    Raises ApiUnavailableError for anything else that goes wrong.
    """
    # try / except: "try this, and if it fails in this way, do that instead".
    try:
        response = requests.get(url, timeout=config.API_TIMEOUT_SECONDS)
    except requests.RequestException:
        # No internet, the website is down, or it took longer than the timeout.
        raise ApiUnavailableError("Could not reach " + url)

    if response.status_code == 404:
        raise PlayerNotFoundError("Player not found")
    if response.status_code != 200:
        # 429 = we asked too many times; 5xx = the website itself is broken.
        raise ApiUnavailableError("The website answered with HTTP " + str(response.status_code))

    try:
        return response.json()
    except ValueError:
        raise ApiUnavailableError("The website sent a reply we could not read")


def get_rating(perfs, time_control):
    """Return the rating for one time control ("bullet", "blitz", "rapid").

    Returns None if the player has never played that time control.
    """
    if time_control in perfs:
        return perfs[time_control]["rating"]
    return None


def fetch_lichess_profile(username):
    """Download a Lichess player's profile.

    Returns a profile dictionary (see docs/DATA_SHAPES.md):
        {"username": "Alice", "platform": "lichess", "bullet_elo": 1700,
         "blitz_elo": 1850, "rapid_elo": None, "wins": 260, "losses": 200, "draws": 40}
    """
    data = get_json(LICHESS_API + "/user/" + username)

    # Lichess puts ratings under "perfs" and the totals under "count".
    # .get(name, {}) means: use an empty dictionary if the key is missing
    # (a closed account has neither).
    perfs = data.get("perfs", {})
    counts = data.get("count", {})

    return {
        "username": data["username"],
        "platform": "lichess",
        "bullet_elo": get_rating(perfs, "bullet"),
        "blitz_elo": get_rating(perfs, "blitz"),
        "rapid_elo": get_rating(perfs, "rapid"),
        "wins": counts.get("win", 0),
        "losses": counts.get("loss", 0),
        "draws": counts.get("draw", 0),
    }


def fetch_stats(username, platform):
    """Download a player's profile and recent games.

    Returns ONE dictionary shaped like this (see docs/DATA_SHAPES.md):
        {"profile": {...profile dict...}, "matches": [ {...match dict...}, ... ]}

    Raise PlayerNotFoundError if the player does not exist.
    Raise ApiUnavailableError on timeout / rate limit / network error.
    """
    raise NotImplementedError("TODO (Mustafa M.): write fetch_stats")
