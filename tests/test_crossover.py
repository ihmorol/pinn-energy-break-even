"""Tests for crossover.py on hand-made lines and synthetic samples."""

import unittest
from unittest import mock

import numpy as np

from pinn_energy_break_even import crossover

# Test settings: few resamples keep the tests fast; the classes do not depend on the count.
N_RESAMPLES = 999
CONFIDENCE = 0.95
SEED = 0
DRIFT_MAX = 0.01


def lines(s_p, e_p, s_c, e_c, n=4):
    """Noise-free samples: every attempt and every block holds the same value."""
    return {"s_p": [s_p] * n, "e_p": [e_p] * n, "s_c": [s_c] * n, "e_c": [e_c] * n}


def classify(samples, n_measured_max):
    point = crossover.n_star(*(np.mean(samples[k]) for k in crossover.KEYS))
    ci = crossover.interval(samples, N_RESAMPLES, CONFIDENCE, SEED)
    return crossover.outcome(point, ci["lo"], ci["hi"], ci["frac_none"], n_measured_max, CONFIDENCE)


class NStarTest(unittest.TestCase):
    def test_exact_value_on_hand_made_lines(self):
        # Powers of 2, so every step is exact.
        self.assertEqual(crossover.n_star(10.0, 0.5, 2.0, 2.5), 4.0)
        self.assertEqual(crossover.n_star(1.0, 1.0, 5.0, 3.0), -2.0)

    def test_none_when_classical_query_is_not_dearer(self):
        self.assertIsNone(crossover.n_star(10.0, 2.0, 2.0, 2.0))
        self.assertIsNone(crossover.n_star(10.0, 3.0, 2.0, 2.0))

    def test_nan_or_infinity_raises(self):
        for bad in (np.nan, np.inf):
            with self.assertRaises(ValueError):
                crossover.n_star(bad, 1.0, 1.0, 2.0)


class ExpectedSetupTest(unittest.TestCase):
    def test_matches_formula(self):
        self.assertEqual(crossover.expected_setup(10.0, 4.0, 0.5), 18.0)
        self.assertEqual(crossover.expected_setup(10.0, 4.0, 1.0), 14.0)

    def test_raises_for_pass_rate_zero_or_above_one(self):
        for p in (0.0, 1.5, -0.1):
            with self.assertRaises(ValueError):
                crossover.expected_setup(10.0, 4.0, p)


class IntervalTest(unittest.TestCase):
    def noisy(self, scale):
        rng = np.random.default_rng(1)
        base = lines(1000.0, 1.0, 100.0, 10.0, n=6)
        return {k: np.array(v) * (1 + scale * rng.standard_normal(len(v))) for k, v in base.items()}

    def test_same_seed_gives_same_result(self):
        samples = self.noisy(0.05)
        first = crossover.interval(samples, N_RESAMPLES, CONFIDENCE, SEED)
        self.assertEqual(crossover.interval(samples, N_RESAMPLES, CONFIDENCE, SEED), first)

    def test_noise_free_gives_true_n_star(self):
        # (1000 - 100) / (10 - 1) = 100, and every mean is exact.
        self.assertEqual(
            crossover.interval(lines(1000.0, 1.0, 100.0, 10.0), N_RESAMPLES, CONFIDENCE, SEED),
            {"lo": 100.0, "hi": 100.0, "frac_none": 0.0},
        )

    def test_width_grows_with_noise(self):
        widths = [
            (ci["hi"] - ci["lo"])
            for ci in (crossover.interval(self.noisy(s), N_RESAMPLES, CONFIDENCE, SEED) for s in (0.0, 0.05, 0.1))
        ]
        self.assertEqual(widths[0], 0.0)
        self.assertLess(widths[0], widths[1])
        self.assertLess(widths[1], widths[2])

    def test_no_crossing_resamples_give_none_ends(self):
        self.assertEqual(
            crossover.interval(lines(100.0, 10.0, 1000.0, 1.0), N_RESAMPLES, CONFIDENCE, SEED),
            {"lo": None, "hi": None, "frac_none": 1.0},
        )


