## Pass 108 (2026-12-08): the grid strays interpolate onto their line ramp and the face stripes become the tile face

The last open options-screen ask: too-dark/too-light line edges on the background grid.

## Cause
Pass 106 closed the palette (blk3 is a clean gradient) and pointed at tile data. The BG2
tilemap is runtime-written (pass 105) but sequential - cell `32+bx+32by`, tile n DMA'd
verbatim from `0x5E90C0+64*(n-32)`, 0/638 tile-byte mismatches against the f5300 VRAM -
so the graphics are stage-reachable. The strays are two off-ramp ink bytes: 49 (521 px,
always on the 2 px line grid, never on the face; a ramp-residual sweep found no other
line-stray values) and 52 (dark face stripes at cols 2/6 of scattered blocks plus
highlight breaks). Pass 88's stage spans `0x5E90C0-0x5EC080` = rows 0-5 only; rows 6-19
kept both classes.

Four stray tiles sit in row 0, inside pass 88's window: `gfx_plategrid.tsv` gave them up
(131 -> 127 rows) and the new stage carries them with the pre-plategrid bytes as old, so
one stage owns each tile byte (stage-span and catalogue gates).

## Fix
`tools/gfx_gridlines.py` + new stage `patches/gfx_gridlines.tsv` (144 tile rows, 1605
byte changes), ordered right after `gfx_plategrid` in `build.py`: line 49/52 pixels take
the linear interpolation of their own line column/row (legitimate left-column 52s
interpolate back to ~52), face 52s take the pass-88 majority-face rule, crossings the mean
of both. Catalogue row `gfx.gridlines.stray` in `docs/text-index.tsv`; verdict and probe
evidence in `docs/re/options-grid-strays.md`.

## Proof (scratch, `work/gfx/p108/`)
`shots/scratch_gba_f005310.png` vs `shots/fixed_gba_f005310.png`: 898 px differ, all
inside the grid (max 34 px per tile), no text/label pixel moves; zooms `cmp_vmid.png`,
`cmp_tr.png`, `cmp_stripe.png` show the notch run, the top-right crossing chunk and the
face stripes gone. `tests/test_gfx_gridlines.py` pins the interpolator and the shipped
stage's 3-column contract.