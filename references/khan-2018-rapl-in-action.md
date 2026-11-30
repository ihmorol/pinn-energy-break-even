# Khan et al. (2018): RAPL in Action

## Source

- Title: RAPL in Action: Experiences in Using RAPL for Power Measurements (full title confirmed on the accepted manuscript. Crossref lists only "RAPL in Action".)
- Authors: Kashif Nizam Khan, Mikael Hirki, Tapio Niemi, Jukka K. Nurminen, Zhonghong Ou
- Year and publication or preprint version: 2018, ACM Transactions on Modeling and Performance Evaluation of Computing Systems 3(2), article 9, pp. 1-26 (Crossref, checked 2026-11-30: journal-article, online 2018-03-22). Version read: author accepted manuscript from the University of Helsinki repository HELDA (dc.type.version = acceptedVersion). Its page labels run 00:1 to 00:24.
- DOI or source URL: https://doi.org/10.1145/3177754 ; open copy http://hdl.handle.net/10138/321707
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the accepted manuscript (not yet read by a human member)
- Access: full text (accepted manuscript; pagination differs from the ACM version)
- Local file: `downloads/khan-2018-rapl-in-action/khan-2018-rapl-in-action.pdf`, SHA-256 f9af8a415582e1b458a89517a6df5d3298b1331b2eb140ca0597878ba853bc78

## Question and setting

What are the strengths and weaknesses of Intel RAPL as an energy meter? Testbeds: a Haswell i7-4770 workstation, a Skylake i5-6500 desktop, about 1000 Taito cluster nodes (Haswell and Sandy Bridge) with IPMI plug power at 0.5 Hz and 0.2 Hz, and five Amazon EC2 instance types. Workloads: micro-benchmarks, Stream, Stress-ng and ParFullCMS (Geant4). No PDEs; this is a measurement-validity study. Locators below use the manuscript's 00:N page labels.

## Claims we may use

- Domains: PKG is the whole socket (cores, integrated graphics, last-level cache, memory controller). PP0 is all cores. PP1 is the integrated GPU (desktop only). DRAM is the attached memory. PSys (some Skylake) is the SoC. Each socket reports its own values. (Section 2, pp. 00:4-00:5)
- Support differs by model. Haswell-EP servers have PKG and DRAM but no PP0 or PP1. "The only universally supported power domain is the Package domain." (Table 1, p. 00:5)
- Counters are 32-bit cumulative registers, updated about every 1 ms. Energy units are 15.3 µJ on Sandy Bridge and 61 µJ on Haswell and Skylake. (Section 2, p. 00:5) The measured mean update interval was 1.00229 ms; the Intel documented time unit is 0.976 ms. (Section 6.5, p. 00:17)
- Accuracy against wall power: Stream package power correlated with wall power at 0.99. (Section 5.1, p. 00:9) Regression from RAPL to plug power on cluster data gave MAPE 1.8% (linear) and 1.7% (GAM) on Haswell, and 4.3% and 4.0% on Sandy Bridge. (Table 3, p. 00:10) Without DRAM, the Haswell MAPE was 3.1%; DRAM alone gave 7.7%. (p. 00:10; Section 6.4, p. 00:17) OS counters alone did worse (MAPE 5-15%). (p. 00:10)
- The linear model has an intercept of 54.4 W and CPU coefficients of about 1.04-1.08, so RAPL is not equal to plug power. Plug readings lagged RAPL by about 10 s (Haswell) and 24 s (Sandy Bridge). (Section 5.1, pp. 00:9-00:10)
- Overhead: wall-clock overhead was 0.07-1.20% when sampling at 100-1100 Hz on a standalone Haswell machine. It was under 2.5% on EC2. One MSR read takes 393 ns from user space. (Table 4, p. 00:11; Table 6, p. 00:20; footnote 2, p. 00:12; Table 7, p. 00:22)
- Temperature: Haswell package power grew about 10-12% between 37 °C and 74 °C (correlation 0.93). Skylake grew about 8-10% between 23 °C and 32 °C (correlation 0.34). "A two-minute warm up period should be enough" before RAPL measurements. (Section 5.3, pp. 00:12-00:13)
- Turbo boost on or off made no major difference to the RAPL analysis, with 2-3% speed difference. (Section 4, p. 00:7)
- Overflow: at 84 W and 61 µJ units, the counter wraps about every 52 minutes (3120 s). Sampling every five minutes is enough for any CPU model. (Section 6.2, p. 00:15)
- Non-atomic updates: on Haswell, PP0 updates 2.8 or 3.6 µs after PKG, and DRAM 4.4 or 5.2 µs after PKG. Mixed fresh and stale reads are possible. (Section 6.3, p. 00:16)
- Sampling choice: at 200 Hz, single samples spike ±20%. Below 50 Hz, the relative spike error is under 0.5%. Energy stays correct at slow sampling because the hardware accumulates it; only time resolution is lost. (Section 6.5, pp. 00:17-00:18)
- Access: the msr driver needs root. Powercap (kernel 3.13+) can be read without root. Perf events need kernel 3.14+. (Section 6.1, p. 00:15)
- No per-core or per-process values. Hyperthreading-based attribution models have errors around 10%, so enable or disable hyperthreading on purpose. (Section 6.6, p. 00:18)
- DRAM: use Haswell or later. Older DRAM readings were unreliable. Table 7 cites up to 20% DRAM deviation from Spencer et al. (Section 6.4, p. 00:16; Table 7, p. 00:22)
- In a virtual machine (EC2 c4.xlarge), idle PKG power swung from mid 30 W to near 100 W because of other tenants. Temperature was a constant dummy 25 °C. (Section 7, pp. 00:20-00:22)

## Relevance to this project

- GC1, GC3, NC1 (method support): RAPL is a valid counter for the CPU sparse solver (e_C, S_C) and for the host side of the PINN. Its error against wall power is a few percent after a fitted model, not zero.
- Our reading: for the CPU solver, read PKG and DRAM for every socket. Warm up for about two minutes. Read RAPL through powercap. Sample at least every five minutes (in practice every 1 s or slower) and handle counter wrap. Do not take single high-rate samples as power.
- Our reading: RAPL PKG plus DRAM is not machine power. Our boundary sentence must say this, and a constant offset cannot convert it (the regression has a 54 W intercept and slopes above 1).
- Our reading: run on bare metal, not a shared virtual machine. Fix and record turbo and hyperthreading state, and record CPU temperature.

## Check status and gaps

- Upgraded from abstract-only: the full accepted manuscript was found on HELDA through the DSpace REST API. Earlier abstract claims ("highly correlated with plug power", "negligible performance overhead") are confirmed.
- Pages in the ACM version will differ from the manuscript's 00:N labels. Cite by section and table where possible.
- Internal inconsistency: Section 4 gives the Plugwise meter's top rate as 0.1 Hz (p. 00:8), while Section 5.4 says 10 Hz (p. 00:13).
- Hardware is 2013-2015 Intel. Whether the numbers hold for current Intel or AMD CPUs is not tested here; Jay et al. 2023 notes AMD RAPL is model-based (see [jay-2023-software-power-meters](jay-2023-software-power-meters.md)).
