# Luccioni, Jernite, Strubell (2024): Power hungry processing

## Source

- Title: Power Hungry Processing: Watts Driving the Cost of AI Deployment?
- Authors: Alexandra Sasha Luccioni, Yacine Jernite, Emma Strubell
- Year and publication or preprint version: 2024, ACM Conference on Fairness, Accountability, and Transparency (FAccT '24), Rio de Janeiro. Preprint arXiv:2311.16863v3 (15 Oct 2024). Crossref check on 2026-11-30 (one retry after HTTP 429): DOI 10.1145/3630106.3658542, The 2024 ACM Conference on Fairness Accountability and Transparency, pages 85-99, published 2024-06-03, 3 authors.
- DOI or source URL: https://doi.org/10.1145/3630106.3658542 ; preprint https://arxiv.org/abs/2311.16863
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v3 text.
- Access: full text of arXiv v3 (21 pages, including the model list in Appendix A and the evaluation in Appendix B). Page numbers below are arXiv page numbers, not ACM pages 85-99.
- Local file: `downloads/luccioni-2024-power-hungry/luccioni-2024-power-hungry.pdf`, SHA-256 997025051680fd262e80da571ddb74d2af4e8f023baea9b6d4bd7539d163ab33

## Question and setting

The paper measures the energy and carbon of using 88 models after deployment (inference), across 10 tasks and 30 datasets in language and vision. There are 80 models fine-tuned for one task each and 8 general-purpose models (Flan-T5 base to xxl, BLOOMz 560M to 7B). Each model ran 1,000 inferences per dataset, without batching, and this was repeated 10 times. For 4 BLOOMz models, the paper also works out how many inferences it takes for inference energy to equal training plus fine-tuning energy. It is not a PDE paper.

## Claims we may use

- Measurement: one AWS node with 8 NVIDIA A100-SXM4-80GB GPUs in region us-west-2 (Oregon, 297.6 g CO2eq per kWh). The Code Carbon package measured energy and carbon during inference (Section 3.2, p. 5). Experiments ran on one GPU, but "the idle power usage of the other GPUs is also reflected in the numbers" (footnote 3, p. 5).
- The Code Carbon logs split the energy into GPU, CPU and RAM (p. 5).
- Reporting: carbon depends on the region's energy sources, so "it is therefore helpful to report both energy and carbon separately to allow for meaningful comparisons across regions and hardware" (Section 3.2, p. 5).
- Repeats: each set of inferences was run 10 times "to ensure statistical significance" (Section 3.2, p. 4). Table 2 gives the mean and standard deviation for each task.
- Cost of the whole study: 754.66 kWh and 178.97 kg CO2eq for all experiments and evaluation (p. 5 and Ethical Considerations, p. 15).
- Energy per 1,000 inferences (Table 2, p. 6): text classification mean 0.002 kWh (std 0.001), image classification 0.007 (0.001), text generation 0.047 (0.03), summarization 0.049 (0.01), image generation 2.907 (3.31). The task means differ by a factor of more than 1450 (p. 6). The least efficient single image-generation model used 11.49 kWh per 1,000 inferences (p. 6).
- General-purpose models (Table 3, p. 10), per 1,000 inferences: Flan-T5-base 0.026 kWh, Flan-T5-xxl 0.083 kWh, BLOOMz-560M 0.054 kWh, BLOOMz-7B 0.104 kWh.
- Where costs become equal (Section 4.3, Table 5, p. 12): training energy (from the logs in the BLOOM carbon paper), fine-tuning energy and the measured energy per inference give equal cost at 592,570,000 inferences for BLOOMz-7B (51,686 kWh training, 7,571 kWh fine-tuning, 1.0 × 10^-4 kWh per inference), 395,602,740 for 3B, 292,467,741 for 1B and 204,592,592 for 560M.
- The fine-tuning energy was estimated. Footnote 6 (p. 12) says such an estimate can be based on GPU TDP: "while it assumes 100% GPU utilization, it is the most accurate estimate possible without energy usage tracking during training."
- The number of inferences needed to reach equal cost "grows with model size". "Training remains orders of magnitude more energy- and carbon- intensive than inference" per run, but equal cost "can be reached quickly for many popular models" (Section 5, p. 13).
- A full life-cycle comparison is rarely possible because the energy of all the life-cycle steps "is very rarely available". Neither the BLOOMz nor the Flan-T5 papers reported training energy (Section 4.3, p. 12).
- Figures cited from others, not measured here: AWS says inference is 80 to 90% of ML cloud demand, Meta puts about one-third of its ML carbon footprint on inference, and Google (Patterson et al. 2022) gives 60% inference and 40% training (Section 1, p. 2).
- The tools disagree: Code Carbon, MLCO2 and LLMCarbon "adopt different approaches and output different results" (Section 2, p. 3).

## Relevance to this project

- GC2 and GC3 (parametric break-even, separate energy and runtime break-even), background: this is the closest earlier green-AI example of a break-even count, N = (training + fine-tuning energy) / energy per inference. But the training side comes from logs or TDP estimates while the inference side is measured, and the comparison is between life-cycle stages of one model, not between a learned model and a classical solver. There is no accuracy matching and no second method. It does not weaken GC2 or GC3.
- Per-query cost and training cost: direct support. Inference energy is measured per 1,000 queries and kept apart from training energy (Table 5).
- Measuring against estimating: it mixes a measured inference side with an estimated training side, and says TDP estimates assume 100% utilization. Our reading: this is an example of why both S and e should be measured in one setup.
- Carbon labels: the paper advises reporting energy and carbon separately, with the region and grid factor (297.6 g/kWh) stated.

## Check status and gaps

- Checked: we read the full v3 text. FAccT pages 85-99 come from Crossref.
- Our arithmetic check: the equal-cost number is (training + fine-tuning) / energy per inference for 7B, 1B and 560M. For 3B, (25,634 + 3,242) / 7.3 × 10^-5 = 395,561,644, not the printed 395,602,740. This small mismatch is probably from rounding. The Table 5 caption says "required to sum to the training cost", but the numbers include fine-tuning.
- Correction to the old note: the old note gave a range of "0.002 kWh to 11.49 kWh". The first is a task mean (Table 2) and the second is one model, so they should not be quoted as one range.
- The Code Carbon readings on cloud GPUs are tool readings, and the paper does not check their accuracy against anything else.
- The sizes are for language and vision models. Do not carry them over to PDE solvers.
