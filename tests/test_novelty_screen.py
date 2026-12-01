import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs" / "reviews" / "2026-11-30-novelty-review" / "search"))

import screen  # noqa: E402


class NoveltyRoutesTest(unittest.TestCase):
    def test_decision_framework_for_neural_versus_classical_takes_nc4(self):
        title = "When to use physics-informed neural networks instead of finite element solvers: a decision framework"
        self.assertIn("NC4", screen.routes(title, "We give guidelines for practitioners."))

    def test_cost_prediction_against_classical_solver_takes_nc3(self):
        abstract = "A cost model predicts the break-even of a neural operator against a finite element solver."
        self.assertIn("NC3", screen.routes("Predicting surrogate payoff", abstract))

    def test_neural_initial_guess_for_multigrid_takes_nc5(self):
        abstract = "A neural network provides the initial guess for a multigrid iterative solver of the Poisson equation."
        self.assertIn("NC5", screen.routes("Learned warm starts", abstract))

    def test_pinn_benchmark_against_fem_takes_nc2(self):
        abstract = "We benchmark PINNs against the finite element method on runtime and accuracy for five PDEs."
        self.assertIn("NC2", screen.routes("A PINN benchmark", abstract))

    def test_unrelated_record_is_dropped(self):
        self.assertEqual(screen.routes("Gaussian process regression for traffic counts", "No differential equations."), [])


if __name__ == "__main__":
    unittest.main()
