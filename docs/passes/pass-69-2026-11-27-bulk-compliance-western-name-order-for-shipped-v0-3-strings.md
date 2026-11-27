## Pass 69 (2026-11-27): bulk compliance - Western name order for shipped v0.3 strings

### Scope
The bulk compliance pass queued by decisions.md 33 (final 14-rule set,
`tools/shared/TRANSLATION-RULES.md` 2/3): shipped v0.3 strings are in scope -
Western name order, glossary Avoid spellings, dialogue case audit. Started
partially in pass 68; this pass closes it.

### What was found and fixed
- v0.3 ships JP name order (`Family Given`) in **9** strings. Pass 68 had
  already overridden 5 via `text/script.tsv` - but two of those override rows
  *re-shipped the JP order verbatim* (row 160 `Fujisaki Akari`, row 3335
  `Meijin Touya Kouyou`): fixed in place. The 4 truly open ones now ship
  Western order through a third text stage `text/compliance.tsv`:
  `0x2706c0` `Shindou Hikaru`->`Hikaru Shindou`, `0x2738f0` and `0x275f86`
  `Touya Akira`->`Akira Touya` (the second reworded `will be X's opponent`->
  `will face X` to stay inside the record), `0x275020`
  `Tsutsui Kimihiro`->`Kimihiro Tsutsui`.
- The glossary claimed the `Tsitsui` speaker-tag typo was xml-only, "the ROM
  never does" - false: it ships at ROM `0x315e2d`. Fixed in the pass-68
  override row (`text/script.tsv` row 3078); glossary row corrected.
- Case audit (rule 9): the v0.3 corpus has **0** ALL-CAPS sentences (full scan
  of the 3,836 `<text pointer>` entries) and our stages have 3 caps lines
  (`GAME`, `GAME OVER`) - non-sentences, exempt. Class consistency: drawn art
  is FULL CAPS, engine rows Title Case, already holds. No ladder rung changes
  (decisions.md 32 keeps the per-string font rulings 12/15/17/20 as shipped).

### Tool changes
- `tools/text2.py`: cp932 replaces plain shift_jis (extract + insert). v0.3
  strings carry the `0x8740/0x8741` control pairs the strict codec raises on -
  the same trap game 2 recorded; the compliance rows' `@NAME@` token
  (`8756 8740 8754`) needs it. `read_tsv` now skips `#` comment lines.
- `tools/audit.py`: `text/compliance.tsv` added to `TEXT_TSVS`, codec cp932.
- `build.py`: third `text2.py insert` stage after `script.tsv`.
- **New gate** `tools/compliance.py`: name order (glossary family+given pairs)
  and Avoid spellings, scanned over the v0.3 corpus (minus pointers our stages
  override) and over our stages' own `en` columns directly. `tests/test_compliance.py`
  pins 0 violations (the v0.3 half skips when the gitignored `hikago.xml` is absent).

### Gate
Build `fe56851274f6610f…` (free area unchanged at `0x7fc78b` - every fix fits
in place). `tools/audit.py` 0 findings (3,620 text rows, 2,089 gfx runs);
`text2 selftest` byte-exact; `check.py` 167 passed / 6 skipped; `jp_left`
0 runs; battery re-run on the new build: same 19 rows as the `68182f5f` run,
identical px counts (these strings are story dialogue, no routed screen shows
them - proof is the ROM bytes + live pointers, same text system the pass-68
label rows proved on screen).
