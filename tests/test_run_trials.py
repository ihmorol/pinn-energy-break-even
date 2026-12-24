"""Tests for scripts/run_trials.py, run as a subprocess on configs/w0-trials.toml in a temporary root with fake counters."""

import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch

from pinn_energy_break_even import classical, pinn, problems
from test_gate import config_text, new_root, occupy_run_folders, read, run_script, toml_value
from test_measure import ROOT, fake_powercap, make_root, records, write_config

TRIALS_CONFIG = ROOT / "configs" / "w0-trials.toml"
TEMPLATE = json.loads((ROOT / "experiments" / "run-template.json").read_text(encoding="utf-8"))
CFG = read(TRIALS_CONFIG)
# A counter that gains 1 J per second, so every window holds energy and the warm-up block can be told apart.
FAKE_COUNTER = (
    "import runpy, sys, time\n"
    "from pinn_energy_break_even import measure\n"
    "start = time.perf_counter()\n"
    "measure._read_uj = lambda name, zone: int((time.perf_counter() - start) * 1e6)\n"
    "sys.argv = sys.argv[1:]\n"
    "runpy.run_path(sys.argv[0], run_name='__main__')\n"
)


def write_json(root, name, data):
    (root / "input").mkdir(exist_ok=True)
    (root / "input" / name).write_text(json.dumps(data), encoding="utf-8")
    return f"input/{name}"


def fake_record(root, name, kind, accuracy, **fields):
    """A record of this kind, completed unless fields say otherwise, under root/input/."""
    r = copy.deepcopy(TEMPLATE)
    r.update(is_template=False, run_id=name, status="completed", run_kind=kind)
    r.update(fields)
    r["accuracy"].update(accuracy)
    return write_json(root, f"{name}.json", r)


def write_inputs(root, orders=2.0, verify_status="completed", passes=True, model_sha256=None):
    """A verification record with these observed orders and a gate record of the config's setting for each method."""
    cases = {"cases": {name: {"orders": [orders, orders]} for name in CFG["trials"]["verify_cases"]}}
    errors_path = write_json(root, "verification.json", cases)
    fake_record(root, "verify", "verification", {"errors_path": errors_path}, status=verify_status)
    for table in ("classical", "pinn"):
        errors_path = write_json(root, f"gate-{table}-result.json", {"setting": CFG[table]})
        accuracy = {"target_relative_l2": CFG["trials"]["target"], "passes": passes, "errors_path": errors_path}
        fake_record(root, f"gate-{table}", "gate", accuracy, method=table, model_sha256=model_sha256,
                    **problems.record_hashes(CFG))
    return root


def run_trials(root, method, model=None, fake_counter=True, measure=None, **trial_changes):
    """Write a small trials config for this method, with extra [measure] keys, and run run_trials.py once."""
    trials = {
        "method": method, "queries_per_block": 3, "blocks": 2, "gap_s": [0.0, 0.01], "rise_discard_s": 0.01,
        "verify_record": "input/verify.json",
        "gate_record": "input/gate-pinn.json" if method == "pinn" else "input/gate-classical.json",
        **trial_changes,
    }
    extra = config_text(TRIALS_CONFIG, trials=trials, **({"model": model} if model else {}))
    config = write_config(root, root / "powercap", kind="trial", extra=extra)
    if measure:
        keys = "".join(f"{key} = {toml_value(value)}\n" for key, value in measure.items())
        config.write_text(config.read_text(encoding="utf-8").replace("[measure]\n", f"[measure]\n{keys}"), encoding="utf-8")
    prefix = ["-c", FAKE_COUNTER] if fake_counter else []
    return run_script("run_trials.py", "--config", config, "--root", root, prefix=prefix)


