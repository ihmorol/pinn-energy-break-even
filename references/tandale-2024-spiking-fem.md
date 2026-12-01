# Tandale and Stoffel (2024): spiking physics-based network inside an FE solver

## Source

- Title: Brain-inspired spiking neural networks in Engineering Mechanics: a new physics-based self-learning framework for sustainable Finite Element analysis
- Authors: Saurabh Balkrishna Tandale, Marcus Stoffel
- Year and publication or preprint version: 2024, Engineering with Computers 40:2703-2738. Received 7 July 2023, accepted 4 March 2024, published online 12 April 2024. Crossref on 2026-11-30 confirms the journal record, volume 40, pages 2703-2738.
- DOI or source URL: https://doi.org/10.1007/s00366-024-01967-3
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read. Not yet read by a human member.
- Access: full text (Springer open-access PDF, 36 pages)
- Local file: `downloads/tandale-2024-spiking-fem/tandale-2024-spiking-fem.pdf`, SHA-256 f86789865ed1f504c129c443769e2deb02e5578686c9e1b5de3315c580677d70

## Question and setting

A hybrid spiking network (spiking Legendre Memory Unit, SLMU, plus dense layers) predicts the equivalent plastic strain increment at Gauss points inside an in-house Python finite element solver for viscoplastic plate structures under cyclic loading. The network is pre-trained on 750 of 1000 sequences taken from FE "virtual experiments" with data and physics loss terms, then retrained online inside the solver when needed (p2709-2710, p2721). Comparator: the same FE solver with the classical implicit integration.

## Claims we may use

- Runtime: the FE solution with the SLMU model was 41% faster, and with the non-spiking LMU 29% faster, than the traditional FE solution for the first plate case; about 33% and 30% for two later cases; about 18% with combined geometric and physical nonlinearity (Section 6.4, p2723).
- The authors state that the speed comparison "must be regarded as conjectural" because it depends on the in-house solver implementation (Section 6.4, p2723).
- Energy per forward pass is computed with KerasSpiking v0.3.1 from published per-operation values for an Intel i7-4960X CPU, an Nvidia GTX Titan Black GPU and the Intel Loihi chip; deployment overhead is not counted, and the values "should be held conjectural" (Section 6.5, p2729-2730).
- Table 6 (p2733): one forward pass costs 38,810 nJ on GPU, 1,107,688 nJ on CPU and 18.55 nJ on Loihi. Table 7 (p2734): reduction factors 1188.2 (Loihi against GPU) and 34,392.3 (Loihi against CPU); 12.96 and 8.07 for Loihi plus GPU or CPU dense layers.
- Xylo-Av2 chip (Tables 4 and 5, p2732): per-layer reduction of 111.55 and 3161.125 for the recurrent spiking layer, but 1.6140 and 1.6051 for the whole model. Total forward-pass energy 2324.6 nJ (GPU) against 1440.2 nJ (Xylo-Av2 + GPU).
- Training time, training energy and the cost of generating the 1000 training sequences are not reported (checked Sections 4 to 6 and Table 8).

## Relevance to this project

- GC1: does not falsify it. The energy comparison is between versions of the network on different chips, from published per-operation values, not between the network-enhanced solver and classical FEM. The FEM comparison is runtime only.
- GC4: training and data generation cost are not counted in the speedup.
- Our reading: the abstract's "reduction in energy consumption down to the thousandth order" comes from the Loihi forward-pass estimate (Table 7), not from a measured FE simulation. For the whole hybrid model on the Xylo-Av2 chip the factor is about 1.6.

## Check status and gaps

- Confirmed: runtime gains and their caveat, the energy method, Tables 4 to 7.
- Correction to the earlier note: page locators are now the journal page numbers (the earlier note used PDF page counts). The earlier note listed 111.55 and 3161.125 as the Xylo-Av2 result; these are for the recurrent spiking layer only, and the whole-model factors are 1.6140 and 1.6051.
- Internal inconsistencies: the conclusion prints 1.6410 where Table 5 gives 1.6140, and calls the Loihi factors "per epoch" where Table 7 gives them per forward pass (p2734-2735).
- Not settled: whether the Xylo-Av2 values in Table 4 were measured on the chip or computed. The text says the model was deployed on the chip and calls this "a numerical validation on a real neuromorphic hardware" (p2729), but no measurement procedure is given.
