## Pass 220 (2026-12-19): beginner undo-state cell repainted ON in 5x7, decision 24 superseded for this cell

## What failed

The 2026-12-19 gate re-run (pass 219) read beginner_page FAIL: a crushed one-tile glyph blob
directly after UNDO at the bottom right (5x crop `work/qa/p178/judge/beg_undo_en.png`). The
blob is the 有 16x16 undo-state cell - the word 待った有's state half - at ROM `0x4EFBFC` with
its byte-identical padstone-table twin at `0x7F18C8` (stage rows 5176316 / 8329416 of
`patches/gfx_begpage.tsv`). Decision 24 had painted it YES stretched: 3 px stroke slivers on a
3x12 body, the same pathology pass 213 ruled against for the 警告 cell. At 6x the slivers read
as a garbled blob, not as letters.

## Measurement

- 5x/6x crops of the built ROM cold route `tools/routes/beg_page.txt` f13400: blob confirmed
  (`beg_br_en_6x.png`), JP slot compared against `beg_br_jp_6x.png`.
- Fit arithmetic at the 5x7 caps family (the page's state-capital family, sibling chips NONE /
  WARN / OFF): YES = 3x6-1 = 17 px body > the 16 px canvas; a three-line stack is forbidden
  (rule 14, the WARN/ING precedent); the cell's neighbours render single state words
  (BEGINNER SETUP ON, COUNT OFF, HINT NONE, OFF WARN).
- ON = 2x6-1 = 11 px body, 7 px tall: fits the canvas with the 1 px outline edge, and ON is a
  full word (glossary full-word rule), voice-matched to the page's other state capitals.

## Fix

- `tools/gfx_begpage.py`: the 有 record's decision-24 override replaced - the cell now paints
  `ON` in the 5x7 family at both copies; the record comment carries the supersession pointer.
- `patches/gfx_begpage.tsv`: rows 5176316 / 8329416 `new_hex` regenerated from the painter
  (both copies byte-identical, as the twin test requires).
- Regression gate `tests/test_gfx_begpage.py::test_undo_state_cell_is_not_a_stretched_sliver`:
  decodes the painted canvas and pins the WHITE body bbox to 11x7, so any future vertical
  stretch (12 tall) or 3 px sliver regresses in pytest instead of in a screenshot. The existing
  painter-parity and twin tests still cover the rows.
- `docs/decisions.md` decision 55 records the override and supersedes decision 24 for this
  cell's surface only.

## Proof (real-rendering rule, decision 53)

- 6x vision after fix: `work/qa/p178/judge/beg_br_en_new_6x.png` reads `UNDO ON` clean;
  full-page 2x `beg_full_en_new_2x.png` shows every label legible (BEGINNER SETUP / ON,
  NORMAL / TERRITORY, COUNT OFF, HINT NONE, GAME SETUP, OFF WARN, GAME SETUP breadcrumb,
  UNDO ON).
- Battery re-run on build sha1 `b808e927977d533945ef0560ae00d9804e9dbd27`: 25 shots, kana pins
  match, boot/archive/title/modes/hub SAME as expected, translated screens DIFF as expected.
  The freeplay_panel 754 px DIFF is pre-existing against JP, not this change: the stage diff is
  confined to the two begpage spans and no undo chip is visible at f41000.
- `tools/check.py`: 646 passed / 21 skipped.

## Ledger folds

- beginner_page FAIL closed (this pass).
- Bar mid-word wrap (PA USE / UN DO / SET UP) closed as by-design: decision 10 + the glossary
  中断 row record the stacked 16 px tab-chip fit with rejected alternatives; the no-mid-word
  copy rule governs flowing dialog text, where the word-aware wrap landed (U3, pass 213).
  Reopening needs a user ruling for abbreviations or cell-widening surgery.
- Still open: class A record header (crt_record / record_details, engine-side header hook),
  title-cartouche scope question (user ruling), class-C tab-4 tail.