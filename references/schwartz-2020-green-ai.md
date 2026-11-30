# Schwartz et al. (2020): Green AI

## Source

- Title: Green AI
- Authors: Roy Schwartz, Jesse Dodge, Noah A. Smith, Oren Etzioni
- Year and publication or preprint version: 2020, Communications of the ACM 63(12):54-63; preprint arXiv:1907.10597v3 (13 Aug 2019). Crossref check on 2026-11-30: DOI 10.1145/3381831, Communications of the ACM, volume 63, issue 12, pages 54-63, published 2020-11-17, 4 authors.
- DOI or source URL: https://doi.org/10.1145/3381831 ; preprint https://arxiv.org/abs/1907.10597
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v3 preprint
- Access: full text of arXiv v3 (12 pages, all sections read). The CACM version was not read; its wording and figures may differ.
- Local file: `downloads/schwartz-2020-green-ai/schwartz-2020-green-ai.pdf`, SHA-256 9530867b0c63506c76ee1d23a35817d89e137f783b2d873ec2f57daf728828ab

## Question and setting

Position paper. It argues that efficiency should be an evaluation criterion for AI research alongside accuracy, and that papers should report the computational "price tag" of finding, training and running models. It reports no new energy measurements. Its own data are a sample of 60 papers from ACL, NeurIPS and CVPR, and FPO counts for some ImageNet models taken from a public counter.

## Claims we may use

- Cost of a result: Cost(R) ∝ E · D · H, where E is the cost of processing one example, D the training dataset size and H the number of hyperparameter experiments (Equation 1, p. 3). The authors call it a simplification that ignores, for example, the number of epochs (p. 3).
- Paper sample: 90% of ACL, 80% of NeurIPS and 75% of CVPR papers in the sample target accuracy; only 10% (ACL) and 20% (CVPR) argue for a new efficiency result (Section 2, p. 3, Figure 2).
- To measure efficiency, report the work to train a model "and if applicable, the sum of works for all hyperparameter tuning experiments" (Section 3.1, p. 5).
- Carbon emission: impractical to measure exactly, depends on the local electricity infrastructure, so "not comparable between researchers in different locations or even the same location at different times" (Section 3.1, p. 6).
- Electricity usage: correlated with carbon and "time- and location-agnostic"; GPUs report per-core electricity, which helps estimation; but it is hardware dependent (Section 3.1, p. 6).
- Elapsed real time: affected by hardware, other jobs on the same machine and core count (Section 3.1, p. 6).
- Proposal: report total floating point operations (FPO) to generate a result, as hardware-agnostic (Section 3.1, p. 6). Stated limits: FPO ignores memory consumption, and two implementations of one model can do very different amounts of work (p. 7).
- Training versus inference: in research, efficient training saves more; "in a production setting more efficient inference can be more important" (Section 3.1 Discussion, p. 7).
- Report the budget/accuracy curve observed during training, that is, expected best validation performance as a function of budget (Section 3.3, p. 8).
- The number of experiments behind a result "is often underreported and underdiscussed"; failure to report them hides the effort needed to reproduce a result (Section 4, p. 8; Section 5, p. 9).

## Relevance to this project

- GC4: supports charging tuning in setup cost. The H term in Equation 1 and the request to report "the sum of works for all hyperparameter tuning experiments" match charging tuning and failed runs to S_P.
- Separating per-query and training cost: the paper says the relative weight of training and inference efficiency depends on use (research vs production, p. 7). Our reading: this fits reporting S and e separately in E(N) = S + N e.
- Measuring versus estimating: the paper prefers FPO over energy because it wants hardware-independent comparisons. Our study compares methods on the same hardware, so the hardware dependence the paper objects to matters less. Patterson et al. (2022) argue that FLOPs can be uncorrelated with time and energy. See [patterson-2022-carbon-plateau](patterson-2022-carbon-plateau.md).
- Carbon labelling: supports treating electricity as the primary quantity and carbon as location- and time-dependent (p. 6).

## Check status and gaps

- Confirmed: full text of arXiv v3; CACM metadata via Crossref.
- Correction to the old note: the old note mentioned a proposed "η notation". No η metric appears in v3. The proposed measure is FPO (Section 3.1). The CACM version was not read and may present the measures differently; check it before quoting it.
- The 300,000x figure is cited from Amodei and Hernandez (2018, blog post), not measured by the authors (p. 1).
