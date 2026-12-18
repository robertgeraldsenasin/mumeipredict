# SportsPredict kit (The Forecasters Challenge)

Everything here is specific to The Forecasters Challenge on SportsPredict.com: its 10 NBA questions, its connector tools (`list_events`, `list_matches`, `list_markets`, `submit_predictions_batch`, `update_prediction` and so on), its event and lobby ids, and its Manila-time schedule.

The files are kept flat because they are uploaded to the contest project one by one. `mumei_calc.py` is deliberately a single file with no imports outside the standard library, so it runs in a sandboxed code tool on its own. The same formulas live, cleaned up, in [`../mumei_core/`](../mumei_core/); [`../tests/test_core.py`](../tests/test_core.py) checks that the two agree.

## Files

| File | Use | Upload to the project? |
| --- | --- | --- |
| `mumei-instructions.md` | Project instructions: the order of tool calls and the hard rules. | Paste into the instructions |
| `mumei-playbook.md` | The method for each of the 10 questions, the research checklist and the consistency checks. | Yes |
| `mumei-lessons.md` | This round's settings, base rates, current constants and every review so far. Wins over the playbook. | Yes |
| `mumei_calc.py` | Turns one game's research into all 10 forecasts (`forecast_game`), with the team stat tables. | Yes |
| `mumei_players.py` + `players.csv` | Player model, used only for `injury_delta()` on Q8 and Q9 when a named player is ruled out. | Optional |
| `mumei_daily.py` | Batch helper for a full slate: reads saved `list_markets` and `list_predictions` output plus market odds and writes the new batches and the updates of 3 points or more. | No, run it in the code tool |
| `mumei-prompts.md` | The prompts for setup, base rates, main pass, revision pass, late check, weekly review and month rollover. | No, keep for yourself |
| `SETUP.md` | Step-by-step setup and the daily rhythm. | No |
| `archive/` | Earlier versions (v3, v4, v4.2, v4.3.1, v4.4), each dated. | No |

## The 10 questions

Every game gets the same questions (playbook section 5). "Named team" is the first team in the match name, which so far has always been the home team.

| Q | Question | Current method (v5) |
| --- | --- | --- |
| Q1 | Named team wins | Market win %, de-vigged |
| Q2 | 2+ double-doubles in the game | 52, open problem |
| Q3 | Named team's bench outscores the other bench | Bench table gap, shrink 0.9, stretch 1.15, caps 25–75 |
| Q4 | Named team commits more turnovers | Turnover table gap plus home adjustment, caps 25–75 |
| Q5 | Named team commits more team fouls | `logistic(0.30 − 0.10·m)` from the market margin, caps 22–78 |
| Q6 | Both teams lead at some point in the 4th | Margin table, scaled, shrunk toward the base rate |
| Q7 | Both teams score 25+ in the 1st quarter | Bivariate normal from the total and margin |
| Q8 | Any player scores 30+ | Total-tilted, 45–65 |
| Q9 | Any player makes 5+ threes | Flat 61 |
| Q10 | A player on the losing team scores 25+ | Flat 53 |

## Setting up and running

Follow [`SETUP.md`](SETUP.md), then the prompts in [`mumei-prompts.md`](mumei-prompts.md). After each weekly review, add the new rules to `mumei-lessons.md`, bump its version line, copy the replaced files into `archive/vX-YYYY-MM-DD/`, and re-upload what changed.

## Running `mumei_daily.py`

```bash
mkdir -p /tmp/an && cp mumei_calc.py /tmp/an/calcv4.py
python3 -I mumei_daily.py markets.json predictions.json odds.json 2026-12-18T12:00:00Z
```

`odds.json` maps each match name to `[away %, home %, total or null]`. The script writes `/tmp/an/new_daily.json` (one batch per match with no forecasts yet) and `/tmp/an/ups_daily.json` (updates of 3 points or more for matches within 36 hours), and skips any match within 25 minutes of tip-off. The lobby id inside it is this contest's public lobby.
