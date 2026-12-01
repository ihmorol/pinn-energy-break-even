# Strubell, Ganesh, McCallum (2019): Energy and policy considerations for deep learning in NLP

## Source

- Title: Energy and Policy Considerations for Deep Learning in NLP
- Authors: Emma Strubell, Ananya Ganesh, Andrew McCallum
- Year and publication or preprint version: 2019, Proceedings of the 57th Annual Meeting of the Association for Computational Linguistics (ACL 2019), Florence, pages 3645-3650. Crossref check on 2026-11-30: DOI 10.18653/v1/P19-1355 resolves to this proceedings article, pages 3645-3650, 3 authors.
- DOI or source URL: https://doi.org/10.18653/v1/P19-1355 ; PDF at https://aclanthology.org/P19-1355.pdf
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text.
- Access: full text (ACL Anthology PDF, 6 pages; all sections, tables and footnotes read)
- Local file: `downloads/strubell-2019-energy-policy/strubell-2019-energy-policy.pdf`, SHA-256 184c42b148a3db99f4a59ed8336c403dc2229bf3100bbc934212116acd8c61d9

## Question and setting

The paper estimates the energy, CO2 and cloud cost of training several NLP models (Transformer base and big, ELMo, BERT base, GPT-2, and a neural architecture search (NAS) run), and of the full development of one NLP pipeline (LISA). It is not a PDE paper. There is no accuracy matching and no inference cost per query.

Method (Section 2, p. 3646): each model was trained for up to 1 day with default settings. GPU power was sampled with nvidia-smi and CPU power with Intel RAPL, and then averaged. The total energy was then extrapolated from the training times and hardware reported in the original papers, multiplied by a power usage effectiveness (PUE) of 1.58, and turned into CO2 with the U.S. EPA factor of 0.954 lbs CO2e per kWh. Hardware: one NVIDIA Titan X GPU, except ELMo on 3 NVIDIA GTX 1080 Ti GPUs.

## Claims we may use

- Energy in kWh is p_t = 1.58 t (p_c + p_r + g p_g) / 1000, where p_c is the average CPU power, p_r the average DRAM power, p_g the average GPU power and g the number of GPUs (Eq. 1, p. 3646). CO2e = 0.954 p_t (Eq. 2, p. 3646).
- The totals are estimates: power is sampled during a run of up to one day and multiplied by training times taken from the original papers (Section 2, p. 3646). The paper gives no error bar or uncertainty for these totals.
- TPU power and carbon are left out "due to lack of public information on power draw for this hardware" (Table 3 caption, p. 3648).
- Table 3 (p. 3648): T2T base, P100x8, 1415.78 W, 12 h, 27 kWh with PUE, 26 lbs CO2e; T2T big, P100x8, 1515.43 W, 84 h, 201 kWh, 192 lbs; ELMo, P100x3, 517.66 W, 336 h, 275 kWh, 262 lbs; BERT base, V100x64, 12,041.51 W, 79 h, 1507 kWh, 1438 lbs; NAS, P100x8, 1515.43 W, 274,120 h, 656,347 kWh, 626,155 lbs.
- The NAS row is a search over network designs, not one training run. Its hours come from turning the 979M training steps reported by So et al. (2019) into "274,120 hours on 8 P100 GPUs" (Section 2.1, p. 3647).
- Table 1 (p. 3645) compares "Training one model (GPU)": NLP pipeline 39 lbs, "w/ tuning & experiments" 78,468 lbs, Transformer (big) 192 lbs, and "w/ neural arch. search" 626,155 lbs, against 126,000 lbs for an average car over its life, fuel included.
- Development cost case study (Section 4.2, p. 3648): 172 days, 123 small hyperparameter grid searches and 4789 jobs. Jobs lasted from 3 minutes ("indicating a crash") to 9 days, 52 hours on average, for a total of 9998 GPU days (27 years) on Titan X (72%) and M40 (28%) GPUs.
- Table 4 (p. 3648): one model 120 h, electricity cost $5; one tuning round (24 jobs) 2880 h, $118; all R&D (4789 jobs) 239,942 h, $9870, at an average U.S. electricity price of $0.12/kWh (footnote 9).
- Recommendation 1 (Section 5, pp. 3648-3649): authors should report training time, computing resources and how sensitive results are to hyperparameters. It asks for a measure of training time that does not depend on hardware, "such as gigaflops required to convergence", and a standard measure of sensitivity to data and hyperparameters.
- The paper advises faster hyperparameter search methods (random or Bayesian) instead of grid search (Section 5, p. 3649).

## Relevance to this project

- Measuring against estimating: this paper is the standard example of sampled power extended with published training times, plus a fixed PUE and a national CO2 factor. Our study measures the whole run, so we can cite this paper as the kind of estimate we avoid.
- GC4 (tuning and failures charged): the development case study shows that tuning and failed runs (jobs that crashed after 3 minutes are still among the 4789 jobs) can be far larger than one training run (120 h against 239,942 h). Our reading: this supports counting tuning and failed runs in S_P.
- Carbon labels: carbon here is energy times one fixed factor (0.954 lbs/kWh). Our reading: we should present carbon the same way, as a labelled conversion of measured energy, with the factor and its source stated.
- It is not about PINNs or PDEs, and it answers none of the GC or NC claims.

## Check status and gaps

- Checked against the full text: the methods, the equations, all four tables, the case study and the recommendations.
- Corrections to the old note: (1) The old note said "274,120 GPU hours". The paper says 274,120 hours on 8 P100 GPUs, and the Table 3 power (1515.43 W) is the total for 8 GPUs, so 274,120 is wall-clock hours for an 8-GPU setup. (2) The paper does not make the "five cars" comparison. Others worked it out from Table 1 (626,155 / 126,000 lbs, about 5), and Dodge et al. (2022) describe the result this way. Cite the rows of Table 1 and Table 3, not "five cars".
- Conflict to note: Patterson et al. (2022, Section 7) report that the actual emissions of the So et al. NAS were 3.2 tCO2e, against this paper's 284 tCO2e, 88 times lower. See [patterson-2022-carbon-plateau](patterson-2022-carbon-plateau.md).
