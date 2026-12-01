# Strubell, Ganesh, McCallum (2019): Energy and policy considerations for deep learning in NLP

## Source

- Title: Energy and Policy Considerations for Deep Learning in NLP
- Authors: Emma Strubell, Ananya Ganesh, Andrew McCallum
- Year and publication or preprint version: 2019, Proceedings of the 57th Annual Meeting of the Association for Computational Linguistics (ACL 2019), Florence, pages 3645-3650. Crossref check on 2026-11-30: DOI 10.18653/v1/P19-1355 resolves to this proceedings article, pages 3645-3650, 3 authors.
- DOI or source URL: https://doi.org/10.18653/v1/P19-1355 ; PDF at https://aclanthology.org/P19-1355.pdf
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read
- Access: full text (ACL Anthology PDF, 6 pages, all sections, tables and footnotes read)
- Local file: `downloads/strubell-2019-energy-policy/strubell-2019-energy-policy.pdf`, SHA-256 184c42b148a3db99f4a59ed8336c403dc2229bf3100bbc934212116acd8c61d9

## Question and setting

The paper estimates the energy, CO2 and cloud cost of training several NLP models (Transformer base and big, ELMo, BERT base, GPT-2, and a neural architecture search (NAS) run) and of the full development of one NLP pipeline (LISA). It is not a PDE paper. There is no accuracy matching and no per-query inference cost.

Method (Section 2, p. 3646): each model was trained for at most 1 day with default settings. GPU power was sampled with nvidia-smi and CPU power with Intel RAPL, then averaged. Total energy was then extrapolated using the training times and hardware reported in the original papers, multiplied by a power usage effectiveness (PUE) of 1.58, and converted to CO2 with the U.S. EPA factor of 0.954 lbs CO2e per kWh. Hardware: one NVIDIA Titan X GPU, except ELMo on 3 NVIDIA GTX 1080 Ti GPUs.

## Claims we may use

- Energy is computed as p_t = 1.58 t (p_c + p_r + g p_g) / 1000 in kWh, where p_c is average CPU power, p_r average DRAM power, p_g average GPU power and g the GPU count (Eq. 1, p. 3646). CO2e = 0.954 p_t (Eq. 2, p. 3646).
- The totals are estimates: power is sampled during a run of at most one day and multiplied by training times taken from the original papers (Section 2, p. 3646). The paper gives no error bar or uncertainty for these totals.
- TPU power and carbon are left out "due to lack of public information on power draw for this hardware" (Table 3 caption, p. 3648).
- Table 3 (p. 3648): T2T base, P100x8, 1415.78 W, 12 h, 27 kWh with PUE, 26 lbs CO2e; T2T big, P100x8, 1515.43 W, 84 h, 201 kWh, 192 lbs; ELMo, P100x3, 517.66 W, 336 h, 275 kWh, 262 lbs; BERT base, V100x64, 12,041.51 W, 79 h, 1507 kWh, 1438 lbs; NAS, P100x8, 1515.43 W, 274,120 h, 656,347 kWh, 626,155 lbs.
- The NAS row is a search over architectures, not a single training run. Its hours come from converting the reported 979M training steps of So et al. (2019) to "274,120 hours on 8 P100 GPUs" (Section 2.1, p. 3647).
- Table 1 (p. 3645) compares "Training one model (GPU)": NLP pipeline 39 lbs, "w/ tuning & experiments" 78,468 lbs, Transformer (big) 192 lbs, "w/ neural arch. search" 626,155 lbs, against an average car lifetime including fuel of 126,000 lbs.
- Development cost case study (Section 4.2, p. 3648): 172 days, 123 small hyperparameter grid searches, 4789 jobs, job lengths from 3 minutes ("indicating a crash") to 9 days, average 52 hours, total 9998 GPU days (27 years) on Titan X (72%) and M40 (28%) GPUs.
- Table 4 (p. 3648): one model 120 h, electricity cost $5; one tune (24 jobs) 2880 h, $118; all R&D (4789 jobs) 239,942 h, $9870, at an average U.S. electricity price of $0.12/kWh (footnote 9).
- Recommendation 1 (Section 5, pp. 3648-3649): authors should report training time, computational resources and sensitivity to hyperparameters. It asks for a hardware-independent measure of training time "such as gigaflops required to convergence" and a standard measure of sensitivity to data and hyperparameters.
- The paper recommends more efficient hyperparameter search (random or Bayesian) instead of grid search (Section 5, p. 3649).

## Relevance to this project

- Measuring rather than estimating: this paper is the standard example of sampled power extrapolated with published training times plus a fixed PUE and a national CO2 factor. Our study meters the whole run, so we can cite it as the estimate category we avoid.
- GC4: its development case study shows tuning and failed runs (jobs that crashed after 3 minutes are still in the 4789 jobs) can dwarf a single training run (120 h vs 239,942 h). Our reading: this supports charging tuning and failed runs in S_P.
- Carbon labelling: carbon here is energy times one fixed factor (0.954 lbs/kWh). Our reading: we should present carbon the same way, as a labelled conversion of measured energy with the factor and its source stated.
- Not about PINNs or PDEs; no GC or NC claim is answered by it.

## Check status and gaps

- Confirmed from full text: methods, equations, all four tables, case study and recommendations.
- Corrections to the old note: (1) the old note said "274,120 GPU hours". The paper says 274,120 hours on 8 P100 GPUs, and the Table 3 power (1515.43 W) is the 8-GPU total, so 274,120 is wall-clock hours of an 8-GPU setup. (2) The "five cars" comparison is not stated in the paper. It is a ratio others drew from Table 1 (626,155 / 126,000 lbs, about 5); Dodge et al. (2022) describe the result this way. Cite Table 1 and Table 3 rows, not "five cars".
- Conflict to note: Patterson et al. (2022, Section 7) report that the actual emissions of the So et al. NAS were 3.2 tCO2e against this paper's 284 tCO2e, a factor of 88 lower. See [patterson-2022-carbon-plateau](patterson-2022-carbon-plateau.md).
