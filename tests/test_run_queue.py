"""Tests for scripts/run_queue.py, run as a subprocess on verification steps in a temporary Git repository root."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from test_measure import ROOT, make_root, records

sys.path.insert(0, str(ROOT / "scripts"))
import run_queue  # noqa: E402

STEP = '[[step]]\nscript = "verify_classical"\nconfig = "{}"\n'
ENV = {**os.environ, "PYTHONPATH": str(ROOT / "src")}


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout.strip()


class RunQueueTest(unittest.TestCase):
    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (folder / "root").mkdir()
        self.root = make_root(folder / "root")
        (self.root / "configs").mkdir()
        shutil.copyfile(ROOT / "configs" / "w0-verify.toml", self.root / "configs" / "w0-verify.toml")
        text = (ROOT / "configs" / "w0-verify.toml").read_text(encoding="utf-8")
        # As in test_end_to_end: CG with an ILU preconditioner and one iteration fails at its cap.
        text = text.replace('method = "lu"', 'method = "cg_ilu"\nilu_drop_tol = 1.0e-4\nilu_fill_factor = 10')
        text = text.replace("maxiter = 1000", "maxiter = 1")
        (self.root / "configs" / "verify-fails.toml").write_text(text, encoding="utf-8")
        (self.root / ".gitignore").write_text("/outputs/\n", encoding="utf-8")  # as in the repository
        git(self.root, "init", "-q")
        git(self.root, "config", "user.name", "Queue Test")
        git(self.root, "config", "user.email", "queue-test@example.invalid")
        git(self.root, "checkout", "-q", "-b", "records")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "start")
        self.queue = folder / "queue.toml"

    def call(self, *extra):
        command = [sys.executable, "-B", str(ROOT / "scripts" / "run_queue.py"), "--queue", self.queue]
        command += ["--root", self.root, *extra]
        return subprocess.run(command, env=ENV, capture_output=True, text=True, timeout=300)

    def run_queue(self, *configs, dry_run=False):
        self.queue.write_text("\n".join(STEP.format(c) for c in configs), encoding="utf-8")
        return self.call(*(["--dry-run"] if dry_run else []))

    def commits(self):
        return git(self.root, "log", "--format=%s").splitlines()

    def clean(self):
        return git(self.root, "status", "--porcelain", "--untracked-files=all") == ""

    def test_commits_each_record_and_skips_done_steps(self):
        done = self.run_queue("configs/w0-verify.toml")
        self.assertEqual(done.returncode, 0, done.stderr)
        [record] = records(self.root)
        self.assertEqual(record["status"], "completed")
        self.assertEqual(self.commits()[0], f"chore: record {record['run_id']} (completed)")
        self.assertTrue(self.clean())
        again = self.run_queue("configs/w0-verify.toml")
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn(f"done in {record['run_id']}", again.stdout)
        self.assertEqual(len(records(self.root)), 1)

    def test_failed_step_is_committed_ends_the_queue_and_is_tried_again(self):
        for attempt in (1, 2):
            done = self.run_queue("configs/verify-fails.toml", "configs/w0-verify.toml")
            self.assertNotEqual(done.returncode, 0)
            self.assertIn("the queue stops here", done.stderr)
            self.assertEqual([r["status"] for r in records(self.root)], ["failed"] * attempt)
            self.assertTrue(self.clean())
            self.assertEqual(len(self.commits()), 1 + attempt)
            time.sleep(1.1)  # Run IDs have whole seconds, so the next attempt must start in a later second.

    def test_a_changed_config_runs_the_step_again(self):
        self.assertEqual(self.run_queue("configs/w0-verify.toml").returncode, 0)
        path = self.root / "configs" / "w0-verify.toml"
        path.write_text(path.read_text(encoding="utf-8") + "# changed\n", encoding="utf-8")
        git(self.root, "commit", "-q", "-am", "change the config")
        self.assertEqual(self.run_queue("configs/w0-verify.toml").returncode, 0)
        self.assertEqual(len(records(self.root)), 2)

    def test_records_left_uncommitted_are_committed_first(self):
        command = [sys.executable, "-B", str(ROOT / "scripts" / "verify_classical.py")]
        command += ["--config", self.root / "configs" / "w0-verify.toml", "--root", self.root]
        done = subprocess.run(command, env=ENV, capture_output=True, text=True, timeout=120)
        self.assertEqual(done.returncode, 0, done.stderr)
        [record] = records(self.root)
        again = self.run_queue("configs/w0-verify.toml")
        self.assertEqual(again.returncode, 0, again.stderr)
        note = "(committed by the next queue run)"
        self.assertEqual(self.commits()[0], f"chore: record {record['run_id']} (completed) {note}")
        self.assertIn(f"done in {record['run_id']}", again.stdout)
        self.assertEqual(len(records(self.root)), 1)
        self.assertTrue(self.clean())

    def test_only_an_old_git_lock_is_removed(self):
        lock = self.root / ".git" / "index.lock"
        # Seconds from now: just written, a little ahead of time.time() (Windows), old, and from a clock set back.
        for offset_s, kept in ((0, True), (5, True), (-3600, False), (3600, False)):
            lock.touch()
            os.utime(lock, (time.time() + offset_s,) * 2)
            run_queue.commit_left(self.root)
            self.assertEqual(lock.exists(), kept, offset_s)

    def test_refuses_other_changes_main_and_bad_steps(self):
        (self.root / "notes.txt").write_text("x", encoding="utf-8")
        done = self.run_queue("configs/w0-verify.toml")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("uncommitted changes: notes.txt", done.stderr)
        (self.root / "notes.txt").unlink()
        git(self.root, "checkout", "-q", "-b", "main")
        self.assertIn("not on main", self.run_queue("configs/w0-verify.toml").stderr)
        self.assertEqual(records(self.root), [])
        self.queue.write_text('[[step]]\nscript = "train_pinn"\nconfig = "configs/w0-verify.toml"\n', encoding="utf-8")
        self.assertIn("train_pinn needs an integer seed", self.call().stderr)

    def test_since_counts_only_records_made_on_or_after_that_commit(self):
        # Records name commits of the code repository, so the test uses its HEAD (present even in a shallow clone).
        head = git(ROOT, "rev-parse", "HEAD")
        config = self.root / "configs" / "w0-verify.toml"
        record = {
            "run_id": "20260101T000000Z-verify-classical", "status": "completed",
            "config_path": "configs/w0-verify.toml", "config_sha256": hashlib.sha256(config.read_bytes()).hexdigest(),
            "training_seed": None,
            "working_tree_dirty": False,
        }
        path = self.root / "experiments" / "records" / f"{record['run_id']}.json"
        path.parent.mkdir()
        step = STEP.format("configs/w0-verify.toml")
        for commit, expected in (("0" * 40, ": to run"), (head, ": done in 20260101T000000Z-verify-classical")):
            path.write_text(json.dumps({**record, "git_commit": commit}), encoding="utf-8")
            self.queue.write_text(step + f'since = "{head}"\n', encoding="utf-8")
            done = self.call("--dry-run")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn(f"since {head[:7]}{expected}", done.stdout)
        self.queue.write_text(step + 'since = "no-such-commit"\n', encoding="utf-8")
        self.assertIn("since 'no-such-commit' is not a commit", self.call("--dry-run").stderr)

    def test_dry_run_lists_steps_and_runs_without_a_record(self):
        (self.root / "outputs" / "20260101T000000Z-train-pinn-seed-0").mkdir(parents=True)
        done = self.run_queue("configs/w0-verify.toml", dry_run=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("no record for outputs/20260101T000000Z-train-pinn-seed-0/", done.stdout)
        self.assertIn("step 1/1: verify_classical configs/w0-verify.toml: to run", done.stdout)
        self.assertEqual(records(self.root), [])


if __name__ == "__main__":
    unittest.main()
