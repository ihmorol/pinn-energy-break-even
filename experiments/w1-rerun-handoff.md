# How to run the W1 rerun on the pilot machine

For the agent or member on the pilot machine (Windows 11, RTX 3070). The run trains the W1 PINN again, stops each training when its target is met, and compares the same networks with five ways to run the classical solver, from the slowest (`fine`) to the fastest (`transform`). It should take about 3 to 3.5 hours (an estimate). Read [AGENTS.md](../AGENTS.md) and the [rules of this run](../docs/research-plan.md#w1-rerun-79) first.

"No break-even point" is a valid result, and so is "the PINN missed the target". Do not change anything to get another one.

## 1. Before the run

1. The owner's approval must be there: the owner merged the PR of this run, or wrote the approval on #79. If neither is true, stop and ask.
2. PR #81 (the records of the W1 main run) must be merged, because this run reads the cost of its trainings.
3. Use the same folder as for the main run, with the CUDA build of torch 2.15.0. The run makes its own references, so it needs nothing from the old `outputs/`. Keep that folder anyway.
4. Make the run branch:

   ```bash
   git switch main
   git pull --ff-only
   git switch -c run/w1-rerun
   git push -u origin run/w1-rerun
   ```

5. Run the tests with `python -B -X utf8 -m unittest discover -s tests`. All must pass.
6. Remove the task of the main run, if it is still there: `schtasks /delete /tn W1Run /f`. An error that the task does not exist is fine.

## 2. Reserve the GPU

From here until Sec. 4 nobody else uses this PC or its GPU. In the main run other programs used the GPU, and the energy result was lost. Windows cannot fully block them, so do this by hand:

1. If the motherboard has a video output that works, connect the monitor to it and not to the RTX 3070. Then Windows can draw the screen with the graphics in the CPU. Restart, and write down which output you used.
2. Sign out every other user, and end remote desktop and screen sharing.
3. Close every other program: browser, chat, games and their launchers, updates, screen recorders, fan and light control. Closing the window is not always enough, so look at the icons beside the clock too.
4. Open the Task Manager, tab Details, and add the column "GPU engine". No program may keep using the RTX 3070. Then close the Task Manager.
5. The app of an AI agent draws on the GPU too. Use the agent in a plain terminal window, not in a desktop app or an editor, and keep that window minimized.
6. After the last restart, check the power settings of the main run. The GPU limit was 100 W and the power plan was "Power saver". The limit can go back to its default at a restart. Then set it again with `nvidia-smi -pl 100` in a terminal with administrator rights. The script stops at once if the limit is not 100 W, also when it carries on after a power cut. The board should be at rest, at about 15 W:

   ```bash
   nvidia-smi --query-gpu=power.draw,power.limit,utilization.gpu --format=csv
   powercfg /getactivescheme
   ```

## 3. Run it

[run-w1.cmd](run-w1.cmd) with the argument `rerun` starts or continues the run and adds to `outputs/w1-rerun.log`. A Windows task calls it every 15 minutes, so the run goes on after a power cut as soon as the user is logged in. Windows does not start a second copy while one is running. In PowerShell, from the repository folder:

```powershell
schtasks /create /f /tn W1Rerun /sc minute /mo 15 /tr "'$PWD\experiments\run-w1.cmd' rerun"
schtasks /run /tn W1Rerun
```

Check after two minutes that the log grows. If the task does not start the script, run this in a terminal of its own and leave it open:

```bash
python -u scripts/run_w1_rerun.py --config configs/w1-rerun.toml --root .
```

The log first says whether the driver reserved the GPU. "WARNING: the driver does not reserve the GPU" is expected on Windows with a GeForce card. The run goes on, and the steps above are what protects it. If the driver asks for more rights, do not run the script as an administrator only for this.

A training that stops early with the reason `target_met` is what we want. A recipe that is not good enough, and a seed that misses the gate, are results and not errors.

Do nothing else on the PC until it says "W1 run finished", and look at the end of the log only about every 30 minutes. After a power cut, check the GPU limit and the board again (Sec. 2). The run carries on with the first step that is not done. For errors, use the table and the "never do this" list in Sec. 3 of the [main run instructions](w1-run-handoff.md). The files that must not change here are `docs/research-plan.md` and `configs/w1-rerun.toml`.

Two warnings show that another program used the GPU: "not quiet after 600 s" (before a step) and "another program used gpu-0 in these blocks" (during a trial). Both name the programs that the driver lists. Close that program if you can do it without touching the run, let the run go on, and report it. Do not repeat a trial. The records are public with the repository, so check that a program name in them says nothing private.

## 4. Give the GPU back

The script does this itself when it ends. If it was killed, or if CUDA programs say that the device is busy afterwards, run this in a terminal with administrator rights, or restart the PC:

```bash
nvidia-smi -c DEFAULT
```

Then connect the monitor as before and open your programs again. Do this before a second run is planned, never between two steps of one run.

## 5. Check the results

Remove the task first: `schtasks /delete /tn W1Rerun /f`.

1. Call the Python command of Sec. 3 once more. It must start no step.
2. Every record of this run is `completed`, or `stopped` if it was cut off.
3. The SHA-256 of every file in `raw_artifacts` matches the file under `outputs/`.
4. Every query block lasted at least 5 s.
5. For every analysis, say whether `linear_model_ok` is true in s, in J for our own devices, and in J for the whole boundary. Where it is false there is no outcome.
6. `python -B -X utf8 scripts/check_workspace.py` passes, `git status` is clean, and everything is pushed.

## 6. Report

Open a pull request "docs: add the W1 rerun records" with `Refs #79`, push a tag `records/pr-<number>` at the branch tip, and do not merge it. Report only what the records say.

`analysis.json` exists once per target, classical variant and pair of settings. Its config has `read_units`: read J only where it lists J, and s only where it lists s. "Our own devices" is `active_devices`.

Make this table twice, for 1e-2 and for 1e-3:

| | `fine` | `matched` | `solver` | `stored` | `transform` |
|---|---|---|---|---|---|
| Classical setting and its cells | | | | | |
| PINN setting: cells, fill, device | | | | | |
| Gate, worst error: classical, PINN | | | | | |
| e_C and e_P in ms | | | | | |
| e_C and e_P in J, our own devices | | | | | |
| e_C and e_P in J, whole boundary | | | | | |
| N* and interval in s, outcome | | | | | |
| N* and interval in J, our own devices, outcome | | | | | |
| N* and interval in J, whole boundary, outcome | | | | | |
| N* with the earlier search | | | | | |
| N* with the sweeps | | | | | |
| N* with the training attempts only | | | | | |

And one table for the training, per target: the recipes that were tried with their best validation error and the step where they stopped, the recipe that was used, time and energy of each attempt, and how many of the 3 attempts passed the gate.

Then add:

- the first run beside it, from PR #81: e_C, e_P and the outcome per target;
- how many CG iterations the `stored` variant needed;
- the prediction that was made before training against the measurement, for every step (`prediction_check` in each analysis): the same "yes" or "no"? Where both say yes, give `ratio` (predicted over measured) and `ratio_at_pass_rate`;
- whether each expectation in the research plan was right;
- whether the driver reserved the GPU, which video output the monitor used, and every warning about other programs;
- total hours and kJ, every stop, and every fix.
