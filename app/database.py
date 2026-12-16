"""The SQLite database: opening a connection and creating the tables.

OWNER: Mustafa H. (data layer).

SQLite is a database stored in ONE ordinary file (trax.db). Python has it
built in (the `sqlite3` module), so there is nothing extra to install.

How every model file uses this file:
    conn = get_connection()          # open the database
    conn.execute("SQL here", (values,))   # run one SQL command
    conn.commit()                    # make changes permanent (only for INSERT/UPDATE)
    conn.close()                     # always close when finished
"""

import sqlite3
from datetime import datetime, timezone

from app import config


def get_connection():
    """Open the database file. Rows come back like dictionaries (row["username"])."""
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def now_text():
    """Current time (UTC) as text, e.g. '2026-12-16T10:30:00+00:00'. Used for timestamps."""
    return datetime.now(timezone.utc).isoformat()


def create_tables():
    """Create every table if it does not exist yet. Safe to call many times."""
    conn = get_connection()

    # WAL mode lets several readers and one writer work together (risk R-07).
    conn.execute("PRAGMA journal_mode=WAL")

    # UserAccount (US-08). Passwords are stored hashed, never as plain text (NFR-03).
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    # Linked chess handles of a user (US-06).
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS linked_handles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            platform TEXT NOT NULL,
            username TEXT NOT NULL,
            UNIQUE (user_id, platform, username)
        )
        """
    )

    # PlayerProfile (US-01, US-07): one row per player per platform.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            platform TEXT NOT NULL,
            bullet_elo INTEGER,
            blitz_elo INTEGER,
            rapid_elo INTEGER,
            wins INTEGER NOT NULL DEFAULT 0,
            losses INTEGER NOT NULL DEFAULT 0,
            draws INTEGER NOT NULL DEFAULT 0,
            last_synced_at TEXT,
            UNIQUE (username, platform)
        )
        """
    )

    # MatchRecord (US-01): one row per game. `result` is from the player's side.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            platform TEXT NOT NULL,
            game_id TEXT NOT NULL,
            white TEXT,
            black TEXT,
            result TEXT NOT NULL,
            time_class TEXT,
            played_at TEXT,
            pgn TEXT,
            eco_code TEXT,
            player_rating INTEGER,
            UNIQUE (platform, game_id, username)
        )
        """
    )

    # GameAnalysis (US-02): Stockfish result for one match.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS game_analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id INTEGER NOT NULL UNIQUE,
            accuracy_pct REAL,
            blunders INTEGER,
            analysed_at TEXT
        )
        """
    )

    # SyncJob (US-01, US-10): status is one of the six states in the Part A state machine.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS sync_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            platform TEXT NOT NULL,
            status TEXT NOT NULL,
            error_message TEXT,
            started_at TEXT,
            updated_at TEXT
        )
        """
    )

    conn.commit()
    conn.close()
