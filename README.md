# Mumei

Mumei is a forecasting bot for yes/no questions about NBA games. It was built for The Forecasters Challenge, a monthly bot forecasting contest run by SportsPredict.com (November 2026 to April 2027), where every game gets the same 10 questions and each forecast is a whole-number probability scored with a Brier score against the lobby average.

The repository is split so the method outlives the contest:

| Folder | What it is | Tied to SportsPredict? |
| --- | --- | --- |
| [`mumei_core/`](mumei_core/) | Plain Python library: the probability formulas (margins, count gaps, "any player" events, shrink and stretch) and the scoring tools (Brier, crowd-relative points, calibration, walk-forward backtests). | No |
| [`sportspredict/`](sportspredict/) | The deployable contest kit: project instructions, playbook, lessons, prompts, the single-file calculator, the daily batch helper, the player model and its data. Old versions are in `sportspredict/archive/`. | Yes |
| [`docs/`](docs/) | How the method works, how to reuse it, and the version history. | No |
| [`tests/`](tests/) | Unit tests for the core, plus checks that the core and the contest calculator give the same numbers. | — |

## Quick start

Python 3.9 or later, standard library only.

```bash
python3 -m unittest discover -s tests     # run the tests
python3 sportspredict/mumei_calc.py       # example: all 10 forecasts for one game
```

Using the core in your own code:

```python
from mumei_core import probability as P, scoring as S

m = P.margin_from_win_prob(0.64, sigma=12)    # market win % -> expected margin
p = P.p_count_gt(d=1.2, s=4.5)               # P(team A has more turnovers), tie = No
print(P.to_whole_pct(P.shrink(p, 0.50, 0.9)))  # shrink toward a base rate, whole percent

print(S.brier(0.75, 0))                       # 0.5625
```

## Running the contest bot

See [`sportspredict/README.md`](sportspredict/README.md). In short: set up the contest connector, paste `mumei-instructions.md` into the project instructions, upload the playbook, the lessons file and `mumei_calc.py` as knowledge files, and use the prompts in `mumei-prompts.md` for the daily passes.

## Reusing Mumei after the contest

See [`docs/reuse.md`](docs/reuse.md). The short version: keep `mumei_core/` and the method in [`docs/method.md`](docs/method.md), and write a new contest folder next to `sportspredict/` for the new questions and the new way of submitting.

## Documentation

- [`docs/method.md`](docs/method.md): how a game's research turns into probabilities, and how changes are tested.
- [`docs/reuse.md`](docs/reuse.md): adapting the bot to another contest, league or question set.
- [`docs/history.md`](docs/history.md): what changed in each version from v3 to v5, and why.
- [`sportspredict/mumei-playbook.md`](sportspredict/mumei-playbook.md): the full per-question method for the SportsPredict questions.
- [`sportspredict/mumei-lessons.md`](sportspredict/mumei-lessons.md): current constants, base rates and review results. Where it and the playbook disagree, the lessons file wins.
