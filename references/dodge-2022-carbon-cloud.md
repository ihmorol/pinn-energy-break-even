# Dodge et al. (2022): Measuring the carbon intensity of AI in cloud instances

## Source

- Title: Measuring the Carbon Intensity of AI in Cloud Instances
- Authors: Jesse Dodge, Taylor Prewitt, Remi Tachet des Combes, Erika Odmark, Roy Schwartz, Emma Strubell, Alexandra Sasha Luccioni, Noah A. Smith, Nicole DeCario, Will Buchanan
- Year and publication or preprint version: 2022, ACM Conference on Fairness, Accountability, and Transparency (FAccT '22), Seoul; preprint arXiv:2206.05229v1 (10 Jun 2022). Crossref check on 2026-11-30: DOI 10.1145/3531146.3533234, 2022 ACM Conference on Fairness Accountability and Transparency, pages 1877-1894, published 2022-06-20, 10 authors.
- DOI or source URL: https://doi.org/10.1145/3531146.3533234 ; preprint https://arxiv.org/abs/2206.05229
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of arXiv v1
- Access: full text of arXiv v1 (25 pages, including appendix Figures 5 to 15 and Tables 6 to 13). Page numbers below are arXiv pages.
- Local file: `downloads/dodge-2022-carbon-cloud/dodge-2022-carbon-cloud.pdf`, SHA-256 f5ffcb4accc8b7b35def3cc110fb432bd1d36ec6552f42a29dc4c907e2e53264

## Question and setting

How should the operational carbon of AI workloads be measured and reported, and can shifting jobs in space or time reduce it? The authors build a tool for Microsoft Azure that combines GPU energy of a single cloud instance with location-based, time-specific marginal carbon intensity from WattTime. They measure 11 training jobs (BERT fine-tuning and pretraining, a partly trained 6.1B parameter transformer, 3 DenseNets, 5 ViTs), compare 16 regions, and simulate two scheduling methods (Flexible Start and Pause and Resume). Not a PDE paper.

## Claims we may use

- Software Carbon Intensity (Green Software Foundation): SCI = ((E × I) + M) per R, where E is energy in kWh (here GPU only), I the location-based marginal carbon intensity (g CO2eq/kWh from WattTime), M embodied carbon and R the functional unit, here one training job (Section 3.1, Eq. 1, p. 4). The paper measures only operational emissions O = E × I (p. 5).
- Boundary: only GPU energy of a single cloud instance is measured, because CPU, RAM and storage are shared across instances. The authors say their energy and emissions "are underestimates" (Section 3.2, pp. 5-6). PUE overheads are not included (p. 6).
- Component check: BERT base on one NVIDIA TITAN X for 12 hours, GPU sampled with nvidia-smi and CPU and DRAM with Intel RAPL: GPU 187.1 W (74%), CPU0 22.9 W, CPU1 9.3 W, DRAM0 23.0 W, DRAM1 9.3 W, total 251.6 W (Table 1, p. 6).
- Energy per job (Table 2, p. 7): BERT fine-tune 4 V100, 6 h, 3.1 kWh; BERT pretrain 8 V100, 36 h, 37.3 kWh; 6B transformer 256 A100, 192 h, 13,812.4 kWh; DenseNet 121 1 P40, 0.3 h, 0.02 kWh; ViT Huge 4 V100, 216 h, 237.6 kWh.
- Extrapolation: the 6B run reached about 13% of training; full training estimated as (60/8) × 13.8 = 103.5 MWh (Section 4.1, p. 7). The Table 2 caption gives 103,593 kWh.
- Region: BERT pretraining in 16 regions ranges from about 7k to 26k grams CO2 (Figure 1, p. 8). The full 6B run would emit 21 to 78 metric tons CO2 depending on region (p. 9).
- Time of day: for BERT fine-tuning in Central US, the start time changes emissions by up to 8% (Table 3, Section 5.2, p. 10).
- Time series: marginal emissions for 2020 at 5-minute granularity, and energy per 5-minute interval (Section 6, p. 10).
- Comparison with prior estimates (p. 10): kWh per GPU hour 0.07 to 0.28 here vs 0.22 to 0.47 and 0.36 in two Patterson et al. reports (theirs include PUE); g CO2 per kWh average 200 in the cleanest region and 755 in the dirtiest.
- Scheduling results with a 24 h allowed delay (Table 4, p. 13): Flexible Start saves 26.8% for DenseNet 121 but 0.5% for the 6B run; Pause and Resume saves 2.5% for the 6B run. With a 100% allowed delay (Table 5, p. 13), Pause and Resume saves 11.4% for the 6B run. Figure 4 caption (p. 12) gives up to about 25% savings in some regions for the 6B run. The results use historical data and are "the best achievable, assuming access to an oracle" (p. 13).
- Reporting recommendation: "record and report the amount of emissions incurred by ML projects, starting with the initial exploratory training phases all the way through hyperparameter tuning and deployment for the final model" (Section 7, p. 13).
- Market-based offsets: deciding when and where to run "should be based on a grid emissions signal, not the amount of emissions offset"; "purchasing clean energy is not the same as consuming clean energy" (Section 2, p. 3).
- Tools such as Code Carbon and Carbon Tracker give results that "vary significantly and are not fully representative of the true emissions" (Section 2, p. 3, citing other work).

## Relevance to this project

- Carbon labelling: the clearest support for treating carbon as measured energy times a stated, location- and time-specific intensity, with the energy boundary stated (GPU only here, labelled as an underestimate).
- Energy boundary: shows that a GPU-only boundary misses about a quarter of node power in one test (74% GPU in Table 1). Our reading: our report must state whether CPU, DRAM and idle power are inside the measured boundary.
- GC4: recommends counting exploratory runs and hyperparameter tuning, which supports charging tuning and failed runs to setup cost.
- Separating per-query and training cost: the reporting recommendation runs from exploration through deployment. Our reading: per-query cost belongs in the same accounting as training.
- Measured versus estimated: GPU energy is measured; the 103.5 MWh full-run figure and the scheduling savings are extrapolations or simulations, and the paper labels them so.

## Check status and gaps

- Confirmed: full text v1 read; full author list and DOI confirmed from the PDF and Crossref (the old note had an incomplete author list).
- Small inconsistencies: BERT fine-tuning is 3.1 kWh in Table 2 and Figure 6 but "around 3.2 kWh" in the text (p. 7); the full 6B estimate is 103.5 MWh in the text and 103,593 kWh in the Table 2 caption.
- The paper does not say how GPU energy was read on Azure instances (driver counter or other); only the Table 1 desktop test names nvidia-smi and RAPL.
- Kilogram figures are cloud results; do not use them for our single-machine runs.
