# Options-screen grid strays (pass 108) - positive: tile-data, stage-reachable

## Question
The options background grid still shows too-dark/too-light line edges after pass 88.
Pass 106 closed the palette route (blk3 @ 0x0853EF1C is a clean monotonic gradient) and
pointed here: tile-data strays. Is the tile data stage-reachable even though the BG2
tilemap is runtime-written (pass 105)?

## Mapping (verified at the options frame f5300)
BG2 is 8 bpp, charBase 0. The runtime tilemap at VRAM 0xF000 is sequential:
cell (bx,by) holds tile number `32 + bx + 32*by` for rows 0-18; the bottom row points at
spare tiles of rows 15-17. Every tile is DMA'd verbatim from ROM: tile n lives at VRAM
64n and comes from `0x5E90C0 + 64*(n-32)`. Tile bytes vs the VRAM dump
(`work/gfx/p108/vram.bin`, f5300): 0 mismatches over all 638 mapped tiles.
So the grid graphics are stage-editable even though the tilemap is not.

## Stray classification (measured on the post-plategrid sheet at f5300)
Two off-ramp ink bytes, and nothing else:
- byte 49: 521 px, always on the 2 px line grid (x%18 in 11/12 or y%18 in 7/8), never on
  the face. A residual sweep of every non-49/52 line pixel against a linear ramp
  interpolation found 0 residuals > 7, i.e. 49/52 are the complete line-stray set.
- byte 52: the dark face stripes at columns 2/6 of scattered blocks (~831 px on screen),
  plus ~300 px on the bright side of lines where the highlight breaks, plus the
  legitimate left-column 52s (x=11, rows 6-18) where the ramp happens to pass through 52.

Pass 88's stage `patches/gfx_plategrid.tsv` spans `0x5E90C0-0x5EC080` = tiles 0-191 =
grid rows 0-5 only. Rows 6-19 kept both stray classes - the user-visible defect.

Four stray tiles sit in row 0, inside pass 88's window, so `gfx_plategrid.tsv` gave them
up (131 -> 127 rows) and this stage carries them with the pre-plategrid bytes as old -
one stage now owns each tile byte, which the stage-span and catalogue gates require.

## Fix
`tools/gfx_gridlines.py ROM VRAM out.tsv` (ROM = post-`gfx_plategrid` image; the stage is
ordered right after it in `build.py`):
- every 49/52 on a line -> value linearly interpolated from the clean values of the same
  line column/row (the lines are smooth diagonal ramps; the left-column legitimate 52s
  interpolate back to ~52 and stay);
- 52 on the face -> the tile's majority non-stray byte (the pass-88 rule);
- crossing pixels -> mean of the two line interpolations.

Shipped stage `patches/gfx_gridlines.tsv`: 144 tile rows, 1605 byte changes
(521 of 49, 1084 of 52), all inside the plate sheet.

## Proof (scratch, `work/gfx/p108/`)
- `shots/scratch_gba_f005310.png` (pre) vs `shots/fixed_gba_f005310.png` (post): 898 px
  differ, all inside the grid, max 34 px per 8x8 tile; no label/text pixel moves.
- Zoom comparisons `shots/cmp_vmid.png`, `shots/cmp_tr.png`, `shots/cmp_stripe.png`
  (left = pre, right = post): the dark notch run on the vertical line, the top-right
  crossing chunk and the face stripes are gone; lines read as continuous ramps.
- Unit test `tests/test_gfx_gridlines.py` (interp lands on the ramp, face 52 -> majority,
  shipped-TSV 3-column contract).

## Verdict
Positive. The strays were tile-data, stage-reachable, and are now gone; the palette route
stays closed (pass 106).