# W1 protocol proposal: layout, component shape, power, ΔT_ref, and output grid

**Approved by the owner on 2026-12-12 (#3, #53). The supervisor has not approved yet.** The approval and the other W1 decisions are in the [research plan, Sec. 8](research-plan.md#w1-protocol-approved-2026-12-12-3). One addition came with the approval: the validation set gets four near-corner points (`val_near_corner_frac = 0.05`).

This file covers the data part of [issue #3](https://github.com/ihmorol/pinn-energy-break-even/issues/3): the values that had to be checked against the DeepOHeat-v1 data files. The values are also in [configs/w1-problem.toml](../configs/w1-problem.toml), marked there as approved. Nothing here is a run result. It was written by an AI agent (Claude Code) on 2026-12-09 and needs a member's review.

Each value has one of three classes:

- **Published:** stated in a DeepOHeat paper (as already cited in [model-equations.md](model-equations.md)) or present in the released code or data.
- **Our arithmetic:** derived by us from published numbers; the steps are shown.
- **Our choice:** a decision the data does not make for us.

## 1. What was downloaded and how it was read

The DeepOHeat-v1 GitHub repository holds code only. Its README links the data to a Google Drive folder. GitHub files were taken at commit `3ef3d9c41666a56b5940b39a61166ccaa5aaedb2`. Every file is in `downloads/deepoheat-v1-data/`, which Git ignores.

| File | Source | Bytes | SHA-256 |
|---|---|---|---|
| `README.md` | [GitHub](https://github.com/xlyu0127/DeepOHeat-v1/blob/3ef3d9c41666a56b5940b39a61166ccaa5aaedb2/README.md) | 785 | `370ea52775e8d9154716565679fc2c553ef79cbd333ab63a6e9f0bbe2397c03a` |
| `heat_volumetric.py` | [GitHub](https://github.com/xlyu0127/DeepOHeat-v1/blob/3ef3d9c41666a56b5940b39a61166ccaa5aaedb2/heat_volumetric.py) | 10,945 | `d2f371178ec122670e7976c542140b32c73b8276758a059f53356bc724c43dae` |
| `heat_surface.py` | [GitHub](https://github.com/xlyu0127/DeepOHeat-v1/blob/3ef3d9c41666a56b5940b39a61166ccaa5aaedb2/heat_surface.py) | 14,473 | `753dd1c51db63cc6f227973e396680d8c6b0cc94b2246f054d05d4880544d396` |
| `eval.py` | [GitHub](https://github.com/xlyu0127/DeepOHeat-v1/blob/3ef3d9c41666a56b5940b39a61166ccaa5aaedb2/eval.py) | 2,798 | `dea95d1e72bdd154e049fa6eca607f5df53019285bc5fef227a9188933e49795` |
| `train.py` | [GitHub](https://github.com/xlyu0127/DeepOHeat-v1/blob/3ef3d9c41666a56b5940b39a61166ccaa5aaedb2/train.py) | 1,514 | `407cc142b69eca316852073e81b345c2f5fae8add9f6f5637312afc93fe829ad` |
| `hybrid_solver.ipynb` | [GitHub](https://github.com/xlyu0127/DeepOHeat-v1/blob/3ef3d9c41666a56b5940b39a61166ccaa5aaedb2/hybrid_solver.ipynb) | 32,271 | `6b195787cd0221d208bc60eae0976d17b7cc7a8fb77051b2ee29e5d1ba725b65` |
| `power_maps_test_volume.npy` | [Drive folder](https://drive.google.com/drive/folders/13g2dkNU1AU0OPGRPvkBAncguAK7Cb6Ek), file id `1DMCzWR-zuBvtJU_j-UDLNjAtNythZGRN` | 8,000,128 | `0b0b66afac8dd3431f88bed29e670e692f10d343e37e42c4b1099d7fb620906c` |
| `fs_test_volume.npy` | same folder, file id `1P2BZ4x2ieUerGofLKbhAJpYUN6ky8J7T` | 8,160,928 | `4aa308609313d9faf861ad9eb18833e58d03cc727fd05a4433e78ba8b4137d9a` |

Not downloaded: `fs_train_volume.npy` (8,160,800,128 bytes, far over the 200 MB limit), `u_test_volume.npy` (457,004,928 bytes, over the limit, and a temperature field rather than a layout), and the three `*_surface.npy` files (the surface-power problem, not W1). Sizes come from the Drive download headers.

Python and notebook files were read as text; nothing from the download was run or imported. The `.npy` files were read with NumPy and `allow_pickle=False` in isolated Python (`python -I`), by short scripts kept outside the repository.

## 2. What the data shows

- `power_maps_test_volume.npy` is float64 with shape (100, 100, 100): 100 test maps of 100 × 100 tiles. `fs_test_volume.npy` is float64 with shape (100, 101, 101): the same maps on the 101 × 101 grid points. Our check: applying the notebook's `convert_interval_to_grid` (which averages the tiles around each grid point, `hybrid_solver.ipynb`, cell 1, cells counted from 0) to each tile map gives `fs_test_volume.npy` with a largest difference of 0.0. This settles how the 100 × 100 tile grid of the paper fits the 101 × 101 network input.
- Tile values are 0 or sums of 0.5, 1, and 2 (17 distinct values from 0 to 8). Every map sums to 5,200 = 400 × (2 × 0.5 + 4 × 1 + 4 × 2), which is ten 400-tile components at the three published power levels.
- Each map splits in exactly one way into ten rectangles of 400 tiles: two of value 0.5, four of 1, and four of 2. All 100 maps use the same shapes per value. Only the positions change.
- Components overlap in every test map (4 to 16 overlapping pairs per map), and overlapping values add. No test map is free of overlap.

How the split was found (our search): all values are positive, so the first nonzero tile in row order is the top-left corner of some component. At that tile the search tries every rectangle of 400 tiles that fits the chip (11 shapes, from 4 × 100 to 100 × 4) with every value still unused, subtracts it, and continues. It keeps a split only if it uses exactly the ten values and leaves an all-zero map. It found exactly one split for each of the 100 maps.

## 3. Proposed values

| Item | Proposed value | Evidence | Class |
|---|---|---|---|
| Chip | 1 mm × 1 mm × 0.55 mm | DeepOHeat-v1 Sec. VI-B1 as cited in [model-equations.md, Sec. 4.2](model-equations.md#42-w1-main-stage-1-problem-three-layer-chip-cooling-coefficients-as-parameters); `heat_volumetric.py` lines 106 to 108 | Published |
| Layers | z = 0 to 0.10 mm, k = 20 W/(m K); 0.10 to 0.15 mm, k = 1; 0.15 to 0.55 mm, k = 1 | Thicknesses and k: Sec. VI-B1 as cited in model-equations Sec. 4.2. Order and position: `heat_volumetric.py` lines 43 to 50, `hybrid_solver.ipynb` cell 1 (`_get_k`: 2 below z = 0.1, 0.1 above, in code units of 0.1 per W/(m K)) | Published |
| Power-layer z range | 0.10 to 0.15 mm | `heat_volumetric.py` lines 43 to 57: source `f` on the planes z = 0.10 and 0.15 and `2f` on the four planes between, on a 0.01 mm grid; `hybrid_solver.ipynb` cell 1, `build_rhs` ("Half power at interfaces") | Published |
| Tile size | 0.01 mm × 0.01 mm | "400 tiles on a 100 × 100 grid" (Sec. VI-B1, as cited in model-equations Sec. 4.2); tile maps are 100 × 100 over a 1 mm chip; grid points every 0.01 mm (`heat_volumetric.py` line 106). 1 mm / 100 = 0.01 mm | Published, our arithmetic |
| Component shape | Rectangles of 400 tiles (0.04 mm²), fixed per power level. 0.5 mW: one 0.10 × 0.40 mm and one 0.40 × 0.10 mm. 1 mW: two 0.20 × 0.20 mm, one 0.16 × 0.25 mm, one 0.25 × 0.16 mm. 2 mW: the same four shapes as 1 mW | `power_maps_test_volume.npy`, all 100 maps, split as in Sec. 2 (x × y, first array index as x, see below) | Published data, split by our search |
| Power per component | C0, C1: 0.5 mW; C2 to C5: 1.0 mW; C6 to C9: 2.0 mW | Sec. VI-B1 as cited in model-equations Sec. 4.2; matches the tile values 0.5, 1, 2 and the map sum of 5,200 | Published |
| q_V per component | 2.5 × 10⁸, 5 × 10⁸, and 1 × 10⁹ W/m³ for 0.5, 1, and 2 mW | Volume 0.04 mm² × 0.05 mm = 2 × 10⁻¹² m³, so 2 × 10⁻³ W / 2 × 10⁻¹² m³ = 1 × 10⁹ W/m³. Cross-check from the code below | Our arithmetic |
| Labels C0 to C9 | Within a power level, ordered by x0, then y0 | The data has no labels | Our choice |
| Layout | Test map 27 of `power_maps_test_volume.npy` (`fs_test_volume.npy[27]` on grid points); boxes in the table below | `hybrid_solver.ipynb` cell 3 solves this map (`fs_test_volume[27]`) | Published layout; choosing it is ours |
| T_amb | 298.15 K | Sec. VI-B1 as cited in model-equations Sec. 4.2; in the code, ambient is u = 0.2 (`heat_volumetric.py` lines 62 and 64) and T = 293.15 + 25u (`eval.py` line 77), so 293.15 + 25 × 0.2 = 298.15 K | Published |
| HTC box | h_top, h_bot from 333.33 to 1000 W/(m² K) | DeepOHeat (DAC 2023) Sec. V-B; the combination with this chip is in model-equations Sec. 4.2 (owner, 2026-12-01) | Published range, already approved |
| ΔT_ref | 10 K | 1D estimate in Sec. 3.3 | Our choice |
| Parameter sets | n_val = 8, n_heldout = 20 (4 box corners and 16 Sobol points), seed_val = 3, seed_heldout = 4 | The W0 set sizes (`configs/w0-problem.toml`) with new seeds, so the W1 sets differ from the W0 sets | Our choice; set sizes are open in #3 |
| Output grid G | 101 × 101 × 56 points, 0.01 mm apart on every axis, both faces included; M = 571,256 | DeepOHeat-v1 test grid: `heat_volumetric.py` lines 106 to 108, `hybrid_solver.ipynb` cell 1 (nx = 101, ny = 101, nz = 56); reference mesh 101 × 101 × 56 (Sec. VI-B1, as cited in [chip-thermal-feasibility.md, Sec. 3.3](literature/chip-thermal-feasibility.md#33-the-deepoheat-v1-three-layer-chip-basis-for-w1-and-w1b)) | Published grid; using it as G is ours |

### 3.1 The layout

**Axis reading.** The training code builds its grid with `meshgrid(x, y, z, indexing='ij')` (`heat_volumetric.py` line 18) and adds the map as `f.reshape(-1, 101, 101, 1, 1)` on the (x, y) axes (lines 52 to 56), so the first array index is x. The notebook solver flattens the map with the first index along y (`hybrid_solver.ipynb` cell 1, row = k·nx·ny + j·nx + i). The chip and its boundary conditions are the same after swapping x and y, so the two readings give mirror-image layouts and mirror-image fields. We use the training code's reading.

Test map 27 in that reading (tile = 0.01 mm):

| Component | Power (mW) | x (mm) | y (mm) | Size x × y (mm) | q_V (W/m³) |
|---|---|---|---|---|---|
| C0 | 0.5 | 0.36 to 0.46 | 0.13 to 0.53 | 0.10 × 0.40 | 2.5 × 10⁸ |
| C1 | 0.5 | 0.37 to 0.77 | 0.15 to 0.25 | 0.40 × 0.10 | 2.5 × 10⁸ |
| C2 | 1.0 | 0.19 to 0.39 | 0.63 to 0.83 | 0.20 × 0.20 | 5 × 10⁸ |
| C3 | 1.0 | 0.38 to 0.63 | 0.44 to 0.60 | 0.25 × 0.16 | 5 × 10⁸ |
| C4 | 1.0 | 0.48 to 0.68 | 0.11 to 0.31 | 0.20 × 0.20 | 5 × 10⁸ |
| C5 | 1.0 | 0.70 to 0.86 | 0.70 to 0.95 | 0.16 × 0.25 | 5 × 10⁸ |
| C6 | 2.0 | 0.01 to 0.17 | 0.69 to 0.94 | 0.16 × 0.25 | 1 × 10⁹ |
| C7 | 2.0 | 0.29 to 0.54 | 0.12 to 0.28 | 0.25 × 0.16 | 1 × 10⁹ |
| C8 | 2.0 | 0.38 to 0.58 | 0.70 to 0.90 | 0.20 × 0.20 | 1 × 10⁹ |
| C9 | 2.0 | 0.63 to 0.83 | 0.65 to 0.85 | 0.20 × 0.20 | 1 × 10⁹ |

All ten sit in z = 0.10 to 0.15 mm. The map has 8 overlapping pairs; the highest tile value is 3.5, where C1, C4, and C7 overlap (x 0.48 to 0.54 mm, y 0.15 to 0.25 mm). `problems.heat_source` and `problems.source_cell_power` add overlapping sources, as the data does.

Our one-off check (not a recorded run): the ten boxes in `configs/w1-problem.toml`, passed through `problems.source_cell_power` on 100 × 100 × 55 cells and divided by the tile volume times 5 × 10⁸ W/m³, rebuild tile map 27 to within 5.1 × 10⁻¹⁴. With x and y swapped the largest difference is 3.5, so the reading above is the one the boxes encode. The total source power is 13 mW, and each component is 0.04 mm² at 0.5, 1, or 2 mW.

Other maps the owner may prefer: maps 58 and 71 have the fewest overlapping pairs (4 each, highest tile value 3.0). Any of the 100 maps fits the same config format.

### 3.2 Power density cross-check from the code

The published equation is k ∇²T + q_V = 0 with lengths in m. The code uses lengths in mm and T = 293.15 + 25u (`eval.py` line 77), so ∇²T in m equals 25 × 10⁶ times the Laplacian of u in mm:

```text
25 × 10⁶ · k · Δu + q_V = 0
divide by 2.5 × 10⁸:     (k / 10) · Δu + q_V / (2.5 × 10⁸) = 0
```

So the code's conductivity is k / 10: 0.1 for k = 1 and 2 for k = 20, as in `heat_volumetric.py` lines 48 to 52 and `_get_k` in the notebook. Inside the heat layer the code's residual is `0.1 · Δu + 2f` (`heat_volumetric.py` line 54), so q_V = 2 × 2.5 × 10⁸ × f = 5 × 10⁸ · f W/m³, with f the tile value. Tile values 0.5, 1, and 2 give 2.5 × 10⁸, 5 × 10⁸, and 1 × 10⁹ W/m³, the same as the volume route in the table. A map sum of 5,200 gives 5,200 × 5 × 10⁸ W/m³ × (10⁻⁵ m)² × 5 × 10⁻⁵ m = 13 mW. This is our reading of the code.

### 3.3 ΔT_ref

ΔT_ref only rescales θ = (T − T_amb) / ΔT_ref, so any value that keeps θ near 1 works. W0 uses 1 K. [chip-thermal-feasibility.md, Sec. 4.1](literature/chip-thermal-feasibility.md#41-scaling-we-would-use-ours) already suggested about 10 K for W1.

1D estimate (our arithmetic, published inputs only): the 13 mW leave the heat layer upward through the 0.4 mm top layer and the top face, and downward through the 0.1 mm bottom layer and the bottom face. With A = 1 mm²:

```text
R_up   = 1 / (h_top · A) + 0.4 mm / (1 W/(m K) · A)  = 10⁶ / h_top + 400 K/W
R_down = 1 / (h_bot · A) + 0.1 mm / (20 W/(m K) · A) = 10⁶ / h_bot + 5 K/W
rise  ≈ P · R_up · R_down / (R_up + R_down)
```

| h_top, h_bot (W/(m² K)) | Estimated rise of the heat layer, chip average |
|---|---|
| 1000, 1000 | 7.6 K |
| 333.33, 1000 | 10.1 K |
| 1000, 333.33 | 12.4 K |
| 500, 500 | 14.2 K |
| 333.33, 333.33 | 20.7 K |

This ignores sideways spreading and the resistance inside the 0.05 mm heat layer, and the rise above a component is higher than the average. With ΔT_ref = 10 K the layer average gives θ of about 0.8 to 2.1. An unrecorded check with our classical solver on this layout gave rises of the same size. It is not a recorded run, so its numbers are not given here and none enter the config. No published temperature rise for W1 was used: the DeepOHeat-v1 test temperatures (`u_test_volume.npy`) were not downloaded.

### 3.4 The output grid G

G is the DeepOHeat-v1 test grid. Its points fall on z = 0.10 and 0.15 mm (z indices 10 and 15) and on every component edge, since the edges are multiples of 0.01 mm. `problems.output_grid` gives 571,256 points with spacing 1 × 10⁻⁵ m on each axis (our check). Size, our arithmetic: one field on G is 571,256 float64 values, about 4.57 MB, so the 28 reference fields of the proposed validation and held-out sets take about 128 MB.

The published reference solutions use a grid-point scheme with half the source on the planes z = 0.10 and 0.15 (Sec. 3.2), while our classical solver puts the exact box power in each cell (`problems.source_cell_power`). Both describe the same layer. Their test temperatures are not an exact reference for our solver, and we do not use them.

## 4. Points the owner should know before approving

- **Three layers or two.** The config lists the published three layers. With `interface = "per_layer"`, `pinn.py` builds one network per config layer, so three networks, with a split at z = 0.15 mm where k does not change. A two-layer config (z = 0, 0.10, 0.55 mm with k = 20, 1) has the same physics and gives two networks. This goes with the interface decision below.
- **Overlap.** Every published test map has overlapping components, so any published layout brings overlap into W1. A layout without overlap would be our own, not published.
- **`configs/w1-analyze.toml`.** `tests/test_configs.py` requires every `configs/w1-*.toml` to copy `[problem]`, `[params]`, and `[grid_out]` from `configs/w1-problem.toml`. `w1-analyze.toml` does not have them yet, and its header says it holds only decided values. So this proposal copies the three tables into `w1-analyze.toml` too, with a comment that they are proposed, not approved. `scripts/analyze.py` does not read them (it compares the problem hashes in the records), so this changes no behaviour. If the owner changes a value, it changes in both files.

## 5. Other decisions in #3, not decided here

This proposal did not choose these. The owner decided them on 2026-12-12, except the Stage 2 items; see the [research plan, Sec. 8](research-plan.md#w1-protocol-approved-2026-12-12-3).

- Gate rule: the accuracy acceptance rule and quantile ([training-pipeline.md, Sec. 10](training-pipeline.md#10-decisions-needed-from-the-team)), and whether validation solves count in setup cost.
- Stop and retry rules, and the maximum number of retries.
- Tuning and training budgets.
- Interface candidate: one network across the layers or one per layer ([model-equations.md, Sec. 6](model-equations.md#6-boundary-and-interface-handling)).
- Query block sizes for the trials.
- C3 predictor recipe and its agreement criterion (`predictor_model`, `predictor_fraction`, `agreement_factor`, `drift_max`), and the predictor timing: week 7 after the gate in the research plan, or before full training as in implementation-plan task 13.
- `spilu` as the stand-in for incomplete Cholesky, or a package for true incomplete Cholesky ([implementation plan, Sec. 7](implementation-plan.md#7-open-decisions-for-the-owner), decision 8).
- Keep or drop W3.
- From the owner's review comment on #3: the reverse-crossing outcome (Q5 in #36) and the empty-boundary policy for verification runs (Q3 in #36).
- Sizes of the validation and held-out sets (the config proposes 8 and 20).
