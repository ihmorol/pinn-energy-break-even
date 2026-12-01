"""Tests for scripts/train_pinn.py, run as a subprocess on the W0 fixture in a temporary root with fake counters."""

import hashlib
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
import torch

from pinn_energy_break_even import pinn, problems
from test_measure import ROOT, fake_powercap, ledger, make_root, records, write_config

W0 = (ROOT / "configs" / "w0-problem.toml").read_text(encoding="utf-8")
# The fixture ends in its [train] table, so the script's own keys land there.
TRAIN = (ROOT / "tests" / "fixtures" / "w0-pinn.toml").read_text(encoding="utf-8") + (
    'threads = 1\nreferences_path = "references.npz"\ntarget_relative_l2 = 1.0e-2\n'
)
SEED = 3
# The run ID that run_script(..., at=PAST) gives, so a test can make its folder first.
PAST, PAST_ID = "2026-12-01T12:00:00", "20261201T120000Z"


def run_script(name, *args, at=None):
    """Run scripts/<name> in a subprocess; with at, the run starts at that UTC time."""
    script = str(ROOT / "scripts" / name)
    code = [script]
    if at is not None:
        code = ["-c", (
            "import datetime, runpy, sys\nfrom unittest import mock\nfrom pinn_energy_break_even import measure\n"
            f"now = datetime.datetime.fromisoformat({at!r}).replace(tzinfo=datetime.timezone.utc)\n"
            "sys.argv = sys.argv[1:]\n"
            "with mock.patch.object(measure, '_utc_now', return_value=now):\n"
            "    runpy.run_path(sys.argv[0], run_name='__main__')\n"
        ), script]
    return subprocess.run(
        [sys.executable, "-B", *code, *map(str, args)],
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")}, capture_output=True, text=True, timeout=300,
    )


def options(name):
    """The long options that scripts/<name> --help lists."""
    done = run_script(name, "--help")
    if done.returncode != 0:
        raise RuntimeError(done.stderr)
    return set(re.findall(r"--[a-z-]+", done.stdout))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def w0_root(folder, train=TRAIN):
    """Temporary root with fake counters, a training config and W0 validation references without held-out keys."""
    root = make_root(folder)
    powercap = fake_powercap(root / "powercap", {"package-0": 1000, "core": 500})
    config = write_config(root, powercap, kind="training", extra=train + W0)
    cfg = tomllib.loads(config.read_text(encoding="utf-8"))
    problem = problems.load_problem(cfg)
    G = problems.output_grid(cfg, problem)
    h = problems.parameter_sets(cfg)["val"]
    rise = np.array([problems.w0_exact(G[:, 2], row, problem) for row in h])
    np.savez(root / "references.npz", val_h=h, val_rise_k=rise, coords_m=G)
    return root, config


def train(root, config, at=None):
    return run_script("train_pinn.py", "--config", config, "--root", root, "--seed", SEED, at=at)


class TrainPinnTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root, cls.config = w0_root(Path(cls.enterClassContext(tempfile.TemporaryDirectory())))
        cls.done = train(cls.root, cls.config)

    def test_help(self):
        self.assertEqual(options("train_pinn.py"), {"--help", "--config", "--root", "--seed"})

    def test_writes_one_record_with_four_windows_a_history_and_the_model_hash(self):
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        [record] = records(self.root)
        self.assertEqual((record["status"], record["run_kind"], record["method"]), ("completed", "training", "pinn"))
        self.assertEqual(record["training_seed"], SEED)
        self.assertEqual(record["environment"]["threads"]["torch"], 1)
        self.assertEqual(record["accuracy"]["target_relative_l2"], 1.0e-2)
        self.assertIsNone(record["accuracy"]["passes"])
        self.assertIn(record["training"]["stop_reason"], {"budget_done", "lbfgs_converged", "optimizer_stalled"})
        self.assertEqual(set(record["training"]["phase_times_s"]), {"adam", "lbfgs"})
        windows = [record["measurement"]["setup"], record["measurement"]["training"], *record["phases"].values()]
        self.assertEqual(set(record["phases"]), {"adam", "lbfgs", "validation"})
        for window in windows:
            self.assertEqual(set(window["energy_j"]), {"package-0", "core"})
            self.assertGreater(window["elapsed_s"], 0)
        self.assertEqual(record["measurement"]["setup"]["source_kind"], "counter")
        self.assertEqual(record["measurement"]["training"]["source_kind"], "counter")

        for artifact in record["raw_artifacts"]:
            self.assertEqual(sha256(self.root / artifact["path"]), artifact["sha256"], artifact["path"])
        model = self.root / record["model_path"]
        self.assertEqual(sha256(model), record["model_sha256"])
        cfg = tomllib.loads(self.config.read_text(encoding="utf-8"))
        sp = pinn.scaled(problems.load_problem(cfg), cfg["pinn"])
        pinn.Model(cfg["pinn"], sp, 0).load_state_dict(torch.load(model, weights_only=True))

        saved = json.loads((self.root / record["training"]["history_path"]).read_text(encoding="utf-8"))
        self.assertEqual(sum(e["phase"] == "adam" for e in saved["history"]), cfg["train"]["adam_steps"])
        # The validation window recomputes the best state's errors along the same path as pinn.train.
        self.assertEqual(max(saved["val_errors"]), saved["val_error"])
        [checks_path] = [a["path"] for a in record["raw_artifacts"] if a["path"].endswith("/checks.json")]
        checks = json.loads((self.root / checks_path).read_text(encoding="utf-8"))
        self.assertEqual(len(checks), sum("val_error" in e for e in saved["history"]))
        for check in checks:
            self.assertEqual(set(check["energy_j"]), {"package-0", "core"})
            self.assertGreater(check["elapsed_s"], 0)
        self.assertEqual({row["source_kind"] for row in ledger(self.root)}, {"counter"})

    def test_reads_no_held_out_references(self):
        self.assertEqual(options("train_pinn.py"), {"--help", "--config", "--root", "--seed"})
        self.assertNotIn("heldout", (ROOT / "scripts" / "train_pinn.py").read_text(encoding="utf-8"))
        # The references file of the shared run has no held-out keys, and that run completed.
        with np.load(self.root / "references.npz") as refs:
            self.assertEqual(set(refs.files), {"val_h", "val_rise_k", "coords_m"})
        self.assertEqual(self.done.returncode, 0, self.done.stderr)

    def test_same_seed_and_config_give_the_same_history_file(self):
        root, config = w0_root(Path(self.enterContext(tempfile.TemporaryDirectory())))
        done = train(root, config)
        self.assertEqual(done.returncode, 0, done.stderr)
        [first], [second] = records(self.root), records(root)
        self.assertEqual(
            sha256(self.root / first["training"]["history_path"]), sha256(root / second["training"]["history_path"])
        )

    def test_nan_loss_gives_a_failed_diverged_record_and_ledger_rows(self):
        nan = TRAIN.replace("weights = { pde = 1.0,", "weights = { pde = nan,")
        self.assertNotEqual(nan, TRAIN)
        root, config = w0_root(Path(self.enterContext(tempfile.TemporaryDirectory())), train=nan)
        done = train(root, config)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("FloatingPointError", done.stderr)
        [record] = records(root)
        self.assertEqual((record["status"], record["training"]["stop_reason"]), ("failed", "diverged"))
        self.assertEqual(record["measurement"]["run"]["source_kind"], "counter")
        rows = ledger(root)
        self.assertEqual([row["measurement_boundary"] for row in rows], ["package-0", "core"])
        self.assertEqual({row["run_id"] for row in rows}, {record["run_id"]})

    def test_existing_run_folder_is_refused(self):
        root, config = w0_root(Path(self.enterContext(tempfile.TemporaryDirectory())))
        existing = root / "outputs" / f"{PAST_ID}-train-pinn-seed-{SEED}"
        existing.mkdir(parents=True)
        done = train(root, config, at=PAST)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("FileExistsError", done.stderr)
        self.assertEqual(list(existing.iterdir()), [])
        self.assertFalse((root / "experiments" / "records").exists())

    def test_exception_gives_a_failed_record(self):
        root, config = w0_root(Path(self.enterContext(tempfile.TemporaryDirectory())))
        (root / "references.npz").unlink()
        done = train(root, config)
        self.assertNotEqual(done.returncode, 0)
        [record] = records(root)
        self.assertEqual(record["status"], "failed")
        self.assertIn("references.npz", record["failure_or_stop_reason"])


if __name__ == "__main__":
    unittest.main()
