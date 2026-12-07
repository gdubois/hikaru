## Pass 91 (2026-12-06): the DATA glyph, the END bar offset and the plate face strays - and the sheet that is not plate

Four user defects on the options screen (`tools/routes/options.txt`, battery f5300):
(a) DATA in ERASE DATA missing pixels, (b) END underline length/offset off the other two,
(c) dark/light tiles on the plate grid, (d) the three underlines unequal, grey JP strays right
of RENAME and END. Three of the four are staged; (d) is measured but NOT fixed, and the
investigation closed a wrong turn that had been staged an hour earlier inside this same pass.

## What landed
Scratch chain on `work/gfx/p91/scratch.gba` (base + shipped stages), each step gfxpatch-verified:
- `fix_bc.tsv` (20 rows, -> `patches/gfx_labels.tsv`): label-record 0x3C2044-0x3C2F84 tiles for
  the DATA glyph pixels and the END bar's row offset. Chain: all 20 offsets already carried a
  pass-72/86 row; appended rows chain on top (old == previous new).
- `fix_plate.tsv` (33 rows) + `fix_plate2.tsv` (72 rows, -> `patches/gfx_plategrid.tsv`):
  pass-88 recipe on the 8 bpp plate sheet 0x5E90C0-0x5EC080 - per tile, face outliers snapped
  to the sheet majority, remaining dark strays (bytes >= 8 below face) cleared to the tile's
  row-median bright byte. 105 tiles touched; the visible grid in the f5300 shot is uniform.
Proof ROM `work/gfx/p91/s3.gba` (sha1 19a208cf4cbfd94601c171db28a50bbf4346c139), shot
`work/gfx/p91/shots_a/s3_gba_f005300.png`, zooms `z_rename.png` / `z_erase.png` / `z_end.png`
(8x), full frame `z_full.png`.

## The wrong turn, kept as a warning
The grey L and the grey tick right of END sit in the sheet **0x5E8000-0x5E90C0**, not the plate
sheet. Every value-based rewrite of those tiles corrupted the screen instead of cleaning it:
clearing "dark" bytes there (fix_L / fix_flat / fix_sheet2 / fix_L2 / fix_L3, ROM
0x5E9040/0x5E9080 etc.) turned the f5300 frame into scrambled orange blocks -
`work/gfx/p91/shots_a/final_gba_f005300.png` and `f2_gba_f005300.png` are the evidence, one
single tile row (0x5E9080, bytes {0,2,4,8} -> row median) is enough to break it, while the same
ROM without that row (s3) renders the options screen. The sheet is therefore not an 8 bpp plate
face the way 0x5E90C0-0x5EC080 is; its bytes carry something else (4bpp art or a different
palette mode), and no palette-index rule can be applied to it blind. The L, the tick and the
checkerboard at screen x149-175, y84-114 stay: **open**, needs the tilemap/palette RE of
0x5E8000-0x5E90C0 first.

## Not fixed: (d) equal underline lengths
Measured on the s3 shot: RENAME bar x72-128, ERASE DATA bar x56-203, END bar shorter and 1-2 px
off the common start. Equalising to the ERASE span needs the screen<->record tile mapping:
the record's ink runs (gfx_bar.py's model: RENAME bar = tiles 9-12 rows 6-7, ERASE = tiles
33-51 wrapping rows 1-2, END = tiles 88-95 rows 6-7) do not line up with the measured screen
spans (4 tiles = 32 px vs 56 px observed), so the row-major assumption behind gfx_bar is wrong
somewhere and the bar rows cannot be extended safely without it. Open; the stray-clearing half
of (d) is covered by fix_plate2 inside the common span for the plate-adjacent strays, but the
RENAME dash at x~122-126 y~30 and the length mismatch remain visible in `z_rename.png`.

## Verification left for the coordinator
- `python3 -X utf8 build.py` then battery: the appended gfx_labels/gfx_plategrid rows change
  `test_no_stage_row_matches_neither_side_of_the_built_rom` until the build lands.
- The 0x5E8000-0x5E90C0 sheet stays untouched by design; do not "clean" it with index rules.