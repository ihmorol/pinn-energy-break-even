# Schwartz et al. (2020): Green AI

## Source

- Title: Green AI
- Authors: Roy Schwartz, Jesse Dodge, Noah A. Smith, Oren Etzioni
- Year and publication or preprint version: 2020, Communications of the ACM 63(12):54-63. Preprint arXiv:1907.10597v3 (13 Aug 2019). Crossref check on 2026-11-30: DOI 10.1145/3381831, Communications of the ACM, volume 63, issue 12, pages 54-63, published 2020-11-17, 4 authors.
- DOI or source URL: https://doi.org/10.1145/3381831 ; preprint https://arxiv.org/abs/1907.10597
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v3 preprint.
- Access: full text of arXiv v3 (12 pages, all sections read). We did not read the CACM version, and its wording and figures may differ.
- Local file: `downloads/schwartz-2020-green-ai/schwartz-2020-green-ai.pdf`, SHA-256 9530867b0c63506c76ee1d23a35817d89e137f783b2d873ec2f57daf728828ab

## Question and setting

A position paper. It argues that efficiency should be judged in AI research next to accuracy, and that papers should report the computing "price tag" of finding, training and running their models. It reports no new energy measurements. Its own data are a sample of 60 papers from ACL, NeurIPS and CVPR, and FPO counts for some ImageNet models taken from a public counter.

## Claims we may use

- Cost of a result: Cost(R) ∝ E · D · H, where E is the cost of processing one example, D is the size of the training dataset and H is the number of hyperparameter experiments (Equation 1, p. 3). The authors call it a simplification that leaves out, for example, the number of epochs (p. 3).
- Paper sample: 90% of the ACL, 80% of the NeurIPS and 75% of the CVPR papers in the sample aim at accuracy. Only 10% (ACL) and 20% (CVPR) argue for a new efficiency result (Section 2, p. 3, Figure 2).
- To measure efficiency, report the work to train a model "and if applicable, the sum of works for all hyperparameter tuning experiments" (Section 3.1, p. 5).
- Carbon emissions: hard to measure exactly and dependent on the local electricity supply, so "not comparable between researchers in different locations or even the same location at different times" (Section 3.1, p. 6).
- Electricity use: it tracks carbon and is "time- and location-agnostic". GPUs report electricity per core, which helps estimates. But it depends on the hardware (Section 3.1, p. 6).
- Elapsed real time: it depends on the hardware, other jobs on the same machine and the number of cores (Section 3.1, p. 6).
- Proposal: report the total number of floating point operations (FPO) needed to produce a result, since this does not depend on the hardware (Section 3.1, p. 6). Limits stated by the authors: FPO ignores memory use, and two implementations of one model can do very different amounts of work (p. 7).
- Training against inference: in research, faster training saves more, but "in a production setting more efficient inference can be more important" (Section 3.1 Discussion, p. 7).
- Report the budget against accuracy curve seen during training, that is, the expected best validation score as a function of budget (Section 3.3, p. 8).
- The number of experiments behind a result "is often underreported and underdiscussed", and not reporting them hides the effort needed to reproduce the result (Section 4, p. 8; Section 5, p. 9).

## Relevance to this project

- GC4 (tuning and failures charged): supports counting tuning in the setup cost. The H term in Equation 1 and the request to report "the sum of works for all hyperparameter tuning experiments" match adding tuning and failed runs to S_P.
- Per-query cost and training cost: the paper says how much training and inference efficiency matter depends on the use (research against production, p. 7). Our reading: this fits reporting S and e separately in E(N) = S + N e.
- Measuring against estimating: the paper prefers FPO to energy because it wants comparisons that do not depend on hardware. Our study compares methods on the same hardware, so the hardware dependence the paper objects to matters less. Patterson et al. (2022) argue that FLOPs may not track time and energy at all. See [patterson-2022-carbon-plateau](patterson-2022-carbon-plateau.md).
- Carbon labels: supports treating electricity as the main quantity and carbon as something that depends on place and time (p. 6).

## Check status and gaps

- Checked: the full text of arXiv v3, and the CACM details through Crossref.
- Correction to the old note: the old note mentioned a proposed "η notation". No η measure appears in v3. The proposed measure is FPO (Section 3.1). We did not read the CACM version, which may present the measures differently; check it before quoting it.
- The 300,000x figure is cited from Amodei and Hernandez (2018, a blog post). The authors did not measure it (p. 1).
