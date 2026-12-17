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
    [x] get_response / get_json / get_json_lines    download a URL, turn failures into our errors
    [x] fetch_lichess_profile    Lichess ratings and win/loss/draw totals
    [x] fetch_lichess_games      Lichess recent games
    [x] fetch_chesscom_profile   Chess.com ratings and win/loss/draw totals
    [x] fetch_chesscom_games     Chess.com recent games
    [x] fetch_stats              picks the platform and joins profile + games
"""

import json
import time
from datetime import datetime, timezone

import requests

from app import config

LICHESS_API = "https://lichess.org/api"
CHESSCOM_API = "https://api.chess.com/pub"

# The three time controls Trax shows (both websites use these names).
TIME_CONTROLS = ["bullet", "blitz", "rapid"]

# Chess.com results that mean the game was a draw. Every other result that is not
# "win" ("checkmated", "resigned", "timeout", "abandoned"...) means that side lost.
CHESSCOM_DRAW_RESULTS = [
    "agreed", "repetition", "stalemate", "insufficient", "50move", "timevsinsufficient",
]

# Our "name tag". Lichess asks API users to include a way to contact them.
USER_AGENT = "Trax-CSE301-student-project (contact: iqmustafa023-lang on GitHub)"

# Lichess game statuses that mean "this game was never finished". We skip those.
UNFINISHED_STATUSES = ["created", "started", "aborted", "noStart"]


class PlayerNotFoundError(Exception):
    """The username does not exist on that platform (US-01: 'Player not found')."""


class ApiUnavailableError(Exception):
    """The API timed out or refused us (HTTP 429). TrackerController then uses the cache (US-07)."""


def get_response(url, headers=None):
    """Download one URL and return the website's reply, after checking that it worked.

    Raises PlayerNotFoundError if the website says 404 (no such player).
    Raises ApiUnavailableError for anything else that goes wrong.
    """
    # Lichess blocks requests that do not say who they are, so we always send a
    # User-Agent (a name tag for our program).
    all_headers = {"User-Agent": USER_AGENT}
    if headers:
        all_headers.update(headers)

    # try / except: "try this, and if it fails in this way, do that instead".
    try:
        response = requests.get(url, headers=all_headers, timeout=config.API_TIMEOUT_SECONDS)
    except requests.RequestException:
        # No internet, the website is down, or it took longer than the timeout.
        raise ApiUnavailableError("Could not reach " + url)

    if response.status_code == 404:
        raise PlayerNotFoundError("Player not found")
    if response.status_code != 200:
        # 429 = we asked too many times; 5xx = the website itself is broken.
        raise ApiUnavailableError("The website answered with HTTP " + str(response.status_code))
    return response


def get_json(url):
    """Download a URL that sends ONE JSON answer. Returns a dictionary or a list."""
    response = get_response(url)
    try:
        return response.json()
    except ValueError:
        raise ApiUnavailableError("The website sent a reply we could not read")


def get_json_lines(url):
    """Download a URL that sends ONE JSON object PER LINE ("ndjson"). Returns a list.

    Lichess sends games this way: one line per game.
    """
    response = get_response(url, {"Accept": "application/x-ndjson"})

    items = []
    for line in response.text.splitlines():
        if line.strip() == "":
            continue  # skip empty lines
        try:
            items.append(json.loads(line))
        except ValueError:
            raise ApiUnavailableError("The website sent a line we could not read")
    return items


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


def ms_to_text(milliseconds):
    """Turn a Lichess time (milliseconds since 1970) into text like '2023-11-14T22:13:20+00:00'."""
    moment = datetime.fromtimestamp(milliseconds / 1000, tz=timezone.utc)
    return moment.isoformat()


def get_player_name(side):
    """Return the player's name from one side ("white" or "black") of a Lichess game.

    Computer opponents and anonymous players have no "user" part, so we call them "Anonymous".
    """
    if "user" in side:
        return side["user"]["name"]
    return "Anonymous"


def get_my_colour(game, username):
    """Return "white" or "black": the colour that `username` played in this game."""
    white_name = get_player_name(game["players"]["white"])
    if white_name.lower() == username.lower():
        return "white"
    return "black"


def lichess_result(game, username):
    """Return "win", "loss" or "draw" from the point of view of `username`.

    Lichess only says which COLOUR won (and says nothing at all for a draw),
    so we first work out which colour our player had.
    """
    if "winner" not in game:
        return "draw"

    if game["winner"] == get_my_colour(game, username):
        return "win"
    return "loss"


def convert_lichess_game(game, username):
    """Turn one Lichess game into a match dictionary (see docs/DATA_SHAPES.md)."""
    players = game["players"]
    my_side = players[get_my_colour(game, username)]
    return {
        "game_id": game["id"],
        "white": get_player_name(players["white"]),
        "black": get_player_name(players["black"]),
        "result": lichess_result(game, username),
        "time_class": game["speed"],
        "played_at": ms_to_text(game["createdAt"]),
        "pgn": game.get("pgn"),
        "eco_code": game.get("opening", {}).get("eco"),
        # Our player's rating in this game (the trends page, US-04, draws these).
        "player_rating": my_side.get("rating"),
    }


def fetch_lichess_games(username):
    """Download a player's most recent finished, rated games from Lichess.

    Returns a list of match dictionaries, newest first (Lichess sends them that way).
    """
    url = (
        LICHESS_API + "/games/user/" + username
        + "?max=" + str(config.RECENT_GAMES_LIMIT)
        + "&rated=true&perfType=bullet,blitz,rapid&pgnInJson=true&opening=true"
    )
    games = get_json_lines(url)

    matches = []
    for game in games:
        if game["status"] not in UNFINISHED_STATUSES:
            matches.append(convert_lichess_game(game, username))
    return matches


def get_chesscom_rating(stats, time_control):
    """Return the current rating for one time control ("bullet", "blitz", "rapid").

    Chess.com calls them "chess_bullet", "chess_blitz", "chess_rapid".
    Returns None if the player has never played that time control.
    """
    key = "chess_" + time_control
    if key in stats:
        return stats[key]["last"]["rating"]
    return None


def add_up_records(stats):
    """Add the wins, losses and draws of bullet, blitz and rapid together.

    Returns a dictionary like {"win": 260, "loss": 200, "draw": 40}.
    """
    totals = {"win": 0, "loss": 0, "draw": 0}
    for time_control in TIME_CONTROLS:
        # .get(name, {}) means: use an empty dictionary if that time control is missing.
        record = stats.get("chess_" + time_control, {}).get("record", {})
        for result in totals:
            totals[result] += record.get(result, 0)
    return totals


def fetch_chesscom_profile(username):
    """Download a Chess.com player's profile.

    Returns a profile dictionary (see docs/DATA_SHAPES.md), the same shape as
    fetch_lichess_profile gives:
        {"username": "alice", "platform": "chesscom", "bullet_elo": 1700,
         "blitz_elo": 1850, "rapid_elo": None, "wins": 260, "losses": 200, "draws": 40}
    """
    stats = get_json(CHESSCOM_API + "/player/" + username + "/stats")
    totals = add_up_records(stats)

    return {
        "username": username,
        "platform": "chesscom",
        "bullet_elo": get_chesscom_rating(stats, "bullet"),
        "blitz_elo": get_chesscom_rating(stats, "blitz"),
        "rapid_elo": get_chesscom_rating(stats, "rapid"),
        "wins": totals["win"],
        "losses": totals["loss"],
        "draws": totals["draw"],
    }


def get_pgn_header(pgn, name):
    """Return one header from a PGN text, e.g. get_pgn_header(pgn, "ECO") -> "B20".

    A PGN starts with lines like  [ECO "B20"].  Returns None if the header is missing.
    """
    if pgn is None:
        return None
    for line in pgn.splitlines():
        if line.startswith("[" + name + ' "'):
            return line.split('"')[1]
    return None


def get_chesscom_side(game, username):
    """Return our player's half of a Chess.com game: game["white"] or game["black"]."""
    if game["white"]["username"].lower() == username.lower():
        return game["white"]
    return game["black"]


