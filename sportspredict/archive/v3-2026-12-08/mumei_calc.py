"""Mumei calculator for the 10 standard questions of The Forecasters Challenge.

Paste this file into the code tool (or upload it and run it), then call
forecast_game(...) with the inputs from your research. Standard library only.
Every constant here is a starting value: replace it with the value in
mumei-lessons.md when that file has a better one.
"""
import math

SIGMA_MARGIN = 12.0     # final margin around the expected margin
SIGMA_Q1_TEAM = 6.5     # one team's 1st-quarter points around expectation
RHO_Q1 = 0.2            # correlation between the two teams' 1st-quarter points (pace)
SIGMA_BENCH = 14.0      # home bench points minus away bench points
SIGMA_TOV = 5.0         # home turnovers minus away turnovers
SIGMA_FOULS = 5.0       # home team fouls minus away team fouls
FOUL_LATE_PER_PT = 0.08 # trailing teams foul late: home fouls drop this much per point of m
LOSER_SHRINK = 0.85     # a player's 25+ chance in games his team loses, relative to all games
FLOOR, CEIL = 3, 97

# Q6 starting table: P(both teams lead at some point in the 4th quarter) by |m|.
# From a Brownian-motion model of the score (sigma 12), counting a lead at the
# start of the 4th as "leading in the 4th". Rescale with the November base rate.
Q6_TABLE = [(0, 28.2), (2, 27.9), (4, 27.3), (6, 25.2), (8, 23.4),
            (10, 20.9), (12, 18.0), (15, 14.6), (20, 9.0)]
Q6_SCALE = 1.0          # set to (November YES rate) / (model's average) once known
SHRINK_WEIGHT = 0.6     # weight on the model for Q3-Q6; the rest goes to the base rate
SHRINK_KEYS = ("Q3", "Q4", "Q5", "Q6")
# Chance of an exact tie (resolves No either way), used to turn a home base rate
# into the away team's base rate: away_more = 100 - home_more - tie.
TIE_PCT = {"Q3": 3, "Q4": 8, "Q5": 8}


def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def pct(p):
    """Probability (0-1) -> whole number inside the floor and ceiling."""
    return int(min(CEIL, max(FLOOR, round(p * 100))))


def p_count_gt(d, s):
    """P(home count > away count) for whole-number counts with expected gap d.
    A tie resolves No, so 'more' means a gap of 1 or more: threshold 0.5."""
    return 1 - phi((0.5 - d) / s)


def p_any(ps):
    """P(at least one of independent events)."""
    out = 1.0
    for p in ps:
        out *= (1 - p)
    return 1 - out


def p_at_least_two(ps):
    """P(2 or more of independent events), Poisson-binomial."""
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
    """Blend a player's hit rate with his chance of playing."""
    return hit_rate * play_prob if dnp_resolves_no else hit_rate


def q6_both_lead(m):
    a = abs(m)
    pts = Q6_TABLE
    if a >= pts[-1][0]:
        v = pts[-1][1]
    else:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= a <= x1:
                v = y0 + (y1 - y0) * (a - x0) / (x1 - x0)
                break
    return min(0.6, v * Q6_SCALE / 100)


def q7_both_25(mu_home_q1, mu_away_q1, s=SIGMA_Q1_TEAM, rho=RHO_Q1, t=24.5):
    """P(both teams score 25+ in Q1), bivariate normal by quadrature."""
    n = 400
    lo, hi = -6.0, 6.0
    h = (hi - lo) / n
    total = 0.0
    for i in range(n):
        z = lo + (i + 0.5) * h
        x = mu_home_q1 + s * z
        if x < t:
            continue
        # away | home: mean shifts by rho*z*s, sd shrinks
        mu_c = mu_away_q1 + rho * s * z
        s_c = s * math.sqrt(1 - rho * rho)
        dens = math.exp(-z * z / 2) / math.sqrt(2 * math.pi)
        total += dens * h * (1 - phi((t - mu_c) / s_c))
    return total


