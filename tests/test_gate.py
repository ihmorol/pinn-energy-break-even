"""Tests for scripts/gate.py, run as a subprocess on configs/w0-gate.toml in a temporary root with fake counters."""

import datetime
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

from pinn_energy_break_even import classical, pinn, problems
from test_measure import ROOT, fake_powercap, make_root, records, write_config

sys.path.insert(0, str(ROOT / "scripts"))
from run_w1 import toml_value  # noqa: E402

GATE_CONFIG = ROOT / "configs" / "w0-gate.toml"


def read(path):
    return tomllib.loads(Path(path).read_text(encoding="utf-8"))


def config_text(path, **changes):
    """Every table of a repository config but [run] and [measure], with the keys in changes replaced, as TOML text."""
    lines = []
    for name, table in read(path).items():
        if name not in ("run", "measure"):
            lines.append(f"\n[{name}]")
            lines += [f"{key} = {toml_value(value)}" for key, value in {**table, **changes.get(name, {})}.items()]
    return "\n".join(lines) + "\n"


def new_root(test):
    """A temporary repository root with a fake powercap tree."""
    root = make_root(Path(test.enterContext(tempfile.TemporaryDirectory())))
    fake_powercap(root / "powercap", {"package-0": 1000, "core": 500})
    return root


def run_script(name, *args, prefix=()):
    """Run scripts/<name> with args; prefix goes between the interpreter and the script."""
    return subprocess.run(
        [sys.executable, "-B", *prefix, str(ROOT / "scripts" / name), *map(str, args)],
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")}, capture_output=True, text=True, timeout=300,
    )


def write_references(path, cfg, heldout_rise_k):
    """references.npz in the shared format, with W0 exact rises for the validation set and the given held-out rises."""
    problem = problems.load_problem(cfg)
    G = problems.output_grid(cfg, problem)
    sets = problems.parameter_sets(cfg)
    val = np.array([problems.w0_exact(G[:, 2], h, problem) for h in sets["val"]])
    np.savez(path, val_h=sets["val"], val_rise_k=val, heldout_h=sets["heldout"], heldout_rise_k=heldout_rise_k, coords_m=G)


def classical_rise(cfg):
    """Rise in K on G (n, M) of the [classical] setting for every held-out row."""
    c, problem = cfg["classical"], problems.load_problem(cfg)
    G = problems.output_grid(cfg, problem)
    grid = classical.make_grid(problem, c["n_cells"])
    parts = classical.assemble_parts(problem, grid)
    setup = classical.prepare(parts, c["method"], c)
    rises = []
    for h in problems.parameter_sets(cfg)["heldout"]:
        x, _ = classical.solve(classical.system(parts, h), parts["b"], c["method"], setup, c["rtol"], c["maxiter"])
        rises.append(classical.interpolation(grid, G)(x))
    return np.array(rises)


def occupy_run_folders(root, tag, seconds):
    """Make outputs/<run-id>/ for every run ID with this tag in the next seconds, so start_run finds it taken."""
    now = datetime.datetime.now(datetime.timezone.utc)
    for s in range(seconds):
        (root / "outputs" / f"{now + datetime.timedelta(seconds=s):%Y%m%dT%H%M%SZ}-{tag}").mkdir(parents=True, exist_ok=True)


