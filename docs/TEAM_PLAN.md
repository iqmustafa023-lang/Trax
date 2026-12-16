# Team plan: finishing Part B

**Deadline: Thursday 17 December, 23:59 (Baghdad time).** Report, slides and code.
Only the last commit before the deadline is marked. We aim to submit by **23:00**.

This file is the plan. If a file's `OWNER:` line and this table disagree, **this table wins**.

---

## 1. Who owns what

| Member | Your files | Stories | Your black-box story |
|---|---|---|---|
| **Mustafa M.** | `services/chess_api_client.py`, `controllers/tracker_controller.py` (search page), `views/search.html` | US-01, US-07 | US-01 |
| **Mustafa H.** | `models/match_record.py`, `models/sync_job.py`, their tests | US-01 (match history) | US-07 |
| **Nahel** | `models/user_account.py`, `controllers/auth_controller.py`, `views/register.html`, `login.html`, `handles.html` | US-08, US-06 | US-08 |
| **Mohammed Ali** | `services/stockfish_engine.py`, `models/game_analysis.py`, `controllers/analysis_controller.py`, `views/analysis.html` | US-02 | US-02 |
| **Hassan** | `controllers/compare_controller.py`, `views/compare.html`, `views/trends.html` | US-03, US-04 | US-03 |

**Edit only your own files.** Shared files (`main.py`, `config.py`, `database.py`,
`requirements.txt`, `docs/DATA_SHAPES.md`, `views/base.html`, `views/home.html`) are
changed only by Mustafa M., after telling the group.

Should/Could stories (US-05, US-09 to US-15) are **dropped**. Do not build them.

---

## 2. Order (who waits for whom)

Everybody starts **now**. Nobody waits to *start*. You can test with fake data.

```
Mustafa H. (match_record) ──► Hassan's trends page, Mohammed Ali's analyse page, search page
Mustafa M. (fetch_stats)  ──► search page
Nahel                     ──► nobody needs her (fully independent)
```

**Mustafa H.'s `match_record.py` is the most urgent file in the project.** Finish it first.

---

## 3. Timeline (Baghdad time)

| By | What must be done |
|---|---|
| **Wed 23:30** | Everyone: repo pulled, app runs, own branch made. PR #1 and PR #2 reviewed and merged. |
| **Thu 11:00** | **Models + unit tests done** and PR'd: `match_record`, `sync_job`, `user_account`, `game_analysis`, `stockfish_engine`, `fetch_stats`, Hassan's two helpers. |
| **Thu 16:00** | **Pages done** and PR'd: search, compare, trends, register/login/handles, analyse. |
| **Thu 17:00** | **Code freeze.** Only bug fixes after this. Everyone runs every Must story in the app. |
| **Thu 19:00** | Black-box tests run, results filled in, defects logged as Issues. Full `pytest` screenshot. |
| **Thu 22:00** | Report sections and slides finished (section 8). |
| **Thu 23:00** | Report PDF + slides uploaded to Moodle. Last check that `main` runs. |

If you are stuck for more than **30 minutes**, post in the group with a screenshot. Do not sit on it.

---

## 4. Your checklist

### Mustafa M.
- [ ] `fetch_chesscom_profile`, `fetch_chesscom_games`, `fetch_stats` + tests
- [ ] Add `player_rating` to every match from both platforms (see `DATA_SHAPES.md`)
- [ ] `/search` page: cache → API → save → show; stale banner if the API fails (US-07)
- [ ] Log the Lichess 404 (missing User-Agent) as a GitHub Issue, closed by PR #2
- [ ] Report section 4 (Git workflow)

### Mustafa H.
- [ ] `save_matches`, `find_matches` (follow the HINT; copy `player_profile.py`)
- [ ] Delete the `pytestmark` skip line, write the 4 TODO tests in `tests/test_match_record.py`
- [ ] Then the same for `sync_job.py` and `tests/test_sync_job.py`
- [ ] Report section 3 (Template A status table, Template B SOLID, class diagram, changes table)

### Nahel
- [ ] `user_account.py`: all 6 functions. Passwords **hashed with bcrypt**, never printed
- [ ] `auth_controller.py`: `/register`, `/login`, `/handles` pages + their templates
- [ ] 5 unit tests in `tests/test_user_account.py` (wrong password, duplicate email, link/unlink)
- [ ] Report section 5 (black-box table Template C, defects Template D, results summary), collecting everyone's cases

### Mohammed Ali
- [ ] Codespace: `sudo apt-get install -y stockfish` (path is in `config.STOCKFISH_PATH`)
- [ ] `evaluate_pgn` with python-chess (`chess.engine.SimpleEngine.popen_uci`), depth from config
- [ ] `save_analysis`, `find_analysis`
- [ ] `/analyze/{match_id}` page: saved analysis → otherwise Stockfish → save → show
- [ ] 5 unit tests (`find_analysis` returns None, save then find, bad PGN raises ValueError, ...)
- [ ] Report sections 7 (reflection) and 8 (contribution statement), and the slides

