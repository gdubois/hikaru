## Pass 128 (2026-12-10): the RENAME tick was leftover JP glyph ink

**Measured.** The options screen (route `tools/routes/options.txt` at f5900, battery shot
`work/qa/shots/options_en.png`) carried a stray dark tick right of the RENAME label: a
horizontal bar at y23 x112-118, a diagonal at x119-122 y25-26 and a stroke at y29
x112-117 - 14 dark px in TICK_BOX (112,23,16,9) by `ink_from_shot` "dark". The JP label
名前変更 is wider than the EN typeset and its last glyph spans the band cells at x112-127
the pass-80 typeset never cleared. Those cells are the stage rows in
`patches/gfx_labels.tsv`: 3942404 (cell x112,y16), 3943428 (x112,y24), 3943460
(x120,y24); the fourth cell 3942436 was already zero. Decoded against the band palette,
the rows still carried glyph ink (indices 09/01) plus stray 08 grid-stripe pixels.

**Fix.** The three `new` columns go to all-zero (`old` columns stay the untouched JP base
bytes). The band layer is transparent at tile index 0, so the BG2 grid shows through the
cleared box and the seam runs clean - verified at 6x zoom on a scratch ROM
(build + the 3x32 zero bytes, no build.py; `work/gfx/p128/fix/zoom6.png`): tick gone,
grid seams continuous, the EN word and the cyan/blue underline (DMA'd at runtime from the
row blobs, pass 113) untouched.

**Predicate.** `tools/screencheck.py` gains `options_rename_tick` (TICK_BOX
(112,23,16,9), zero dark px required) with synthetic red/green cases in
`tests/test_screencheck.py`:

RED pre (`build/Hikaru no Go (English).gba`):
    options_rename_tick FAIL boxes=((112, 23, 16, 9),) rename-tick dark px: 14
GREEN post (`work/gfx/p128/scratch.gba`):
    options_rename_tick PASS boxes=((112, 23, 16, 9),) rename-tick dark px: 0

Files: `patches/gfx_labels.tsv` (3 rows + header), `tools/screencheck.py`,
`tests/test_screencheck.py`, `docs/re/graphics.md`, this entry.