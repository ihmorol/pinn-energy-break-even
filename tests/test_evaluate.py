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


if __name__ == "__main__":
    unittest.main()
