# Coding Standard

Trax follows **PEP 8**, the official Python style guide
(https://peps.python.org/pep-0008/). Check your code before every commit:

```
flake8 app tests
```

If flake8 prints nothing, the style is fine.

## The rules we actually use

| Rule | Example |
|---|---|
| Names for functions and variables use `snake_case` | `find_cached`, `new_count` |
| Names for classes use `CamelCase` | `PlayerNotFoundError` |
| Constants use `UPPER_CASE` and live in `app/config.py` | `STOCKFISH_DEPTH` |
| Names say what the thing is | `new_count`, not `n` or `x` |
| One job per function (about 20 lines at most) | `save_matches` saves; it does not print or format |
| No "magic numbers": give the number a name in `config.py` | `API_TIMEOUT_SECONDS`, not a bare `5` |
| No copy-pasted code: if two places need the same thing, make a function | |
| Keep nesting shallow (no more than 2 levels of `if` / `for`) | return early instead |
| Every function has a docstring saying what it does and returns | `"""Return the profile or None."""` |
| Comments explain WHY, not what | `# usernames are stored in lowercase` |
| Lines are at most 100 characters | |
| Never build SQL by joining strings; use `?` placeholders | `execute("... WHERE id = ?", (id,))` |

## Layers (from the Part A architecture)

| Folder | Layer | May use |
|---|---|---|
| `app/controllers/` | Controller: web pages, checks input | models, services |
| `app/services/` | Service: talks to Chess.com, Lichess, Stockfish | config only |
| `app/models/` | Model: reads/writes the database | database, config |
| `app/views/` | View: HTML templates | nothing (just displays data) |

A **service never touches the database** and a **model never calls a website**.

## Git rules

* Never commit straight to `main`. Make a branch: `feature/<short-name>`
  (for example `feature/match-record`).
* Commit small and often. Message = what changed, in plain English:
  `Add save_matches to MatchRecord`, not `update` or `fix`.
* Every Pull Request is reviewed by one other member before it is merged.
* A PR that fixes a bug says `Fixes #12` in its description (12 = the issue number).
* Credit any code copied from a tutorial or Stack Overflow in a comment and in the report references.