def chesscom_result(side):
    """Return "win", "loss" or "draw" for one side of a Chess.com game.

    Chess.com gives every side its own result word, e.g. "win", "resigned", "agreed".
    """
    if side["result"] == "win":
        return "win"
    if side["result"] in CHESSCOM_DRAW_RESULTS:
        return "draw"
    return "loss"


def convert_chesscom_game(game, username):
    """Turn one Chess.com game into a match dictionary (see docs/DATA_SHAPES.md)."""
    my_side = get_chesscom_side(game, username)
    return {
        # The game's web address ends with its number: .../game/live/123456 -> "123456"
        "game_id": game["url"].split("/")[-1],
        "white": game["white"]["username"],
        "black": game["black"]["username"],
        "result": chesscom_result(my_side),
        "time_class": game["time_class"],
        # Chess.com times are in seconds; ms_to_text wants milliseconds.
        "played_at": ms_to_text(game["end_time"] * 1000),
        "pgn": game.get("pgn"),
        "eco_code": get_pgn_header(game.get("pgn"), "ECO"),
        "player_rating": my_side.get("rating"),
    }


def is_standard_rated_game(game):
    """True for rated games of normal chess in bullet, blitz or rapid (what Trax shows)."""
    return (
        game.get("rules") == "chess"
        and game.get("rated") is True
        and game.get("time_class") in TIME_CONTROLS
    )


