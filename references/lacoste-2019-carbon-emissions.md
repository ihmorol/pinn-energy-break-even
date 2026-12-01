# Lacoste et al. (2019): Quantifying the carbon emissions of machine learning

## Source

- Title: Quantifying the Carbon Emissions of Machine Learning
- Authors: Alexandre Lacoste, Alexandra Luccioni, Victor Schmidt, Thomas Dandres
- Year and publication or preprint version: 2019 preprint, arXiv:1910.09700v2 (4 Nov 2019), marked "Preprint. Under review." Presented at the Tackling Climate Change with Machine Learning workshop, NeurIPS 2019 (non-archival, per the old note). Crossref title search on 2026-11-30 (3 rows): no record of this paper; the hits were unrelated papers with similar titles. Treat it as an arXiv preprint.
- DOI or source URL: https://arxiv.org/abs/1910.09700
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read
- Access: full text (8 pages, including Appendix A grid data and Appendix B hardware table)
- Local file: `downloads/lacoste-2019-carbon-emissions/lacoste-2019-carbon-emissions.pdf`, SHA-256 696e4d3c6a14bfbcc568dd1ca91da678ac604180d7b424d8de75c53672326e73

## Question and setting

The paper presents the Machine Learning Emissions Calculator (https://mlco2.github.io/impact/), a tool that approximates the CO2eq of training a model from the server region, GPU type and training time. It explains the factors and lists mitigation actions. It reports no measurements of its own. Not a PDE paper.

## Claims we may use

- Calculator inputs: "the geographical zone of the server, the type of GPU, and the training time"; output: "the approximate amount of CO2 eq" (Section 3, p. 3).
- Four data variables: (i) hardware energy consumption, (ii) provider region locations, assumed connected to the local grid, (iii) regional CO2eq per kWh, (iv) offsets bought by the provider (Section 3, p. 3). The paper does not print an explicit formula.
- Hardware power comes from thermal design power (TDP). Device efficiency is estimated in FLOPS/W from theoretical peak performance over TDP (Section 3, p. 4; Appendix B, p. 8). Footnote 3 (p. 4): empirical GFLOPS/W measurement "would provide more accurate numbers", but the authors only want approximate values.
- Error statement: the calculator "remains simply an approximation of the true emissions", and there is "still a large margin of error" on the energy consumed and carbon produced, owing to limited transparency from organizations (Section 4, p. 4). No numeric error is given.
- Grid intensity range: 20 g CO2eq/kWh (Quebec) to 736.6 g CO2eq/kWh (Iowa) within North America (Section 2.1, p. 2); location choice can change direct emissions "by a factor of 40", from 20 to 820 g CO2eq/kWh (Section 3, p. 3). Appendix A lists regions up to 1009 g/kWh (Azure South Africa, p. 8).
- Global load balancing means the real gain from moving region would be "much smaller" than 40-fold (Section 4, p. 4).
- PUE example: Google average PUE 1.1 (Section 3, p. 3).
- Failed experiments are common and can be reduced by testing and early debugging. Unstable algorithms that need averaging over many random seeds cause "uninformative experiments" (Section 3, "Reduce Wasted Ressources", p. 4).
- Inference is out of scope of the tool, although "the inference process is also energy-expensive, especially if done continuously and on a large scale" (Section 4, p. 4).
- Appendix B (p. 8) lists TDP and peak TFLOPS, for example Tesla V100 300 W, 15.00 TFLOPS32; Intel Xeon E5-2699 145 W, 0.70 TFLOPS32.

## Relevance to this project

- Measuring versus estimating: this is the reference for a TDP times time times grid-factor estimate. The authors say it has a large but unquantified margin of error. Our reading: it supports metering energy and labelling any TDP-based or tool-based number as an estimate.
- GC4: names failed runs and multi-seed averaging as real energy costs, which supports charging failed runs and seeds.
- Separating per-query and training cost: the tool covers training only and the paper names inference as a separate cost.
- Carbon labelling: grid intensity varies about 40-fold by location. Our reading: a carbon number is only meaningful with its grid factor and region stated.

## Check status and gaps

- Confirmed: full text v2 read, including both appendices.
- Correction to the old note: the old note said the "exact formula and its coefficients were not transcribed". The paper has no explicit formula; it lists the four inputs (p. 3) and the per-region and per-device values (Appendices A and B).
- Internal inconsistencies to note when citing: the "factor of 40" range (20 to 820 g/kWh) does not match the Appendix maximum of 1009 g/kWh. The text says a PUE of 1.1 means "only 11%" of energy is overhead, but by definition a PUE of 1.1 means about 9% (0.1/1.1).
- Venue: non-archival workshop, not confirmed by Crossref. Cite as an arXiv preprint.
