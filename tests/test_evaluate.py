"""Tests for the shared error check in evaluate.py."""

import unittest

import numpy as np

from pinn_energy_break_even import evaluate


class RelL2Test(unittest.TestCase):
    def test_known_arrays(self):
        # |(0, 0.5)| / |(3, 4)| = 0.5 / 5; one division, correctly rounded.
        self.assertAlmostEqual(evaluate.rel_l2([3.0, 4.5], [3.0, 4.0]), 0.1, delta=1e-16)
        self.assertEqual(evaluate.rel_l2([1.0, 2.0], [1.0, 2.0]), 0.0)

    def test_bad_input_raises(self):
        for rise, ref, reason in (
            ([1.0, 2.0], [0.0, 0.0], "zero norm"),
            ([np.nan, 2.0], [1.0, 2.0], "NaN or infinity"),
            ([1.0, 2.0], [np.inf, 2.0], "NaN or infinity"),
            ([1.0, 2.0], [1.0], "shape"),
        ):
            with self.subTest(reason=reason, rise=rise, ref=ref):
                with self.assertRaisesRegex(ValueError, reason):
                    evaluate.rel_l2(rise, ref)


class ErrorsTest(unittest.TestCase):
    def setUp(self):
        self.params = np.array([[400.0, 500.0], [600.0, 700.0], [800.0, 900.0]])
        self.refs = np.array([[1.0, 2.0, 2.0], [3.0, 4.0, 0.0], [0.0, 0.0, 2.0]])

    def test_known_errors(self):
        table = {tuple(p): ref * (1 + 0.1 * i) for i, (p, ref) in enumerate(zip(self.params, self.refs))}
        errors = evaluate.errors(lambda p: table[tuple(p)], self.params, self.refs)
        # Each error is |0.1 i ref| / |ref| = 0.1 i up to a few roundings.
        np.testing.assert_allclose(errors, [0.0, 0.1, 0.2], rtol=1e-14, atol=1e-16)

    def test_two_callables_with_the_same_arrays_give_identical_errors(self):
        def solver_like(p):
            return self.refs[int(np.argmin(np.abs(self.params[:, 0] - p[0])))] + p[1] * 1e-6

        stored = {tuple(p): solver_like(p) for p in self.params}
        first = evaluate.errors(solver_like, self.params, self.refs)
        second = evaluate.errors(lambda p: stored[tuple(p)].copy(), self.params, self.refs)
        np.testing.assert_array_equal(first, second)

    def test_count_mismatch_raises(self):
        with self.assertRaises(ValueError):
            evaluate.errors(lambda p: self.refs[0], self.params, self.refs[:2])


class PassesTest(unittest.TestCase):
    def setUp(self):
        self.errors = np.array([1e-3] * 19 + [5e-2])

    def test_worst_case_rule(self):
        self.assertTrue(evaluate.passes(self.errors, 5e-2, "worst"))
        self.assertFalse(evaluate.passes(self.errors, 4.9e-2, "worst"))
        self.assertFalse(evaluate.passes(self.errors, 1e-3, "worst"))

    def test_quantile_rule(self):
        # numpy's linear quantile at 0.9 lies between the 18th and 19th sorted values, both exactly 1e-3.
        self.assertTrue(evaluate.passes(self.errors, 1e-3, "quantile", 0.9))
        self.assertFalse(evaluate.passes(self.errors, 9e-4, "quantile", 0.9))
        self.assertFalse(evaluate.passes(self.errors, 1e-3, "quantile", 1.0))

    def test_unknown_rule_raises(self):
        with self.assertRaisesRegex(ValueError, "unknown rule"):
            evaluate.passes(self.errors, 1e-3, "mean")

    def test_lower_quantile_lets_exactly_one_set_miss(self):
        # The linear 0.95 quantile of 20 errors is 0.009 + 0.05 * (0.05 - 0.009) = 0.01105, above the target;
        # the lower one is the second-largest error, 0.009.
        errors = np.array([0.005] * 18 + [0.009, 0.05])
        self.assertFalse(evaluate.passes(errors, 1e-2, "quantile", 0.95))
        self.assertFalse(evaluate.passes(errors, 1e-2, "quantile", 0.95, "linear"))
        self.assertTrue(evaluate.passes(errors, 1e-2, "quantile", 0.95, "lower"))
        # A second miss fails the lower rule as well.
        errors[0] = 0.02
        self.assertFalse(evaluate.passes(errors, 1e-2, "quantile", 0.95, "lower"))
        # Over 12 validation errors the lower 0.95 quantile is also the second largest.
        twelve = np.array([0.001] * 10 + [0.008, 0.5])
        self.assertTrue(evaluate.passes(twelve, 1e-2, "quantile", 0.95, "lower"))
        self.assertFalse(evaluate.passes(twelve, 7e-3, "quantile", 0.95, "lower"))

    def test_the_worst_rule_ignores_the_quantile_method(self):
        self.assertFalse(evaluate.passes(self.errors, 4.9e-2, "worst", 0.95, "lower"))

    def test_unknown_quantile_method_raises(self):
        with self.assertRaisesRegex(ValueError, "unknown quantile method"):
            evaluate.passes(self.errors, 1e-3, "quantile", 0.95, "nearest")


class RuleLabelTest(unittest.TestCase):
    def test_labels(self):
        self.assertEqual(evaluate.rule_label("worst"), "worst")
        self.assertEqual(evaluate.rule_label("worst", 0.95, "lower"), "worst")
        # The linear quantile keeps the wording of the records made before the method option.
        self.assertEqual(evaluate.rule_label("quantile", 0.9), "quantile 0.9")
        self.assertEqual(evaluate.rule_label("quantile", 0.95, "lower"), "quantile 0.95, lower")


if __name__ == "__main__":
    unittest.main()
