"""Scoring and review tools for probability forecasts.

These work for any contest that grades yes/no forecasts with a Brier score,
and for checking your own calibration when nobody is grading you.
"""
from collections import defaultdict


def brier(p, outcome):
    """Brier score of one forecast. p is 0-1 (or 0-100, detected), outcome is 0 or 1."""
    if p > 1:
        p = p / 100
    return (p - outcome) ** 2


def mean_brier(forecasts):
    """Average Brier score of (p, outcome) pairs."""
    forecasts = list(forecasts)
    return sum(brier(p, o) for p, o in forecasts) / len(forecasts)


def relative_brier_points(own_brier, crowd_brier, scale=100):
    """Points for beating a crowd: (crowd Brier - own Brier) * scale.
    Positive means you beat the crowd."""
    return (crowd_brier - own_brier) * scale


def crowd_brier_from_points(own_brier, points, scale=100):
    """Recover the crowd's Brier score on a question from your own Brier score
    and the relative points you were awarded. With it, any other forecast you
    could have made on that question can be scored exactly against the crowd."""
    return own_brier + points / scale


def rescore(alt_p, outcome, crowd_brier, scale=100):
    """Relative points an alternative forecast alt_p would have earned."""
    return relative_brier_points(brier(alt_p, outcome), crowd_brier, scale)


def calibration_table(forecasts, edges=(0, 20, 35, 45, 55, 65, 80, 101)):
    """Group (p, outcome) pairs into buckets of forecast percent and return
    rows of (bucket label, count, mean forecast %, observed yes %)."""
    buckets = defaultdict(list)
    for p, o in forecasts:
        pp = p * 100 if p <= 1 else p
        for lo, hi in zip(edges, edges[1:]):
            if lo <= pp < hi:
                buckets[(lo, hi)].append((pp, o))
                break
    rows = []
    for lo, hi in zip(edges, edges[1:]):
        b = buckets.get((lo, hi))
        if not b:
            continue
        n = len(b)
        rows.append((f"{lo}-{min(hi, 100) - 1}", n,
                     round(sum(p for p, _ in b) / n, 1),
                     round(100 * sum(o for _, o in b) / n, 1)))
    return rows


def walk_forward(games, fit, predict, min_train=20):
    """Score a method honestly: for each game after the first min_train, fit on
    the earlier games only and predict this one.

    games    list in time order
    fit      fit(train_games) -> params
    predict  predict(params, game) -> probability (0-1)
    Returns a list of (game, probability) pairs for the scored games.
    """
    out = []
    for i in range(min_train, len(games)):
        params = fit(games[:i])
        out.append((games[i], predict(params, games[i])))
    return out
