"""Tests for scripts/run_w1.py: the choices between runs, and the whole W1 order on a tiny W0 case with fake counters.

The tiny case checks the plumbing, not accuracy or energy. One recipe diverges, and the PINN passes the loose target and
misses the tight one. The run is cut off twice: a training is killed, as by a power loss, and the script stops inside a
trial group. The third call must finish it, and a fourth must find every step done.
"""

import collections
import csv
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import tomllib
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from pinn_energy_break_even import classical, problems
from test_end_to_end import E2E, W0
from test_gate import run_script
from test_measure import ROOT, fake_powercap, ledger, make_root, records
from test_run_queue import git
from test_run_trials import FAKE_COUNTER

sys.path.insert(0, str(ROOT / "scripts"))
import run_queue  # noqa: E402
import run_w1  # noqa: E402

LOOSE, TIGHT = 1.0, 0.02
RECIPES = 'recipes = [{ name = "start" }, { name = "diverges", train = { lr = 1e200 } }]\n'


def fixture(name):
    return tomllib.loads((E2E / f"{name}.toml").read_text(encoding="utf-8"))


def write_settings(root):
    """configs/tiny-run.toml and its source configs under root, from the end-to-end fixtures; returns its path."""
    configs = root / "configs"
    configs.mkdir()
    shutil.copyfile(ROOT / "configs" / "w0-verify.toml", configs / "w0-verify.toml")
    shared = tomllib.loads(W0)
    meters = {"powercap_root": (root / "powercap").as_posix(), "zones": ["package-0", "core"], "gpu": False,
              "poll_s": 0.1, "idle_s": 0.05}
    targets = {"targets": [LOOSE, TIGHT]}
    for name in ("reference", "sweep"):
        tables = fixture(name)
        tables["gate"].update(targets)
        (configs / f"{name}.toml").write_text(run_w1.toml({**tables, **shared}), encoding="utf-8")
    no_meters = {"zones": [], "gpu": False, "poll_s": 1.0, "no_energy_claim_kinds": ["analysis"]}
    tables = {"run": {"kind": "analysis"}, "measure": no_meters, **fixture("analyze")}
    tables["analysis"]["agreement_factor"] = 2.0
    (configs / "analyze.toml").write_text(run_w1.toml(tables), encoding="utf-8")
    trials = fixture("trials")["trials"]
    made_by_the_run = ("targets", "counters", "sweep_path", "references_path", "recipes", "fixed_j", "fixed_s")
    predict = {k: v for k, v in fixture("predict")["predict"].items() if k not in made_by_the_run}
    pinn = {"pinn": {**fixture("pinn")["pinn"], "query_dtype": "float32", "query_chunk": 16}}
    settings = {
        "sources": {"verify": "configs/w0-verify.toml", "reference": "configs/reference.toml",
                    "sweep": "configs/sweep.toml", "analyze": "configs/analyze.toml", "other_tuning": []},
        "cap": {"hours": 1.0, "kilojoules": 100.0},
        "backup": {"push": True},
        "protocol": {"retry_policy": "test"},
        "measure": meters,
        **pinn,
        **fixture("train"),
        "seeds": {"search": 0, "full": [1]},
        "predict": predict,
        "classical": {"output_dtype": "float32"},
        "gate": {**targets, "safety": 1.0, "rule": "worst", "quantile": 0.95, "threads": 1},
        "trials": {"placements": ["cpu"], "pinn_threads": 1, "blocks": 2, "min_block_s": 0.02, "margin": 1.3,
                   "gap_s": [0.0, 0.01], "gpu_rise_discard_s": 0.0, "min_order": trials["min_order"],
                   "verify_cases": trials["verify_cases"]},
        **shared,
    }
    path = configs / "tiny-run.toml"
    path.write_text(RECIPES + run_w1.toml(settings), encoding="utf-8")
    return path


def run_step(step, root):
    """run_queue.run_step with the clock counters of the trial tests."""
    seed = ["--seed", step["seed"]] if step["seed"] is not None else []
    done = run_script(f"{step['script']}.py", "--config", root / step["config"], "--root", root, *seed,
                      prefix=["-c", FAKE_COUNTER])
    if done.returncode and "FloatingPointError" not in done.stderr:
        raise AssertionError(f"{step}: {done.stderr}")
    return done.returncode, False


