# How to run W1 on the pilot machine

For the agent or member on the pilot machine (Windows 11, RTX 3070). The job is to run the W1 main run from start to finish without supervision, repair what goes wrong, check the results, and store them. Read [AGENTS.md](../AGENTS.md) and the [W1 main run settings](../docs/research-plan.md#w1-main-run-settings-79) first.

Do not ask questions during the run. Use the tables below, decide, write down what you did in `outputs/w1-notes.md`, and go on.

## 1. Before the run

1. Pull request #80 must be merged. Then make the run branch. The push must work without a login window, because the run pushes after every step.

   ```bash
   git switch main
   git pull --ff-only
   git switch -c run/w1-main-run
   git push -u origin run/w1-main-run
   ```

   If the branch exists already, switch to it and continue with step 3 of this file. Do not start over.
2. Use the project environment with the CUDA build of torch 2.15.0 ([CONTRIBUTING.md](../CONTRIBUTING.md)), run `python -m pip install -e .`, and then the tests with `python -B -X utf8 -m unittest discover -s tests`. They also test the training step on the GPU. All must pass.
3. Close heavy programs that you started. Do not change the Windows power plan until the run is finished.

## 2. Start it so that it restarts by itself

[run-w1.cmd](run-w1.cmd) starts or continues the run, adds to `outputs/w1-run.log`, and does nothing once the run has finished. A Windows task calls it every 15 minutes, so the run goes on after a power cut, a restart or a closed window, as soon as the user is logged in. Windows does not start a second copy while one is running. In PowerShell, from the repository folder:

```powershell
schtasks /create /f /tn W1Run /sc minute /mo 15 /tr "'$PWD\experiments\run-w1.cmd'"
schtasks /run /tn W1Run
```

Check after two minutes that `outputs/w1-run.log` grows. If the task cannot be made or does not start the script, run `experiments\run-w1.cmd` yourself in the background and start it again after every stop.

The run should take about 2 to 4 hours (an estimate). After the prediction step, the log gives the expected training time.

## 3. While it runs

Look at the end of the log about every 20 to 30 minutes, and do nothing else on this PC: no tests, no other jobs, no edits, no `git pull`, no branch switch. Other work changes the energy readings. The run is finished when the log says "W1 run finished".

If it stopped, find the cause and use this table. After a fix, start it again with `schtasks /run /tn W1Run`.

| What you see | What to do |
|---|---|
| Power cut, restart, closed window | Nothing. The task starts it again, records the step that was cut off as stopped, and repeats it |
| "may still be alive" or "already running" | An old process is still on. Wait two minutes. If its log and `power.csv` do not change, end only that Python process |
| "need a GPU", a missing package, a full disk, a counter that cannot be read for a moment | Repair the environment and start again |
| "WARNING: the push failed" | The run goes on. Repair the network or the login when nothing is being measured |
| "uncommitted changes" | Find out who made them. Commit your own notes elsewhere or remove your own files, never records, configs of the run, or `experiments/w1-run/` |
| An error in our code | Fix it with the smallest change and a test, commit it on the run branch, and start again. Allowed only if it changes no setting and no number that is already recorded |
| "failed 3 times on this code" | The same as an error in our code |

These are results and not errors: a training that diverged, a missed accuracy target, "no break-even". The run goes on by itself.

**Never do this,** whatever goes wrong: change a setting, seed, target, recipe or cap; edit `docs/research-plan.md` or `configs/w1-run.toml`; delete, edit or hide a record; use held-out data to choose something; use `git reset --hard`, `git clean`, `git stash` or a forced push.

**End the job early only in these cases.** Do not wait for an answer. Do step 5 with what is there and say in the report what is missing.

- "the cap is reached".
- The same problem is still there after three different fixes.
- The only fix would change a setting or a recorded number.
- The GPU or the energy counters are broken for good.

## 4. Check the results

Do every check. If one fails, repair the cause by the rules above, and then do all checks again, up to three rounds.

1. Run `python -u scripts/run_w1.py --config configs/w1-run.toml --root .` once more. It must print "W1 run finished" and must not start any step.
2. Every record of this run in `experiments/records/` is `completed`, `stopped` (cut off) or a training that diverged. A `failed` record of another kind has a later `completed` record of the same config.
3. The SHA-256 of every file in `raw_artifacts` and of every `power.csv` matches the file under `outputs/`.
4. `experiments/study-energy.csv` has rows for every record, and `experiments/w1-run/runs.csv` has one row per record.
5. There is an `analysis.json` for each target. For each target it has either N* results with `linear_model_ok` true, or `gate_missed`.
6. Every query block lasted at least 5 s, and the log has no other WARNING.
7. Similar runs drew similar power (`mean_power_w` in `runs.csv`). A difference above 20% between two trials of the same method and target, or between trainings of the same recipe, is reported.
8. The prediction record is older than the first training record.
9. `python -B -X utf8 scripts/check_workspace.py` passes, `git status` is clean, and nothing is left to push.

Checks 5 to 7 can fail because of what was measured. Then do not repeat a run to get a nicer value. Report it.

## 5. Store and report

1. Remove the task: `schtasks /delete /tn W1Run /f`.
2. Keep the whole `outputs/` folder on this PC, and make a second copy of it on another drive if there is one.
3. Push, and open a pull request "docs: add the W1 main run records" with `Refs #79`. Do not merge it. Push a tag `records/pr-<number>` at the branch tip, because the records name these commits.
4. In the pull request, report only what the records say:
   - the picked recipe per target, and the validation error of every recipe;
   - the gate result per target and method: worst, second-largest and mean error;
   - per target: setup cost, cost per query, N* with its interval, and the outcome, in J and in s side by side;
   - the prediction against the measurement (`prediction_check` in `analysis.json`);
   - total hours and kJ, every failed or stopped run, every power cut, every WARNING line, and every fix from `outputs/w1-notes.md`;
   - the result of each check in step 4.

"No break-even" and "the PINN missed the target" are valid results. Do not soften them.
