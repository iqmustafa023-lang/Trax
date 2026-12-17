"""Fixed settings and numbers for Trax.

Every "magic number" lives here with a name and a comment, so nobody has to
guess what a 14 or a 5 means when they read the code.
"""

import os

# --- Database ---------------------------------------------------------------
DB_PATH = "trax.db"

# --- Web server -------------------------------------------------------------
HOST = "127.0.0.1"
PORT = 8000

# --- External chess APIs ----------------------------------------------------
SUPPORTED_PLATFORMS = ["chesscom", "lichess"]
# NFR-02: give up on a slow chess API after 5 seconds.
API_TIMEOUT_SECONDS = 5
# NFR-06: at most 1 request per second to Chess.com / Lichess.
SECONDS_BETWEEN_API_REQUESTS = 1

# --- Stockfish --------------------------------------------------------------
# NFR-04: Stockfish looks 14 half-moves ahead, so one game finishes in ~15 s.
STOCKFISH_DEPTH = 14
# Where the Stockfish program is. In Codespaces: sudo apt-get install -y stockfish
STOCKFISH_PATH = "/usr/games/stockfish"

# --- Caching ----------------------------------------------------------------
# US-13: a saved profile older than 24 hours counts as "stale".
STALE_AFTER_HOURS = 24

# --- Display ----------------------------------------------------------------
# How many recent games the dashboard shows.
RECENT_GAMES_LIMIT = 20
# How many saved games the trends page may use.
TRENDS_MATCH_LIMIT = 100

# --- Login sessions (US-08) -------------------------------------------------
# The key that signs the login cookie. On a real server, set the environment
# variable TRAX_SECRET_KEY instead of using this development value.
SECRET_KEY = os.environ.get("TRAX_SECRET_KEY", "dev-only-secret-change-me")