def forecast_game(m, home_q1, away_q1,
                  dd_probs, bench_gap, tov_gap, foul_gap,
                  p30, p5threes, home_25, away_25, base_rates=None,
                  named_is_home=True):
    """Return the 10 forecasts as whole numbers.

    Inside this function "home" means the team the markets name (after the
    flip below), so the late-foul effect uses that team's m.

    m          expected margin, home minus away (from spread or ratings)
    home_q1    expected home 1st-quarter points; away_q1 likewise
    dd_probs   list of each likely double-double candidate's chance (both teams)
    bench_gap  expected home bench pts minus away bench pts
    tov_gap    expected home turnovers minus away turnovers
    foul_gap   expected home fouls minus away fouls, BEFORE the late-game effect
    p30        list of each candidate's chance of 30+ (both teams)
    p5threes   list of each candidate's chance of 5+ threes (both teams)
    home_25    list of home players' chances of 25+ (all games)
    away_25    list of away players' chances of 25+ (all games)
    base_rates optional dict like {"Q3": 49, "Q4": 46, ...} from mumei-lessons.md,
               always the HOME team's rates; Q3-Q6 are shrunk toward them
               with SHRINK_WEIGHT
    named_is_home  the markets name a team ("Will Atlanta Hawks win?"). Keep
               every input in home-minus-away terms and set this to False when
               the named team is the AWAY team: Q1 and Q3-Q5 are then returned
               for the named team, and the base rates are flipped to match.
    """
    if not named_is_home:
        m, bench_gap, tov_gap, foul_gap = -m, -bench_gap, -tov_gap, -foul_gap
        home_25, away_25 = away_25, home_25
        if base_rates:
            base_rates = {k: (100 - v - TIE_PCT.get(k, 0) if k in ("Q1", "Q3", "Q4", "Q5") else v)
                          for k, v in base_rates.items()}
    p_home = phi(m / SIGMA_MARGIN)
    foul_d = foul_gap - FOUL_LATE_PER_PT * m
    shrink = lambda ps: [p * LOSER_SHRINK for p in ps]
    q10 = p_home * p_any(shrink(away_25)) + (1 - p_home) * p_any(shrink(home_25))
    out = {
        "Q1 named team wins": p_home,
        "Q2 2+ double-doubles": p_at_least_two(dd_probs),
        "Q3 named team bench outscores": p_count_gt(bench_gap, SIGMA_BENCH),
        "Q4 named team more turnovers": p_count_gt(tov_gap, SIGMA_TOV),
        "Q5 named team more team fouls": p_count_gt(foul_d, SIGMA_FOULS),
        "Q6 both teams lead in the 4th": q6_both_lead(m),
        "Q7 both teams 25+ in the 1st quarter": q7_both_25(home_q1, away_q1),
        "Q8 any player 30+": p_any(p30),
        "Q9 any player 5+ threes": p_any(p5threes),
        "Q10 any player on losing team 25+": q10,
    }
    if base_rates:
        for k in list(out):
            key = k.split()[0]
            if key in SHRINK_KEYS and key in base_rates:
                out[k] = SHRINK_WEIGHT * out[k] + (1 - SHRINK_WEIGHT) * base_rates[key] / 100
    return {k: pct(v) for k, v in out.items()}


if __name__ == "__main__":
    # Worked example with made-up inputs, only to show the call.
    res = forecast_game(
        m=4.5, home_q1=29.0, away_q1=27.5,
        dd_probs=[0.55, 0.35, 0.30, 0.20, 0.15, 0.10],
        bench_gap=2.0, tov_gap=-0.5, foul_gap=-0.6,
        p30=[0.30, 0.18, 0.12, 0.08, 0.06],
        p5threes=[0.22, 0.15, 0.12, 0.08, 0.06],
        home_25=[0.45, 0.25, 0.12], away_25=[0.40, 0.20, 0.10],
        base_rates={"Q3": 49, "Q4": 46, "Q5": 42, "Q6": 25})
    for k, v in res.items():
        print(f"{k:40s} {v}")
