# 14 · Pin the software

**Phase:** 4 · Machine (flowchart page 2) · **Overview box:** box 3 · **Status:** done

**What this is.** Exact package versions, recorded in every run.

**Our job.**
- Install from `pyproject.toml`; the CUDA build of the same torch on the GPU machine.

**What to understand.**
- Tests fail if installed versions differ from the pins.

**What to look for.**
- A silent upgrade between W1 runs.

**Done when.** Pins merged (PR #37); CI on Python 3.12.

**Novelty.** Not novel; needed for the open release (C5).

**Files and evidence.** [pyproject.toml](../../pyproject.toml)

---
← [13 Ask for approval](13-ask-for-approval.md) · [all steps](README.md) · [15 Check counter access](15-check-counter-access.md) →
