# Lacoste et al. (2019): Quantifying the carbon emissions of machine learning

## Source

- Title: Quantifying the Carbon Emissions of Machine Learning
- Authors: Alexandre Lacoste, Alexandra Luccioni, Victor Schmidt, Thomas Dandres
- Year and publication or preprint version: 2019 preprint, arXiv:1910.09700v2 (4 Nov 2019), marked "Preprint. Under review." It was presented at the Tackling Climate Change with Machine Learning workshop at NeurIPS 2019 (non-archival, according to the old note). A Crossref title search on 2026-11-30 (3 rows) found no record of this paper; the hits were other papers with similar titles. Treat it as an arXiv preprint.
- DOI or source URL: https://arxiv.org/abs/1910.09700
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text.
- Access: full text (8 pages, including the grid data in Appendix A and the hardware table in Appendix B)
- Local file: `downloads/lacoste-2019-carbon-emissions/lacoste-2019-carbon-emissions.pdf`, SHA-256 696e4d3c6a14bfbcc568dd1ca91da678ac604180d7b424d8de75c53672326e73

## Question and setting

The paper presents the Machine Learning Emissions Calculator (https://mlco2.github.io/impact/), a tool that gives a rough CO2eq figure for training a model from the server region, the GPU type and the training time. It explains what drives the result and lists ways to cut emissions. It reports no measurements of its own. It is not a PDE paper.

## Claims we may use

- Calculator inputs: "the geographical zone of the server, the type of GPU, and the training time". Output: "the approximate amount of CO2 eq" (Section 3, p. 3).
- Four data inputs: (i) the energy use of the hardware, (ii) where the provider's regions are, assumed to be connected to the local grid, (iii) CO2eq per kWh for each region, and (iv) offsets bought by the provider (Section 3, p. 3). The paper does not print a formula.
- Hardware power comes from the thermal design power (TDP). Device efficiency is estimated in FLOPS/W as peak theoretical speed divided by TDP (Section 3, p. 4; Appendix B, p. 8). Footnote 3 (p. 4) says measuring GFLOPS/W "would provide more accurate numbers", but the authors only want rough values.
- Error: the calculator "remains simply an approximation of the true emissions", and there is "still a large margin of error" on the energy used and carbon produced, because organizations share little information (Section 4, p. 4). No error value is given.
- Grid intensity: from 20 g CO2eq/kWh (Quebec) to 736.6 g CO2eq/kWh (Iowa) within North America (Section 2.1, p. 2). The choice of location can change direct emissions "by a factor of 40", from 20 to 820 g CO2eq/kWh (Section 3, p. 3). Appendix A lists regions up to 1009 g/kWh (Azure South Africa, p. 8).
- Because grids share load across regions, the real gain from moving to another region would be "much smaller" than 40-fold (Section 4, p. 4).
- PUE example: Google's average PUE is 1.1 (Section 3, p. 3).
- Failed experiments are common, and testing and early debugging can reduce them. Unstable algorithms that need averaging over many random seeds lead to "uninformative experiments" (Section 3, "Reduce Wasted Ressources", p. 4).
- The tool does not cover inference, although "the inference process is also energy-expensive, especially if done continuously and on a large scale" (Section 4, p. 4).
- Appendix B (p. 8) lists TDP and peak TFLOPS, for example Tesla V100 300 W, 15.00 TFLOPS32, and Intel Xeon E5-2699 145 W, 0.70 TFLOPS32.

## Relevance to this project

- Measuring against estimating: this is the reference for an estimate made from TDP times time times a grid factor. The authors say it has a large error margin but do not give its size. Our reading: this supports measuring energy and labelling any number from TDP or from a tool as an estimate.
- GC4 (tuning and failures charged): the paper names failed runs and averaging over many seeds as real energy costs. This supports counting failed runs and seeds.
- Per-query cost and training cost: the tool covers training only, and the paper names inference as a separate cost.
- Carbon labels: grid intensity varies about 40-fold by location. Our reading: a carbon number only means something if its grid factor and region are stated.

## Check status and gaps

- Checked: we read the full v2 text, including both appendices.
- Correction to the old note: the old note said the "exact formula and its coefficients were not transcribed". The paper has no formula. It lists the four inputs (p. 3) and the values for each region and device (Appendices A and B).
- The paper disagrees with itself in two places, which matters when citing it. The "factor of 40" range (20 to 820 g/kWh) does not match the Appendix maximum of 1009 g/kWh. The text says a PUE of 1.1 means "only 11%" of the energy is overhead, but by definition a PUE of 1.1 means about 9% (0.1/1.1).
- Venue: a non-archival workshop, not confirmed by Crossref. Cite it as an arXiv preprint.
