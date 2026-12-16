# Trax: Chess Analytics & Performance Tracker

CSE301 Team Project, Part B.

Trax lets a player search any Chess.com or Lichess username, see their Elo ratings and
recent games, run Stockfish analysis on a game (accuracy and blunders), compare two
players, and view rating trends. If a chess website is down or rate-limiting, Trax shows
the last saved copy instead.

## Install

You need Python 3.10 or newer.

```
python -m venv venv
venv\Scripts\activate          (Windows)      source venv/bin/activate   (Mac / Linux)
pip install -r requirements.txt
```

## Run

```
python run.py
```

Then open http://127.0.0.1:8000 in your browser.

## Test

```
pytest              # run all tests
flake8 app tests    # check code style (prints nothing when everything is fine)
```

## Project layout (mirrors the Part A architecture: MVC + Service Layer)

```
app/
  controllers/   web pages (TrackerController, AnalysisController, AuthController)
  services/      ChessApiClient (Chess.com / Lichess), StockfishEngine
  models/        database code: PlayerProfile, MatchRecord, SyncJob, GameAnalysis, UserAccount
  views/         HTML templates (Jinja2)
  config.py      all fixed numbers and settings, with names
  database.py    opens the SQLite database and creates the tables
tests/           automated tests (pytest)
docs/            data shapes, changes from Part A, AI-use log, meeting log
```

**Team: read `docs/TEAM_PLAN.md` first** (who does what, in which order, by when).

Then read `docs/DATA_SHAPES.md` (the format of the data we pass around) and
`CODING_STANDARD.md`.

## Who owns what

| Member | Module | Stories |
|---|---|---|
| Mustafa M. | `services/chess_api_client.py`, search + sync page | US-01, US-07 |
| Mustafa H. | `models/match_record.py`, `models/sync_job.py` (example: `models/player_profile.py`) | US-01 |
| Nahel | `models/user_account.py`, `controllers/auth_controller.py` | US-08, US-06 |
| Mohammed Ali | `services/stockfish_engine.py`, `models/game_analysis.py`, `controllers/analysis_controller.py` | US-02 |
| Hassan | `controllers/compare_controller.py`, compare and trends templates in `views/` | US-03, US-04 |

## How to finish your part

1. `git pull`, then make your own branch: `git checkout -b feature/<name>`.
2. Open your file. Every function you must write currently says
   `raise NotImplementedError("TODO ...")`. Read the HINT under it.
3. Replace the `raise` line with your code. Run `pytest` often.
4. Write your own tests in `tests/` (at least 5), run `flake8 app tests`.
5. Commit, push the branch, open a Pull Request, ask a teammate to review it.

## Status

| Story | Priority | Status |
|---|---|---|
| US-01 Search and sync a player | Must | Not started |
| US-02 Analyse a game with Stockfish | Must | Not started |
| US-03 Compare two players | Must | Not started |
| US-04 Rating trends | Must | Not started |
| US-06 Link handles | Must | Not started |
| US-07 Cached profile when API fails | Must | Not started |
| US-08 Register and log in | Must | Not started |
