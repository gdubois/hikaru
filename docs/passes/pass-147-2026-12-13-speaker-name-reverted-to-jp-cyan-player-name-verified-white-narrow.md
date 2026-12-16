## Pass 147 (2026-12-13) - Speaker name reverted to JP cyan; player name verified white+narrow

Two user tasks from the 2026-12-13 request. Task 1 landed as a gfx-stage revert;
Task 2 was verified to already hold (no code change).

## Task 1: revert the speaker name from yellow to cyan

Pass 124 repainted the dialog speaker name yellow out of the second dialog bank -
entries 8/9 (the in-glyph stripe and the name body) across the four 16-word bank
copies at 0x067558 / 0x067578 / 0x067598 / 0x0FFD84. The user asked for the JP
accent back. `patches/gfx_dlgnames.tsv` drops the eight yellow repaint rows -
offsets 423272-423338 and 1047956-1047958, the stripe row `0863 -> 1002` and the
body row `ec7f -> ff03` per bank copy - so the name renders at its JP cyan/teal
again. The four dialog-frame rows (3292438 / 3292446 / 3300742 / 3300750) are the
pass-116 frame accent and are deliberately kept: the revert is the name only.

The gate followed the art. `tools/screencheck.py`'s `speaker_yellow` predicate is
now `speaker_cyan` (`is_cyan`: R < 120, G > 150, B > 150 - low R, high G/B, the JP
accent), and `tests/test_screencheck.py` flips the two speaker tests: a yellow or
white band must now fail, cyan must pass. `docs/re/graphics.md`'s scene map and
`tools/README.md`'s QA line are updated for the rename.

## Task 2: the player name is white + narrow (verified, no change)

The queued "player names render full-width" observation (2026-12-11) was superseded
by the NameDisplay report (2026-12-13): the record printer's half-width stride-32
table already renders ASCII names at the 8px pitch. Confirmed on the live build -
the in-match right panel (`match_start` f20900) shows the player name `AA` and the
opponent `Akari` in pure white (255,255,255) at the same narrow pitch as the
adjacent PRISONERS / MOVES text, and the record row and kifu card (the DisplayWire
slice) are white + narrow likewise. No display-code change was needed.

## Verification

- `tools/screencheck.py "build/Hikaru no Go (English).gba" --check speaker_cyan`:
  PASS, 282 cyan name px (salon `Ishikawa`, match_setup f8100) on the rebuilt ROM.
- Vision, salon dialog 3x zoom: `Ishikawa` cyan glyphs clean, `Welcome.` body white,
  dialog frame the kept yellow pass-116 accent.
- check.py: 428 passed / 9 skipped, including
  test_no_stage_row_matches_neither_side_of_the_built_rom against the rebuilt ROM.
- build.py: sha1 0237f5ba, crc32 8EC93109 (reverted stage; speaker name cyan again).
  This supersedes the v0.7.11 build (191f5280), which still carried pass 124's yellow.
