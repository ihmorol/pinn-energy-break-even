# 7 · Plan the code

**Phase:** 2 · Problem and plan (flowchart page 1) · **Overview box:** before box 1 · **Status:** done

**What this is.** The implementation plan: module jobs, inputs and outputs, tests, run order and gates.

**Our job.**
- Follow the coding rules: least code, settings in TOML, one evaluation path.
- Use the run order in Sec. 5 of the plan (tasks 1 to 18).

**What to understand.**
- Cost phases stay apart in code: setup, training, query blocks each get their own meter window.

**What to look for.**
- Hidden extra features (registries, frameworks) that the plan rules out.

**Done when.** Plan merged (PR #14).

**Novelty.** Supports the novelty: the code is built so every joule lands in the right cost bucket.

**Files and evidence.** [Implementation plan](../implementation-plan.md) · [Coding rules](../coding-rules.md)

---
← [6 Write the equations](06-write-the-equations.md) · [all steps](README.md) · [8 Plan the records](08-plan-the-records.md) →
