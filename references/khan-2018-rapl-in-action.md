# Khan et al. (2018): RAPL in Action

## Source

- Title: RAPL in Action: Experiences in Using RAPL for Power Measurements (full title confirmed on the accepted manuscript. Crossref lists only "RAPL in Action".)
- Authors: Kashif Nizam Khan, Mikael Hirki, Tapio Niemi, Jukka K. Nurminen, Zhonghong Ou
- Year and publication or preprint version: 2018, ACM Transactions on Modeling and Performance Evaluation of Computing Systems 3(2), article 9, pp. 1-26 (Crossref, checked 2026-11-30: journal-article, online 2018-03-22). We read the author's accepted manuscript from the University of Helsinki repository HELDA (dc.type.version = acceptedVersion). Its page labels run from 00:1 to 00:24.
- DOI or source URL: https://doi.org/10.1145/3177754 ; open copy http://hdl.handle.net/10138/321707
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full accepted manuscript. No team member has read it yet.
- Access: full text (accepted manuscript; its page numbers differ from the ACM version)
- Local file: `downloads/khan-2018-rapl-in-action/khan-2018-rapl-in-action.pdf`, SHA-256 f9af8a415582e1b458a89517a6df5d3298b1331b2eb140ca0597878ba853bc78

## Question and setting

The paper asks how good Intel RAPL is as an energy meter, and where it falls short. Test machines: a Haswell i7-4770 workstation, a Skylake i5-6500 desktop, about 1000 nodes of the Taito cluster (Haswell and Sandy Bridge) with IPMI power readings at the plug at 0.5 Hz and 0.2 Hz, and five Amazon EC2 instance types. Workloads: micro-benchmarks, Stream, Stress-ng and ParFullCMS (Geant4). There are no PDEs. This is a study of whether the measurements can be trusted. Page numbers below use the manuscript's 00:N labels.

## Claims we may use

- Domains: PKG is the whole socket (cores, integrated graphics, last-level cache, memory controller). PP0 is all the cores. PP1 is the integrated GPU (desktop chips only). DRAM is the attached memory. PSys (on some Skylake chips) is the system on chip. Each socket reports its own values. (Section 2, pp. 00:4-00:5)
- Which domains exist depends on the CPU model. Haswell-EP servers have PKG and DRAM but no PP0 or PP1. "The only universally supported power domain is the Package domain." (Table 1, p. 00:5)
- The counters are 32-bit registers that keep adding up, updated about every 1 ms. The energy unit is 15.3 µJ on Sandy Bridge and 61 µJ on Haswell and Skylake. (Section 2, p. 00:5) The measured mean update interval was 1.00229 ms. Intel's documented time unit is 0.976 ms. (Section 6.5, p. 00:17)
- Accuracy against wall power: Stream package power had a correlation of 0.99 with wall power. (Section 5.1, p. 00:9) A regression from RAPL to plug power on cluster data gave a MAPE of 1.8% (linear) and 1.7% (GAM) on Haswell, and 4.3% and 4.0% on Sandy Bridge. (Table 3, p. 00:10) Without DRAM, the Haswell MAPE was 3.1%. DRAM alone gave 7.7%. (p. 00:10; Section 6.4, p. 00:17) Operating system counters alone did worse (MAPE 5-15%). (p. 00:10)
- The linear model has an intercept of 54.4 W and CPU coefficients of about 1.04-1.08, so RAPL does not equal plug power. Plug readings lagged RAPL by about 10 s (Haswell) and 24 s (Sandy Bridge). (Section 5.1, pp. 00:9-00:10)
- Overhead: 0.07-1.20% extra wall-clock time when sampling at 100-1100 Hz on a single Haswell machine, and under 2.5% on EC2. One MSR read takes 393 ns from user space. (Table 4, p. 00:11; Table 6, p. 00:20; footnote 2, p. 00:12; Table 7, p. 00:22)
- Temperature: Haswell package power rose about 10-12% between 37 °C and 74 °C (correlation 0.93). Skylake rose about 8-10% between 23 °C and 32 °C (correlation 0.34). "A two-minute warm up period should be enough" before RAPL measurements. (Section 5.3, pp. 00:12-00:13)
- Turning turbo boost on or off made no large difference to the RAPL results, with a 2-3% difference in speed. (Section 4, p. 00:7)
- Counter wrap: at 84 W and 61 µJ units, the counter wraps about every 52 minutes (3120 s). Reading it every five minutes is enough for any CPU model. (Section 6.2, p. 00:15)
- Updates are not all at once: on Haswell, PP0 updates 2.8 or 3.6 µs after PKG, and DRAM 4.4 or 5.2 µs after PKG. So one read can mix new and old values. (Section 6.3, p. 00:16)
- Sampling rate: at 200 Hz, single samples jump by ±20%. Below 50 Hz, these jumps are under 0.5%. Energy stays correct at slow sampling because the hardware keeps adding it up. Only the time detail is lost. (Section 6.5, pp. 00:17-00:18)
- Access: the msr driver needs root. Powercap (kernel 3.13+) can be read without root. Perf events need kernel 3.14+. (Section 6.1, p. 00:15)
- RAPL gives no values per core or per process. Models that share energy out using hyperthreading have errors of about 10%, so turn hyperthreading on or off on purpose. (Section 6.6, p. 00:18)
- DRAM: use Haswell or later, because DRAM readings on older chips were unreliable. Table 7 cites a DRAM error of up to 20% from Spencer et al. (Section 6.4, p. 00:16; Table 7, p. 00:22)
- In a virtual machine (EC2 c4.xlarge), idle PKG power swung from the mid 30s W to near 100 W because of other users on the same host. Temperature was a fixed dummy value of 25 °C. (Section 7, pp. 00:20-00:22)

## Relevance to this project

- GC1, GC3 and NC1 (metered energy, separate energy and runtime break-even, full protocol). This paper supports our method. RAPL is a valid counter for the CPU sparse solver (e_C, S_C) and for the host side of the PINN. Its error against wall power is a few percent after fitting a model, not zero.
- Our reading: for the CPU solver, read PKG and DRAM on every socket, warm up for about two minutes, and read RAPL through powercap. Read at least every five minutes (in practice every 1 s or slower) and handle counter wrap. Do not treat single high-rate samples as power.
- Our reading: RAPL PKG plus DRAM is not the power of the whole machine. Our boundary statement must say so, and a constant offset cannot convert one into the other (the regression has a 54 W intercept and slopes above 1).
- Our reading: run on the bare machine, not a shared virtual machine. Fix and record the turbo and hyperthreading settings, and record CPU temperature.

## Check status and gaps

- Upgraded from abstract only: we found the full accepted manuscript on HELDA through the DSpace REST API. The earlier abstract claims ("highly correlated with plug power", "negligible performance overhead") are confirmed.
- Page numbers in the ACM version will differ from the manuscript's 00:N labels. Cite by section and table where possible.
- The paper disagrees with itself on one point: Section 4 gives the Plugwise meter's top rate as 0.1 Hz (p. 00:8), while Section 5.4 says 10 Hz (p. 00:13).
- The hardware is Intel from 2013-2015. The paper does not test whether the numbers hold for current Intel or AMD CPUs. Jay et al. 2023 notes that AMD RAPL comes from a model (see [jay-2023-software-power-meters](jay-2023-software-power-meters.md)).
