# Reference and fact check of the submitted paper

Checked on 12 December 2026 by an AI agent (Claude Code). No team member has checked this report yet. The paper files in [source/](source/main.tex) were not changed.

**What was checked.** All 27 entries in `references.bib`, every sentence and table cell that cites one of them (69 places), and three sentences that make claims about the literature without a citation.

**How.** The citation-check mode of the academic-paper skill and the project's [literature-check skill](../../.agents/skills/literature-check/SKILL.md).
- Each DOI was looked up on Crossref, along with any correction or retraction notice linked to it.
- The 4 entries without a DOI were checked on the official JMLR, PMLR, ICLR and NeurIPS proceedings pages.
- Each cited claim was compared with the paper's own text, using the PDFs in `downloads/` and the notes in [references/](../../references/README.md).
- DeepOHeat has no local PDF, so it was read from its arXiv HTML version.

## Summary

- **All 27 references are real.** For each one, the authors, title, venue, year, volume, pages and DOI match the official record. No retraction, correction or expression of concern was found.
- **No preprint is cited as a published paper.** All 27 have a peer-reviewed published version, and the bibliography cites that version.
- **But every claim was checked against a preprint or author copy, not the published text.** All 27 notes were read from arXiv, HAL, an accepted manuscript, or (for DeepOHeat) arXiv plus the released code. Numbers in the published versions were not compared.
- **4 errors** should be fixed in any later version (Section 3.1). Two are wrong numbers or wrong sources, and two are missing citations.
- **7 places are loose or overstated** (Section 3.2). The rest of the cited claims match their sources (Section 3.3).

## 1. Is each reference real?

| # | Key | Published in | Checked against | Result |
|---|---|---|---|---|
| 1 | raissi2019 | J. Comput. Phys. 378, 2019 | Crossref | Matches |
| 2 | mcgreivy2024 | Nat. Mach. Intell. 6(10), 2024 | Crossref | Matches |
| 3 | grossmann2024 | IMA J. Appl. Math. 89(1), 2024 | Crossref | Matches |
| 4 | sun2020 | CMAME 361, 2020 | Crossref | Matches |
| 5 | wang2021deeponet | Science Advances 7(40), 2021 | Crossref | Matches |
| 6 | wang2021gradient | SIAM J. Sci. Comput. 43(5), 2021 | Crossref | Matches |
| 7 | wang2022ntk | J. Comput. Phys. 449, 2022 | Crossref | Matches |
| 8 | markidis2021 | Frontiers in Big Data 4, 2021 | Crossref | Matches |
| 9 | urban2025 | J. Comput. Phys. 523, 2025 | Crossref | Matches |
| 10 | wu2023 | CMAME 403, 2023 | Crossref | Matches |
| 11 | sukumar2022 | CMAME 389, 2022 | Crossref | Matches |
| 12 | mishra2023 | IMA J. Numer. Anal. 43(1), 2023 (online Jan 2022) | Crossref | Matches |
| 13 | khan2018 | ACM TOMPECS 3(2), 2018 | Crossref | Matches (the subtitle is stored as a separate field) |
| 14 | henderson2020 | JMLR 21(248), 2020 | jmlr.org page | Matches. JMLR gives no DOI |
| 15 | patterson2022 | IEEE Computer 55(7), 2022 | Crossref | Matches |
| 16 | winkler2026 | J. Comput. Sci. 102, 2027 | Crossref | Matches. The key says 2026 but the volume is dated January 2027, so `year = 2027` is right |
| 17 | eshaghi2026 | CMAME 458, 2026 | Crossref | Matches |
| 18 | liu2023deepoheat | DAC 2023 | Crossref | Matches |
| 19 | rathore2024 | ICML 2024, PMLR 235 | PMLR page | Matches. PMLR gives no DOI |
| 20 | xu2025 | NeurIPS 2025 | Crossref | Matches |
| 21 | krishnapriyan2021 | NeurIPS 2021 | NeurIPS page | Matches. No DOI exists |
| 22 | hao2024 | NeurIPS 2024 | Crossref | Matches |
| 23 | chuang2022 | SciPy 2022 | Crossref | Matches |
| 24 | deryck2024 | ICLR 2024 | ICLR proceedings page | Matches. The page now gives pp. 54886 to 54914, which the entry leaves out |
| 25 | yang2024 | SC24 | Crossref | Matches |
| 26 | jay2023 | CCGrid 2023 | Crossref | Matches |
| 27 | chung2025 | NeurIPS 2025 | Crossref | Matches |

