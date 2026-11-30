# Wang et al. (2026): extended parametric PINNs (ePPINNs) for heat transfer and flow

## Source

- Title: Extended parametric physics-informed neural networks (ePPINNs) for efficient solution of heat transfer and fluid flow problems
- Authors: Tongsheng Wang, Chenqing Zhang, Guang Xi, Zhu Huang (Crossref order; OpenAlex lists Xi'an Jiaotong University for all four)
- Year and publication or preprint version: 2026, Case Studies in Thermal Engineering 83:108226 (published online 2026-05-29; issue July 2026). Open access, CC BY 4.0 per Crossref. Crossref DOI lookup on 2026-11-30.
- DOI or source URL: https://doi.org/10.1016/j.csite.2026.108226
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, abstract only. Full text not read.
- Access: abstract-only. ScienceDirect returned HTTP 403 with a bot check twice; the Elsevier API link from Crossref returned HTTP 429 twice; no arXiv version found (arXiv API title and keyword search, 2026-11-30); OpenAlex lists no repository copy. Abstract taken from the OpenAlex record.
- Local file: none (not downloaded)

## Question and setting

From the abstract only: a parametric PINN takes PDE parameters as an extra input so that one trained model covers a parameter range. Test cases: Burgers equation, 1D and 2D heat conduction, and 2D natural convection with Rayleigh number 10^0 ≤ Ra ≤ 10^6. Comparators: a local radial basis function method (LRBF) on CPU and per-parameter PINNs on GPU.

## Claims we may use

- Natural convection over six orders of Ra: one ePPINN training needs 8.72 h on a single GPU (abstract).
- The traditional LRBF method needs 1.30 h per parameter (CPU); the original PINN needs 3.65 h per parameter (GPU) (abstract).
- The abstract calls this "a speedup of over 100×"; the number of parameter values behind that figure is not in the abstract.

## Relevance to this project

- GC2: a physics-trained parametric model whose total training time is compared with per-parameter classical solve time. From the abstract, no break-even count is stated.
- Our reading (derived from the abstract, not the authors' result): 8.72 h / 1.30 h is about 6.7 parameter values against LRBF, and 8.72 h / 3.65 h is about 2.4 against per-parameter PINNs, ignoring inference time. Hardware differs (GPU against CPU).
- GC1, GC3, GC4, GC5: cannot be judged without the full text. No energy is mentioned in the abstract.

## Check status and gaps

- Unread: methods, accuracy against LRBF, hardware models, inference time, seeds, tuning, the basis of the "over 100×" figure, and any break-even statement.
- Action: a human member should open the open-access article in a browser and check the cost section and tables.
