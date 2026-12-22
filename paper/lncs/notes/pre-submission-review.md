# Pre-submission review, 2026-12-22

Review of the draft at commit `7e5f28c` (31 pages), with AI assistance (Claude Code). The text and tables were then revised to 23 pages. Quotes are from the reviewed draft.

## Format rules from the marked draft

The supervisor's marks on the printed draft (`Green paper draft feedback.pdf`, repository root) give these rules. Check them before every new version.

1. No "Dr." or other titles in the author line.
2. No codes such as G1 or C1 for gaps and contributions. Use plain bullets.
3. No run-in headings in Related Work.
4. No "Section" column in the gap table.
5. The section is called "Methodology".
6. No "Overview" subsection. The overview text comes straight after the section heading.

The marks renumbered "3.2 Cost Model" to 3.1 and kept it, so topic subsections in the Methodology are fine.

## Findings

| # | Finding | Severity | State |
|---|---|---|---|
| 1 | The W1 trials have not run, so the paper cannot answer its main question | CRITICAL | Open, needs the runs |
| 2 | "Breakeven complexity" (Zhang et al. 2026, `references/zhang-2026-breakeven-complexity.md`) is close to this work and is not cited. Our own notes rate it as a core source | MAJOR | Open, needs the owner's decision |
| 3 | The Methodology ran for about ten pages without a subsection | MAJOR | Fixed: four subsections |
| 4 | Table captions held up to seven sentences | MAJOR | Fixed: one short line each |
| 5 | Tables repeated the text (design choices, energy setup) or listed runs that do not exist | MAJOR | Fixed, see `removed-material.md` |
| 6 | The abstract was above the LNCS limit of 250 words | MAJOR | Fixed |
| 7 | Gap and contribution bullets had two or three sentences each | MAJOR | Fixed: one sentence each |
| 8 | H1 to H8 used codes like the ones marked in rule 2 | MINOR | Fixed: plain numbered rows in the same order |
| 9 | Project status in the paper: "Faculty approval of the W1 protocol and owner approval of the proposed budget cap are still pending" | MINOR | Removed from the paper; it stays in `docs/research-plan.md` |
| 10 | "Disclosure of Interests" is not filled in, and the acknowledgment has a note to the authors | MAJOR | Open, for the authors |
| 11 | One machine, one chip and three seeds | MAJOR | Stated as limits |

## Phrases changed

| Before | Now |
|---|---|
| "Using the rise prevents a large common ambient offset from obscuring an error" | "An error on T itself would look too small" |
| "leaves the energy cost of using the learned guess open" | "Fewer iterations may not repay the training" |
| "It closes the comparative trial path for that target" | "we run no comparison at that target" |
| "a finite crossing cannot be distinguished from no crossing" | "a case that the interval cannot resolve" |
| "this residual swamps the Robin terms" | "this residual hides the terms of the cooled faces" |
| "A measured absence of one would tell them not to train" | "the designer then knows not to train a PINN for this use" |
| "charged to", "ledger" | "counted in", "record" |

No em dash and no word from the banned list is left in the text. All 28 references and every measured value are unchanged. A few values are rounded in Tables 8 and 9.

## Score of the revised draft

6 of 10. The writing and layout are ready. The paper needs the W1 results, or a venue that accepts a protocol with a pilot, before it is submitted.
