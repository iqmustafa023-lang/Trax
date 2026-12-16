# Glossary: words you need to explain our code

Short, plain definitions. If the module leader asks "what is X?", one of these sentences is enough.

## Python basics
| Word | Meaning |
|---|---|
| function | A named block of code that does one job. `def name(arguments):` |
| return | Hands a value back to whoever called the function. |
| dictionary (dict) | Data stored as key → value pairs: `{"username": "alice", "wins": 10}`. |
| list | Several values in order: `[game1, game2]`. |
| `None` | "No value". We use it when a player never played a time control. |
| exception / `raise` | Stopping a function with an error, e.g. `raise PlayerNotFoundError(...)`. |
| `try` / `except` | "Try this; if this error happens, do that instead." |
| import | Use code from another file or library. |
| constant / config | A fixed number with a name (in `config.py`) instead of a "magic number". |

## Web and APIs
| Word | Meaning |
|---|---|
| API | A website address that sends data for programs instead of pages for people. |
| request / response | We ask a URL (request); the website answers (response). |
| JSON | Text format for data that looks like Python dicts and lists. |
| ndjson | "Newline-delimited JSON": one JSON object per line. Lichess sends games this way. |
| HTTP status code | Number in every answer: 200 OK, 404 not found, 429 too many requests, 5xx server broken. |
| header | Extra information sent with a request, e.g. `User-Agent` or `Accept`. |
| User-Agent | Our program's name tag. Lichess blocks requests without a proper one. |
| timeout | How long we wait before giving up (5 s, NFR-02). |
| rate limit | The website only allows so many requests; we wait 1 s between them (NFR-06). |

## Our architecture (MVC + Service Layer)
| Word | Meaning |
|---|---|
| model | Code that reads/writes the database (`app/models/`). |
| service | Code that talks to outside programs or websites (`app/services/`). |
| controller | A web page's code: takes the request, calls models/services, picks a template. |
| view / template | The HTML file with `{{ placeholders }}` filled in by Jinja2 (`app/views/`). |
| FastAPI | The web framework. `@router.get("/search")` connects a URL to a function. |
| route / decorator | The `@router.get(...)` line above a function that says which URL runs it. |
| cache | A saved copy in our database, used when the website is down (US-07). |
| stale | A cached copy older than 24 hours. |

## Database
| Word | Meaning |
|---|---|
| SQLite | A database stored in one file (`trax.db`). Built into Python as `sqlite3`. |
| table / row / column | Like a spreadsheet: a table has rows (records) and columns (fields). |
| SQL | The language for databases: `SELECT` (read), `INSERT` (add), `UPDATE` (change), `DELETE`. |
| `?` placeholder | Where a value goes in SQL. Stops "SQL injection" (users typing SQL into our forms). |
| connection / commit | Open the database; `commit()` makes changes permanent. (Not the same as a Git commit.) |
| UNIQUE | The database refuses two rows with the same value, e.g. the same game twice. |
| hash (bcrypt) | Scrambling a password one way so we never store the real one (NFR-03). |

## Chess
| Word | Meaning |
|---|---|
| Elo / rating | A number for player strength. Different for bullet, blitz, rapid. |
| time class | Game speed: bullet (< 3 min), blitz (3-10 min), rapid (10+ min). |
| PGN | Text record of a whole game's moves. |
| ECO code | A code for the opening, e.g. `C50`. |
| Stockfish | A free chess engine program that scores positions. |
| depth | How many half-moves ahead Stockfish looks (we use 14, NFR-04). |
| blunder | A move that loses a lot (we count a big drop in Stockfish's score). |
| accuracy | How close a player's moves were to Stockfish's best moves, as a percentage. |

## Testing and tools
| Word | Meaning |
|---|---|
| unit test | A small automatic check of one function (`tests/`, run with `pytest`). |
| assert | "This must be true, otherwise the test fails." |
| fixture | Setup pytest runs before a test, e.g. `fresh_database` gives an empty database. |
| monkeypatch | Temporarily replaces something in a test, e.g. a fake website instead of the real one. |
| parametrised test | One test run with several inputs (`@pytest.mark.parametrize`). |
| black-box test | A test designed from the user story only, without looking at the code. |
| equivalence partition / boundary value | Groups of inputs that behave the same / the values at the edges of those groups. |
| flake8 / PEP 8 | A style checker / the Python style rules it checks. |

## Git
| Word | Meaning |
|---|---|
| repository | The project folder with its full history. |
| commit | A saved snapshot of your changes with a message. |
| branch | Your own copy of the code to work on without breaking `main`. |
| push / pull | Upload your commits to GitHub / download others' commits. |
| pull request (PR) | Asking for your branch to be merged into `main`, after a teammate reviews it. |
| merge conflict | Two people changed the same lines; Git asks a human to choose. |
| Issue | A recorded bug or task on GitHub. `Fixes #n` in a PR closes it. |
