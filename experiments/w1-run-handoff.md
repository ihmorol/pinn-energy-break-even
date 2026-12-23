# How to run W1 on the pilot machine

For the member or agent on the pilot machine (Windows 11, RTX 3070). Your job is to run the W1 main run, continue it after any power cut, and report the results. Do not redesign anything. Read [AGENTS.md](../AGENTS.md) and the [W1 main run settings](../docs/research-plan.md#w1-main-run-settings-79) first.

## Before the run

1. Pull request #80 must be merged. If it is not, stop and tell the owner.
2. Make the run branch. The push must work without asking for a login, because the run pushes after every step.

   ```bash
   git switch main
   git pull --ff-only
   git switch -c run/w1-main-run
   git push -u origin run/w1-main-run
   ```

3. Use the project environment with the CUDA build of torch 2.15.0 ([CONTRIBUTING.md](../CONTRIBUTING.md)). Then run the tests. They take several minutes and also test the training step on the GPU. All must pass.

   ```bash
   python -m pip install -e .
   python -B -X utf8 -m unittest discover -s tests
   ```

4. Ask the owner of the PC to pause Windows updates, close games, browsers and other heavy programs, and leave the PC alone during the run. Do not change the Windows power plan until the run is finished.

## The run

```bash
python -u scripts/run_w1.py --config configs/w1-run.toml --root . >> outputs/w1-run.log 2>&1
```

Start it once, in the background. It should take about 2 to 4 hours (an estimate). It is finished when the log says "W1 run finished". After the prediction step, the log gives the expected time of the training.

While it runs, do nothing else on this PC: no tests, no other jobs, no edits, no `git pull`, no branch switch. Other work changes the energy readings. Never edit `docs/research-plan.md` or `configs/w1-run.toml` on this branch.

## After a power cut, a restart or a closed window

Stay on the branch, wait 30 seconds, and run the same command again. It repairs the files, records the step that was cut off as stopped, repeats that step, and goes on. Do this as often as needed. Do not delete or clean anything first, and do not use `git reset`, `git clean` or `git stash`.

## If it stops with an error

Read the end of the log.

| Message | What to do |
|---|---|
| "may still be alive" or "already running" | An old process is still on. Wait for it, or end only that Python process, then start again |
| "need a GPU" | torch has no CUDA. Install the CUDA build and start again |
| "the cap is reached" | Stop and tell the owner. Do not raise the cap |
| "WARNING: the push failed" | The run goes on. Fix the network or the login when you can |
| Anything else | Do not change settings, seeds, targets or recipes, and do not delete records. Report the error and the likely cause, and wait |

A diverged training or a missed accuracy target is a result, not an error.

## After the run

1. `git status` must be clean, and `experiments/w1-run/` must hold `runs.csv` and one folder per run. Keep the whole `outputs/` folder on the PC.
2. Run `python -B -X utf8 scripts/check_workspace.py`.
3. Push, and open a pull request "docs: add the W1 main run records" with `Refs #79`. Do not merge it. Push a tag `records/pr-<number>` at the branch tip.
4. In the pull request, report only what the records say:
   - the picked recipe per target, and the validation error of all recipes;
   - the gate result per target and method: worst, second-largest and mean error;
   - per target: setup cost, cost per query, N* with its interval, and the outcome, in J and in s side by side;
   - the prediction against the measurement (`prediction_check` in `analysis.json`);
   - total hours and kJ, every failed or stopped run, every power cut, and every WARNING line;
   - the mean power of each training and trial (`runs.csv`), and whether similar runs drew similar power.

"No break-even" and "the PINN missed the target" are valid results. Do not soften them.
