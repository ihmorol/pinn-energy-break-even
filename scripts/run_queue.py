"""Run the steps of a queue file in order, skip each step that already has a completed record, and commit every record.

A step is one call of scripts/<script>.py with --config and, for train_pinn, --seed. It is done when the records under
the root hold a completed record with the same config path and config SHA-256 (and seed). A code change alone does not
make it run again; a step's since commit does, as only records made on that commit or a later one then count. After
each call the queue commits the new record and the ledger, so a later stop loses no finished run and the next step
starts on a clean tree. A failed or stopped step keeps its record and ends the queue; calling the queue again skips the
steps already done and tries that step again as a new attempt. A step killed with no record (power cut, closed window)
gets a stopped record at the next start, with its energy up to the last line of its power.csv, and records that a stop
left uncommitted are committed first. An outputs/<run-id>/ folder that still has no record is named.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import tomllib
from pathlib import Path

from pinn_energy_break_even import measure

SCRIPTS = Path(__file__).resolve().parent
# The repository whose commits the records name: measure.py reads Git where the package is.
CODE = SCRIPTS.parent
RUNNABLE = (
    "check_counters", "verify_classical", "make_reference", "sweep_classical", "sweep_pinn", "train_pinn", "gate",
    "predict_break_even", "run_trials", "analyze",
)


def git(root, *args):
    # Only the line ends are trimmed: a porcelain status line can start with a space. By default Git does not wait for
    # new objects to reach the disk, so a power loss could leave a commit that points at empty files.
    command = ["git", "-c", "core.fsync=all", "-C", str(root), *args]
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout.rstrip()


def load_steps(path, root):
    """The [[step]] tables of the queue file: script, config (POSIX, relative to root), seed and since (or None)."""
    steps = tomllib.loads(path.read_text(encoding="utf-8")).get("step", [])
    if not steps:
        raise ValueError(f"{path}: no [[step]] tables")
    out = []
    for i, step in enumerate(steps, start=1):
        keys = {"script", "config", "seed", "since"}
        if set(step) - keys:
            raise ValueError(f"{path} step {i}: unknown keys {sorted(set(step) - keys)}")
        if step.get("script") not in RUNNABLE:
            raise ValueError(f"{path} step {i}: script must be one of {', '.join(RUNNABLE)}")
        if ("seed" in step) != (step["script"] == "train_pinn") or not isinstance(step.get("seed", 0), int):
            raise ValueError(f"{path} step {i}: train_pinn needs an integer seed, and only train_pinn takes one")
        config = (root / step.get("config", "")).resolve()
        if not config.is_file():
            raise ValueError(f"{path} step {i}: config {step.get('config')} not found under {root}")
        since = step.get("since")
        if since is not None:
            found = subprocess.run(["git", "-C", str(CODE), "rev-parse", "--verify", "--quiet", f"{since}^{{commit}}"],
                                   capture_output=True, text=True)
            if found.returncode != 0:
                raise ValueError(f"{path} step {i}: since {since!r} is not a commit of {CODE}")
            since = found.stdout.strip()
        out.append({"script": step["script"], "config": config.relative_to(root).as_posix(), "seed": step.get("seed"),
                    "since": since})
    return out


def records(root):
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((root / measure.RECORDS).glob("*.json"))]


def on_or_after(commit, since):
    """True when commit is since or a later commit that contains it; False for a commit this clone does not have."""
    command = ["git", "-C", str(CODE), "merge-base", "--is-ancestor", since, commit]
    return subprocess.run(command, capture_output=True).returncode == 0


def done_record(step, root):
    """The first completed record of this step's config path, config hash, seed and since, a clean one before a dirty
    one."""
    sha256 = hashlib.sha256((root / step["config"]).read_bytes()).hexdigest()
    matches = [
        r for r in records(root)
        if (r["status"], r["config_path"], r["config_sha256"]) == ("completed", step["config"], sha256)
        and (step["seed"] is None or r["training_seed"] == step["seed"])
        and (step["since"] is None or on_or_after(r["git_commit"], step["since"]))
    ]
    return min(matches, key=lambda r: r["working_tree_dirty"], default=None)


def uncommitted(root):
    """Paths with uncommitted changes, each file listed on its own."""
    return [line[3:] for line in git(root, "status", "--porcelain", "--untracked-files=all").splitlines()]


def commit_records(root, run_ids, note=""):
    for run_id in run_ids:
        status = json.loads((root / measure.RECORDS / f"{run_id}.json").read_text(encoding="utf-8"))["status"]
        git(root, "add", "--", (measure.RECORDS / f"{run_id}.json").as_posix(), measure.LEDGER.as_posix())
        git(root, "commit", "-q", "-m", f"chore: record {run_id} ({status}){note}")
        print(f"  committed {run_id} ({status})", flush=True)


def run_step(step, root):
    """Run the step's script; returns (exit code, interrupted). Ctrl+C reaches the script too, which then writes its
    stopped record, so the queue waits for it before it commits."""
    command = [sys.executable, "-B", str(SCRIPTS / f"{step['script']}.py"), "--config", str(root / step["config"])]
    command += ["--root", str(root)] + (["--seed", str(step["seed"])] if step["seed"] is not None else [])
    paths = [str(SCRIPTS.parent / "src"), os.environ.get("PYTHONPATH", "")]
    child = subprocess.Popen(command, env={**os.environ, "PYTHONPATH": os.pathsep.join(p for p in paths if p)})
    try:
        return child.wait(), False
    except KeyboardInterrupt:
        return child.wait(), True


def attempt(step, root, label):
    """Run one step on a clean tree and commit its new records; returns (exit code, interrupted, new run IDs)."""
    if changed := uncommitted(root):
        sys.exit(f"{label}: uncommitted changes: {', '.join(changed)}; commit them first so the record is clean")
    print(f"{label}: running", flush=True)
    before = {p.stem for p in (root / measure.RECORDS).glob("*.json")}
    code, interrupted = run_step(step, root)
    new = sorted({p.stem for p in (root / measure.RECORDS).glob("*.json")} - before)
    commit_records(root, new)
    # Run IDs have whole seconds, so two short steps of one kind must not start in the same second.
    time.sleep(1)
    return code, interrupted, new


def commit_left(root):
    """Repair what an earlier stop left: runs without a record, uncommitted records and half-written ledger rows.

    Nothing is committed when other files changed too. Refuses main.
    """
    if git(root, "rev-parse", "--abbrev-ref", "HEAD") in ("main", "HEAD"):
        sys.exit("run the queue on a records branch, not on main or a detached HEAD")
    lock = Path(root, git(root, "rev-parse", "--git-path", "index.lock"))
    # A Git command here takes about a second, so an older lock belongs to one that a power loss ended. A new file can be
    # some ms ahead of time.time() on Windows, so a lock from just now may have a negative age.
    if lock.exists() and abs(time.time() - lock.stat().st_mtime) >= 60:
        lock.unlink()
        print("removed the Git lock that an earlier stop left", flush=True)
    for run_id in measure.close_interrupted(root):
        print(f"{run_id} was cut off; it has a stopped record now", flush=True)
    changed = uncommitted(root)
    left = [Path(p).stem for p in changed if Path(p).parent == measure.RECORDS and p.endswith(".json")]
    allowed = {measure.LEDGER.as_posix(), *(f"{measure.RECORDS.as_posix()}/{r}.json" for r in left)}
    if left and set(changed) <= allowed:
        print("records left uncommitted by an earlier stop:")
        # The rows of these records can be missing or cut short, so they are written again on the committed ledger.
        git(root, "checkout", "HEAD", "--", measure.LEDGER.as_posix())
        for run_id in sorted(left):
            path = root / measure.RECORDS / f"{run_id}.json"
            measure.append_ledger(json.loads(path.read_text(encoding="utf-8")), root)
        commit_records(root, sorted(left), " (committed by the next queue run)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--queue", type=Path, required=True, help="TOML file with one [[step]] table per run")
    parser.add_argument("--root", type=Path, required=True, help="repository root; records and outputs are under it")
    parser.add_argument("--dry-run", action="store_true", help="list each step as done or to run, and run nothing")
    args = parser.parse_args()
    root = args.root.resolve()
    steps = load_steps(args.queue, root)
    if not args.dry_run:
        commit_left(root)
    have = {p.stem for p in (root / measure.RECORDS).glob("*.json")}
    outputs = root / measure.OUTPUTS
    for folder in sorted(outputs.iterdir() if outputs.is_dir() else []):
        if folder.is_dir() and measure.RUN_ID.fullmatch(folder.name) and folder.name not in have:
            print(f"no record for outputs/{folder.name}/: that run ended without writing one; note it in the PR")
    for i, step in enumerate(steps, start=1):
        label = f"step {i}/{len(steps)}: {step['script']} {step['config']}"
        label += f" seed {step['seed']}" if step["seed"] is not None else ""
        label += f" since {step['since'][:7]}" if step["since"] is not None else ""
        record = done_record(step, root)
        if record:
            dirty = ", working tree was dirty" if record["working_tree_dirty"] else ""
            print(f"{label}: done in {record['run_id']} (commit {record['git_commit'][:7]}{dirty})", flush=True)
            continue
        if args.dry_run:
            print(f"{label}: to run")
            continue
        code, interrupted, new = attempt(step, root, label)
        if interrupted or code != 0 or not new:
            sys.exit(f"{label}: exit code {code}{', no record' if not new else ''}; the queue stops here, and the next "
                     "call tries this step again")
        if done_record(step, root) is None:
            sys.exit(f"{label}: its record {new[-1]} does not match the step's config path, hash and seed")
        if uncommitted(root):
            sys.exit(f"{label}: the step changed files besides its record: {', '.join(uncommitted(root))}")
    print("queue finished" if not args.dry_run else "dry run: nothing ran")


if __name__ == "__main__":
    main()
