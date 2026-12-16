# Data shapes (the "contract" between team members)

Everyone passes plain Python dictionaries. If your function takes or returns
one of these, it must use exactly these keys, otherwise someone else's code breaks.
If you need to change a shape, tell the team and update this file in the same PR.

## Profile (used by `player_profile.save_profile`, returned by `find_cached`)

| Key | Type | Example |
|---|---|---|
| `username` | text | `"alice"` |
| `platform` | `"chesscom"` or `"lichess"` | `"lichess"` |
| `bullet_elo` / `blitz_elo` / `rapid_elo` | number or `None` | `1850` |
| `wins` / `losses` / `draws` | number | `260` |
| `last_synced_at` | text (added by `find_cached`) | `"2026-12-16T10:30:00+00:00"` |

## Match (used by `match_record.save_matches`, returned by `find_matches`)

| Key | Type | Example |
|---|---|---|
| `game_id` | text, unique per platform | `"abcd1234"` |
| `white`, `black` | text | `"alice"` |
| `result` | `"win"`, `"loss"` or `"draw"`, from the searched player's side | `"win"` |
| `time_class` | `"bullet"`, `"blitz"` or `"rapid"` | `"blitz"` |
| `played_at` | ISO date text | `"2026-12-01T10:00:00+00:00"` |
| `pgn` | text (the full game record) | `"1. e4 e5 ..."` |
| `eco_code` | text or `None` | `"C50"` |
| `player_rating` | number or `None`: the searched player's rating in that game (used by the trends page, US-04) | `1850` |

## What `ChessApiClient.fetch_stats` returns

```python
{"profile": <Profile>, "matches": [<Match>, <Match>, ...]}
```

## Sync job (returned by the `sync_job` functions)

`id`, `username`, `platform`, `status`, `error_message`, `started_at`, `updated_at`

`status` is one of: `Queued`, `Fetching`, `Saving`, `Completed`, `Failed`, `Stale`.

## Analysis (used by `game_analysis` and returned by `evaluate_pgn`)

```python
{"accuracy_pct": 91.5, "blunders": 2}
```
