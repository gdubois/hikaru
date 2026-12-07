## Pass 99 (2026-12-07): the seventeen rule audit classifies every finding and twenty-two rows get capitalized

User ask: check the latest shared translation rules (`tools/shared/TRANSLATION-RULES.md`, 17-rule set,
submodule pinned at `83f1d8e` - no rule drift since pass 95) and ensure all lines comply. Ran
`tools/textreview.py` over the merged corpus (3,620 strings: script + untranslated + compliance,
later stage wins): **1,280 findings in 7 families**. Verdict per family, then the 22 fixes.

## The 22 fixes (all in `text/script.tsv`, all in-slot, build re-proven)

- **sentence family, 21 of 125 are true violations.** The family flags any dialog string starting
  lowercase "check continuation". Classifying each against its predecessor: 104 are genuine
  continuations (predecessor ends mid-sentence with `,` or nothing - the JP sentence is split across
  dialog pages, so the lowercase start is correct per rule 9); **21 follow a terminated predecessor
  (`.!?`) and are new sentences that must capitalize**: 192, 234, 1302, 1347, 1595, 1772, 1949,
  1988, 2022, 2050, 2225, 2231, 2331, 2392, 2473, 2550, 2778, 3022, 3079, 3188, 3288. Capitalized.
- **one typo (rule 8)**: 2077 `thats also 2 eyes.` The first fix attempt (`that's also 2 eyes.`,
  19 chars) **overflowed the row's 19-byte slot** and `text2.py` relocated it - which broke two
  gates that pin the contract: `test_script_tsv_offsets_match_build` reads the en string at the TSV
  offset and found the relocated-away hole, and `test_unedited_script_insert_is_noop` re-inserts the
  TSV over the built ROM and crashed (insert is not idempotent over a relocated row: the row's
  pointers no longer reference the old string, and insert verifies that before repointing). The fix
  stayed inside the slot: `that's 2 eyes too.` (18 chars + NUL = the 19-byte max_len). Both gates
  green again; no test was loosened.
- Build after the fixes: sha1 `4269b7e11bc12953cad4d6eb45846dd502bbf929`, `tools/check.py`
  322 passed / 6 skipped.

## Judged compliant, no byte change

- **punct (19)**: every flagged row's JP source also lacks terminal punctuation (captions and
  mid-flow splits: `Such formations that seem to↓be but are not two eyes`, `…Yet he loses to↓a
  beginner`). Rule 11 governs punctuation *form* (fullwidth→ASCII), not presence; EN mirrors the
  source's caption class. Compliant.
- **stray (2) + case (3)**: rows 366-368 `GAME` / `GAME    OV` / `GAME    OVER` mirror the JP
  staggered banner お　し / お　し　ま / お　し　ま　い - the fullwidth-space stagger is the source's
  own, and ALL-CAPS is the drawn-banner class (rules 10/16). Not stray ink, not case drift.
- **variants (1)**: `komi` is spelled `Komi` x2 / `komi` x17. Both `Komi`s are correct: 405 starts a
  sentence after "You play black." and 2481 is a score-notation label; the 17 lowercase ones are
  mid-prose, which is how English Go literature writes it. The family's skip only covers
  string-initial, not sentence-initial - a tool limitation, recorded here, not a corpus defect.

## Still queued, unchanged, with the census now measured

- **wb (1,130, 320 distinct templates)**: the tutorial problem prompts and notation (`B's turn. How
  can B live?` x133, `B's turn. How to kill W?` x97, `By playing here, W lives.` x45, …) plus the
  turn strings and the `W %s`/`B %d` chips. Rewording is mechanically simple; the blocker is proof,
  not effort: a longer string leaves the slot and `text2.py` relocates it, and the only relocation
  render this repo has ever proven **garbled** (the result-card pointer table, pass 91), while the
  tutorial screens have no route - so there is no screen to prove a relocated render on. Precondition
  for the bulk pass: a route to a tutorial screen, then either reword the in-slot-fitting templates
  in place or prove one relocated render and apply the rest on that proof. Status improvement list.
- The score-line rows 36/37 (`W %s`, `B %d`) and the unmeasured in-match chip stay W/B for the same
  relocation reason (status bullet, pass 91).

## Checks run

`tools/check.py` 322 passed / 6 skipped / 0 failed after the last edit; battery re-run over all 19
routed screens (rows read in full; only intended dialog changes may DIFF).
