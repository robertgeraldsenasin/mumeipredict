"""Mumei calculator v5.1 (Dec 20, 2026: Q2, Q9, Q10 = 50/50 blend of the player model and a flat base; v5 Dec 17: market-margin Q5).
v5 walk-forward backtest on 56 graded games (trained on earlier games only, scored on the last 36,
exact lobby RBP): Q5 from the market margin alone +166 to +223 RBP vs +19 submitted and +49 for v4.4;
Q9 flat 61 +11 vs -46 submitted (the team/shooter tilt had no signal, corr -0.03);
Q10 flat 53 +22 vs +11 submitted. Q3 (v4.4 bench model), Q4, Q6, Q7, Q8 unchanged.
v4.4 (Dec 16, 2026: full bench table, sharper Q4/Q5 with home terms, tighter caps).
v4.3 (Dec 15): logit stretch on Q3-Q5, Q9 base 66.
v4 notes follow.

What changed from v3, and why (backtest on Mumei's 16 graded December games):
- Q3/Q4/Q5 were being submitted as flat placeholders (49/46/44) because no team
  stats were fed in. The crowd beat Mumei by 163 RBP on these three questions alone.
  v4 carries a season team-stat table and team_gaps(home, away) fills bench_gap,
  tov_gap and foul_gap automatically. Backtest Brier: Q3 0.245 -> 0.187,
  Q4 0.260 -> 0.180, Q5 0.260 -> 0.201 (crowd: 0.198 / 0.215 / 0.228).
- SIGMA_BENCH 14 -> 12, per-question shrink weights (0.8 on Q3-Q5), new base rates.
- forecast_game refuses to run Q3-Q5 on all-zero gaps (the placeholder bug).
- Q6 rescaled up (December YES rate 38% vs model 26%), Q9 base rate 58.
Refresh the stat tables about weekly (teamrankings.com + statmuse bench ppg).
"""
import math

SIGMA_MARGIN = 12.0     # final margin around the expected margin
SIGMA_Q1_TEAM = 6.5     # one team's 1st-quarter points around expectation
RHO_Q1 = 0.2            # correlation between the two teams' 1st-quarter points (pace)
SIGMA_BENCH = 11.0      # home bench points minus away bench points (Dec 14 backtest, 30 games: best 10-11)
SIGMA_TOV = 4.5         # home turnovers minus away turnovers
SIGMA_FOULS = 4.5       # home team fouls minus away team fouls
FOUL_LATE_PER_PT = 0.08 # trailing teams foul late: home fouls drop this much per point of m
LOSER_SHRINK = 0.85     # a player's 25+ chance in games his team loses, relative to all games
FLOOR, CEIL = 3, 97

# Q6 starting table: P(both teams lead at some point in the 4th quarter) by |m|.
# From a Brownian-motion model of the score (sigma 12), counting a lead at the
# start of the 4th as "leading in the 4th". Rescale with the November base rate.
Q6_TABLE = [(0, 28.2), (2, 27.9), (4, 27.3), (6, 25.2), (8, 23.4),
            (10, 20.9), (12, 18.0), (15, 14.6), (20, 9.0)]
Q6_SCALE = 1.15         # Dec: YES 38% (6/16) vs model avg 26%; crowd sat at 33. Partial move.
SHRINK_WEIGHT = {"Q3": 0.9, "Q4": 0.9, "Q5": 1.0, "Q6": 0.6}  # v4.4 (43-game backtest)  # model weight; rest to base rate
SHRINK_WEIGHT_NO_DATA = 0.4  # use when the team-stat tables could not be checked
BASE_RATES = {"Q1": 55, "Q3": 50, "Q4": 50, "Q5": 50, "Q6": 31, "Q7": 44, "Q9": 61}  # home team; Dec 14 review
FOUL_HOME_ADJ = 1.0  # v4.4: home team fouled more in 58% of 43 games; backtest best 1.5
TOV_HOME_ADJ = 0.5   # v4.4: home team had more turnovers in 58% of 43 games; backtest best 1.0
#    # Dec 14: named/home team committed more fouls in 63% of 30 games; backtest best +1.0, half used
SHRINK_KEYS = ("Q3", "Q4", "Q5", "Q6")
# Chance of an exact tie (resolves No either way), used to turn a home base rate
# into the away team's base rate: away_more = 100 - home_more - tie.
TIE_PCT = {"Q3": 3, "Q4": 8, "Q5": 8}
# Caps after the shrink (small backtest, five bench values estimated): never more extreme than this.
Q_CAPS = {"Q3": (25, 75), "Q4": (25, 75), "Q5": (22, 78)}  # v4.4: tightened after the 13 latest games lost to the crowd
# v4.3: after the shrink, stretch Q3-Q5 away from 50 on the logit scale. The 30-game
# backtest improved at every step up to 1.3 (Q3 .178->.172, Q4 .194->.187, Q5 .189->.184);
# 1.15 is half of that move, to avoid overfitting 30 games.
STRETCH = {"Q3": 1.15, "Q4": 1.15}  # v5: Q5 comes from q5_from_margin, already calibrated

