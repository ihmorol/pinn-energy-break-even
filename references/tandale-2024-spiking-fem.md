# Tandale and Stoffel (2024): spiking physics-based network inside an FE solver

## Source

- Title: Brain-inspired spiking neural networks in Engineering Mechanics: a new physics-based self-learning framework for sustainable Finite Element analysis
- Authors: Saurabh Balkrishna Tandale, Marcus Stoffel
- Year and publication or preprint version: 2024, Engineering with Computers 40:2703-2738. Received 7 July 2023, accepted 4 March 2024, published online 12 April 2024. Crossref on 2026-11-30 confirms the journal record, volume 40, pages 2703-2738.
- DOI or source URL: https://doi.org/10.1007/s00366-024-01967-3
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text (Springer open-access PDF, 36 pages)
- Local file: `downloads/tandale-2024-spiking-fem/tandale-2024-spiking-fem.pdf`, SHA-256 f86789865ed1f504c129c443769e2deb02e5578686c9e1b5de3315c580677d70

## Question and setting

A hybrid spiking network (a spiking Legendre Memory Unit, SLMU, plus dense layers) predicts the increase in equivalent plastic strain at Gauss points. It runs inside the authors' own Python finite element solver for viscoplastic plates under repeated loading. The network is first trained on 750 of 1000 sequences from FE "virtual experiments", with data and physics loss terms, and is then trained again inside the solver when needed (p2709-2710, p2721). It is compared with the same FE solver using the usual implicit integration.

## Claims we may use

- Run time: for the first plate case, the FE solution with the SLMU model was 41% faster than the usual FE solution, and 29% faster with the non-spiking LMU. It was about 33% and 30% faster for two later cases, and about 18% faster when both geometric and material nonlinearity were present (Section 6.4, p2723).
- The authors say the speed comparison "must be regarded as conjectural", because it depends on how their own solver is written (Section 6.4, p2723).
- Energy per forward pass is worked out with KerasSpiking v0.3.1 from published energy values per operation for an Intel i7-4960X CPU, an Nvidia GTX Titan Black GPU and the Intel Loihi chip. The cost of deploying the model is not counted, and the values "should be held conjectural" (Section 6.5, p2729-2730).
- Table 6 (p2733): one forward pass costs 38,810 nJ on the GPU, 1,107,688 nJ on the CPU and 18.55 nJ on Loihi. Table 7 (p2734): Loihi uses 1188.2 times less than the GPU and 34,392.3 times less than the CPU. With the dense layers on a GPU or CPU next to Loihi, the factors are 12.96 and 8.07.
- Xylo-Av2 chip (Tables 4 and 5, p2732): for the recurrent spiking layer alone the factors are 111.55 and 3161.125, but for the whole model they are 1.6140 and 1.6051. The total forward-pass energy is 2324.6 nJ (GPU) against 1440.2 nJ (Xylo-Av2 + GPU).
- Training time, training energy and the cost of making the 1000 training sequences are not reported (we checked Sections 4 to 6 and Table 8).

## Relevance to this project

- GC1 (metered energy): the paper does not disprove this gap. The energy comparison is between versions of the network on different chips, using published energy values per operation. It does not compare the solver with the network against classical FEM. The FEM comparison is run time only.
- GC4 (tuning and failures charged): training and data generation costs are not counted in the speed-up.
- Our reading: the abstract's "reduction in energy consumption down to the thousandth order" comes from the Loihi forward-pass estimate (Table 7), not from a measured FE simulation. For the whole hybrid model on the Xylo-Av2 chip, the factor is about 1.6.

## Check status and gaps

- Checked: the run-time gains and the authors' warning about them, the energy method, and Tables 4 to 7.
- Correction to the earlier note: page numbers are now journal page numbers (the earlier note counted PDF pages). The earlier note gave 111.55 and 3161.125 as the Xylo-Av2 result. These are for the recurrent spiking layer only. The factors for the whole model are 1.6140 and 1.6051.
- The paper disagrees with itself in two places. The conclusion prints 1.6410 where Table 5 gives 1.6140, and it calls the Loihi factors "per epoch" where Table 7 gives them per forward pass (p2734-2735).
- Still open: whether the Xylo-Av2 values in Table 4 were measured on the chip or worked out. The text says the model was put on the chip and calls this "a numerical validation on a real neuromorphic hardware" (p2729), but it gives no measurement method.
