# Dodge et al. (2022): Measuring the carbon intensity of AI in cloud instances

## Source

- Title: Measuring the Carbon Intensity of AI in Cloud Instances
- Authors: Jesse Dodge, Taylor Prewitt, Remi Tachet des Combes, Erika Odmark, Roy Schwartz, Emma Strubell, Alexandra Sasha Luccioni, Noah A. Smith, Nicole DeCario, Will Buchanan
- Year and publication or preprint version: 2022, ACM Conference on Fairness, Accountability, and Transparency (FAccT '22), Seoul. Preprint arXiv:2206.05229v1 (10 Jun 2022). Crossref check on 2026-11-30: DOI 10.1145/3531146.3533234, 2022 ACM Conference on Fairness Accountability and Transparency, pages 1877-1894, published 2022-06-20, 10 authors.
- DOI or source URL: https://doi.org/10.1145/3531146.3533234 ; preprint https://arxiv.org/abs/2206.05229
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v1 text.
- Access: full text of arXiv v1 (25 pages, including appendix Figures 5 to 15 and Tables 6 to 13). Page numbers below are arXiv pages.
- Local file: `downloads/dodge-2022-carbon-cloud/dodge-2022-carbon-cloud.pdf`, SHA-256 f5ffcb4accc8b7b35def3cc110fb432bd1d36ec6552f42a29dc4c907e2e53264

## Question and setting

The paper asks how to measure and report the carbon that AI jobs emit while they run, and whether moving jobs to another place or time can lower it. The authors build a tool for Microsoft Azure. It combines the GPU energy of a single cloud instance with the marginal carbon intensity from WattTime for that location and time. They measure 11 training jobs (BERT fine-tuning and pretraining, a partly trained 6.1B parameter transformer, 3 DenseNets and 5 ViTs), compare 16 regions, and simulate two scheduling methods (Flexible Start, and Pause and Resume). It is not a PDE paper.

## Claims we may use

- Software Carbon Intensity (Green Software Foundation): SCI = ((E × I) + M) per R. E is energy in kWh (GPU only here), I is the marginal carbon intensity for the location (g CO2eq/kWh from WattTime), M is embodied carbon, and R is the unit of work, here one training job (Section 3.1, Eq. 1, p. 4). The paper measures only the emissions from running the job, O = E × I (p. 5).
- Boundary: only the GPU energy of one cloud instance is measured, because CPU, RAM and storage are shared with other instances. The authors say their energy and emissions "are underestimates" (Section 3.2, pp. 5-6). PUE overheads are not included (p. 6).
- Check of the parts of a machine: BERT base on one NVIDIA TITAN X for 12 hours, with the GPU read by nvidia-smi and CPU and DRAM read by Intel RAPL. GPU 187.1 W (74%), CPU0 22.9 W, CPU1 9.3 W, DRAM0 23.0 W, DRAM1 9.3 W, total 251.6 W (Table 1, p. 6).
- Energy per job (Table 2, p. 7): BERT fine-tune on 4 V100, 6 h, 3.1 kWh; BERT pretrain on 8 V100, 36 h, 37.3 kWh; 6B transformer on 256 A100, 192 h, 13,812.4 kWh; DenseNet 121 on 1 P40, 0.3 h, 0.02 kWh; ViT Huge on 4 V100, 216 h, 237.6 kWh.
- Extrapolation: the 6B run reached about 13% of its training. The full training is estimated as (60/8) × 13.8 = 103.5 MWh (Section 4.1, p. 7). The Table 2 caption gives 103,593 kWh.
- Region: BERT pretraining in 16 regions emits from about 7k to 26k grams CO2 (Figure 1, p. 8). The full 6B run would emit 21 to 78 metric tons CO2, depending on the region (p. 9).
- Time of day: for BERT fine-tuning in Central US, the start time changes emissions by up to 8% (Table 3, Section 5.2, p. 10).
- Time series: marginal emissions for 2020 in 5-minute steps, and energy for each 5-minute step (Section 6, p. 10).
- Comparison with earlier estimates (p. 10): 0.07 to 0.28 kWh per GPU hour here, against 0.22 to 0.47 and 0.36 in two reports by Patterson et al. (theirs include PUE). Average g CO2 per kWh is 200 in the cleanest region and 755 in the dirtiest.
- Scheduling with up to 24 h of delay allowed (Table 4, p. 13): Flexible Start saves 26.8% for DenseNet 121 but 0.5% for the 6B run. Pause and Resume saves 2.5% for the 6B run. With a delay of up to 100% of the job length allowed (Table 5, p. 13), Pause and Resume saves 11.4% for the 6B run. The Figure 4 caption (p. 12) gives savings of up to about 25% in some regions for the 6B run. These results use past data and are "the best achievable, assuming access to an oracle" (p. 13).
- Reporting advice: "record and report the amount of emissions incurred by ML projects, starting with the initial exploratory training phases all the way through hyperparameter tuning and deployment for the final model" (Section 7, p. 13).
- Offsets bought on the market: deciding when and where to run "should be based on a grid emissions signal, not the amount of emissions offset", and "purchasing clean energy is not the same as consuming clean energy" (Section 2, p. 3).
- Tools such as Code Carbon and Carbon Tracker give results that "vary significantly and are not fully representative of the true emissions" (Section 2, p. 3, citing other work).

## Relevance to this project

- Carbon labels: this is the clearest support for reporting carbon as measured energy times a stated carbon intensity for a given place and time, and for stating the energy boundary. Here the boundary is the GPU only, and the paper labels the result as too low.
- Energy boundary: in one test the GPU was 74% of machine power (Table 1), so a GPU-only boundary misses about a quarter. Our reading: our report must state whether CPU, DRAM and idle power are inside the measured boundary.
- GC4 (tuning and failures charged): the paper advises counting early trial runs and hyperparameter tuning. This supports adding tuning and failed runs to the setup cost.
- Per-query cost and training cost: the reporting advice covers everything from early trials to deployment. Our reading: per-query cost belongs in the same total as training.
- Measured against estimated: GPU energy is measured. The 103.5 MWh figure for the full run and the scheduling savings are extrapolations or simulations, and the paper says so.

## Check status and gaps

- Checked: we read the full v1 text and confirmed the full author list and DOI from the PDF and Crossref (the old note had an incomplete author list).
- Small mismatches in the paper: BERT fine-tuning is 3.1 kWh in Table 2 and Figure 6 but "around 3.2 kWh" in the text (p. 7). The full 6B estimate is 103.5 MWh in the text and 103,593 kWh in the Table 2 caption.
- The paper does not say how GPU energy was read on the Azure instances (driver counter or something else). Only the desktop test in Table 1 names nvidia-smi and RAPL.
- The kilogram figures are cloud results. Do not use them for our runs on a single machine.
