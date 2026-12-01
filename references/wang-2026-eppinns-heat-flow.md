# Wang et al. (2026): extended parametric PINNs (ePPINNs) for heat transfer and flow

## Source

- Title: Extended parametric physics-informed neural networks (ePPINNs) for efficient solution of heat transfer and fluid flow problems
- Authors: Tongsheng Wang, Chenqing Zhang, Guang Xi, Zhu Huang (Crossref order; OpenAlex lists Xi'an Jiaotong University for all four)
- Year and publication or preprint version: 2026, Case Studies in Thermal Engineering 83:108226 (published online 2026-05-29; July 2026 issue). Open access, CC BY 4.0 according to Crossref. Crossref DOI lookup on 2026-11-30.
- DOI or source URL: https://doi.org/10.1016/j.csite.2026.108226
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, abstract only. We did not read the full text.
- Access: abstract only. ScienceDirect returned HTTP 403 with a bot check twice, and the Elsevier API link from Crossref returned HTTP 429 twice. We found no arXiv version (arXiv API search by title and keyword, 2026-11-30), and OpenAlex lists no repository copy. The abstract comes from the OpenAlex record.
- Local file: none (not downloaded)

## Question and setting

From the abstract only: a parametric PINN takes the PDE parameters as an extra input, so that one trained model covers a range of parameters. Test cases: the Burgers equation, 1D and 2D heat conduction, and 2D natural convection with Rayleigh number 10^0 ≤ Ra ≤ 10^6. It is compared with a local radial basis function method (LRBF) on a CPU and with PINNs trained for each parameter value on a GPU.

## Claims we may use

- Natural convection over six orders of magnitude of Ra: one ePPINN training takes 8.72 h on one GPU (abstract).
- The traditional LRBF method takes 1.30 h per parameter value (CPU), and the original PINN takes 3.65 h per parameter value (GPU) (abstract).
- The abstract calls this "a speedup of over 100×". It does not say how many parameter values that figure is based on.

## Relevance to this project

- GC2 (parametric break-even): a physics-trained parametric model whose total training time is compared with the classical solve time per parameter value. The abstract states no break-even count.
- Our reading (our own calculation from the abstract, not the authors' result): 8.72 h / 1.30 h is about 6.7 parameter values against LRBF, and 8.72 h / 3.65 h is about 2.4 against PINNs trained per value, leaving out inference time. The hardware differs (GPU against CPU).
- GC1, GC3, GC4 and GC5: we cannot judge these without the full text. The abstract does not mention energy.

## Check status and gaps

- Not read: the methods, accuracy against LRBF, hardware models, inference time, seeds, tuning, where the "over 100×" figure comes from, and any break-even statement.
- To do: a team member should open the open-access article in a browser and check the cost section and tables.
