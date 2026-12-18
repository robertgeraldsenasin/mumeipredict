"""Probability building blocks for yes/no sports forecasts.

Nothing in this module knows about a particular contest, league or question
wording. Every function takes plain numbers and returns plain numbers, so the
same pieces can price "home team wins", "team A commits more fouls than team B"
or "some player scores 30+" in any sport where those ideas make sense.

The SportsPredict calculator (sportspredict/mumei_calc.py) uses the same
formulas; tests/test_core.py checks that the two agree.
"""
import math
from statistics import NormalDist

_N = NormalDist()


# ---------------------------------------------------------------------------
# Normal distribution helpers
# ---------------------------------------------------------------------------

def phi(z):
    """Standard normal CDF."""
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def phi_inv(p):
    """Inverse standard normal CDF."""
    return _N.inv_cdf(p)


def win_prob_from_margin(m, sigma):
    """P(final margin > 0) when the margin is Normal(m, sigma)."""
    return phi(m / sigma)


def margin_from_win_prob(p, sigma):
    """Expected margin implied by a win probability (inverse of the above).

    Handy for turning a de-vigged moneyline into a point margin when no
    spread is posted.
    """
    return sigma * phi_inv(p)


def devig_two_way(p_a, p_b):
    """Normalise two implied probabilities (which include a bookmaker margin)
    so they sum to 1. Returns (p_a, p_b)."""
    s = p_a + p_b
    return p_a / s, p_b / s


# ---------------------------------------------------------------------------
# Counts and events
# ---------------------------------------------------------------------------

def p_count_gt(d, s):
    """P(count A > count B) for whole-number counts whose expected gap A - B
    is d with spread s. A tie resolves No, so "more" means a gap of at least 1,
    which is a threshold of 0.5 under the normal approximation."""
    return 1 - phi((0.5 - d) / s)


def p_at_least(mu, sd, threshold):
    """P(X >= threshold) for a whole-number stat approximated by Normal(mu, sd),
    with a continuity correction."""
    return 1 - phi((threshold - 0.5 - mu) / sd)


def poisson_at_least(lam, k):
    """P(X >= k) for X ~ Poisson(lam)."""
    return 1 - sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k))


def p_any(ps):
    """P(at least one of several independent events happens)."""
    out = 1.0
    for p in ps:
        out *= (1 - p)
    return 1 - out


def p_at_least_two(ps):
    """P(two or more of several independent events happen), Poisson-binomial."""
    none = 1.0
    for p in ps:
        none *= (1 - p)
    one = 0.0
    for i, p in enumerate(ps):
        prod = p
        for j, q in enumerate(ps):
            if j != i:
                prod *= (1 - q)
        one += prod
    return 1 - none - one


def player_p(hit_rate, play_prob=1.0, dnp_resolves_no=True):
    """Blend a player's hit rate with the chance that the player plays.
    If a did-not-play resolves the question No, the two multiply."""
    return hit_rate * play_prob if dnp_resolves_no else hit_rate


def p_both_over(mu_a, mu_b, s, rho, threshold, n=400):
    """P(A >= threshold and B >= threshold) for a bivariate normal with equal
    spread s and correlation rho, by midpoint quadrature over A.

    Use a half-point threshold for whole-number stats (24.5 for "25 or more").
    """
    lo, hi = -6.0, 6.0
    h = (hi - lo) / n
    s_c = s * math.sqrt(1 - rho * rho)
    total = 0.0
    for i in range(n):
        z = lo + (i + 0.5) * h
        if mu_a + s * z < threshold:
            continue
        mu_c = mu_b + rho * s * z
        dens = math.exp(-z * z / 2) / math.sqrt(2 * math.pi)
        total += dens * h * (1 - phi((threshold - mu_c) / s_c))
    return total


def interp_table(table, x):
    """Linear interpolation in a sorted list of (x, y) pairs, flat beyond the ends."""
    if x <= table[0][0]:
        return table[0][1]
    if x >= table[-1][0]:
        return table[-1][1]
    for (x0, y0), (x1, y1) in zip(table, table[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise ValueError("table must be sorted by x")


# ---------------------------------------------------------------------------
# Calibration transforms
# ---------------------------------------------------------------------------

def logistic(x):
    return 1 / (1 + math.exp(-x))


def logit(p):
    return math.log(p / (1 - p))


def shrink(p, base_rate, weight):
    """Move a model probability toward a base rate: weight * p + (1 - weight) * base.
    Both p and base_rate are 0-1 probabilities."""
    return weight * p + (1 - weight) * base_rate


def stretch(p, k):
    """Scale a probability away from (k > 1) or toward (k < 1) 0.5 on the logit
    scale. k = 1 returns p unchanged."""
    if k == 1.0:
        return p
    p = min(0.999, max(0.001, p))
    return logistic(k * logit(p))


def flip_with_tie(p_home_more, tie_pct):
    """Turn P(home has more) into P(away has more) when a tie resolves No for
    both: away = 1 - home - tie. tie_pct is in points (0-100)."""
    return max(0.0, 1 - p_home_more - tie_pct / 100)


def to_whole_pct(p, floor=3, ceil=97, cap=None):
    """Probability (0-1) -> whole-number percent, kept inside [floor, ceil]
    and, if given, inside an extra (lo, hi) cap."""
    v = int(min(ceil, max(floor, round(p * 100))))
    if cap:
        v = min(cap[1], max(cap[0], v))
    return v
