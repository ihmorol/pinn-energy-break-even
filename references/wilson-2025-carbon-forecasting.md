# Wilson et al. (2025): performance-carbon trade-offs in shear flow forecasting

## Source

- Title: Performance-Carbon Trade-Offs across Architectural Biases in Shear Flow Forecasting
- Authors: Sophia N. Wilson, Jens Hesselbjerg Christensen, Raghavendra Selvan
- Year and publication or preprint version: preprint, arXiv:2509.24517v3 [cs.LG], 13 August 2026 (v1 posted 2025-09-29). No venue printed. Crossref title search on 2026-11-30 found no published version.
- DOI or source URL: https://arxiv.org/abs/2509.24517
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read. Not yet read by a human member.
- Access: full text (arXiv PDF v3, 15 pages)
- Local file: `downloads/wilson-2025-carbon-forecasting/wilson-2025-carbon-forecasting.pdf`, SHA-256 cded76c3ee4a52639c4b9473472f60e04e4328f915db015f5f77b5ac843810d0

## Question and setting

How are a model's receptive field and periodicity assumption linked to accuracy and to carbon cost in training and inference? Seven autoregressive forecasters (UNet, UNet-CN, their circular-padded versions, FNO, TFNO, UFNO), about 17.5M to 19.3M parameters, trained on 2D incompressible shear flow from The Well (Dedalus simulations, 256 × 512, 240 simulations). One Nvidia A40 GPU. No classical solver is run or timed.

## Claims we may use

- Carbon method: Carbontracker estimates energy; energy is converted with a fixed global average of 445 gCO2/kWh for 2024 (Section 3, "Carbon Footprint", p7). The paper does not state which components Carbontracker measured.
- Training carbon totals: UNet 2.72 kg (43 epochs, 12.7 h); UNet-CN 4.71 kg (27 epochs, 15.9 h); FNO 0.80 kg (12 epochs, 4.0 h); UFNO 1.12 kg (30 epochs, 3.6 h) (Table 3, p9).
- Inference: one-step forecasts over 4,704 test samples cost 3.59 g (UNet) to 8.94 g (UFNO); 24 rollouts of 50 steps cost 2.11 to 2.81 g (Table 3, p9). Inference excludes model loading and is mean ± SD over three runs (Table 3 caption).
- Training carbon is from a single run per model (Fig. 5 caption, p9; Limitations, p12).
- "Runtime and carbon footprint are correlated but not strictly proportional" across models, more so for training (Section 4, p10; Fig. 6). Discussion: runtime "is not a fully reliable proxy for carbon cost" (p11).
- UFNO has the lowest training cost per epoch (37 g) but the highest one-step inference cost (8.94 g) (p10).
- A toy PINN example (Fig. 1, p2) shows a semi-supervised PINN on the Pareto front of test MSE against relative carbon, compared with a data-only network and a residual-only PINN; no numbers are printed and the setup is adapted from another paper.
- Author limitations: learning rates were not tuned per model (factor of two between families), epoch counts differ by about four times, single training run, one PDE, one GPU (Limitations, p12).

## Relevance to this project

- GC1: does not falsify it. No classical solver is measured, and carbon is tool-estimated.
- GC3: supports our choice to report energy and runtime separately. The paper shows that runtime does not rank models the same way as estimated energy, on one GPU.
- GC4: training cost is reported per model, but tuning is not charged (learning rates were inherited from prior work), and the data generation cost of the Dedalus dataset is not counted.
- Our reading: the PINN toy figure is a qualitative point only and cannot be cited for numbers.

## Check status and gaps

- Confirmed: carbon tool and intensity, Table 3 values, single-run training, limitations.
- Correction to the earlier note: the version read is v3 dated 13 August 2026, not a 2025-09-29 v3. The earlier note was abstract-level; carbon is confirmed to be a Carbontracker estimate, not a meter reading.
- Not stated in the paper: Carbontracker's measured components (GPU, CPU, DRAM) and PUE setting.
