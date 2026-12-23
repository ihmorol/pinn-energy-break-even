"""End-to-end smoke test: every script in order on a tiny W0 case, on CPU, in one temporary root with fake counters.

It checks the plumbing between the stages, not accuracy or energy: each script reads the real outputs of the one
before and writes one run folder, one schema 2 record and its ledger rows. Targets are loose (tests/fixtures/e2e/)
so a briefly trained PINN passes, and the counters read a clock, so every window holds energy.
"""

import collections
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

import test_train_pinn
from test_gate import run_script
from test_measure import ROOT, fake_powercap, ledger, make_root, records, write_config
from test_run_trials import FAKE_COUNTER, write_json

sys.path.insert(0, str(ROOT / "scripts"))
import run_w1  # noqa: E402

E2E = ROOT / "tests" / "fixtures" / "e2e"
W0 = (ROOT / "configs" / "w0-problem.toml").read_text(encoding="utf-8")
TARGET = tomllib.loads((E2E / "train.toml").read_text(encoding="utf-8"))["train"]["target_relative_l2"]
# Far below the discretization error of the classical setting, so its gate fails.
STRICT = 1.0e-12
SEEDS = (1, 2)
GATE, TRIALS = ("gate.toml", "pinn.toml", "classical.toml"), ("trials.toml", "pinn.toml", "classical.toml")
# The records analyze.py reads; the warm start has no N* of its own.
ANALYZED = ("train-1", "train-2", "gate-classical", "gate-pinn", "trial-classical", "trial-pinn", "trial-classical-2")
OUTCOMES = {"no_crossing", "cheaper_from_start", "crossing_measured", "crossing_extrapolated", "indistinguishable"}


def config(root, name, kind, parts, zones=("package-0", "core"), **values):
    """configs/<name>.toml: [run], [measure], the fixture parts with each "<key>" set to values[key], and W0."""
    text = "".join((E2E / part).read_text(encoding="utf-8") for part in parts)
    for key, value in values.items():
        if f'"<{key}>"' not in text:
            raise AssertionError(f"no <{key}> in {parts}")
        text = text.replace(f'"<{key}>"', json.dumps(value))
    path = write_config(root, root / "powercap", kind=kind, zones=zones, extra=text + W0)
    return path.replace(path.with_name(f"{name}.toml"))


def run(root, script, config_path, *args, at=None):
    """Run scripts/<script>.py on the root; returns the process and the records it wrote.

    With at, the run starts at that UTC time and reads no clock counters.
    """
    folder = root / "experiments" / "records"
    before = set(folder.glob("*.json"))
    cli = (f"{script}.py", "--config", config_path, "--root", root, *args)
    if at is None:
        done = run_script(*cli, prefix=["-c", FAKE_COUNTER])
    else:
        done = test_train_pinn.run_script(*cli, at=at)
    return done, [json.loads(p.read_text(encoding="utf-8")) for p in sorted(set(folder.glob("*.json")) - before)]


def step(root, script, config_path, *args):
    """Run a stage that must complete and return its one record."""
    done, new = run(root, script, config_path, *args)
    if done.returncode != 0 or len(new) != 1:
        raise AssertionError(f"{script}.py exited with {done.returncode}:\n{done.stderr}")
    return new[0]


def path(record):
    return f"experiments/records/{record['run_id']}.json"


def git_status():
    return subprocess.run(
        ["git", "-C", str(ROOT), "status", "--porcelain"], check=True, capture_output=True, text=True
    ).stdout


class EndToEndTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.git_before = git_status()
        root = cls.root = make_root(Path(cls.enterClassContext(tempfile.TemporaryDirectory())))
        fake_powercap(root / "powercap", {"package-0": 0, "core": 0})
        (root / "configs").mkdir()
        shutil.copyfile(ROOT / "configs" / "w0-verify.toml", root / "configs" / "w0-verify.toml")

        r = cls.runs = {}
        cls.check_config = config(root, "check-counters", "counter_check", ["check-counters.toml"])
        r["check"] = step(root, "check_counters", cls.check_config)
        r["verify"] = step(root, "verify_classical", root / "configs" / "w0-verify.toml")
        r["reference"] = step(root, "make_reference", config(root, "reference", "reference", ["reference.toml"]))
        refs = cls.refs = r["reference"]["accuracy"]["reference_path"]
        r["sweep"] = step(root, "sweep_classical", config(root, "sweep", "sweep", ["sweep.toml"], references=refs))
        train = config(root, "train", "training", ["pinn.toml", "train.toml"], references=refs)
        for seed in SEEDS:
            r[f"train-{seed}"] = step(root, "train_pinn", train, "--seed", seed)
        # config() writes JSON values, and a list of tables is not one in TOML.
        predict = config(root, "predict", "prediction", ["predict.toml", "pinn.toml"],
                         sweep_path=r["sweep"]["accuracy"]["errors_path"], references=refs, recipes=[])
        recipe = {"name": "smoke", "pinn": tomllib.loads((E2E / "pinn.toml").read_text(encoding="utf-8"))["pinn"],
                  "train": tomllib.loads((E2E / "train.toml").read_text(encoding="utf-8"))["train"]}
        text = predict.read_text(encoding="utf-8")
        predict.write_text(text.replace("recipes = []", f"recipes = {run_w1.toml_value([recipe])}"), encoding="utf-8")
        r["predict"] = step(root, "predict_break_even", predict)

        cls.model = {"model_path": r["train-1"]["model_path"], "model_sha256": r["train-1"]["model_sha256"]}
        for method in ("classical", "pinn"):
            gate = config(root, f"gate-{method}", "gate", GATE, method=method, target=TARGET, references=refs,
                          **cls.model)
            r[f"gate-{method}"] = step(root, "gate", gate)
        # The two classical trials give S_C two samples; the runs between them keep their run IDs apart.
        for name, method in (("classical",) * 2, ("pinn",) * 2, ("warm",) * 2, ("classical-2", "classical")):
            gate = r["gate-pinn"] if method == "pinn" else r["gate-classical"]
            trials = config(root, f"trial-{name}", "trial", TRIALS, method=method, target=TARGET,
                            verify_record=path(r["verify"]), gate_record=path(gate), **cls.model)
            r[f"trial-{name}"] = step(root, "run_trials", trials)
        analyzed = [path(r[k]) for k in ANALYZED]
        analyze = config(root, "analyze", "analysis", ["analyze.toml"], zones=[], records=analyzed)
        r["analyze"] = step(root, "analyze", analyze)
        cls.records, cls.ledger = records(root), ledger(root)

    def output(self, record):
        """The one raw artifact of a record, parsed, after checking its SHA-256."""
        [artifact] = record["raw_artifacts"]
        return json.loads((self.root / artifact["path"]).read_text(encoding="utf-8"))

    def analyze(self, recs, at):
        """Run analyze.py at a fixed start time, so two runs in one second cannot share a run ID."""
        paths = [write_json(self.root, f"{r['run_id']}-{i}.json", r) for i, r in enumerate(recs)]
        name = f"analyze-{at[-2:]}"
        return run(self.root, "analyze", config(self.root, name, "analysis", ["analyze.toml"], zones=[], records=paths),
                   at=at)

    def test_happy_path_writes_one_completed_schema_2_record_per_script_run(self):
        template = json.loads((self.root / "experiments" / "run-template.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(r["run_id"] for r in self.records), sorted(r["run_id"] for r in self.runs.values()))
        kinds = collections.Counter(r["run_kind"] for r in self.records)
        self.assertEqual(kinds, {
            "counter_check": 1, "verification": 1, "reference": 1, "sweep": 1, "training": 2, "prediction": 1,
            "gate": 2, "trial": 4, "analysis": 1,
        })
        for r in self.records:
            self.assertEqual((r["schema_version"], r["status"]), (2, "completed"), r["run_id"])
            self.assertEqual(r.keys(), template.keys(), r["run_id"])
            self.assertTrue((self.root / "outputs" / r["run_id"]).is_dir(), r["run_id"])
        self.assertEqual(len({r["protocol"]["commit"] for r in self.records}), 1)
        self.assertIsNotNone(self.records[0]["protocol"]["commit"])
        # Each stage read the outputs of the one before.
        r = self.runs
        self.assertEqual(r["gate-pinn"]["model_sha256"], r["train-1"]["model_sha256"])
        self.assertEqual(r["trial-warm"]["model_sha256"], r["train-1"]["model_sha256"])
        prediction = self.output(r["predict"])
        [row] = prediction["rows"]
        self.assertEqual((row["recipe"], row["target"]), ("smoke", TARGET))
        for unit in ("J", "s"):
            self.assertIn(row[unit]["outcome"], {"crossing", "no_crossing", "too_close"}, unit)
        self.assertTrue(r["gate-pinn"]["accuracy"]["passes"] and r["gate-classical"]["accuracy"]["passes"])

    def test_ledger_rows_do_not_overlap_within_a_group_and_each_has_one_record(self):
        groups = collections.defaultdict(list)
        for row in self.ledger:
            groups[row["overlap_group"]].append(row["measurement_boundary"])
            self.assertEqual(row["overlap_group"], row["run_id"])
        for group, boundaries in groups.items():
            self.assertEqual(len(boundaries), len(set(boundaries)), group)
        per_id = collections.Counter(r["run_id"] for r in self.records)
        self.assertEqual(set(groups), set(per_id))
        self.assertEqual(set(per_id.values()), {1})
        for r in self.records:
            rows = [row["entry_id"] for row in self.ledger if row["run_id"] == r["run_id"]]
            self.assertEqual(rows, r["study_energy_entry_ids"])

    def test_analysis_has_an_outcome_class_in_j_and_in_s(self):
        analysis = self.output(self.runs["analyze"])
        self.assertEqual(analysis["records"], [self.runs[k]["run_id"] for k in ANALYZED])
        [cell] = analysis["cells"]
        self.assertEqual((cell["target"], cell["pinn_placement"], cell["classical_placement"]), (TARGET, "cpu", "cpu"))
        for unit in ("J", "s"):
            self.assertIn(cell[unit]["outcome"], OUTCOMES, unit)
            # One of the two attempts was gated and passed.
            self.assertEqual(cell[unit]["p_pass"], 0.5, unit)

    def test_repository_is_unchanged(self):
        self.assertEqual(git_status(), self.git_before)

    def test_existing_run_folder_is_refused_and_nothing_is_overwritten(self):
        existing = self.root / "outputs" / f"{test_train_pinn.PAST_ID}-check-counters"
        existing.mkdir()
        (existing / "kept.txt").write_text("kept\n", encoding="utf-8")
        rows = ledger(self.root)
        done, new = run(self.root, "check_counters", self.check_config, at=test_train_pinn.PAST)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("FileExistsError", done.stderr)
        self.assertEqual(new, [])
        self.assertEqual(ledger(self.root), rows)
        self.assertEqual([p.name for p in existing.iterdir()], ["kept.txt"])
        self.assertEqual((existing / "kept.txt").read_text(encoding="utf-8"), "kept\n")

    def test_missing_counter_zone_gives_a_failed_record_and_no_estimate(self):
        cfg = config(self.root, "missing-zone", "counter_check", ["check-counters.toml"], zones=["package-0", "dram"])
        done, [record] = run(self.root, "check_counters", cfg)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("powercap zone dram found 0 times", done.stderr)
        self.assertEqual(record["status"], "failed")
        window = record["measurement"]["run"]
        self.assertEqual((window["source_kind"], window["energy_j"]), ("unavailable", None))
        self.assertEqual(record["measurement"]["counters"], [])
        [row] = [row for row in ledger(self.root) if row["run_id"] == record["run_id"]]
        self.assertEqual((row["source_kind"], row["energy_j"]), ("unavailable", ""))

    def test_nan_training_gives_a_failed_diverged_record_and_ledger_rows(self):
        cfg = config(self.root, "train-nan", "training", ["pinn.toml", "train.toml"], references=self.refs)
        text = cfg.read_text(encoding="utf-8")
        self.assertIn("pde = 1.0", text)
        cfg.write_text(text.replace("pde = 1.0", "pde = nan"), encoding="utf-8")
        done, [record] = run(self.root, "train_pinn", cfg, "--seed", SEEDS[0])
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("FloatingPointError", done.stderr)
        self.assertEqual((record["status"], record["training"]["stop_reason"]), ("failed", "diverged"))
        rows = [row["measurement_boundary"] for row in ledger(self.root) if row["run_id"] == record["run_id"]]
        self.assertEqual(rows, ["package-0", "core"])

    def test_cg_at_maxiter_gives_a_failed_record(self):
        text = (ROOT / "configs" / "w0-verify.toml").read_text(encoding="utf-8")
        changes = {
            'method = "lu"': 'method = "cg_ilu"\nilu_drop_tol = 1.0e-4\nilu_fill_factor = 10',
            "maxiter = 1000": "maxiter = 1",
        }
        for old, new in changes.items():
            self.assertIn(old, text)
            text = text.replace(old, new)
        cfg = self.root / "configs" / "verify-maxiter.toml"
        cfg.write_text(text, encoding="utf-8")
        done, [record] = run(self.root, "verify_classical", cfg)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(record["status"], "failed")
        self.assertIn("CG stopped at its cap of 1 iterations", record["failure_or_stop_reason"])

    def test_failing_gate_record_makes_run_trials_refuse_to_start(self):
        gate = config(self.root, "gate-strict", "gate", GATE, method="classical", target=STRICT, references=self.refs,
                      **self.model)
        failing = step(self.root, "gate", gate)
        self.assertIs(failing["accuracy"]["passes"], False)
        trials = config(self.root, "trial-strict", "trial", TRIALS, method="classical", target=STRICT,
                        verify_record=path(self.runs["verify"]), gate_record=path(failing), **self.model)
        folders = set((self.root / "outputs").iterdir())
        done, new = run(self.root, "run_trials", trials)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("run_trials.py refuses to start", done.stderr)
        self.assertEqual(new, [])
        self.assertEqual(set((self.root / "outputs").iterdir()), folders)

    def test_analyze_refuses_records_with_another_parameter_set_hash(self):
        recs = [copy.deepcopy(self.runs[k]) for k in ANALYZED]
        recs[-1]["parameter_set_sha256"] = "0" * 64
        done, [record] = self.analyze(recs, "2026-12-01T12:00:01")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("records must share one parameter_set_sha256", done.stderr)
        self.assertEqual(record["status"], "failed")

    def test_classical_query_cheaper_than_pinn_query_gives_no_crossing(self):
        recs = [copy.deepcopy(self.runs[k]) for k in ANALYZED]
        blocks = self.runs["trial-pinn"]["measurement"]["query_blocks"]
        # Half the cheapest PINN block in both units, so e_C < e_P in every bootstrap resample too.
        cheap = {
            "energy_j": {k: min(b["energy_j"][k] for b in blocks) / 2 for k in blocks[0]["energy_j"]},
            "elapsed_s": min(b["elapsed_s"] for b in blocks) / 2,
        }
        for r in recs:
            if r["run_kind"] == "trial" and r["method"] == "classical":
                for b in r["measurement"]["query_blocks"]:
                    b.update(copy.deepcopy(cheap))
        done, [record] = self.analyze(recs, "2026-12-01T12:00:02")
        self.assertEqual(done.returncode, 0, done.stderr)
        [cell] = self.output(record)["cells"]
        for unit in ("J", "s"):
            self.assertEqual((cell[unit]["n_star"], cell[unit]["outcome"]), (None, "no_crossing"), unit)


if __name__ == "__main__":
    unittest.main()
