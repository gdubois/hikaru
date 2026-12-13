## Pass 145 (2026-12-13) - options-plate geometry: erase data to y53, word-width band removed, ERASE bar trimmed

User direction (2026-12-13): ERASE DATA renders a few pixels too high; remove the cyan bar
just below each sentence; keep the 1 px cyan line just above the 1 px blue line.

## Measurements (live VRAM at the options frame, `work/gfx/p145/vram.bin`, f=5300)

Row pitch is 36 px: RENAME glyph 0 top at y17 (map row 2, word tile ink row 1), END at y89
(map row 11). ERASE DATA sat at y49 (map row 6, word tile ink row 1) - 4 px high, the
y48-vs-y53 confusion of the old static-inference route resurfacing as the shipped geometry.

Bar stacks (tile-row signatures of the bar map rows):

| map row | screen | bar tiles | dither rows | cyan | dark |
|---------|--------|-----------|-------------|------|------|
| 4  | RENAME | 0x82-0x8A | 0          | 1    | 2    |
| 8  | ERASE  | 0x31-0x43 | 2,3,4      | 5    | 6    |
| 13 | END    | 0x11-0x14 | 0          | 1    | 2    |

The ERASE bar carries three dither rows where the other two rows carry one: the "cyan bar
below the sentence" on that row. Word-width dither bands (bottom tile rows 6-7) sit under
all three sentences: RENAME row 3 cols 8-13 (0x68-0x6D), ERASE row 7 cols 8-19, END row 12
cols 8-11 (0x19-0x1C); row 7 cols 20-23 are blank tail fillers.

Tick decoration on the ERASE top tiles = palette >= 11 cells in rows 0-4 (0x77: cols 2-3
rows 0-2 + col 3 rows 3-4; 0x73: col 6 rows 0-2 + col 7 row 0). Ink is palette 1, dither 10,
bar 8/9, so >= 11 separates cleanly.

## Fix

Painter `tools/gfx_options_p145.py`: re-split the ERASE word for a y53 window - glyph rows
0-2 into top tile rows 5-7, glyph rows 3-10 into bottom tile rows 0-7, glyph rows 11-12 into
the bar tile's cleared rows 0-1; keep rows 4-7 of the bar tile (the kept 1 px cyan dither
line, blue, dark, tick) and clear bar rows 2-3; zero bottom-tile rows 6-7 under RENAME and
END; tick cells stay at their old place above the word. 53 stage rows.

Folded into `gfx_labels.tsv` with `tools/gfx_supersede.py` (the pass-142 rows already live
there, so one call folds all 53; the chain assert proved every old side against the built
bytes). Build sha1 `7adc6b2acbe7f829575fc4c20c5dd18d4c86a938` identical before and after
the fold. `patches/gfx_options_p145.tsv` and its `build.py` line removed after the fold.

## Verification

- `tests/test_gfx_options_p145.py`: 5 synthetic-fixture tests (window split at y53, tick
  kept/ink moved, band rows removed, no dither in the ERASE bottom, bar trim to one line).
- check.py: 428 passed / 9 skipped / 0 failed. Battery: 21 screens (5 SAME, options DIFF as
  expected). Smoke green. Vision: 4x crops of all three bands - words intact and evenly
  spaced, no teal band under any sentence, cyan-over-blue line kept on all three.

## Traps paid

- Regenerating painter rows against a build that already wired the stage yields 0 rows (old
  side == new side). Recovery: revert the build.py line, rebuild the pre-stage image, copy it
  aside (`work/gfx/p145/pre.gba`), regenerate against that, then fold.
- Windows text-mode TSV writes CRLF and trips the stage-shape gates; write with
  `newline="\n"`.