class GateTest(unittest.TestCase):
    def gate(self, root, refs_rise, **gate_changes):
        """Write references with these held-out rises, run gate.py once, and return its record and gate.json."""
        cfg = read(GATE_CONFIG)
        write_references(root / "references.npz", cfg, refs_rise)
        gate = {"references": "references.npz", **gate_changes.pop("gate", {})}
        config = write_config(root, root / "powercap", kind="gate", extra=config_text(GATE_CONFIG, gate=gate, **gate_changes))
        done = run_script("gate.py", "--config", config, "--root", root)
        self.assertEqual(done.returncode, 0, done.stderr)
        [record] = records(root)
        [artifact] = record["raw_artifacts"]
        data = (root / artifact["path"]).read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), artifact["sha256"])
        self.assertEqual(record["accuracy"]["errors_path"], artifact["path"])
        return record, json.loads(data)

    def test_pass_flags_under_both_rules_and_the_three_labels(self):
        cfg = read(GATE_CONFIG)
        rise = classical_rise(cfg)
        n, t = len(rise), cfg["gate"]["target"]
        low, one_high, high = np.full(n, t / 2), np.full(n, t / 2), np.full(n, 5 * t)
        # One bad parameter: the worst error fails, the 0.9 quantile and the mean pass.
        one_high[3] = 5 * t
        cases = [
            ("worst", low, True, "passed"),
            ("worst", one_high, False, "missed_some_parameters"),
            ("quantile", one_high, True, "passed"),
            ("quantile", high, False, "missed_target"),
        ]
        for rule, errors, passes, label in cases:
            with self.subTest(rule=rule, label=label):
                # rel_l2(r, r / (1 + e)) = e, so these references give the script exactly these errors.
                record, result = self.gate(new_root(self), rise / (1 + errors[:, None]), gate={"rule": rule, "quantile": 0.9})
                # The script repeats the same solves; thread count and CG rounding change them far below 1e-6.
                np.testing.assert_allclose(result["errors"], errors, rtol=1e-6)
                self.assertEqual((result["passes"], result["label"]), (passes, label))
                self.assertEqual(result["quantile_method"], "linear")
                self.assertEqual((record["status"], record["run_kind"], record["method"]), ("completed", "gate", "classical"))
                self.assertIs(record["accuracy"]["passes"], passes)
                self.assertEqual(record["accuracy"]["acceptance_rule"], "worst" if rule == "worst" else "quantile 0.9")
                self.assertEqual(record["accuracy"]["target_relative_l2"], t)
                self.assertTrue(record["notes"].startswith(f"{label}:"))
                self.assertEqual(result["setting"], cfg["classical"])
                for key, value in problems.record_hashes(cfg).items():
                    self.assertEqual(record[key], value)

    def test_lower_quantile_lets_one_held_out_set_miss(self):
        cfg = read(GATE_CONFIG)
        rise = classical_rise(cfg)
        n, t = len(rise), cfg["gate"]["target"]
        self.assertEqual(n, 20)
        # Sorted: 18 at t/2, then 0.9 t and 5 t. The linear 0.95 quantile is 0.9 t + 0.05 (5 t - 0.9 t) = 1.105 t,
        # above the target; the lower one is the second-largest error, 0.9 t.
        errors = np.full(n, t / 2)
        errors[3], errors[7] = 0.9 * t, 5 * t
        for method, passes, rule in (("linear", False, "quantile 0.95"), ("lower", True, "quantile 0.95, lower")):
            with self.subTest(method=method):
                gate = {"rule": "quantile", "quantile": 0.95, "quantile_method": method}
                record, result = self.gate(new_root(self), rise / (1 + errors[:, None]), gate=gate)
                np.testing.assert_allclose(result["errors"], errors, rtol=1e-6)
                self.assertEqual((result["quantile_method"], result["passes"]), (method, passes))
                self.assertIs(record["accuracy"]["passes"], passes)
                self.assertEqual(record["accuracy"]["acceptance_rule"], rule)

    def test_an_lu_setting_needs_no_rtol_or_maxiter(self):
        root = new_root(self)
        cfg = read(GATE_CONFIG)
        lu = {k: v for k, v in cfg["classical"].items() if k not in ("rtol", "maxiter")} | {"method": "lu"}
        problem = problems.load_problem(cfg)
        G = problems.output_grid(cfg, problem)
        grid = classical.make_grid(problem, lu["n_cells"])
        parts = classical.assemble_parts(problem, grid)
        heldout = problems.parameter_sets(cfg)["heldout"]
        rise = np.array([
            classical.interpolation(grid, G)(classical.solve(classical.system(parts, h), parts["b"], "lu", None, None, None)[0])
            for h in heldout
        ])
        error = cfg["gate"]["target"] / 2
        write_references(root / "references.npz", cfg, rise / (1 + error))
        extra = config_text(GATE_CONFIG, gate={"references": "references.npz"})
        # Replace the [classical] table, so rtol and maxiter are absent rather than set.
        head, rest = extra.split("\n[classical]\n")
        table = "\n".join(f"{key} = {json.dumps(value)}" for key, value in lu.items())
        extra = head + "\n[classical]\n" + table + "\n" + rest[rest.index("\n["):]
        config = write_config(root, root / "powercap", kind="gate", extra=extra)
        done = run_script("gate.py", "--config", config, "--root", root)
        self.assertEqual(done.returncode, 0, done.stderr)
        [record] = records(root)
        result = json.loads((root / record["accuracy"]["errors_path"]).read_text(encoding="utf-8"))
        np.testing.assert_allclose(result["errors"], error, rtol=1e-9)
        self.assertEqual(result["setting"], lu)
        self.assertEqual((record["solver"]["method"], record["solver"]["rtol"]), ("lu", None))
        self.assertEqual(result["label"], "passed")

    def test_pinn_record_holds_the_judged_model(self):
        root = new_root(self)
        cfg = read(GATE_CONFIG)
        problem = problems.load_problem(cfg)
        sp = pinn.scaled(problem, cfg["pinn"])
        model = pinn.Model(cfg["pinn"], sp, 0)
        torch.save(model.state_dict(), root / "model.pt")
        sha = hashlib.sha256((root / "model.pt").read_bytes()).hexdigest()
        theta = pinn.deploy(model, pinn.query_input(problems.output_grid(cfg, problem), sp))
        p = problems.p_from_h(problems.parameter_sets(cfg)["heldout"], problem) * pinn.MM_PER_M
        rise = np.array([pinn.rise_k(theta(row), problem).numpy() for row in p])
        error = cfg["gate"]["target"] / 2
        record, result = self.gate(
            root, rise / (1 + error), gate={"method": "pinn"}, model={"path": "model.pt", "sha256": sha}
        )
        # Same model and inputs in both processes; float64 rounding is far below 1e-9.
        np.testing.assert_allclose(result["errors"], error, rtol=1e-9)
        self.assertEqual((record["method"], record["model_sha256"], record["device_placement"]), ("pinn", sha, "cpu"))
        self.assertEqual((result["label"], record["accuracy"]["passes"]), ("passed", True))
        self.assertEqual(result["setting"], cfg["pinn"])

    def test_help_existing_run_folder_and_failed_record(self):
        root = new_root(self)
        done = run_script("gate.py", "--help")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("usage", done.stdout)

        extra = config_text(GATE_CONFIG, gate={"references": "missing.npz"})
        config = write_config(root, root / "powercap", kind="gate", extra=extra)
        done = run_script("gate.py", "--config", config, "--root", root)
        self.assertNotEqual(done.returncode, 0)
        [record] = records(root)
        self.assertEqual(record["status"], "failed")
        self.assertIn("missing.npz", record["failure_or_stop_reason"])

        occupy_run_folders(root, "gate-classical", 120)
        done = run_script("gate.py", "--config", config, "--root", root)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("FileExistsError", done.stderr)
        self.assertEqual(len(records(root)), 1)


class HeldOutReadersTest(unittest.TestCase):
    def test_only_the_reference_gate_and_trial_scripts_read_held_out_data(self):
        # Held-out rows come from parameter_sets(cfg)["heldout"] or the heldout_* keys of references.npz.
        # The count n_heldout is not held-out data: run_w1.py needs it to size a query block.
        readers = {p.name for p in (ROOT / "scripts").glob("*.py")
                   if re.search(r"(?<!n_)heldout", p.read_text(encoding="utf-8"))}
        self.assertEqual(readers - {"make_reference.py"}, {"gate.py", "run_trials.py"})


if __name__ == "__main__":
    unittest.main()