# v5 Q5: home team commits more fouls = logistic(Q5_A - Q5_B * m), m = expected home margin.
# Fitted on 56 games (LR coef 0.36 / 0.131 per point); these are shrunk for safety.
# Trailing teams foul late and underdogs foul more; the PF tables added only noise.
Q5_A, Q5_B = 0.30, 0.10
def q5_from_margin(m, named_is_home=True):
    p = 1 / (1 + math.exp(-(Q5_A - Q5_B * m)))
    return p if named_is_home else max(0.0, 1 - p - TIE_PCT["Q5"] / 100)

# v5 Q9 and Q10: flat. Neither the shooter tilt (Q9) nor the margin tilt (Q10) beat a constant.
Q9_FLAT = 61
Q10_FLAT = 53
Q2_FLAT = 52
# v5.1 (Dec 20): p = flat base + 0.5 * (mumei_players.raw() - raw model's average). Centring keeps the
# flat base rate as the level and uses the player model only for game-to-game tilt. Backtest, 75 graded games:
# Q2 -86 -> +28 RBP, Q9 +16 -> +63 (better in all 3 game blocks), Q10 +32 -> +68. Q8 stays as is.
# tuple = (weight, flat base %, raw-model average over the 75 games)
PLAYER_BLEND = {"Q2": (0.5, Q2_FLAT, 0.456), "Q9": (0.5, Q9_FLAT, 0.497), "Q10": (0.5, Q10_FLAT, 0.528)}
def player_blend(home, away, p_home, home_out=(), away_out=()):
    """Returns {Q2,Q9,Q10: prob}. home/away: full team names. Needs mumei_players.py + players.csv next to this file."""
    import importlib, os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    MP = importlib.import_module("mumei_players")
    r = MP.raw(key(home), key(away), p_home, tuple(home_out), tuple(away_out))
    return {k: base / 100 + w * (r[k] - mu) for k, (w, base, mu) in PLAYER_BLEND.items()}
def stretch(key_, p):
    k = STRETCH.get(key_, 1.0)
    if k == 1.0: return p
    p = min(0.999, max(0.001, p))
    return 1 / (1 + math.exp(-k * math.log(p / (1 - p))))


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
    if bench_gap == 0 and tov_gap == 0 and foul_gap == 0:
        raise ValueError("Q3-Q5 gaps are all 0: that is the placeholder bug. Call team_gaps(home, away).")
    if base_rates is None:
        base_rates = dict(BASE_RATES)
    if not named_is_home:
        m, bench_gap, tov_gap, foul_gap = -m, -bench_gap, -tov_gap, -foul_gap
        home_25, away_25 = away_25, home_25
        if base_rates:
            base_rates = {k: (100 - v - TIE_PCT.get(k, 0) if k in ("Q1", "Q3", "Q4", "Q5") else v)
                          for k, v in base_rates.items()}
    p_home = phi(m / SIGMA_MARGIN)
    foul_d = foul_gap - FOUL_LATE_PER_PT * m + FOUL_HOME_ADJ
    shrink = lambda ps: [p * LOSER_SHRINK for p in ps]
    q10 = p_home * p_any(shrink(away_25)) + (1 - p_home) * p_any(shrink(home_25))
    out = {
        "Q1 named team wins": p_home,
        "Q2 2+ double-doubles": p_at_least_two(dd_probs),
        "Q3 named team bench outscores": p_count_gt(bench_gap, SIGMA_BENCH),
        "Q4 named team more turnovers": p_count_gt(tov_gap + (TOV_HOME_ADJ if named_is_home else -TOV_HOME_ADJ), SIGMA_TOV),
        "Q5 named team more team fouls": q5_from_margin(m if named_is_home else -m, named_is_home),
        "Q6 both teams lead in the 4th": q6_both_lead(m),
        "Q7 both teams 25+ in the 1st quarter": q7_both_25(home_q1, away_q1),
        "Q8 any player 30+": p_any(p30),
        "Q9 any player 5+ threes": Q9_FLAT / 100,   # v5: flat (p5threes ignored)
        "Q10 any player on losing team 25+": Q10_FLAT / 100,  # v5: flat (q10 player model ignored)
    }
    if base_rates:
        for k in list(out):
            key = k.split()[0]
            if key in SHRINK_KEYS and key in base_rates:
                w = SHRINK_WEIGHT[key] if isinstance(SHRINK_WEIGHT, dict) else SHRINK_WEIGHT
                out[k] = w * out[k] + (1 - w) * base_rates[key] / 100
    for k in list(out):
        out[k] = stretch(k.split()[0], out[k])
    res = {k: pct(v) for k, v in out.items()}
    for k in res:
        lo, hi = Q_CAPS.get(k.split()[0], (FLOOR, CEIL))
        res[k] = min(hi, max(lo, res[k]))
    return res