### Hassan
- [ ] `build_comparison` and `rating_points` (the HINT is in `compare_controller.py`) + 5 tests
- [ ] `/compare` page + `compare.html`
- [ ] `/trends` page + `trends.html`
- [ ] Report sections 1 (cover: all 5 names, IDs, roles), 2 (summary), 9 (references + AI-use note), 10 (appendices: meeting log, board screenshot)

---

## 5. Git: exactly what to type

**Start (once):**
```
git checkout main
git pull
pip install -r requirements.txt
rm -f trax.db               # the database layout changed; it is rebuilt on start
git checkout -b feature/<what-you-are-doing>
```

**Save your work (often, small commits):**
```
pytest
flake8 app tests
git add .
git commit -m "Add save_matches and its tests"
git push -u origin feature/<what-you-are-doing>
```
Then on GitHub: **Compare & pull request** → base `main` → ask your reviewer.

**Before your second branch:** `git checkout main`, `git pull`, then `git checkout -b ...` again.

**Never** commit to `main` directly. **Never** merge your own PR. **Never** commit passwords or tokens.

---

## 6. Rules the brief marks (every member)

| Rule | How we meet it |
|---|---|
| ≥ 2 merged PRs each | Split your work: PR 1 = model/functions + tests, PR 2 = page + template |
| ≥ 2 reviews each | Reviewer table below. Leave **one real comment** (question, suggestion or problem), not just "LGTM" |
| ≥ 5 unit tests each | Include one parametrised test (`@pytest.mark.parametrize`) and one error test (`pytest.raises`) |
| ≥ 1 test on a teammate's module | Test-partner table below, added in its own small PR |
| Black-box tests for 1 story each (≥ 10 total) | 2-3 cases each for your story in section 1: valid input, empty input, boundary, doing it twice. Give them to Nahel |
| Defects | Every bug you find = a GitHub Issue. The PR that fixes it says `Fixes #n` |
| Explain your code | You will be asked to open your file and explain it. Read `docs/GLOSSARY.md` |

**Reviewers** (you review these people's PRs):

| Reviewer | Reviews PRs by |
|---|---|
| Mustafa M. | Mustafa H., Hassan |
| Mustafa H. | Mustafa M., Nahel |
| Nahel | Mohammed Ali, Mustafa M. |
| Mohammed Ali | Hassan, Nahel |
| Hassan | Mustafa H., Mohammed Ali |

**Test partners** (you add one test to this person's module):

| You | Add a test for |
|---|---|
| Mustafa M. | Mustafa H. (`match_record`) |
| Mustafa H. | Mustafa M. (`chess_api_client`) |
| Nahel | Mohammed Ali (`game_analysis`) |
| Mohammed Ali | Nahel (`user_account`) |
| Hassan | Mustafa H. (`sync_job`) |

---

## 7. The contract (do not break it)

- Function names and arguments stay **exactly** as they are in the stub files.
- Dictionaries use **exactly** the keys in `docs/DATA_SHAPES.md`.
- Models talk to the database. Services talk to websites. Controllers join them. Nothing else.
- Keep it simple: plain functions, `if`/`for`, `sqlite3`. No classes you can't explain, no async, no ORM.

---

## 8. Report sections

| Section (brief structure) | Owner |
|---|---|
| 1 Cover, 2 Executive summary | Hassan |
| 3 Implementation and OO design (Templates A, B, class diagram, changes from Part A) | Mustafa H. |
| 4 Collaborative development (workflow, 2 example PRs, GitHub Insights, conflicts) | Mustafa M. |
| 5 Testing (Templates C, D, test-run screenshot, results summary) | Nahel |
| 6 Evolution (optional) | **Skipped** |
| 7 Reflection, 8 Contribution statement (signed by all) | Mohammed Ali |
| 9 References + AI-use note, 10 Appendices | Hassan |
| Slides | Mohammed Ali (everyone sends 1 slide on their part) |

Report sections go in our shared Google Doc. Code goes in GitHub.

---

## 9. If you use AI (Claude, ChatGPT, ...)

It is allowed **if you declare it and can explain every line**. To keep everyone's code matching:

1. Give the AI **these files**: your stub file, `docs/DATA_SHAPES.md`, `CODING_STANDARD.md`,
   `app/models/player_profile.py` (the finished example), and this plan.
2. Paste this first:
   > "This is a university project. Fill in ONLY the TODO functions in the file I give you.
   > Keep every function name, argument and dictionary key exactly as they are. Use only
   > simple Python (functions, if, for, sqlite3); no classes, async or ORM. Follow the
   > HINT in each docstring. Then explain each function to me in plain words."
3. Run `pytest`. Read every line until you can explain it.
4. Add a row to `docs/AI_USE.md` (date, tool, what it helped with, files, your name).