class OutcomeTest(unittest.TestCase):
    def test_each_class_is_reached(self):
        rng = np.random.default_rng(2)
        uncertain = {
            "s_p": 1000 + 50 * rng.standard_normal(3),
            "e_p": 1 + 0.5 * rng.standard_normal(6),
            "s_c": 100 + 5 * rng.standard_normal(3),
            "e_c": 1.3 + 0.5 * rng.standard_normal(6),
        }
        cases = {
            "no_crossing": (lines(1000.0, 10.0, 100.0, 1.0), 100),
            "cheaper_from_start": (lines(50.0, 1.0, 100.0, 10.0), 100),
            "crossing_measured": (lines(1000.0, 1.0, 100.0, 10.0), 100),
            "crossing_extrapolated": (lines(1000.0, 1.0, 100.0, 10.0), 99),
            "indistinguishable": (uncertain, 10**6),
        }
        for expected, (samples, n_max) in cases.items():
            with self.subTest(expected):
                self.assertEqual(classify(samples, n_max), expected)

    def test_pinn_cheaper_at_first_is_its_own_class(self):
        # PINN cheaper first (s_p < s_c), classical cheaper later (e_c < e_p).
        samples = lines(100.0, 10.0, 1000.0, 1.0)
        self.assertIsNone(crossover.n_star(100.0, 10.0, 1000.0, 1.0))
        # Roles swapped give the reverse crossing: (1000 - 100) / (10 - 1).
        reverse = crossover.n_star(1000.0, 1.0, 100.0, 10.0)
        self.assertEqual(reverse, 100.0)
        self.assertEqual(classify(samples, 10**6), "no_crossing")
        self.assertEqual(crossover.outcome(None, None, None, 1.0, 10**6, CONFIDENCE, reverse), "cheaper_at_first")
        # A resample tail that crosses still wins over the reverse value.
        self.assertEqual(crossover.outcome(None, 50.0, None, 0.6, 100, CONFIDENCE, reverse), "indistinguishable")

    def test_no_crossing_point_with_many_crossing_resamples_is_indistinguishable(self):
        self.assertEqual(crossover.outcome(None, 50.0, None, 0.6, 100, CONFIDENCE), "indistinguishable")


class DriftTest(unittest.TestCase):
    def test_planted_slope_is_flagged_and_flat_passes(self):
        position = np.arange(10)
        sloped = crossover.drift(1 + 0.02 * position, position)
        # Slope 0.02 over the mean cost 1.09; a few roundings in the fit.
        self.assertAlmostEqual(sloped, 0.02 / 1.09, delta=1e-12)
        self.assertGreater(abs(sloped), DRIFT_MAX)
        self.assertLessEqual(abs(crossover.drift(np.full(10, 2.5), position)), DRIFT_MAX)


class PredictTest(unittest.TestCase):
    ARGS = {"t_tune": 900.0, "t_attempt": 100.0, "p_pass": [1.0, 0.5], "e_p": 1.0, "s_c": 10.0, "margin": 0.05,
            "planned_queries": 1000}

    def test_attempt_cost_counts_every_step_and_check(self):
        unit = {"start": 5.0, "adam": 2.0, "lbfgs": 3.0, "check": 10.0}
        train = {"adam_steps": 100, "lbfgs_max_iter": 60, "val_every": 50}
        # Checks: Adam steps 0 and 50; L-BFGS 0, 50 and 60; one at the end of the script.
        self.assertEqual(crossover.attempt_cost(unit, train), 5 + 200 + 180 + 6 * 10)

    def test_outcome_follows_the_query_costs_and_n_star_the_pass_rates(self):
        out = crossover.predict(**self.ARGS, e_c=3.0)
        self.assertEqual((out["outcome"], out["n_star"]), ("crossing", [(1000 - 10) / 2, (1100 - 10) / 2]))
        self.assertEqual(out["free_queries"], (1000 - 10) / 3)
        self.assertTrue(out["worth_training"])
        self.assertFalse(crossover.predict(**{**self.ARGS, "planned_queries": 400}, e_c=3.0)["worth_training"])
        for e_c, outcome in ((0.5, "no_crossing"), (1.04, "too_close"), (0.96, "too_close")):
            out = crossover.predict(**self.ARGS, e_c=e_c)
            self.assertEqual((out["outcome"], out["n_star"], out["worth_training"]), (outcome, [None, None], False))

    def test_check_needs_the_same_answer_and_n_star_within_the_factor(self):
        predicted = crossover.predict(**self.ARGS, e_c=3.0)
        measured = {"p_pass": 0.5, "s_p": 2200.0, "e_p": 1.0, "s_c": 10.0, "e_c": 3.0, "outcome": "crossing_extrapolated"}
        for n, correct in ((495.0 * 1.9, True), (495.0 * 2.1, False), (495.0 / 1.9, True)):
            check = crossover.check_prediction(predicted, {**measured, "n_star": n}, 2.0)
            self.assertIs(check["correct"], correct)
            # The headline assumed that every attempt passes; at the measured rate of 0.5 N* is (1100 - 10) / 2.
            self.assertAlmostEqual(check["ratio"], 495.0 / n, delta=1e-12)
            self.assertAlmostEqual(check["ratio_at_pass_rate"], 545.0 / n, delta=1e-12)
        # S_P is compared at the measured pass rate: 900 + 100 / 0.5 = 1100, half of 2200.
        self.assertEqual(check["parts"], {"s_p": 0.5, "e_p": 1.0, "s_c": 1.0, "e_c": 1.0})
        none = {**measured, "n_star": None}
        self.assertIs(crossover.check_prediction(predicted, {**none, "outcome": "no_crossing"}, 2.0)["correct"], False)
        never = crossover.predict(**self.ARGS, e_c=0.5)
        self.assertIs(crossover.check_prediction(never, {**none, "outcome": "no_crossing"}, 2.0)["correct"], True)
        self.assertIsNone(crossover.check_prediction(never, {**none, "outcome": "indistinguishable"}, 2.0)["correct"])


if __name__ == "__main__":
    unittest.main()
