"""ChessApiClient: gets player data from the Chess.com and Lichess web APIs.

OWNER: Mustafa M.      Stories: US-01 (search a player), US-07 (API failure)

This is the ONLY file that talks to the chess websites (Part A, NFR-05 / R-04).
If an API changes, only this file changes.

TODO for Mustafa M.: write fetch_stats (and the small helper functions it needs).

The two APIs (free, no key needed):
    Chess.com:  https://api.chess.com/pub/player/<username>/stats
                https://api.chess.com/pub/player/<username>/games/<YYYY>/<MM>
    Lichess:    https://lichess.org/api/user/<username>
                https://lichess.org/api/games/user/<username>?max=20
Use the `requests` package: requests.get(url, timeout=config.API_TIMEOUT_SECONDS)
Wait config.SECONDS_BETWEEN_API_REQUESTS between requests (time.sleep).
"""

from app import config  # noqa: F401  (used once you write the code)


class PlayerNotFoundError(Exception):
    """The username does not exist on that platform (US-01: 'Player not found')."""


class ApiUnavailableError(Exception):
    """The API timed out or refused us (HTTP 429). TrackerController then uses the cache (US-07)."""


def fetch_stats(username, platform):
    """Download a player's profile and recent games.

    Returns ONE dictionary shaped like this (see docs/DATA_SHAPES.md):
        {"profile": {...profile dict...}, "matches": [ {...match dict...}, ... ]}

    Raise PlayerNotFoundError if the player does not exist.
    Raise ApiUnavailableError on timeout / rate limit / network error.
    """
    raise NotImplementedError("TODO (Mustafa M.): write fetch_stats")
