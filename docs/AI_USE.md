# AI-use log

The Part B brief requires us to state which AI tools we used and for what, and every
member must be able to explain every line of their own code. **Add a row each time AI helps.**
This log feeds the AI-use note at the end of the report's References.

| Date | Tool | What it helped with | Which files | Who reviewed and understood it |
|---|---|---|---|---|
| 2026-12-16 | Claude | Wrote the project skeleton (folders, config, database schema, one finished example model, stubs with hints, test examples, docs and templates) | whole repository, commit 1 | whole team |

| 2026-12-16 | Claude | Wrote get_json, get_rating and fetch_lichess_profile with their tests; | Mustafa M. | fixed pytest.ini | app/services/chess_api_client.py, tests/test_chess_api_client.py, pytest.ini 

| 2026-12-16 | Claude | Drafted the get_response helper, get_json and fetch_lichess_profile; Mustafa M. Drafted get_rating ran them against the real Lichess API, verified, and wrote the commit | app/services/chess_api_client.py, tests/test_chess_api_client.py | Mustafa M. |
| 2026-12-16 | Claude | Drafted ndjson reading, game conversion, and fetch_lichess_games; found the User-Agent fix after the real API returned 404; Mustafa M.  win/loss/draw logic ; tested it on a real player and explained each function to Claude | app/services/chess_api_client.py, tests/test_chess_api_client.py | Mustafa M. |
| 2026-12-16 | Claude | Wrote save_matches, find_matches, create_job, find_job and update_status with their tests, and explained each function in plain words | app/models/match_record.py, app/models/sync_job.py, tests/test_match_record.py, tests/test_sync_job.py | Mustafa H. |