# ---- Team stat tables: 2026-27 season per game (refreshed Dec 14; bench ppg still Dec 9), fetched Dec 12 2026 (teamrankings.com, statmuse.com)
TOV={'Philadelphia': 12.2, 'Oklahoma City': 12.4, 'San Antonio': 12.8, 'Toronto': 13.5, 'Denver': 13.5, 'Detroit': 13.8, 'Indiana': 13.9, 'New York': 13.9, 'Washington': 14.1, 'Phoenix': 14.3, 'Houston': 14.5, 'Miami': 14.5, 'Cleveland': 14.6, 'Boston': 14.6, 'Atlanta': 15.2, 'Dallas': 15.3, 'New Orleans': 15.4, 'Memphis': 15.8, 'Minnesota': 15.8, 'Milwaukee': 16.0, 'Orlando': 16.1, 'Portland': 16.2, 'Chicago': 16.2, 'LA Lakers': 16.3, 'LA Clippers': 16.6, 'Sacramento': 16.7, 'Golden State': 17.0, 'Brooklyn': 17.4, 'Charlotte': 17.5, 'Utah': 17.5}
OTOV={'LA Lakers': 18.3, 'Detroit': 17.9, 'Atlanta': 17.8, 'Toronto': 17.4, 'Dallas': 16.6, 'Minnesota': 16.4, 'Miami': 16.3, 'Boston': 16.3, 'Golden State': 15.9, 'New Orleans': 15.8, 'Phoenix': 15.8, 'LA Clippers': 15.5, 'Brooklyn': 15.1, 'Chicago': 15.0, 'Denver': 15.0, 'Indiana': 14.7, 'Orlando': 14.4, 'Memphis': 14.4, 'Sacramento': 14.3, 'Oklahoma City': 14.3, 'Philadelphia': 14.1, 'Portland': 14.1, 'Charlotte': 14.0, 'Houston': 14.0, 'San Antonio': 13.9, 'Utah': 13.8, 'Cleveland': 13.8, 'New York': 13.4, 'Washington': 13.0, 'Milwaukee': 12.9}
PF={'San Antonio': 18.5, 'Oklahoma City': 19.1, 'Denver': 19.2, 'Indiana': 19.3, 'Philadelphia': 19.4, 'Houston': 19.5, 'Washington': 20.3, 'Charlotte': 20.3, 'Miami': 20.5, 'Atlanta': 20.8, 'Golden State': 21.0, 'Boston': 21.0, 'New York': 21.2, 'Phoenix': 21.2, 'Minnesota': 21.3, 'Dallas': 21.3, 'LA Clippers': 21.4, 'Portland': 21.5, 'LA Lakers': 21.8, 'Cleveland': 21.9, 'Sacramento': 22.0, 'Detroit': 22.0, 'Chicago': 22.0, 'Milwaukee': 22.3, 'Orlando': 22.3, 'Memphis': 22.8, 'Utah': 23.0, 'New Orleans': 23.5, 'Brooklyn': 24.6, 'Toronto': 24.9}
OPF={'Miami': 24.2, 'New Orleans': 23.6, 'LA Lakers': 23.3, 'Toronto': 23.0, 'Brooklyn': 22.9, 'Portland': 22.8, 'Minnesota': 22.6, 'Utah': 22.4, 'Indiana': 22.4, 'Houston': 22.2, 'Denver': 22.1, 'Chicago': 21.6, 'Golden State': 21.4, 'Orlando': 21.2, 'San Antonio': 21.1, 'Detroit': 21.0, 'Boston': 21.0, 'Charlotte': 20.9, 'Washington': 20.6, 'Oklahoma City': 20.4, 'Memphis': 20.3, 'Dallas': 20.3, 'Cleveland': 20.3, 'Sacramento': 20.1, 'New York': 19.9, 'LA Clippers': 19.9, 'Philadelphia': 19.8, 'Phoenix': 19.8, 'Milwaukee': 19.6, 'Atlanta': 19.3}
BENCH={'Memphis':47.4,'Milwaukee':44.2,'New Orleans':44.1,'Chicago':43.7,'Golden State':43.0,'Boston':41.2,'LA Clippers':40.5,'Indiana':40.5,'Atlanta':40.4,'Dallas':39.5,'Utah':39.2,'Detroit':37.4,'Portland':36.7,'Minnesota':36.6,'Phoenix':36.4,'Miami':35.9,'Brooklyn':35.6,'Oklahoma City':35.4,'Charlotte':33.0,'Cleveland':32.8,'LA Lakers':32.8,'Toronto':31.8,'Orlando':31.7,'Denver':31.5,'Houston':30.0,'New York':29.0,'San Antonio':28.7,'Philadelphia':26.1,'Washington':25.8,'Sacramento':24.9}  # statmuse, all 30 teams, Dec 16 2026
NICK={'Hawks':'Atlanta','Celtics':'Boston','Nets':'Brooklyn','Hornets':'Charlotte','Bulls':'Chicago','Cavaliers':'Cleveland','Mavericks':'Dallas','Nuggets':'Denver','Pistons':'Detroit','Warriors':'Golden State','Rockets':'Houston','Pacers':'Indiana','Clippers':'LA Clippers','Lakers':'LA Lakers','Grizzlies':'Memphis','Heat':'Miami','Bucks':'Milwaukee','Timberwolves':'Minnesota','Pelicans':'New Orleans','Knicks':'New York','Thunder':'Oklahoma City','Magic':'Orlando','76ers':'Philadelphia','Suns':'Phoenix','Trail Blazers':'Portland','Kings':'Sacramento','Spurs':'San Antonio','Raptors':'Toronto','Jazz':'Utah','Wizards':'Washington'}
def key(full):
    for n,k in NICK.items():
        if full.endswith(n): return k
    raise KeyError(full)
