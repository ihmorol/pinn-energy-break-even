# 57 · Combine the records

**Phase:** 17 · Costs (flowchart page 6) · **Overview box:** box 15 · **Status:** code built and tested, not run yet

**What this is.** Load all records for one problem and refuse any that do not match.

**Our job.**
- Run `scripts/analyze.py` with the record list.

**What to understand.**
- Records must share problem, parameter-set, grid hashes and protocol commit.

**What to look for.**
- Mixing runs from before and after a protocol change.

**Done when.** analysis.json written.

**Novelty.** Supports all gaps.

**Files and evidence.** [analyze.py](../../scripts/analyze.py)

---
← [56 Records, ledger](56-write-records-and-ledger.md) · [all steps](README.md) · [58 Setup costs](58-compute-setup-costs.md) →
