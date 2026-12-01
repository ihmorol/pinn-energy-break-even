# Sources and paper notes

This folder has one note per paper. Each note records what was read, which version, where it was found, and the page, section, or table behind every claim we may use. The list of papers, with their IDs (P01 to P59) and the extracted fields, is the [evidence table](../docs/literature/evidence-table.csv). The [gap analysis](../docs/literature/gap-analysis.md) says what the notes add up to.

Lower-relevance papers that were checked but have no note are in [background-papers.md](background-papers.md). Only their abstract or a short passage was read, so they cannot support a claim in the report until someone writes a full note.

## State of the notes (2026-11-30)

- 59 notes. 56 come from a full-text read on 2026-11-30, and 3 are abstract-only because the publisher showed a bot check or a login page (P11 Sacchetti 2026, P17 Wang et al. 2026 ePPINNs, P36 Wang, Chen and Du 2024).
- All notes were written by an AI agent. No note has yet been checked by a team member.
- Each full-text note records the PDF path under `downloads/` and its SHA-256 hash. The PDFs are in Git so team members can open them. The repository is private for this reason: do not make it public while the PDFs are in it.

## The submitted proposal's references

The original proposal cites Grossmann et al. 2024 ([note](grossmann-2024-pinn-vs-fem.md)) and Huang et al. 2026 ([note](huang-2026-solver-review.md)). Both were read in full. Huang et al. 2026 is a preprint. Do not change the submitted PDF or Word file to fix a citation; record any correction in the note.

## Add a paper note

1. Copy the [paper-note template](paper-note-template.md) to `<firstauthor>-<year>-<short-topic>.md`.
2. Read the passage behind every claim. Record the page, section, table, or figure, and keep quotes short.
3. Record whether you read the full text, only the abstract, or a secondary account, and the version and date.
4. Separate what the paper reports from our interpretation.
5. Add a row to the evidence table with the next P number, and update the gap analysis if the paper changes a gap.

Use the [literature-check skill](../.agents/skills/literature-check/SKILL.md). Do not write "nobody has measured this": say what was searched and what was not found. A paper about runtime does not support an energy claim.

Keep each download in its own new folder under `downloads/` (Git tracks only the PDFs there), record its source and hash in the note, keep scripts elsewhere, and do not run code from a paper.