Every key cited in the text is in the bibliography, and every bibliography entry is cited. Nothing is orphaned. None of the references are by the authors (0% self-citation). 19 of 27 (70%) are from 2022 or later, and none is older than 2018.

## 2. Published and unpublished

### 2.1 Published papers, most important first

The order follows how much of the paper's argument rests on each paper, how often the paper cites it, and whether a reviewer would test the novelty claims against it. Read from the top.

**A. The papers the novelty and design stand on**

1. **McGreivy and Hakim 2024**, Nature Machine Intelligence. The fair-comparison rules (equal accuracy or equal runtime, strong baseline) and the break-even formula the paper uses. Cited 7 times.
2. **Winkler and Stoll 2027**, Journal of Computational Science. The closest earlier break-even counts (about 70 and 646 queries). G2 depends on how our study differs from it.
3. **Eshaghi et al. 2026**, CMAME (NOWS). The earlier warm-start break-even. C4 and G5 depend on it, and the paper misquotes its range (error E1).
4. **Liu et al. 2023**, DAC (DeepOHeat). The chip use case and the W0 pilot. Cited 7 times.

   Read **Yu et al. 2026** (DeepOHeat-v1) next to it. It is published but not cited (error E3), and the W1 chip comes from it.

**B. Earlier comparisons of PINNs with classical solvers (related work and Table 1)**

5. **Grossmann et al. 2024**, IMA J. Appl. Math. PINN against finite elements, and the source of the loss form.
6. **Chuang and Barba 2022**, SciPy. 32 h of training to match a 16 × 16 finite-difference run, with failed runs not costed.
7. **Markidis 2021**, Frontiers in Big Data. PINN training time against CG on the same CPU.
8. **Sun et al. 2020**, CMAME. A parametric PINN trained without data. Its 2000× speedup leaves out 3.5 h of training.
9. **Wang, Wang and Perdikaris 2021**, Science Advances. Physics-informed DeepONet, with 0.15 to 9.25 h of training.
10. **Hao et al. 2024**, NeurIPS (PINNacle). A plain PINN solves 10 of 22 tasks below 10% error.

**C. Energy measurement (methodology)**

11. **Yang et al. 2024**, SC24. What the NVIDIA power sensor misses, and the source of the rule that GPU blocks must last at least 5 s.
12. **Khan et al. 2018**, ACM TOMPECS. RAPL accuracy, warm-up time and counter wrap.
13. **Jay et al. 2023**, CCGrid. Software power meters that read the same counters disagree. AMD RAPL comes from a model.
14. **Chung et al. 2025**, NeurIPS (ML.ENERGY). Per-query energy taken from batch energy, and a GPU-only boundary.
15. **Henderson et al. 2020**, JMLR. How to report energy, and RAPL counting other jobs on a shared machine.
16. **Patterson et al. 2022**, IEEE Computer. An estimate 88 times higher than the real figure.

**D. PINN training choices (methodology)**

17. **Xu et al. 2025**, NeurIPS. L-BFGS stops early in float32, which is why the PINN trains in float64.
18. **Rathore et al. 2024**, ICML. Adam then L-BFGS beats either alone.
19. **Krishnapriyan et al. 2021**, NeurIPS. PINN error grows on harder parameter values.
20. **Mishra and Molinaro 2023**, IMA J. Numer. Anal. Large retraining ensembles that are not costed.
21. **De Ryck et al. 2024**, ICLR. Training steps grow with the condition number.
22. **Wang, Teng and Perdikaris 2021**, SIAM J. Sci. Comput. Loss terms that pull against each other.
23. **Wang, Yu and Perdikaris 2022**, J. Comput. Phys. The same problem seen through the neural tangent kernel.
24. **Urbán et al. 2025**, J. Comput. Phys. Small networks can reach high accuracy.
25. **Wu et al. 2023**, CMAME. How to choose collocation points.
26. **Sukumar and Srivastava 2022**, CMAME. Building boundary conditions into the network.

