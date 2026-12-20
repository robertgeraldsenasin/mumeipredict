"""Checks for mumei_core, and that it agrees with the SportsPredict calculator.

Run from the repository root:  python3 -m unittest discover -s tests
"""
import math
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "sportspredict"))

from mumei_core import probability as P  # noqa: E402
from mumei_core import scoring as S  # noqa: E402
import mumei_calc as C  # noqa: E402


class ProbabilityTests(unittest.TestCase):
    def test_margin_round_trip(self):
        for p in (0.2, 0.5, 0.73):
            m = P.margin_from_win_prob(p, 12)
            self.assertAlmostEqual(P.win_prob_from_margin(m, 12), p, places=9)

    def test_devig(self):
        a, b = P.devig_two_way(0.55, 0.50)
        self.assertAlmostEqual(a + b, 1.0)

    def test_tie_resolves_no(self):
        # Equal expected counts: "more" is below 50 because a tie is No.
        self.assertLess(P.p_count_gt(0, 4.5), 0.5)

    def test_any_and_two(self):
        self.assertAlmostEqual(P.p_any([0.5, 0.5]), 0.75)
        self.assertAlmostEqual(P.p_at_least_two([0.5, 0.5]), 0.25)

    def test_stretch_identity_and_direction(self):
        self.assertEqual(P.stretch(0.6, 1.0), 0.6)
        self.assertGreater(P.stretch(0.6, 1.3), 0.6)
        self.assertAlmostEqual(P.stretch(0.5, 2.0), 0.5)

    def test_whole_pct(self):
        self.assertEqual(P.to_whole_pct(0.999), 97)
        self.assertEqual(P.to_whole_pct(0.0), 3)
        self.assertEqual(P.to_whole_pct(0.9, cap=(25, 75)), 75)

    def test_interp(self):
        t = [(0, 10.0), (10, 20.0)]
        self.assertEqual(P.interp_table(t, 5), 15.0)
        self.assertEqual(P.interp_table(t, 50), 20.0)


class MatchesCalculator(unittest.TestCase):
    """The core formulas must give the same numbers as sportspredict/mumei_calc.py."""

    def test_same_formulas(self):
        for d in (-3.0, 0.0, 1.7):
            self.assertAlmostEqual(P.p_count_gt(d, 4.5), C.p_count_gt(d, 4.5))
        ps = [0.3, 0.2, 0.55, 0.1]
        self.assertAlmostEqual(P.p_any(ps), C.p_any(ps))
        self.assertAlmostEqual(P.p_at_least_two(ps), C.p_at_least_two(ps))
        self.assertAlmostEqual(P.stretch(0.62, 1.15), C.stretch("Q3", 0.62))
        self.assertAlmostEqual(P.p_both_over(29, 27.5, 6.5, 0.2, 24.5),
                               C.q7_both_25(29, 27.5))

    def test_q6_table(self):
        for m in (0, 3, 11, 25):
            core = min(0.6, P.interp_table(C.Q6_TABLE, abs(m)) * C.Q6_SCALE / 100)
            self.assertAlmostEqual(core, C.q6_both_lead(m))

    def test_q5_margin_model(self):
        for m in (-10, 0, 10):
            core = P.logistic(C.Q5_A - C.Q5_B * m)
            self.assertAlmostEqual(core, C.q5_from_margin(m))
            away = P.flip_with_tie(core, C.TIE_PCT["Q5"])
            self.assertAlmostEqual(away, C.q5_from_margin(m, named_is_home=False))

    def test_calculator_example_runs(self):
        bg, tg, fg = C.team_gaps("Memphis Grizzlies", "Milwaukee Bucks")
        res = C.forecast_game(
            m=4.5, home_q1=29.0, away_q1=27.5,
            dd_probs=[0.55, 0.35, 0.30, 0.20, 0.15, 0.10],
            bench_gap=bg, tov_gap=tg, foul_gap=fg,
            p30=[0.30, 0.18, 0.12, 0.08, 0.06],
            p5threes=[0.22, 0.15, 0.12, 0.08, 0.06],
            home_25=[0.45, 0.25, 0.12], away_25=[0.40, 0.20, 0.10])
        self.assertEqual(len(res), 10)
        for v in res.values():
            self.assertTrue(3 <= v <= 97)

    def test_player_blend(self):
        r = C.player_blend("Memphis Grizzlies", "Milwaukee Bucks", 0.6)
        self.assertEqual(set(r), {"Q2", "Q9", "Q10"})
        for v in r.values():
            self.assertTrue(0 < v < 1)


class ScoringTests(unittest.TestCase):
    def test_brier(self):
        self.assertAlmostEqual(S.brier(0.5, 1), 0.25)
        self.assertAlmostEqual(S.brier(97, 0), 0.9409)
        self.assertAlmostEqual(S.brier(75, 0), 0.5625)

    def test_crowd_round_trip(self):
        own = S.brier(0.6, 1)
        crowd = S.crowd_brier_from_points(own, 3.0)
        self.assertAlmostEqual(S.relative_brier_points(own, crowd), 3.0)
        # A 50 against the same crowd:
        self.assertAlmostEqual(S.rescore(0.5, 1, crowd), (crowd - 0.25) * 100)

    def test_calibration(self):
        rows = S.calibration_table([(0.6, 1), (0.62, 0), (0.1, 0)])
        self.assertEqual(sum(r[1] for r in rows), 3)

    def test_walk_forward(self):
        games = [1, 0, 1, 1, 0, 1]
        out = S.walk_forward(games, fit=lambda tr: sum(tr) / len(tr),
                             predict=lambda prm, g: prm, min_train=2)
        self.assertEqual(len(out), 4)
        self.assertTrue(all(0 <= p <= 1 for _, p in out))


if __name__ == "__main__":
    unittest.main()
