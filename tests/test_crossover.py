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
PREDICTOR = {"predictor_model": "power_law_floor"}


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
    def pilot(self, error, targets):
        cost = np.logspace(1, 4, 20)
        return {
            "cost": cost, "error": error(cost), "t_tune": 10.0, "p_pass": 0.5, "e_p": 0.1,
            "targets": targets, "s_c": [1.0] * len(targets), "e_c": [1.0] * len(targets),
        }

    def test_recovers_power_law_and_flags_target_below_floor(self):
        a, b, floor = 2.0, 0.5, 1e-3
        result = crossover.predict_n_star(self.pilot(lambda c: a * c**-b + floor, [0.05, 5e-4]), PREDICTOR)
        for name, planted in (("a", a), ("b", b), ("floor", floor)):
            # Acceptance check 6: within 1 percent on noise-free data.
            self.assertAlmostEqual(result[name] / planted, 1.0, delta=0.01, msg=name)
        reached, below = result["targets"]
        self.assertTrue(below["unreachable"])
        self.assertNotIn("n_star", below)
        self.assertFalse(reached["unreachable"])
        t_attempt = (a / (0.05 - floor)) ** (1 / b)
        # Inherits the 1 percent fit tolerance, raised to the power 1 / b = 2.
        self.assertAlmostEqual(reached["t_attempt"] / t_attempt, 1.0, delta=0.03)
        self.assertEqual(reached["s_p"], 10.0 + reached["t_attempt"] / 0.5)
        self.assertEqual(reached["n_star"], (reached["s_p"] - 1.0) / (1.0 - 0.1))

    def test_error_that_does_not_fall_is_unreachable(self):
        result = crossover.predict_n_star(self.pilot(lambda c: 1e-3 * c**0.2, [0.05]), PREDICTOR)
        self.assertLessEqual(result["b"], 0)
        self.assertTrue(result["targets"][0]["unreachable"])

    def test_fit_that_does_not_converge_is_recorded_not_raised(self):
        pilot = self.pilot(lambda c: 2.0 * c**-0.5, [0.05, 5e-4])
        with mock.patch.object(crossover.optimize, "curve_fit", side_effect=RuntimeError("maxfev exceeded")):
            result = crossover.predict_n_star(pilot, PREDICTOR)
        self.assertEqual(result["fit_failed"], "maxfev exceeded")
        self.assertEqual([r["target"] for r in result["targets"]], [0.05, 5e-4])
        self.assertTrue(all(r["unreachable"] is None and "n_star" not in r for r in result["targets"]))
        good = crossover.predict_n_star(pilot, PREDICTOR)
        self.assertIsNone(good["fit_failed"])

    def test_unknown_model_raises(self):
        with self.assertRaises(ValueError):
            crossover.predict_n_star(self.pilot(lambda c: c**-0.5, [0.05]), {"predictor_model": "other"})


if __name__ == "__main__":
    unittest.main()