LG_TOV=sum(TOV.values())/30; LG_PF=sum(PF.values())/30; LG_BENCH=36.0
def gaps(home, away):
    h,a=key(home),key(away)
    tov=(TOV[h]+OTOV[a]-LG_TOV)-(TOV[a]+OTOV[h]-LG_TOV)
    pf=(PF[h]+OPF[a]-LG_PF)-(PF[a]+OPF[h]-LG_PF)
    bench=BENCH[h]-BENCH[a]
    return bench,tov,pf
TPM={'Boston':15.8,'Golden State':15.2,'Milwaukee':15.1,'Portland':15.0,'Brooklyn':14.9,'New York':14.4,'Chicago':14.2,'Charlotte':14.2,'Cleveland':14.2,'Miami':14.1,'Orlando':14.1,'Atlanta':14.0,'Memphis':14.0,'Minnesota':13.8,'LA Lakers':13.8,'LA Clippers':13.5,'Detroit':13.2,'San Antonio':12.9,'Utah':12.9,'Houston':12.9,'Phoenix':12.9,'Dallas':12.4,'Indiana':12.0,'Oklahoma City':11.8,'Sacramento':11.7,'Toronto':11.6,'Washington':11.4,'Philadelphia':11.4,'Denver':10.9,'New Orleans':10.5}