**E. Background**

27. **Raissi et al. 2019**, J. Comput. Phys. The original PINN paper. Cited once. Read it first only if you are new to PINNs.

### 2.2 Unpublished papers and preprints

**In the bibliography: none.** No reference is a preprint, thesis or other unpublished work presented as published.

Three sources the project uses but the paper does not cite are worth knowing:

| Source | Status on 12 Dec 2026 | Why it matters |
|---|---|---|
| Yu et al., DeepOHeat-v1 | Was arXiv:2504.03955. **Now published:** IEEE Trans. Components, Packaging and Manufacturing Technology 16(1):82 to 96, 2026, [doi:10.1109/TCPMT.2025.3619906](https://doi.org/10.1109/TCPMT.2025.3619906). The project notes still call it a preprint with no journal record. | The W1 chip comes from this paper and should be cited (error E3) |
| Li, Jiang and Song 2026, parametric PINN for microfluidic chip cooling | **Preprint only** (arXiv:2611.10666v1, Nov 2026). No published version on Crossref or arXiv. | It reports a break-even for a physics-only parametric PINN (about 108 designs by runtime). One sentence in the paper reads as if no such count exists (error E4) |
| Jediný 2025, bachelor's thesis, Charles University | **Not peer reviewed** | It estimates energy for a PINN and a finite-difference solver from power ratings. The paper's words "measures" and "metered" keep G1 safe from it |

### 2.3 Which version each claim was checked against

Every published reference was cited, but our notes were read from an earlier copy:

- **arXiv preprint (23):** Raissi, McGreivy, Grossmann, Sun, Wang (DeepONet), Wang (gradient), Wang (NTK), Markidis, Urbán, Wu, Sukumar, Mishra, Henderson, Patterson, Winkler, Eshaghi, Rathore, Xu, Krishnapriyan, Hao, Chuang, De Ryck, Yang.
- **Author copy (2):** Khan (accepted manuscript) and Jay (HAL version).
- **arXiv plus released code (1):** Liu (DeepOHeat).
- **arXiv, matched to the camera-ready (1):** Chung.

Published versions often change numbers and section numbers in revision. The most recent papers carry the most risk. Winkler and Stoll was read as arXiv v2 and Eshaghi et al. as arXiv v4, and both quote exact counts. Hao et al. was read as an arXiv version marked "under review". Before reusing any number from these in a new paper, check it against the published text.

## 3. Fact check of the cited claims

### 3.1 Errors to fix

| # | Where | The paper says | The source says | Fix |
|---|---|---|---|---|
| E1 | Sec. 2, NOWS paragraph, and Table 1 (Eshaghi row) | NOWS break-even points range "from 14 to 434 solves" | Supplement Tables S4 to S6 give values from under 1 up to 434. Even when the training and inference grids are the same, the lowest value is 10 (Burgers), with 11 for the plate with voids. The 14 is only the 512 × 512 Poisson case. Our [note](../../references/eshaghi-2026-nows-warm-start.md) recorded Tables S4 and S5 but missed Table S6. | "from under 1 to 434 solves", or "10 to 434 solves when the model runs at its training resolution" |
| E2 | Sec. 1, paragraph 2 | RAPL or NVML "are reliable", citing Patterson 2022 and Jay 2023 | Patterson 2022 does not discuss RAPL or NVML. Jay 2023 shows that tools reading these counters disagree (one gave almost twice the energy of the others) and miss part of each change in power. RAPL is a hardware counter interface, not a software library. | Cite Khan 2018 for RAPL and Yang 2024 for NVML, and say the counters are usable with care, not reliable |
| E3 | Sec. 3, Eq. (1) and the W1 description | The layered equation with k(z), and the three-layer W1 chip with conductivities 20, 1 and 1 and ten heat sources, are cited only to Liu et al. 2023, or to nothing | DeepOHeat (2023) uses one constant conductivity, k = 0.1 W/(m K) (Sec. V-A1, V-B). The layered chip comes from DeepOHeat-v1 (Yu et al. 2026), as the project's own [model-equations notes](../model-equations.md) say. | Cite Yu et al. 2026 for W1 and for k(z) |
| E4 | Sec. 1, paragraph on gaps | "Already studied break-even counts are for a data-trained model [Winkler] and for a warm start [Eshaghi]" | Li et al. 2026 (preprint) give a runtime break-even of about 108 designs for a physics-only parametric PINN, with training counted. The [gap analysis](../literature/gap-analysis.md) already marks the broad claim as false. G2 itself is narrow and still holds, because Li et al. do not match accuracy or count tuning. | Either cite Li et al. as a preprint, or limit the sentence to peer-reviewed work |

### 3.2 Loose or overstated

| # | Where | The paper says | The source says | Suggested wording |
|---|---|---|---|---|
| L1 | Sec. 2 (energy) and Sec. 3 (energy) | RAPL was "within a few percent of wall power after about two minutes of warming up" (Khan 2018) | Two separate results are merged here. RAPL package power correlates with wall power (r = 0.99), and a model fitted to it predicts wall power within 1.7% to 4.3% (Table 3). The two-minute warm-up advice is about temperature drift (Sec. 5.3). Raw package power is well below wall power. | "RAPL tracks wall power closely (r = 0.99), and a fitted model predicts it within a few percent. A two-minute warm-up avoids temperature drift." |
| L2 | Sec. 2 (Markidis) | "On a 128² Poisson grid, PINN training took 6,380 s" | The 6,380 s is the PINN's training time. The 128 × 128 grid belongs to the CG run (92.28 s). Both numbers are right. | "PINN training took 6,380 s, while CG on a 128 × 128 grid took 92.28 s on the same CPU" |
| L3 | Sec. 1 | "Recent work says energy use should be reported for this kind of problem" (Henderson 2020) | The paper is about machine learning in general, not PDE solvers, and is from 2020 | "Henderson et al. ask machine learning work to report energy" |
| L4 | Sec. 3 (PINN training) | Points are regenerated at every Adam step, then L-BFGS runs on a fixed Sobol set (Wu 2023) | Wu et al. found that redrawing points about every 200 steps worked best, and they do not prescribe a fixed Sobol set for L-BFGS. The citation supports low-discrepancy and resampled points in general. | Present the schedule as our choice, and cite Wu for the general finding |
| L5 | Sec. 3 (W1), no citation | The kink "is impossible to fit with a single smooth network" | Not a cited claim. A smooth network can come close to a kink but cannot form it exactly. The paper's own design table says it "may not fit". | "cannot be formed exactly by a single smooth network" |
| L6 | Sec. 2 (Grossmann) | Finite elements solve faster, but the trained PINN evaluates faster | This is correct, but the authors say the slow finite-element interpolation is possibly due to inefficient code (Sec. 4.2) | Add "though the authors suspect their finite-element interpolation code was slow" |
| L7 | Table 1 (DeepOHeat row) | Same hardware: "Unchecked" | Not wrong, but it can now be filled in. DeepOHeat times its 0.1 s prediction on the same CPU as the Celsius 3D run (Sec. V-A7). The cooling case does not name its training hardware (the power-map case trained on a V100 GPU). | "Yes for prediction (CPU)" |

### 3.3 Claims that match their sources

| Source | Claim in the paper | Where in the source |
|---|---|---|
| Liu 2023 (DeepOHeat) | Trained from the heat equation alone, faster than the solver, about 2 h of training, top and bottom cooled with insulated sides, 1 × 1 × 0.55 mm, k = 0.1, heat transfer coefficients 333.33 to 1000, Celsius 3D reference | Sec. IV-B, V-A1, V-A7, V-B (1200× speedup on CPU) |
| McGreivy 2024 | 79% of articles that claim to beat a standard method use a weak baseline (60 of 76), out of 82 articles audited. Equal-accuracy or equal-runtime rules. Break-even formula. | Abstract, Sec. 2, Advice 3 (Eq. 1) |
| Winkler 2027 | Break-even of about 70 (film) and 646 (wake) queries. Training simulations are counted, but the configuration search is not. Data-trained models. DOLFINx finite elements. | Table 4, Sec. 5.4, Sec. 3 (arXiv v2) |
| Eshaghi 2026 | Warm start for CG with Jacobi, SSOR, ICC or ILU, and no multigrid. Mixed data and physics loss in the break-even runs. Runtime only. | Sec. 3.3, Supplement S2.4, Eq. 31 and 33 |
| Markidis 2021 | 6,380 s of PINN training against 92.28 s for CG on the same dual-core CPU. Accuracy not matched. | p. 7, next to Fig. 2 |
| Chuang 2022 | About 32 h of training to match a 16 × 16 finite-difference run that took under 20 s. Cylinder-flow runs on 8 A100s for up to 64 h gave no physical solution, and their cost is not counted. | Abstract, cylinder-flow section |
| Grossmann 2024 | Loss as a weighted sum of mean squared residuals | Sec. 2.2 |
| Hao 2024 | 22 tasks, and a plain PINN gets under 10% error on 10 | Sec. 4.1 |
| Sun 2020 | 2000× speedup that excludes about 3.5 h of training | Sec. 3 |
| Wang 2021 (DeepONet) | Physics-informed DeepONet training takes 0.15 to 9.25 h | Appendix C table |
| Mishra 2023 | 360 settings × 5 retraining runs, with their cost not counted | Sec. 3.4.2 |
| Patterson 2022 | An estimate 88 times the real figure (284 against 3.2 tCO2e) | Sec. on NAS emissions |
| Khan 2018 | The RAPL counter wraps around, so long windows must count the wraps | Sec. 6.2 |
| Yang 2024 | On A100 and H100 the sensor samples only 25% of the run time. Measure for at least 5 s with random gaps. | Sec. 4.3, 5.1 |
| Jay 2023 | Tools on the same counters disagree. AMD RAPL values come from a model. | Sec. II.A.3, V.A.3 |
| Chung 2025 | GPU-only boundary. Per-query energy is batch energy divided by batch size. | Sec. 2.1, 3.2 (Eq. 1) |
| Henderson 2020 | Reports should say what was measured. RAPL counts other jobs on a shared node. | Sec. 4.3.1 |
| Krishnapriyan 2021 | PINN error grows as the PDE coefficient grows | Sec. 3.1, 3.2 |
| De Ryck 2024 | Steps to reach error ε grow as κ ln(1/ε) | Theorem 2.3 |
| Rathore 2024 | Adam then L-BFGS gives the lowest error | Table 1 |
| Xu 2025 | L-BFGS stops early in float32 because its tolerance is below float32 machine epsilon | Sec. 5.2 |
| Wang 2021 (gradient), Wang 2022 (NTK) | Boundary and PDE loss terms can pull against each other | Main results of both papers |
| Sukumar 2022 | Boundary conditions can be built into the network instead of the loss | Sec. 1, 5 to 8 |
| Urbán 2025 | Small networks (2 to 3 layers of 20 to 40 neurons) reach 1e-5 to 1e-7 error | Table 1, Sec. 5 |
| Raissi 2019 | PINNs as a way to solve PDEs | Whole paper |

## 4. Bibliography format

The paper uses `splncs04`, a numbered style, so this check only reports problems and changes nothing. Apart from the missing ICLR page range (De Ryck) and the 2026 key with year 2027 (Winkler), the entries are complete and consistent. The four entries without a DOI come from venues that do not issue them (JMLR, PMLR, NeurIPS 2021, ICLR 2024).

## 5. What this check did not cover

- **The published versions.** No claim was compared with the published text (see Section 2.3).
- **Retractions beyond Crossref.** The check used the correction and retraction links that Crossref records. The Retraction Watch site was not searched directly.
- **dblp.** It showed a bot check, so it was not used.
- **Grammar and typos.** These were not reviewed (for example "separte" and "run(W0)" in Sec. 3).
- **Novelty.** The gap claims G1 to G5 were checked only against the project's existing [gap analysis](../literature/gap-analysis.md). No new literature search was run.
