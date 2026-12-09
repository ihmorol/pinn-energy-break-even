"""Tests for scripts/verify_classical.py, run as a subprocess on configs/w0-verify.toml in a temporary root."""

import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_measure import ROOT, ledger, make_root, records


class VerifyClassicalTest(unittest.TestCase):
    def test_writes_one_record_with_grids_errors_and_orders(self):
        root = make_root(Path(self.enterContext(tempfile.TemporaryDirectory())))
        config = root / "configs" / "w0-verify.toml"
        config.parent.mkdir()
        shutil.copyfile(ROOT / "configs" / "w0-verify.toml", config)
        done = subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts" / "verify_classical.py"), "--config", config, "--root", root],
            env={**os.environ, "PYTHONPATH": str(ROOT / "src")}, capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        [record] = records(root)
        self.assertEqual((record["status"], record["run_kind"]), ("completed", "verification"))
        self.assertEqual(record["environment"]["threads"]["OMP_NUM_THREADS"], 1)
        [artifact] = record["raw_artifacts"]
        path = root / artifact["path"]
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), artifact["sha256"])
        self.assertEqual(record["accuracy"]["errors_path"], artifact["path"])
        cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
        inside = {f"w0_edges_inside_cells_{i}" for i in range(1, 11)}
        self.assertEqual(set(cases), {"manufactured_one_layer", "manufactured_layered", "w0_edges_on_faces", *inside})
        for name, case in cases.items():
            self.assertGreaterEqual(len(case["n_cells"]), 3, name)
            self.assertEqual(len(case["errors"]), len(case["n_cells"]), name)
            self.assertEqual(len(case["orders"]), len(case["n_cells"]) - 1, name)
            self.assertTrue(all(math.isfinite(v) for v in case["errors"] + case["orders"]), name)
            self.assertIn(name, record["notes"])
            # Gate V on the committed config: every observed order is at least 1.9.
            self.assertTrue(all(o >= 1.9 for o in case["orders"]), (name, case["orders"]))
        # Each misaligned sequence keeps both heat-layer edges (at 5n/11 and 6n/11 cells) at one fraction of a cell.
        for name in inside:
            fractions = {(round(5 * n / 11 % 1, 9), round(6 * n / 11 % 1, 9)) for _, _, n in cases[name]["n_cells"]}
            self.assertEqual(len(fractions), 1, name)
            self.assertNotIn(0.0, next(iter(fractions)), name)
        self.assertEqual([row["source_kind"] for row in ledger(root)], ["unavailable"])


if __name__ == "__main__":
    unittest.main()
