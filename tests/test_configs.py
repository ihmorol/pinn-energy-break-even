"""Check that per-purpose configs share one problem definition, and the W0 values."""

import tempfile
import tomllib
import unittest
from pathlib import Path

import numpy as np

from pinn_energy_break_even import problems

CONFIGS = Path(__file__).resolve().parents[1] / "configs"
SHARED = ("problem", "params", "grid_out")


def read(path):
    return tomllib.loads(path.read_text(encoding="utf-8"))


def drifted(folder):
    """(file name, table) for every <workload>-*.toml whose shared tables differ from <workload>-problem.toml."""
    found = []
    for base in sorted(folder.glob("*-problem.toml")):
        shared = read(base)
        for path in sorted(folder.glob(base.name.replace("-problem.toml", "-*.toml"))):
            cfg = read(path)
            found += [(path.name, table) for table in SHARED if cfg.get(table) != shared[table]]
    return found


class SharedTablesTest(unittest.TestCase):
    def test_every_config_copies_its_problem_tables(self):
        self.assertTrue((CONFIGS / "w0-problem.toml").is_file())
        self.assertEqual(drifted(CONFIGS), [])

    def test_a_drifted_or_missing_table_is_found(self):
        base = (CONFIGS / "w0-problem.toml").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "w0-problem.toml").write_text(base, encoding="utf-8")
            (folder / "w0-train.toml").write_text(base.replace("n_val = 8", "n_val = 9"), encoding="utf-8")
            (folder / "w0-gate.toml").write_text(base.replace("[grid_out]", "[grid_other]"), encoding="utf-8")
            self.assertEqual(drifted(folder), [("w0-gate.toml", "grid_out"), ("w0-train.toml", "params")])


class W0ValuesTest(unittest.TestCase):
    def test_w0_matches_model_equations_section_4_1(self):
        problem = problems.load_problem(read(CONFIGS / "w0-problem.toml"))
        mm = 1e-3
        # Each value is one mm-to-m product, so at most one rounding step.
        np.testing.assert_allclose(problem["size_m"], np.array([1.0, 1.0, 0.55]) * mm, rtol=1e-15)
        np.testing.assert_array_equal(problem["k_w_per_mk"], [0.1])
        x0, x1, y0, y1, z0, z1, q = problem["sources"][0]
        self.assertEqual(len(problem["sources"]), 1)
        self.assertEqual((x0, x1, y0, y1), (0.0, problem["size_m"][0], 0.0, problem["size_m"][1]))
        np.testing.assert_allclose([z0, z1], np.array([0.25, 0.30]) * mm, rtol=1e-15)
        # q times the layer volume: a few roundings, and 0.30 - 0.25 in binary loses a few more bits.
        self.assertAlmostEqual(q * (x1 - x0) * (y1 - y0) * (z1 - z0) / 0.000625, 1.0, delta=1e-12)
        np.testing.assert_array_equal(problem["h_box"], [[333.33, 1000.0], [333.33, 1000.0]])
        self.assertEqual(problem["t_amb_k"], 298.15)


if __name__ == "__main__":
    unittest.main()