def team_gaps(home, away, home_out=(), away_out=()):
    """Expected (bench_gap, tov_gap, foul_gap), home minus away, from the tables.

    Each team's expected count = its own rate + the opponent's allowed/forced rate
    - league average. home_out / away_out: bench points to remove from that
    team's bench (about 1/3 of a promoted starter's ppg, playbook 5/Q3) is NOT
    automatic; pass e.g. home_out=(6.0,) to drop 6 bench points.
    """
    b, t, f = gaps(home, away)
    b -= sum(home_out) - sum(away_out)
    return round(b, 1), round(t, 2), round(f, 2)


def q9_from_teams(home, away, base=None):
    """Fallback Q9 when there is no shooter list: base rate tilted 1 pt per
    combined made three above the league (backtest found only a weak team effect)."""
    # v5: flat. The team tilt had no signal over 56 games (corr with outcome -0.03).
    return Q9_FLAT if base is None else base


# ---- Ratings fallback (teamrankings average-scoring-margin and points-per-game, Dec 11 2026)
MOV={'San Antonio': 9.9, 'Houston': 9.5, 'Minnesota': 8.9, 'Boston': 8.6, 'Memphis': 7.3, 'Detroit': 5.5, 'LA Lakers': 5.4, 'Portland': 3.4, 'New York': 3.0, 'Atlanta': 2.8, 'Miami': 2.4, 'Oklahoma City': 2.4, 'Toronto': 1.6, 'Dallas': 0.7, 'Golden State': 0.7, 'Philadelphia': 0.2, 'Orlando': -0.8, 'Denver': -0.8, 'Indiana': -1.4, 'Phoenix': -2.9, 'Cleveland': -3.0, 'Utah': -5.4, 'Brooklyn': -5.6, 'LA Clippers': -6.0, 'Washington': -6.0, 'Chicago': -6.0, 'New Orleans': -6.3, 'Charlotte': -7.5, 'Milwaukee': -10.5, 'Sacramento': -12.3}
PPG = {'Miami': 119.4, 'Houston': 118.8, 'San Antonio': 117.4, 'LA Lakers': 117.4, 'Cleveland': 115.3, 'Minnesota': 115.2, 'Memphis': 114.8, 'New Orleans': 114.4, 'Denver': 114.3, 'Chicago': 114.2, 'Atlanta': 114.2, 'Portland': 114.0, 'Toronto': 113.4, 'Oklahoma City': 113.1, 'Indiana': 113.0, 'Dallas': 112.7, 'Golden State': 112.7, 'Philadelphia': 112.1, 'Phoenix': 111.9, 'Brooklyn': 111.3, 'Boston': 111.3, 'Detroit': 111.0, 'Milwaukee': 110.5, 'Washington': 109.9, 'Utah': 109.9, 'New York': 109.7, 'LA Clippers': 109.5, 'Orlando': 107.9, 'Sacramento': 106.1, 'Charlotte': 102.7}


def game_from_ratings(home, away, regress=0.7, hca=2.5):
    """(m, home_pts, away_pts) when no betting line is posted yet.
    m = 0.7 x (home MOV - away MOV) + 2.5. Replace with the real spread/total once posted."""
    h, a = key(home), key(away)
    m = regress * (MOV[h] - MOV[a]) + hca
    tot = (PPG[h] + PPG[a] - MOV[a]) / 2 + (PPG[a] + PPG[h] - MOV[h]) / 2
    return round(m, 1), round((tot + m) / 2, 1), round((tot - m) / 2, 1)


if __name__ == "__main__":
    # Example: m from the line, gaps from the tables.
    bg, tg, fg = team_gaps("Memphis Grizzlies", "Milwaukee Bucks")
    res = forecast_game(
        m=4.5, home_q1=29.0, away_q1=27.5,
        dd_probs=[0.55, 0.35, 0.30, 0.20, 0.15, 0.10],
        bench_gap=bg, tov_gap=tg, foul_gap=fg,
        p30=[0.30, 0.18, 0.12, 0.08, 0.06],
        p5threes=[0.22, 0.15, 0.12, 0.08, 0.06],
        home_25=[0.45, 0.25, 0.12], away_25=[0.40, 0.20, 0.10])
    for k, v in res.items():
        print(f"{k:40s} {v}")