def output(root, record):
    """trials.json of a record, after checking its SHA-256."""
    [artifact] = record["raw_artifacts"]
    data = (root / artifact["path"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != artifact["sha256"]:
        raise AssertionError(f"{artifact['path']} does not match its SHA-256")
    return json.loads(data)


class TrialsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Train a tiny W0 PINN, then run one classical, one warm and one PINN trial with the same seed in one root."""
        problem = problems.load_problem(CFG)
        G = problems.output_grid(CFG, problem)
        val_h = problems.parameter_sets(CFG)["val"]
        val = {"h": val_h, "rise_k": np.array([problems.w0_exact(G[:, 2], h, problem) for h in val_h]), "coords_m": G}
        sp = pinn.scaled(problem, CFG["pinn"])
        model = pinn.Model(CFG["pinn"], sp, 0)
        pinn.train(model, sp, read(ROOT / "tests" / "fixtures" / "w0-pinn.toml")["train"], 0, val)
        root = make_root(Path(cls.enterClassContext(tempfile.TemporaryDirectory())))
        fake_powercap(root / "powercap", {"package-0": 1000, "core": 500})
        torch.save(model.state_dict(), root / "model.pt")
        cls.sha = hashlib.sha256((root / "model.pt").read_bytes()).hexdigest()
        cls.root, cls.runs = write_inputs(root, model_sha256=cls.sha), {}
        for method in ("classical", "warm", "pinn"):
            done = run_trials(root, method, model={"path": "model.pt", "sha256": cls.sha})
            if done.returncode:
                raise RuntimeError(done.stderr)
            [cls.runs[method]] = [r for r in records(root) if r["method"] == method]

    def test_per_query_cost_is_block_total_over_k(self):
        record = self.runs["classical"]
        self.assertEqual((record["status"], record["run_kind"], record["device_placement"]), ("completed", "trial", "cpu"))
        blocks = record["measurement"]["query_blocks"]
        counted = [(b["index"], b["query_count"], b["source_kind"]) for b in blocks]
        self.assertEqual(counted, [(0, 3, "counter"), (1, 3, "counter")])
        for block, written in zip(blocks, output(self.root, record)["blocks"], strict=True):
            self.assertEqual((written["energy_j"], written["elapsed_s"]), (block["energy_j"], block["elapsed_s"]))
            self.assertGreater(block["energy_j"]["package-0"], 0)
            # The same division as in the script, so the floats match exactly.
            self.assertEqual(written["per_query"]["energy_j"], {n: e / 3 for n, e in block["energy_j"].items()})
            self.assertEqual(written["per_query"]["elapsed_s"], block["elapsed_s"] / 3)

    def test_warmup_block_is_not_in_the_totals(self):
        record = self.runs["classical"]
        blocks, summary = record["measurement"]["query_blocks"], record["measurement"]["query_block"]
        self.assertGreater(output(self.root, record)["warmup"]["energy_j"]["package-0"], 0)
        self.assertEqual(summary["query_count"], 6)
        # Sums in the same order as in the script, so the floats match exactly.
        self.assertEqual(summary["elapsed_s"], sum(b["elapsed_s"] for b in blocks))
        self.assertEqual(summary["energy_j"], {n: sum(b["energy_j"][n] for b in blocks) for n in blocks[0]["energy_j"]})

    def test_same_seed_gives_the_same_block_order(self):
        plans = []
        for method in ("classical", "warm", "pinn"):
            written = output(self.root, self.runs[method])
            plans.append([(b["order"], b["gap_s"]) for b in [written["warmup"], *written["blocks"]]])
            self.assertEqual(self.runs[method]["query_seed"], CFG["trials"]["seed"])
        self.assertEqual(plans[0], plans[1])
        self.assertEqual(plans[0], plans[2])
        # The seeded draws differ from block to block.
        self.assertEqual(len({tuple(order) for order, _ in plans[0]}), 3)

    def test_warm_start_from_the_pinn_takes_no_more_iterations_than_from_zero(self):
        cold, warm = (self.runs[m]["solver"]["iteration_counts"] for m in ("classical", "warm"))
        # One count per held-out row of the first block; trials.json has the count of every query.
        self.assertEqual(len(warm), 3)
        self.assertEqual([len(b["iterations"]) for b in output(self.root, self.runs["warm"])["blocks"]], [3, 3])
        self.assertTrue(all(w <= c for w, c in zip(warm, cold, strict=True)), f"warm {warm}, from zero {cold}")
        self.assertEqual(self.runs["warm"]["solver"]["rtol"], CFG["classical"]["rtol"])
        self.assertEqual(self.runs["warm"]["model_sha256"], self.sha)

    def test_warm_start_from_the_exact_discrete_solution_takes_zero_iterations(self):
        c, problem = CFG["classical"], problems.load_problem(CFG)
        parts = classical.assemble_parts(problem, classical.make_grid(problem, c["n_cells"]))
        setup = classical.prepare(parts, c["method"], c)
        for h in problems.parameter_sets(CFG)["heldout"]:
            A = classical.system(parts, h)
            exact = classical.splu(A.tocsc()).solve(parts["b"])
            _, iters = classical.solve(A, parts["b"], c["method"], setup, c["rtol"], c["maxiter"], exact)
            self.assertEqual(iters, 0)

    def test_pinn_trial_records_the_model_and_no_iterations(self):
        record = self.runs["pinn"]
        self.assertEqual((record["status"], record["model_sha256"], record["device_placement"]), ("completed", self.sha, "cpu"))
        self.assertEqual(record["solver"]["iteration_counts"], [])
        self.assertEqual(len(record["measurement"]["query_blocks"]), 2)


class QuietTest(unittest.TestCase):
    def test_a_trial_waits_for_idle_counters_and_names_the_blocks_that_another_program_disturbed(self):
        # The fake counters draw 1 W all the time; core stands for a device that this method does not use.
        for limit, warned in ((2.0, False), (0.5, True)):
            with self.subTest(limit=limit):
                root = write_inputs(new_root(self))
                done = run_trials(root, "classical", active_counters=["package-0"], measure={
                    "quiet_w": {"core": limit}, "quiet_window_s": 0.01, "quiet_wait_s": 0.05})
                self.assertEqual(done.returncode, 0, done.stderr)
                [record] = records(root)
                self.assertEqual([w.split(" (W)")[0].split(" after")[0] for w in record["warnings"]],
                                 ["not quiet", "another program used core in these blocks"] if warned else [])
                # Every block is kept, disturbed or not.
                self.assertEqual(len(record["measurement"]["query_blocks"]), 2)


class RefusalTest(unittest.TestCase):
    def assert_refused(self, root, reason, **trial_changes):
        done = run_trials(root, "classical", fake_counter=False, **trial_changes)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("refuses to start", done.stderr)
        self.assertIn(reason, done.stderr)
        self.assertFalse((root / "outputs").exists())
        self.assertFalse((root / "experiments" / "records").exists())

    def test_refuses_without_a_passing_gate_record(self):
        self.assert_refused(write_inputs(new_root(self)), "does not exist", gate_record="input/missing.json")
        self.assert_refused(write_inputs(new_root(self), passes=False), "passing classical gate record")

    def test_refuses_without_a_passing_verification_record(self):
        self.assert_refused(write_inputs(new_root(self)), "does not exist", verify_record="input/missing.json")
        self.assert_refused(write_inputs(new_root(self), verify_status="failed"), "completed verification record")
        self.assert_refused(write_inputs(new_root(self), orders=1.5), "gate V")


class ScriptTest(unittest.TestCase):
    def test_help_existing_run_folder_and_failed_record(self):
        root = write_inputs(new_root(self))
        done = run_script("run_trials.py", "--help")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("usage", done.stdout)

        done = run_trials(root, "classical", fake_counter=False, active_counters=["gpu-0"])
        self.assertNotEqual(done.returncode, 0)
        [record] = records(root)
        self.assertEqual(record["status"], "failed")
        self.assertIn("active_counters", record["failure_or_stop_reason"])

        occupy_run_folders(root, "trial-classical", 120)
        done = run_trials(root, "classical", fake_counter=False)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("FileExistsError", done.stderr)
        self.assertEqual(len(records(root)), 1)


if __name__ == "__main__":
    unittest.main()