def fetch_chesscom_month(archive_url, username):
    """Download one month of a player's games. Returns match dictionaries, newest first."""
    games = get_json(archive_url)["games"]
    matches = []
    for game in reversed(games):  # Chess.com lists the OLDEST game of the month first
        if is_standard_rated_game(game):
            matches.append(convert_chesscom_game(game, username))
    return matches


def fetch_chesscom_games(username):
    """Download a player's most recent finished, rated games from Chess.com.

    Chess.com stores games per month, so we start with the newest month and go
    back one month at a time until we have enough games.
    Returns a list of match dictionaries, newest first.
    """
    archives = get_json(CHESSCOM_API + "/player/" + username + "/games/archives")["archives"]

    matches = []
    for archive_url in reversed(archives):  # the list is oldest month first
        if len(matches) >= config.RECENT_GAMES_LIMIT:
            break
        time.sleep(config.SECONDS_BETWEEN_API_REQUESTS)  # NFR-06: be polite to Chess.com
        matches += fetch_chesscom_month(archive_url, username)

    return matches[:config.RECENT_GAMES_LIMIT]


def fetch_stats(username, platform):
    """Download a player's profile and recent games.

    Returns ONE dictionary shaped like this (see docs/DATA_SHAPES.md):
        {"profile": {...profile dict...}, "matches": [ {...match dict...}, ... ]}

    Raise PlayerNotFoundError if the player does not exist.
    Raise ApiUnavailableError on timeout / rate limit / network error.
    """

    if platform not in config.SUPPORTED_PLATFORMS:
        raise ValueError("Unsupported platform: " + str(platform))

    if platform == "lichess":
        profile = fetch_lichess_profile(username)
        time.sleep(config.SECONDS_BETWEEN_API_REQUESTS)  # be polite to the website
        matches = fetch_lichess_games(username)
    else:
        profile = fetch_chesscom_profile(username)
        time.sleep(config.SECONDS_BETWEEN_API_REQUESTS)
        matches = fetch_chesscom_games(username)

    return {"profile": profile, "matches": matches}
