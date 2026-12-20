"""Tests for scripts/make_reference.py, run as a subprocess on configs/w0-reference.toml in a temporary root."""

import datetime
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

import numpy as np

from pinn_energy_break_even import evaluate, problems
from test_measure import ROOT, fake_powercap, ledger, make_root, records


def load_script(name):
    """Import scripts/<name>.py as a module."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def script_root(folder, config_name, changes=()):
    """Temporary root with a fake counter tree and configs/<config_name>, pointed at the tree and edited by changes."""
    root = make_root(Path(folder))
    powercap = fake_powercap(root / "powercap", {"package-0": 1000, "core": 500})
    text = (ROOT / "configs" / config_name).read_text(encoding="utf-8")
    # The repository config names the pilot machine's counters (powercap or Windows Energy Meter); use the fakes.
    fake = f"powercap_root = {json.dumps(powercap.as_posix())}"
    text, count = re.subn(r'^(powercap_root = .*|counter_source = "windows-energy-meter")$', fake, text, flags=re.M)
    if count != 1:
        raise AssertionError(f"{config_name} has {count} counter source lines")
    for old, new in changes:
        if old not in text:
            raise AssertionError(f"{old!r} is not in {config_name}")
        text = text.replace(old, new)
    config = root / "configs" / config_name
    config.parent.mkdir()
    config.write_text(text, encoding="utf-8")
    return root, config


def run(script, *args):
    """Run scripts/<script>.py with args in a subprocess that sees the package."""
    return subprocess.run(
        [sys.executable, "-B", str(ROOT / "scripts" / f"{script}.py"), *map(str, args)],
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")}, capture_output=True, text=True, timeout=120,
    )


def artifacts(test, root, record):
    """Check every raw artifact hash against its file and return {file name: path}."""
    out = {}
    for artifact in record["raw_artifacts"]:
        path = root / artifact["path"]
        test.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), artifact["sha256"])
        out[path.name] = path
    return out


class ScriptChecks:
    """Acceptance check 5 for a script; subclasses set script, config_name, tag and failing_change."""

    def test_help_works(self):
        done = run(self.script, "--help")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("--config", done.stdout)

    def test_existing_run_folder_is_refused(self):
        root, config = script_root(self.enterContext(tempfile.TemporaryDirectory()), self.config_name)
        now = datetime.datetime.now(datetime.timezone.utc)
        # Run IDs have one-second steps, so taking every ID of the next two minutes covers the script's start.
        for s in range(120):
            (root / "outputs" / f"{now + datetime.timedelta(seconds=s):%Y%m%dT%H%M%SZ}-{self.tag}").mkdir(parents=True)
        done = run(self.script, "--config", config, "--root", root)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("FileExistsError", done.stderr)
        self.assertFalse((root / "experiments" / "records").exists())

    def test_exception_gives_failed_record(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        root, config = script_root(folder, self.config_name, [self.failing_change])
        done = run(self.script, "--config", config, "--root", root)
        self.assertNotEqual(done.returncode, 0)
        [record] = records(root)
        self.assertEqual(record["status"], "failed")
        self.assertTrue(record["failure_or_stop_reason"])
        self.assertEqual(len(ledger(root)), 2)


class MakeReferenceTest(ScriptChecks, unittest.TestCase):
    script, config_name, tag = "make_reference", "w0-reference.toml", "make-reference"
    failing_change = ('method = "refined"', 'method = "bogus"')

    @classmethod
    def setUpClass(cls):
        cls.root, config = script_root(cls.enterClassContext(tempfile.TemporaryDirectory()), cls.config_name)
        cls.done = run(cls.script, "--config", config, "--root", cls.root)
        cls.cfg = tomllib.loads(config.read_text(encoding="utf-8"))

    def setUp(self):
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        [self.record] = records(self.root)

    def test_references_are_within_their_own_estimate_and_hashes_match(self):
        self.assertEqual((self.record["status"], self.record["run_kind"]), ("completed", "reference"))
        files = artifacts(self, self.root, self.record)
        self.assertEqual(self.record["accuracy"]["reference_path"], "/".join(files["references.npz"].parts[-3:]))
        result = json.loads(files["refinement.json"].read_text(encoding="utf-8"))
        problem = problems.load_problem(self.cfg)
        sets = problems.parameter_sets(self.cfg)
        with np.load(files["references.npz"]) as f:
            refs = {k: f[k] for k in f.files}
        self.assertEqual(set(refs), {"val_h", "val_rise_k", "heldout_h", "heldout_rise_k", "coords_m"})
        self.assertTrue(all(a.dtype == np.float64 for a in refs.values()))
        np.testing.assert_array_equal(refs["coords_m"], problems.output_grid(self.cfg, problem))
        for name in ("val", "heldout"):
            np.testing.assert_array_equal(refs[f"{name}_h"], sets[name])
            exact = [problems.w0_exact(refs["coords_m"][:, 2], h, problem) for h in refs[f"{name}_h"]]
            errors = evaluate.errors(lambda h, e=iter(exact): next(e), refs[f"{name}_h"], refs[f"{name}_rise_k"])
            self.assertTrue(np.all(errors <= result[f"{name}_estimate"]), name)
        self.assertLessEqual(10 * self.record["accuracy"]["reference_error_allowance"], 1e-3)
        self.assertEqual(self.record["accuracy"]["reference_error_allowance"], result["allowance"])

    def test_validation_and_heldout_have_separate_windows(self):
        windows = self.record["phases"]
        self.assertEqual(set(windows), {"val_references", "heldout_references"})
        for window in windows.values():
            self.assertEqual(window["source_kind"], "counter")
            self.assertEqual(set(window["energy_j"]), {"package-0", "core"})
            self.assertGreater(window["elapsed_s"], 0)

    def test_solver_tolerance_change_is_recorded(self):
        result = json.loads(artifacts(self, self.root, self.record)["refinement.json"].read_text(encoding="utf-8"))
        # CG at rtol 1e-10 and 1e-11 on a 176-cell system: the change sits far below the refinement estimate.
        self.assertLess(result["rtol_change"], 1e-6)
        self.assertIn("rtol / 10", self.record["notes"])

    def test_too_coarse_grids_fail_and_write_no_reference(self):
        coarse = ("[[1, 1, 44], [1, 1, 88], [1, 1, 176]]", "[[1, 1, 11], [1, 1, 22], [1, 1, 44]]")
        root, config = script_root(self.enterContext(tempfile.TemporaryDirectory()), self.config_name, [coarse])
        done = run(self.script, "--config", config, "--root", root)
        self.assertNotEqual(done.returncode, 0)
        [record] = records(root)
        self.assertEqual(record["status"], "failed")
        self.assertIn("is not 10 times below the tightest target 0.001", record["failure_or_stop_reason"])
        self.assertIsNone(record["accuracy"]["reference_path"])
        self.assertEqual(set(artifacts(self, root, record)), {"refinement.json"})
        self.assertEqual(list(root.glob("outputs/*/references.npz")), [])

    def test_exact_method_gives_w0_exact_with_zero_error(self):
        exact = ('method = "refined"', 'method = "exact"')
        root, config = script_root(self.enterContext(tempfile.TemporaryDirectory()), self.config_name, [exact])
        done = run(self.script, "--config", config, "--root", root)
        self.assertEqual(done.returncode, 0, done.stderr)
        [record] = records(root)
        self.assertEqual(record["accuracy"]["reference_error_allowance"], 0.0)
        self.assertIn("zero by construction", record["notes"])
        problem = problems.load_problem(self.cfg)
        with np.load(artifacts(self, root, record)["references.npz"]) as f:
            z = f["coords_m"][:, 2]
            np.testing.assert_array_equal(f["val_rise_k"], [problems.w0_exact(z, h, problem) for h in f["val_h"]])

    def test_refinement_estimate_on_a_second_order_sequence(self):
        estimate = load_script("make_reference").refinement_estimate
        u, c = np.array([1.0, 2.0, 3.0]), np.array([1.0, -1.0, 0.5])
        rises = np.array([u + c / n**2 for n in (4, 8, 16)])
        value, order = estimate(rises, 2.0, 2.0, 1.25)
        # Exact second-order data, so only rounding separates the results from the closed forms.
        self.assertAlmostEqual(order, 2.0, delta=1e-9)
        self.assertAlmostEqual(value, 1.25 * np.linalg.norm(c / 256) / np.linalg.norm(rises[-1]), delta=1e-12)
        with self.assertRaisesRegex(ValueError, "does not converge"):
            estimate(rises[::-1], 2.0, 2.0, 1.25)


if __name__ == "__main__":
    unittest.main()
