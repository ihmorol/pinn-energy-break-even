# Rules for an easy draft

Written on 2026-12-25 with AI assistance (Claude Code). The owner can follow the explainer videos better than the draft. So we compared the script of the video of this paper (`outputs/paper-explainer`, not in Git) with the draft, sentence by sentence. These rules say what the script does better. They change how a sentence is built and not what it claims. The tone stays formal.

## What we measured

| | Video script | Draft before | Draft now |
|---|---:|---:|---:|
| Words per sentence | 11.1 | 14.6 | 13.4 |
| Sentences with more than 20 words | 4% | 21% | 13% |
| Sentences with more than 25 words | 1 | 31 | 2 |
| School grade (Flesch-Kincaid) | 4.7 | 6.1 | 5.6 |

The words themselves are not harder in the draft: 5% have three or more syllables in both. The length and the load of the sentences make the difference.

## The rules

1. **One idea per sentence.** If a sentence has a fact and its reason, or a fact and its result, split it. Start the second one with "So", "But" or "Then".
2. **One target per sentence, if the sentence says more than the numbers.** "After 18 queries at the 1% target and after 1,000 at the 0.1% target" is fine. Two sentences in a row with the same frame ("At the 1% target... At the 0.1% target...") read like a machine. Changed on 2026-12-25.
3. **Say what a number means before the number.** "The table shows how many queries the PINN needs to cover its training." Then the values.
4. **After a formula, say it in words and use it once with real numbers.** Eq. 4 now has 1.88 kJ, 105 J and 18 queries under it.
5. **Start a part with its job or its question.** The reader should know why this part exists after one sentence.
6. **Result first, then the reason.** "The number was far too high. The check had assumed that every recipe is trained for all its steps." Do not announce the reason with "The reason is simple".
7. **No question hooks in the paper.** The video may ask "Can a faster network change this?" and answer it. The paper says it directly: "A faster network could change the order of the two queries." Question hooks were already flagged in the review of 22 December, and this rule brought them back for a day. Changed on 2026-12-25.
8. **Clear up a double meaning at once.** "Energy" is the electricity that we measure and also a value of the temperature field. Section 3.4 says so.
9. **One name for one thing.** The five ways to run the solver are steps. The advice in Section 6.3 is a list of rules, not steps.
10. **Limits have one place.** Section 6.4 and its table hold them. In the results, keep only the conditions that a reader needs to read a number correctly, such as "no valid result" or the note under a table.
11. **Do not copy the tone of the video.** No "you" in the results, no contractions, no spoken fillers.

12. **No counted lists in the text.** Do not write "The first one is... The second one is...". Say the points with their own names. Added on 2026-12-25, after the pass with the humanizer and humanlike-writing skills.
13. **Short is not the same as choppy.** Three or more sentences in a row with ten words or fewer read like a list. Join two of them.

## Check

Read each paragraph aloud. If you need a breath in the middle of a sentence, split it.
