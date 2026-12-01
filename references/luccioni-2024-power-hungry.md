# Luccioni, Jernite, Strubell (2024): Power hungry processing

## Source

- Title: Power Hungry Processing: Watts Driving the Cost of AI Deployment?
- Authors: Alexandra Sasha Luccioni, Yacine Jernite, Emma Strubell
- Year and publication or preprint version: 2024, ACM Conference on Fairness, Accountability, and Transparency (FAccT '24), Rio de Janeiro; preprint arXiv:2311.16863v3 (15 Oct 2024). Crossref check on 2026-11-30 (one retry after HTTP 429): DOI 10.1145/3630106.3658542, The 2024 ACM Conference on Fairness Accountability and Transparency, pages 85-99, published 2024-06-03, 3 authors.
- DOI or source URL: https://doi.org/10.1145/3630106.3658542 ; preprint https://arxiv.org/abs/2311.16863
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of arXiv v3
- Access: full text of arXiv v3 (21 pages, including Appendix A model list and Appendix B evaluation). Page numbers below are the arXiv page numbers, not ACM pages 85-99.
- Local file: `downloads/luccioni-2024-power-hungry/luccioni-2024-power-hungry.pdf`, SHA-256 997025051680fd262e80da571ddb74d2af4e8f023baea9b6d4bd7539d163ab33

## Question and setting

Measures the inference (deployment) energy and carbon of 88 models across 10 tasks and 30 datasets in language and vision: 80 task-specific fine-tuned models and 8 multi-purpose models (Flan-T5 base to xxl, BLOOMz 560M to 7B). Each model ran 1,000 inferences per dataset, without batching, repeated 10 times. It also computes, for 4 BLOOMz models, how many inferences make inference energy equal training plus fine-tuning energy. Not a PDE paper.

## Claims we may use

- Measurement: one node of 8 NVIDIA A100-SXM4-80GB GPUs on AWS, region us-west-2 (Oregon, 297.6 g CO2eq per kWh), with the Code Carbon package measuring energy and carbon during inference (Section 3.2, p. 5). Experiments ran on a single GPU, but "the idle power usage of the other GPUs is also reflected in the numbers" (footnote 3, p. 5).
- Code Carbon logs give a breakdown by GPU, CPU and RAM (p. 5).
- Reporting: because carbon varies with the region's energy source, "it is therefore helpful to report both energy and carbon separately to allow for meaningful comparisons across regions and hardware" (Section 3.2, p. 5).
- Repeats: each set of inferences was run 10 times "to ensure statistical significance" (Section 3.2, p. 4). Table 2 gives mean and standard deviation per task.
- Whole-study cost: 754.66 kWh and 178.97 kg CO2eq for all experiments and evaluation (p. 5 and Ethical Considerations, p. 15).
- Per 1,000 inferences (Table 2, p. 6): text classification mean 0.002 kWh (std 0.001); image classification 0.007 (0.001); text generation 0.047 (0.03); summarization 0.049 (0.01); image generation 2.907 (3.31). Task means differ by a factor of over 1450 (p. 6). The least efficient single image-generation model used 11.49 kWh per 1,000 inferences (p. 6).
- Multi-purpose models (Table 3, p. 10) per 1,000 inferences: Flan-T5-base 0.026 kWh, Flan-T5-xxl 0.083 kWh, BLOOMz-560M 0.054 kWh, BLOOMz-7B 0.104 kWh.
- Cost parity (Section 4.3, Table 5, p. 12): training energy (from the BLOOM carbon paper logs), fine-tuning energy and measured per-inference energy give parity at 592,570,000 inferences (BLOOMz-7B: 51,686 kWh training, 7,571 kWh fine-tuning, 1.0 × 10^-4 kWh per inference), 395,602,740 (3B), 292,467,741 (1B) and 204,592,592 (560M).
- The fine-tuning energy was estimated, and footnote 6 (p. 12) says such an estimate can be based on GPU TDP: "while it assumes 100% GPU utilization, it is the most accurate estimate possible without energy usage tracking during training."
- Parity "grows with model size"; "Training remains orders of magnitude more energy- and carbon- intensive than inference" per run, but parity "can be reached quickly for many popular models" (Section 5, p. 13).
- Total life-cycle comparison is rarely possible because the energy of all life-cycle steps "is very rarely available"; neither BLOOMz nor Flan-T5 papers reported training energy (Section 4.3, p. 12).
- Context figures cited, not measured here: AWS says inference is 80 to 90% of ML cloud demand; Meta attributes about one-third of its ML carbon footprint to inference; Google (Patterson et al. 2022) 60% inference, 40% training (Section 1, p. 2).
- Tools disagree: Code Carbon, MLCO2 and LLMCarbon "adopt different approaches and output different results" (Section 2, p. 3).

## Relevance to this project

- GC2 and GC3 context: this is the closest green-AI precedent for a break-even count, N = (training + fine-tuning energy) / per-inference energy. But the training side is taken from logs or TDP-based estimates, the inference side is measured, and the comparison is between life-cycle stages of one model, not between a learned model and a classical solver. No accuracy matching, no second method. It does not weaken GC2 or GC3.
- Separating per-query and training cost: direct support. Inference energy is measured per 1,000 queries and kept separate from training energy (Table 5).
- Measuring versus estimating: it mixes a measured inference side with an estimated training side and says TDP-based estimates assume 100% utilization. Our reading: an example of why both S and e should be metered in one setup.
- Carbon labelling: recommends reporting energy and carbon separately, with region and grid factor (297.6 g/kWh) stated.

## Check status and gaps

- Confirmed: full text v3 read; FAccT pages 85-99 from Crossref.
- Arithmetic check (ours): parity equals (training + fine-tuning) / per-inference energy for 7B, 1B and 560M. For 3B, (25,634 + 3,242) / 7.3 × 10^-5 = 395,561,644, not the printed 395,602,740; small inconsistency, likely from rounding. The Table 5 caption says "required to sum to the training cost" but the numbers include fine-tuning.
- Correction to the old note: the old note gave a range "0.002 kWh to 11.49 kWh"; the first is a task mean (Table 2) and the second a single model, so they should not be quoted as one range.
- Code Carbon readings on cloud GPUs are tool readings; the paper gives no independent check of their accuracy.
- Magnitudes are for language and vision models; do not transfer them to PDE solvers.