class Cut(Exception):
    """The driver ends here, as in a power loss."""


def kill_training(step, root):
    """Start the starting recipe for real, kill it once its trace has an energy row, and leave a damaged ledger."""
    if "tune-start" not in step["config"]:
        return run_step(step, root)
    command = [sys.executable, "-B", "-c", FAKE_COUNTER, str(ROOT / "scripts" / "train_pinn.py")]
    command += ["--config", str(root / step["config"]), "--root", str(root), "--seed", "0"]
    child = subprocess.Popen(command, env={**os.environ, "PYTHONPATH": str(ROOT / "src")})
    traces, deadline = [], time.monotonic() + 120
    while not any(line.endswith(",") for t in traces for line in t.read_text(encoding="utf-8").splitlines()[1:]):
        if child.poll() is not None or time.monotonic() > deadline:
            raise AssertionError("the training ended before it could be killed")
        time.sleep(0.05)
        traces = list((root / "outputs").glob("*-train-pinn-seed-0/power.csv"))
    child.kill()
    child.wait()
    with traces[0].open("ab") as file:
        file.write(b"9.9,1\0\0\0")
    with (root / "experiments" / "study-energy.csv").open("a", encoding="utf-8") as file:
        file.write("half a row")
    lock = root / ".git" / "index.lock"
    lock.touch()
    for path in (lock, *traces[0].parent.iterdir()):
        os.utime(path, (time.time() - 3600,) * 2)
    raise Cut


def cut_in_trials(step, root):
    if step["config"].endswith("group-1-pinn-cpu-1.toml"):
        raise Cut
    return run_step(step, root)


class ChoiceTest(unittest.TestCase):
    def test_recipe_is_the_cheapest_that_meets_the_target_or_else_the_most_accurate(self):
        tuned = {"a": (5.0, 0.004), "b": (3.0, 0.009), "c": (1.0, 0.02), "gone": (0.1, None)}
        self.assertEqual(run_w1.pick_recipe(tuned, 0.01, lambda joules: joules), "b")
        self.assertEqual(run_w1.pick_recipe(tuned, 0.001, lambda joules: joules), "a")
        self.assertIsNone(run_w1.pick_recipe({"gone": (0.1, None)}, 0.01, lambda joules: joules))

    def test_block_size_covers_every_held_out_row_and_lasts_long_enough(self):
        t = {"min_block_s": 5.0, "margin": 1.3}
        for per_query_s in (0.0004, 0.012, 0.25, 3.0):
            k = run_w1.block_size(per_query_s, t, 20)
            self.assertEqual(k % 20, 0)
            self.assertGreaterEqual(k * per_query_s, 6.5)
            self.assertTrue(k == 20 or (k - 20) * per_query_s < 6.5)

    def test_settings_start_with_the_base_recipe_and_survive_a_round_trip(self):
        cfg = tomllib.loads((ROOT / "configs" / "w1-run.toml").read_text(encoding="utf-8"))
        self.assertEqual(cfg["recipes"][0], {"name": "start"})
        tables = {k: v for k, v in cfg.items() if k != "recipes"} | {"predict": {"recipes": cfg["recipes"]}}
        self.assertEqual(tomllib.loads(run_w1.toml(tables)), tables)

    def test_the_loss_weight_follows_from_the_size_of_the_terms(self):
        cfg = tomllib.loads((ROOT / "configs" / "w1-run.toml").read_text(encoding="utf-8"))
        problem = problems.load_problem(cfg)
        # Every source edge is a multiple of 0.01 mm, so the tile centres of the heat layer give mean(s^2) exactly.
        x = (np.arange(100) + 0.5) * 1e-5
        X, Y = np.meshgrid(x, x, indexing="ij")
        q = sum(r[6] * ((r[0] < X) & (X < r[1]) & (r[2] < Y) & (Y < r[3])) for r in problem["sources"])
        s = q / 1e6 / (cfg["pinn"]["k_ref_w_per_mk"] * problem["dt_ref_k"])
        # Training draws equal points in each of the three layers, and only the middle one has sources.
        mean_s2 = np.mean(s**2) / 3
        grid = classical.make_grid(problem, [25, 25, 22])
        parts = classical.assemble_parts(problem, grid)
        table = {"amg_kind": "smoothed_aggregation", "amg_cycle": "V", "amg_reuse": "fixed"}
        setup = classical.prepare(parts, "cg_amg", table)
        rises = [classical.solve(classical.system(parts, h), parts["b"], "cg_amg", setup, 1e-6, 1000)[0]
                 for h in problems.parameter_sets(cfg)["val"]]
        ratio = mean_s2 / np.mean((np.array(rises) / problem["dt_ref_k"]) ** 2)
        self.assertAlmostEqual(ratio, 683, delta=7)
        [weights] = [r["train"]["weights"] for r in cfg["recipes"] if r["name"] == "residual"]
        self.assertEqual(weights.pop("pde"), 1.0)
        self.assertEqual(set(weights.values()), {float(f"{ratio:.0e}")})


    def test_a_missing_gpu_stops_the_run_at_the_start(self):
        for answer, stops in (("\n", True), ("NVIDIA GeForce RTX 3070\n", False)):
            done = subprocess.CompletedProcess([], 0, stdout=answer)
            with mock.patch.object(run_w1.subprocess, "run", return_value=done) as asked:
                run_w1.need_gpu({"cpu"})
                asked.assert_not_called()
                if stops:
                    with self.assertRaisesRegex(SystemExit, "need a GPU"):
                        run_w1.need_gpu({"cuda"})
                else:
                    run_w1.need_gpu({"cuda"})

    def test_a_changed_gpu_limit_stops_the_run_before_any_step(self):
        for watts, stops in ((100.001, False), (220.0, True)):
            nvml = mock.Mock(nvmlDeviceGetPowerManagementLimit=lambda handle: watts * 1e3)
            with self.subTest(watts=watts), mock.patch.object(run_w1.measure, "_open_gpu", return_value=(nvml, None)):
                m = {"gpu_index": 0, "gpu_limit_w": 100.0}
                if stops:
                    with self.assertRaisesRegex(SystemExit, "220 W.*nvidia-smi -pl 100"):
                        run_w1.need_gpu_limit(m)
                else:
                    run_w1.need_gpu_limit(m)
                nvml.nvmlShutdown.assert_called_once()

    def test_every_pinn_step_of_w1_is_set_to_the_gpu(self):
        cfg = tomllib.loads((ROOT / "configs" / "w1-run.toml").read_text(encoding="utf-8"))
        devices = {r.get("pinn", {}).get("device", cfg["pinn"]["device"]) for r in cfg["recipes"]}
        self.assertEqual(devices | set(cfg["trials"]["placements"]), {"cuda"})


class WholeRunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = cls.root = make_root(Path(cls.enterClassContext(tempfile.TemporaryDirectory())).resolve())
        fake_powercap(root / "powercap", {"package-0": 0, "core": 0})
        cls.path = write_settings(root)
        (root / ".gitignore").write_text("/outputs/\n", encoding="utf-8")
        for args in (("init", "-q"), ("config", "user.name", "W1 Test"),
                     ("config", "user.email", "w1-test@example.invalid"), ("checkout", "-q", "-b", "records"),
                     ("add", "-A"), ("commit", "-q", "-m", "start")):
            git(root, *args)
        cls.remote = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        git(cls.remote, "init", "-q", "--bare")
        git(root, "remote", "add", "origin", str(cls.remote))
        cls.enterClassContext(mock.patch.object(sys, "argv", ["run_w1.py", "--config", str(cls.path), "--root", str(root)]))
        for cut in (kill_training, cut_in_trials):
            with mock.patch.object(run_queue, "run_step", cut):
                try:
                    run_w1.main()
                except Cut:
                    continue
                raise AssertionError(f"{cut.__name__} did not cut the run")
        with mock.patch.object(run_queue, "run_step", run_step):
            run_w1.main()
        cls.records = records(root)

    def result(self, target):
        """analysis.json of the one analysis at this target."""
        [r] = [r for r in self.records if f"-analyze-{target}-" in r["config_path"]]
        return json.loads((self.root / "experiments" / "tiny-run" / r["run_id"] / "analysis.json").read_text("utf-8"))

    def test_every_step_ran_once_and_is_committed(self):
        kinds = collections.Counter((r["run_kind"], r["status"]) for r in self.records)
        self.assertEqual(kinds, {
            ("verification", "completed"): 1, ("reference", "completed"): 1, ("sweep", "completed"): 1,
            ("tuning", "completed"): 1, ("tuning", "failed"): 1, ("tuning", "stopped"): 1,
            ("prediction", "completed"): 1, ("training", "completed"): 1, ("gate", "completed"): 6,
            # One more than the two groups need: the first trial of the group that was cut in two.
            ("trial", "completed"): 7,
            ("analysis", "completed"): 2,
        })
        self.assertFalse(any(r["config_path"].startswith("configs/tiny") and r["config_path"] not in
                             git(self.root, "ls-files").splitlines() for r in self.records))
        self.assertEqual(git(self.root, "status", "--porcelain"), "")
        self.assertEqual({r["protocol"]["retry_policy"] for r in self.records if r["run_kind"] != "verification"
                          and r["run_kind"] != "analysis"}, {"test"})

    def test_a_killed_training_keeps_its_energy_and_is_not_charged_to_the_pinn(self):
        [stopped] = [r for r in self.records if r["status"] == "stopped"]
        window = stopped["measurement"]["run"]
        self.assertGreater(window["energy_j"]["package-0"], 0)
        # The clock counters gain 1 J per second; the damaged last row (9.9 s) is not used.
        self.assertLess(window["elapsed_s"], 9.9)
        self.assertIn("interrupted", stopped["failure_or_stop_reason"])
        rows = [row["run_id"] for row in ledger(self.root)]
        self.assertEqual(rows.count(stopped["run_id"]), 2)
        self.assertEqual(set(rows), {r["run_id"] for r in self.records})
        for r in self.records:
            if r["run_kind"] == "analysis":
                self.assertNotIn(stopped["run_id"], (self.root / r["config_path"]).read_text(encoding="utf-8"))

    def test_the_trials_of_a_target_come_from_one_uncut_group(self):
        [analysis] = [r for r in self.records if f"-analyze-{LOOSE}-" in r["config_path"]]
        used = tomllib.loads((self.root / analysis["config_path"]).read_text(encoding="utf-8"))["analysis"]["records"]
        steps = {r["run_id"]: r["config_path"] for r in self.records if r["run_kind"] == "trial"}
        groups = [steps[Path(p).stem] for p in used if Path(p).stem in steps]
        # Mirrored order, so a slow drift adds the same to both methods.
        self.assertEqual([g.split("-group-2-")[1] for g in sorted(groups, key={v: k for k, v in steps.items()}.get)],
                         ["classical-1.toml", "pinn-cpu-1.toml", "pinn-cpu-2.toml", "classical-2.toml"])

    def test_the_prediction_is_made_before_any_training_and_checked_against_the_trials(self):
        order = [r["run_kind"] for r in self.records]
        self.assertLess(order.index("prediction"), min(order.index(k) for k in ("tuning", "training", "gate", "trial")))
        [cell] = self.result(LOOSE)["cells"]
        for unit in ("J", "s"):
            check = cell["prediction_check"][unit]
            self.assertEqual(set(check["parts"]), {"s_p", "e_p", "s_c", "e_c"})
            self.assertIn(check["predicted_outcome"], {"crossing", "no_crossing", "too_close"})

    def test_files_for_the_paper_are_saved_and_pushed(self):
        self.assertEqual(git(self.remote, "rev-parse", "records"), git(self.root, "rev-parse", "HEAD"))
        folder = self.root / "experiments" / "tiny-run"
        with (folder / "runs.csv").open(encoding="utf-8", newline="") as file:
            rows = {row["run_id"]: row for row in csv.DictReader(file)}
        self.assertEqual(set(rows), {r["run_id"] for r in self.records})
        tracked = set(git(self.root, "ls-files", "experiments/tiny-run").splitlines())
        for r in self.records:
            here = {Path(p).name for p in tracked if Path(p).parent.name == r["run_id"]}
            self.assertIn("power.csv", here, r["run_id"])
            if r["run_kind"] == "tuning" and r["status"] == "completed":
                self.assertLessEqual({"model.pt", "history.json", "checks.json"}, here)
                self.assertGreater(float(rows[r["run_id"]]["val_error"]), 0)
                history = json.loads((folder / r["run_id"] / "history.json").read_text(encoding="utf-8"))["history"]
                self.assertEqual(set(history[0]["terms"]), {"pde", "top", "bottom"})
                self.assertEqual(max(history[0]["val_errors"]), history[0]["val_error"])
                trace = (folder / r["run_id"] / "power.csv").read_text(encoding="utf-8")
                for event in ("setup start", "training start", "training end", "validation end"):
                    self.assertIn(event, trace)
            if r["run_kind"] == "trial":
                block = json.loads((folder / r["run_id"] / "trials.json").read_text(encoding="utf-8"))["blocks"][0]
                self.assertEqual(len(block["query_s"]), len(block["order"]))
                self.assertLessEqual(sum(block["query_s"]), block["elapsed_s"])

    def test_a_step_that_failed_three_times_on_this_code_is_not_tried_again(self):
        study = run_w1.Study(self.path, self.root)
        step = {"script": "gate", "config": "configs/tiny-run-gate-broken.toml", "seed": None, "since": None}
        (self.root / step["config"]).write_text("# never read\n", encoding="utf-8")
        self.addCleanup((self.root / step["config"]).unlink)
        # Records name commits of the code repository; an old commit stands for the code before a fix.
        head, old = git(ROOT, "rev-parse", "HEAD"), "0" * 40
        broken = {**self.records[-1], "status": "failed", "config_path": step["config"], "training_seed": None,
                  "failure_or_stop_reason": "RuntimeError: test"}
        for commits, runs in (([head] * 3, False), ([head] * 2 + [old], True)):
            fake = self.records + [{**broken, "git_commit": c} for c in commits]
            with mock.patch.object(run_queue, "records", return_value=fake), mock.patch.object(study, "save"), \
                    mock.patch.object(run_queue, "attempt", return_value=(1, False, [])) as attempt:
                with self.assertRaisesRegex(SystemExit, "the run stops here" if runs else "failed 3 times"):
                    study.run(step)
                self.assertEqual(attempt.called, runs)

    def test_a_second_copy_is_refused(self):
        with socket.socket() as taken:
            taken.bind(("127.0.0.1", run_w1.PORT))
            with self.assertRaisesRegex(SystemExit, "already running"):
                run_w1.main()

    def test_a_second_call_runs_nothing_again(self):
        head = git(self.root, "rev-parse", "HEAD")
        with mock.patch.object(run_queue, "run_step", side_effect=AssertionError("a step ran again")):
            run_w1.main()
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), head)

    def test_loose_target_gives_an_outcome_with_every_cost_counted_once(self):
        [cell] = self.result(LOOSE)["cells"]
        by = {r["config_path"]: r for r in self.records if r["run_kind"] in ("tuning", "reference")}
        diverged = by["configs/tiny-run-tune-diverges.toml"]["measurement"]["run"]["energy_j"]["package-0"]
        validation = by["configs/tiny-run-reference.toml"]["phases"]["val_references"]["energy_j"]["package-0"]
        # The picked seed-0 run is an attempt, so only the diverged recipe is left in the search.
        self.assertAlmostEqual(cell["J"]["t_tune"], diverged + validation, delta=1e-9)
        self.assertAlmostEqual(cell["without_val_references"]["J"]["t_tune"], diverged, delta=1e-9)
        self.assertEqual(cell["J"]["p_pass"], 1.0)
        self.assertIn("outcome", cell["J"])

    def test_tight_target_is_missed_by_the_pinn_and_still_has_classical_trials(self):
        result = self.result(TIGHT)
        self.assertEqual([c["gate_missed"] for c in result["cells"]], [["pinn"]])
        self.assertEqual({(g["method"], g["passes"]) for g in result["gates"]}, {("pinn", False), ("classical", True)})
        trials = [r["method"] for r in self.records if r["run_kind"] == "trial"
                  and r["accuracy"]["target_relative_l2"] == TIGHT]
        self.assertEqual(trials, ["classical", "classical"])

    def test_the_cap_and_a_changed_research_plan_stop_the_run(self):
        study = run_w1.Study(self.path, self.root)
        study.check_limits("next", 60.0)
        with self.assertRaisesRegex(SystemExit, "the cap is reached"):
            study.check_limits("next", 3600.0)
        changed = [{**r, "protocol": {**r["protocol"], "commit": str(i)}} for i, r in enumerate(self.records)]
        with mock.patch.object(run_queue, "records", return_value=changed):
            with self.assertRaisesRegex(SystemExit, "research plan changed"):
                study.check_limits("next", 0.0)


if __name__ == "__main__":
    unittest.main()
