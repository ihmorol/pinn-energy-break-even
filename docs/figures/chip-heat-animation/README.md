# Heat inside a stacked chip: animation (v2)

A 134 s film and an interactive three.js page. They show steady heat conduction in the W1 chip (1 mm x 1 mm x 0.55 mm, three layers, ten heat sources), the W0 chip, and what a parametric PINN is trained on. Every steady temperature field, the cooling sweep, the flux paths and every number in the panels come from the project's own finite-difference solver (`classical.py`) or from `w0_exact`. The parts that are only illustrative are listed below.

Version 2 adds chapter tags, data panels in the corners, more labels with units, a chapter on the PINN, and a timeline bar in the live view.

Read the [video guide](video-guide.md) for a scene-by-scene explanation and answers to likely questions. A timed [voice-over script](narration-script.md) is there if you want to add a voice.

## Files

| File | What it is |
|---|---|
| `chip-heat.mp4` | The film (v2): 1920 x 1080, 30 fps, H.264, 134 s. This copy is re-encoded at CRF 27 (22 MB) to keep the repository small. The first render (CRF 18, 77 MB) and the 90 s version 1 stay outside Git. |
| `chip-heat-preview.gif` | A 15 s preview for the main README: chapters 2, 3, 4 and 7, sped up. |
| `video-guide.md`, `narration-script.md` | The scene-by-scene guide and the voice-over script. |
| `index.html`, `scene.js`, `hud.js`, `vendor/` | The interactive page. `hud.js` draws the panels and labels. three.js 0.180.0 is copied from disk, no CDN. |
| `data/` | Not in Git (about 58 MB). Made by `compute_fields.py` and `pinn_demo.py`: solver output used by the page (volume textures, face maps, flux paths, `manifest.json`), the inferno colour table, and `pinn_demo.json` (the demo PINN run). |
| `stills/` | Four frames from the film (JPEG). |
| `compute_fields.py` | Computes every field, path, panel curve and check. |
| `pinn_demo.py` | The short demo PINN run for chapter 7 (illustrative, see below). |
| `render.mjs` | Renders the film frame by frame in headless Chrome, then encodes it with ffmpeg. |
| `checks.json` | The physics checks, the panel-data checks and the demo-run summary. |

## How to view the page

