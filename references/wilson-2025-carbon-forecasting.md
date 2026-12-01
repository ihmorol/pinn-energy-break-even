# Wilson et al. (2025): performance-carbon trade-offs in shear flow forecasting

## Source

- Title: Performance-Carbon Trade-Offs across Architectural Biases in Shear Flow Forecasting
- Authors: Sophia N. Wilson, Jens Hesselbjerg Christensen, Raghavendra Selvan
- Year and publication or preprint version: preprint, arXiv:2509.24517v3 [cs.LG], 13 August 2026 (v1 posted 2025-09-29). No venue is printed. A Crossref title search on 2026-11-30 found no published version.
- DOI or source URL: https://arxiv.org/abs/2509.24517
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text (arXiv PDF v3, 15 pages)
- Local file: `downloads/wilson-2025-carbon-forecasting/wilson-2025-carbon-forecasting.pdf`, SHA-256 cded76c3ee4a52639c4b9473472f60e04e4328f915db015f5f77b5ac843810d0

## Question and setting

The paper asks how a model's receptive field and its assumption of periodicity relate to accuracy and to the carbon cost of training and inference. It compares seven forecasters that predict step by step (UNet, UNet-CN, their versions with circular padding, FNO, TFNO and UFNO), with about 17.5M to 19.3M parameters each. They are trained on 2D incompressible shear flow from The Well (Dedalus simulations, 256 × 512, 240 simulations), on one Nvidia A40 GPU. No classical solver is run or timed.

## Claims we may use

- Carbon method: Carbontracker estimates energy, and energy is turned into carbon with a fixed global average of 445 gCO2/kWh for 2024 (Section 3, "Carbon Footprint", p7). The paper does not say which parts of the machine Carbontracker measured.
- Total training carbon: UNet 2.72 kg (43 epochs, 12.7 h), UNet-CN 4.71 kg (27 epochs, 15.9 h), FNO 0.80 kg (12 epochs, 4.0 h) and UFNO 1.12 kg (30 epochs, 3.6 h) (Table 3, p9).
- Inference: one-step forecasts over 4,704 test samples cost 3.59 g (UNet) to 8.94 g (UFNO). 24 rollouts of 50 steps cost 2.11 to 2.81 g (Table 3, p9). Inference leaves out loading the model and is the mean ± SD over three runs (Table 3 caption).
- Training carbon comes from one run per model (Fig. 5 caption, p9; Limitations, p12).
- "Runtime and carbon footprint are correlated but not strictly proportional" across models, and more so for training (Section 4, p10; Fig. 6). The discussion says run time "is not a fully reliable proxy for carbon cost" (p11).
- UFNO has the lowest training cost per epoch (37 g) but the highest one-step inference cost (8.94 g) (p10).
- A toy PINN example (Fig. 1, p2) places a semi-supervised PINN on the Pareto front of test MSE against relative carbon, next to a network trained on data only and a PINN trained on the residual only. No numbers are printed, and the setup is adapted from another paper.
- Limits stated by the authors: learning rates were not tuned for each model (they differ by a factor of two between families), the number of epochs differs by about four times, there is one training run, one PDE and one GPU (Limitations, p12).

## Relevance to this project

- GC1 (metered energy): the paper does not disprove this gap. No classical solver is measured, and carbon is a tool estimate.
- GC3 (separate energy and runtime break-even): supports our choice to report energy and run time separately. On one GPU, run time does not rank the models in the same order as estimated energy.
- GC4 (tuning and failures charged): training cost is reported for each model, but tuning is not counted (the learning rates were taken from earlier work), and the cost of making the Dedalus dataset is not counted.
- Our reading: the toy PINN figure makes a general point only and cannot be cited for numbers.

## Check status and gaps

- Checked: the carbon tool and intensity, the Table 3 values, the single training run and the limits.
- Correction to the earlier note: the version we read is v3, dated 13 August 2026, not a v3 from 2025-09-29. The earlier note was based on the abstract only. It is now confirmed that the carbon is a Carbontracker estimate, not a meter reading.
- Not stated in the paper: which parts Carbontracker measured (GPU, CPU, DRAM) and the PUE setting.