A hosted copy runs at [claude.ai/artifact/Nsg73Sj3cfWA6HXeekf8WT](https://claude.ai/artifact/Nsg73Sj3cfWA6HXeekf8WT). It is private to the owner until they share it. The host serves no `.bin` files, so that copy keeps each data file as gzip then base64 text (`data/<name>.gz.txt`), and its `scene.js` unpacks them in the browser. Nothing else differs.

To run it locally:

The page loads ES modules and binary data, so the browser needs a local server. No network is used. Make `data/` first (see below), because it is not stored in Git.

```bash
cd docs/figures/chip-heat-animation
python3 -m http.server 8000     # any free port
# open http://localhost:8000/
```

A timeline bar sits at the bottom: play and pause, a seek slider over the whole film, the time, and the chapter markers (click one to jump). Dragging the slider updates the 3D scene and all panels at once. Drag in the scene to orbit; this works while paused too. The ⟲ button or the `c` key brings back the film camera. Keys: `space` play or pause, left and right arrows jump 5 s. In a narrow window the markers show only the chapter numbers, and the panels and labels shrink but stay readable. `index.html?render=1` hides the bar, and `window.renderAt(seconds)` draws the exact frame for any time.

## Chapters

| Time (s) | Chapter | What it shows |
|---|---|---|
| 0 to 18 | 1 · The chip | The glass chip with scale bars (1 mm, 0.55 mm). The layers come apart with their conductivity (bottom k = 20 W/(m·K), power layer and top layer k = 1). The sources show their power (0.5, 1 and 2 mW, 13 mW in total), and the cooling faces show their h range (333 to 1000 W/(m²·K)). |
| 18 to 34 | 2 · Heat turns on | The sources light up. Heat spreads, the flux streaks appear as heat starts to leave the faces, and the field settles. Panels: hottest ΔT against time, and heat leaving the top and bottom faces against time, filling up to the 13 mW input. |
| 34 to 47 | 3 · Inside | A cut plane sweeps through x and shows the section with isotherm lines every 0.5 K. It stops on the hottest point (12.1 K, marked in 3D). Panel: ΔT along z through the hot spot and through the coolest column, with the layer bands. |
| 47 to 78 | 4 · Cooling | The colour scale widens to the full W1 range, then h_top and h_bot follow a path through the h box: centre, (333, 333), (1000, 333), (1000, 1000), (333, 1000), centre. Panels: live h_top, h_bot and hottest ΔT; the h box with its corner values; hottest ΔT along the path; heat out of each face in mW. The share of heat through each face is written at the plates. |
| 78 to 90 | 5 · W0 vs W1 | W0 (one heat sheet, flat bands, a flat hot-zone slab) next to W1 (3D hot spots). Panel: ΔT along z for each chip, each on its own scale. |
| 90 to 102 | 6 · New layout | The sources slide to a spread-out layout and back. The field follows. Panel: hottest ΔT during the slide. |
| 102 to 125 | 7 · What the PINN learns | The W0 chip with the collocation points, the network (inputs z, h_top, h_bot; W1 adds x and y; three hidden layers of 64 tanh units; output θ = ΔT), the three residual pieces and the loss. Then a demo training run plays: the network's θ(z) moves toward the exact curves, the loss pieces fall, the validation error moves toward the 1e-2 target, and the PDE residual stays high at the two faces of the heat sheet. The dots in the chip glow by their own residual. |
| 125 to 134 | End | The W1 chip returns, slow orbit and fade. |

## What each panel shows and where its data comes from

| Chapter | Panel | Data |
|---|---|---|
| 2 | Hottest ΔT against time (log axis) | `manifest.json` `transient.stats.max_rise_k` and `t_s`: the backward Euler run on the solver matrix. The time axis is marked "illustrative time". |
| 2 | Heat leaving the faces (top, bottom, sum) | `transient.stats.top_w` and `bottom_w`: the solver's Robin face terms, h (T_face − T_amb) summed over each face. The sum reaches 13.000 mW at the end. |
| 3 | ΔT along z, hot spot and cool spot | `sweep.stats[0].profile_hot` and `profile_cool`: the 55 solver cells of one column plus the two face values, at the centre h. The hot column is the one with the hottest cell (x 0.745, y 0.775 mm). The cool column is the one whose hottest cell is the coolest (x 0.995, y 0.005 mm, a corner). The slope drops by 20x in the k = 20 bottom layer, so the kink at z = 0.10 mm shows. |
| 4 | Hottest ΔT along the h path | `sweep.stats[].max_rise_k` for the 53 solved states, with corner dots in the inset's colours and the 10.6 K hot-zone level. |
| 4 | Heat out of each face | `sweep.stats[].top_w` and `bottom_w`, in mW. The percentages at the plates use the same numbers. |
| 4 | h box inset and readouts | Corner values from the corner solves: 21.9, 13.6, 11.3 and 8.8 K. h_top, h_bot and ΔT max follow the path, between solved states by linear interpolation. |
| 5 | W0 and W1 ΔT along z | W0: `w0_exact` at the centre h (221 points). W1: the hot-spot column above. Each has its own scale, as the panel says. |
| 6 | Hottest ΔT during the slide | `layout.stats[].max_rise_k` for the 13 slide states: 12.11 K to 11.69 K. |
| 7 | θ(z) exact and network, loss pieces, validation error, residual along z | `data/pinn_demo.json` (the demo run). Exact curves from `w0_exact`. The Adam loss values are shown as means over blocks of 10 steps. |

Between two solved states, panels and the 3D field are interpolated linearly in the state index. All panel numbers on screen are solver values or such interpolations, apart from the demo run in chapter 7.

## What is computed and what is illustrative

Computed with the project solver (`make_grid`, `assemble_parts`, `system`, `solve` with CG and smoothed-aggregation AMG, `rtol = 1e-10`):

- Every steady W1 field: the four h corners, the centre, the 53 states of the cooling sweep and the 13 states of the layout slide.
- The heat flux q = −k grad T on the cell faces, from the same conductances as the solver matrix. In a test at the centre h, the net face flux of every cell matched its source power to 2e-16 W.
- The 600 flux paths per state: streamlines of q from seeds inside the sources (seed density follows the source power) to the top or bottom face. No path is lost in any state. The share of paths per face follows the heat split only roughly, because paths do not carry equal heat.
- The heat leaving each face, the ΔT(z) columns and every number in the chapter 2 to 6 panels.
- The hottest point, at x = 0.745, y = 0.775, z = 0.135 mm for every h: the C5 and C9 overlap. At the centre h the C1, C4, C7 overlap is a second peak at 11.84 K, against 12.10 K.
- W0: the exact profile from `w0_exact`, and its flux paths from the solver.

Illustrative only. These are not study results:

- **Heat-on time scale.** The project has no heat capacity. The transient uses backward Euler on the same matrix, (C/dt + A) T_new = C/dt T_old + b, with an assumed silicon-like 1.6e6 J/(m³ K). It runs from 0.2 ms to 18 s of physical time in 45 steps with growing dt, played on a log time axis. The last frame is the steady solve itself; the last backward Euler step differs from it by 8.5e-7 (relative).
- **Demo PINN run (chapter 7).** A short training run on this laptop, made only for the film. It is not a study run, it is not recorded in `experiments/`, and its numbers are not study results. Details are below.
- **Moved layouts.** Each source keeps its published size and power and stays inside the chip. The positions of the spread layout are our choice. Each slide state is a real steady solve, but the layouts are made up.
- **Particle speed.** Particles move faster where |q| is large, with a log mapping: v = 0.07 + 0.065 clip(log10(|q| / 300 W/m²), 0, 3.2) mm per film second. The paths are real; the speed is a display choice.
- **Plate glow.** The heat leaving a face changes by only a few percent across the face, so the plate pattern is contrast-stretched (6x) around the face mean. The overall plate brightness follows the total heat through that face, and the ripple speed follows h. Ripples and drifting motes are decoration.
- **Colour scale.** Chapters 1 to 3 use 0 to 13.5 K, so the heat-on and the section are not too dark. At 46 to 48 s the scale widens to 0 to 21.93 K (the hottest rise in all W1 fields). The colour bar ticks slide with it and a short note says so. From then on every W1 frame, including the whole cooling sweep, uses that one fixed scale. In chapter 5, W0 uses its own scale: its peak (1.29 K) is drawn in the colour of W1's centre peak.
- The glass, the metal look of the bottom slab, bloom, the floor and the network drawing are styling only.

## Demo PINN run (illustrative)

`pinn_demo.py` trains the project's parametric PINN (`pinn.py`: `scaled`, `Model`, `sample`, `residuals`, `predict`) on W0 with one network (`interface = "single"`, no `split_z_m`). It uses the settings of `configs/w0-train-bc1000-points4000-width64.toml`:

- width 64, depth 3, tanh, float64 on the CPU;
- loss weights 1 (PDE), 1000 (top), 1000 (bottom);
- 4000 interior, 400 top and 400 bottom points per Adam step;
- Adam lr 1e-3 with a decay of 0.9 every 1000 steps and gradient clipping at 10;
- then L-BFGS (history 50, strong Wolfe) on a fixed Sobol set of the same size.

The budget is shorter than the recipe: 800 Adam steps instead of 2000, and 400 L-BFGS iterations instead of 2000. It uses seed 0 and 4 threads. The loop is our own, so that each loss piece can be logged separately. Validation is the largest relative L2 error over the recipe's 8 validation rows on the 56-point output grid, against `w0_exact`.

- **Run time:** 177 s (Adam 102 s, L-BFGS 74 s) on the i5-6200U.
- **Validation error:** 0.054 at the end of the run, and 0.025 at its best snapshot. The target is 1e-2, so the demo does not reach it.
- **Residual:** the PDE residual stays high at the two faces of the heat sheet, |r| = 68 and 61 K/mm² at z = 0.25 and 0.30 mm, against a median of about 1 K/mm² elsewhere. A single smooth tanh network cannot follow the jump in θ″ there. That is what chapter 7 shows.

The split-network version was not run. That check belongs to the study's run on the pilot machine.

## Grid and data

- Solver grid for W1: 100 x 100 x 55 cells (0.01 mm on every axis), so the layer faces at z = 0.10 and 0.15 mm are cell faces.
- Volume textures: cell values averaged over 2 x 2 cells in x and y (50 x 50 x 55 texels), float16. The ΔT(z) panel columns use the full 100 x 100 x 55 grid.
- W0: 8 x 8 x 55 cells for the paths. The checks also use 8 x 8 x 550.
- About 58 MB of data in `data/`.

## Checks (`checks.json`)

| Check | Result |
|---|---|
| (a) W0 solver against `w0_exact`, largest relative gap | 1.38e-3 on 55 z cells and 1.38e-5 on 550 z cells: 100x smaller for 10x more cells, as a second-order method should give. |
| (b) W1 energy balance, heat out of both faces against 13 mW in | Worst relative error 6.8e-12 over all 72 W1 fields. |
| (c) Hottest rise at the h corners | 21.93 K at (333.33, 333.33), 13.60 K at (1000, 333.33), 11.35 K at (333.33, 1000), 8.80 K at (1000, 1000). Highest at the weakest cooling, lowest at the strongest. |
| Panel data | The peak of every hot-spot column equals that state's hottest rise. At the end of the transient the heat out of both faces is 13.000 mW. |
| Demo PINN run | Logged under `demo_pinn_illustrative_not_a_study_result`: settings, run time, final and best validation error. |

## How to recompute and re-render

```bash
cd docs/figures/chip-heat-animation
PYTHONPATH=../../../src python pinn_demo.py        # about 3 min; writes data/pinn_demo.json
PYTHONPATH=../../../src python compute_fields.py   # about 17 min on 4 threads
npm install --no-save playwright-core              # only for render.mjs
node render.mjs test 12,27,42,55,83,118     # a few frames into _work/test/
node render.mjs full                         # every frame, then chip-heat.mp4
```

Run `pinn_demo.py` first, so `compute_fields.py` can copy its summary into `checks.json`. Both read the configs from `CHIP_REPO` (default: this repository). Use the project's `.venv` Python. `render.mjs` serves the folder on a free local port, and uses playwright-core and Google Chrome (`/usr/bin/google-chrome`, or the path in `CHROME`) with ANGLE on Vulkan (on the machine that made the film, an Intel HD 520 GPU). Use `--gpu=swiftshader` to render in software instead, which is much slower. Frames go to `frames/`. A stopped render resumes where it stopped. Delete `frames/` after encoding. The render writes the full-quality `chip-heat.mp4` over the compressed copy; re-encode it before you commit:

```bash
ffmpeg -i chip-heat.mp4 -c:v libx264 -preset medium -crf 27 -pix_fmt yuv420p -movflags +faststart -an small.mp4
```

## Render time

On this machine (Intel i5-6200U, 4 threads, Intel HD 520 through ANGLE and Vulkan): 4020 frames in 815 s (about 0.2 s per frame at 1920 x 1080), then 400 s for the ffmpeg encode (libx264, preset slow, CRF 18, yuv420p, `+faststart`). That is 20 min in total. The data took 1010 s (`compute_fields.py`) plus 177 s (`pinn_demo.py`).
