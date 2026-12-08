# Options-screen underline tilemap decode (pass 104)

## Question
Are the options-screen underline bar's on-screen cells tilemap cells sourced from a ROM
blob (stage-editable), or written at runtime by code (not stage-editable)?

## Root cause of the prior "garbage cells" decode — VERIFIED
The prior decode (`work/gfx/p102/optmap.py`, via `tools/bgmap.py`) read mGBA's VRAM buffer
for 0x20000 bytes. mGBA's VRAM is only **0x18000** bytes; the trailing 0x8000 is **host
process heap**. Verified in `work/gfx/p104/vfull5300.bin`: offset 0x18000+ holds an ELF
header (`7F 45 4C 46`), CPython runtime strings (`PyErr_Format`, `_Py_TrueStruct`), and
x86-64 machine code. Every prior "hatch/noise / 0-of-1 ROM match" decode was decoding host
heap as a tilemap. This is why the old decode could never be right.

## Real-VRAM scan — VERIFIED
`work/gfx/p104/vram5300.bin` is the true 0x18000-byte VRAM at the options frame (f5300).
Every u16 scanned for a tile index (bits 0-9, charBase 0xC000) in the bar-tile range
103-137 (sheet 0x0600CCE0-0x0600D140, the DMA'd record bar tiles). Hits:

| VRAM off | len | tile idx        | u16 high byte |
|----------|-----|-----------------|---------------|
| 0E8CE    | 11  | 0x67-0x71 (103-113) | 0x50      |
| 0E916    | 5   | 0x86-0x82 desc  | 0x50          |
| 0E990    | 8   | 0x79-0x72 desc  | 0x50          |
| 0F08E    | 23  | 0x67-0x7D (103-125) | 0x00      |
| 0F0C0    | 10  | 0x80-0x89 (128-137) | 0x00      |

These are the only bar-tile-range cells anywhere in the real VRAM.

## Why these are NOT a confirmed tilemap — VERIFIED
- **0F040-0F0E0 is a sequential lookup table, not a map.** The u16 values run
  0x0040, 0x0041, 0x0042, ... 0x009D with periodic 0x0000 separators (at 0F06E, 0F0AE,
  0F0EC). A horizontal bar row repeats a single tile index; it never sequences
  0x40→0x9D. This is a font-glyph / animation-frame tile-index table. The 0F08E and 0F0C0
  "runs" are just the bar-range slices of that table, not bar cells.
- **0E800 region** is dominated by idx-0 cells (454 of 1024) with short scattered bar-tile
  runs (high byte 0x50, lengths 5-11). It could be a tilemap, but its structure is
  unconfirmed and the runs are too short / too sequential for the known bar widths
  (RENAME 64 px = 8 tiles, END 32 px = 4 tiles, ERASE DATA 152 px = 19 tiles).

## ROM-match — VERIFIED
0x800-byte windows of the candidate regions against the base ROM
(`rom/Hikaru no Go (Japan).gba`):
- 0E000, 0E800, 0F000, 0F800 → **no verbatim match**
- 10000 → matches ROM 0x44AD54, but that region is tile *data* (pixel bytes:
  `00 00 ... 42 42 43 43 ...`), not a map

No candidate tilemap region is a verbatim ROM blob.

## Layer decode — RESOLVED (pass 105)

The two regions above are now identified. DISPCNT at f5300 is **0x1740**, not 0x1540 —
the old value came from the pre-fix tool reading the register at a skewed offset (the
same bug that mis-read every BGCNT, e.g. BG1 as 0x1D80/disabled). Mode 0: **BG0, BG1,
BG2 enabled; BG3, WIN0, WIN1 disabled; OBJ enabled.** `tools/bgmap.py` is fixed (VRAM
clamped to 0x18000; map base = `(BGCNT bits 8-12) * 0x800`, mGBA's ScreenBase formula;
charBase from BGCNT bits 2-3) and decodes all four layers at f5300
(`work/gfx/p104/bgmap_bg[0-3].out`):

| Layer | BGCNT  | charBase | mapBase | enabled | map verbatim | band content               |
|-------|--------|----------|---------|---------|--------------|----------------------------|
| BG0   | 0x1C01 | 0x0000   | 0xE000  | yes     | no           | all idx-0 (blank)          |
| BG1   | 0x1D0E | **0xC000** | 0xE800 | yes   | **no**       | bar cells 0x67-0x89, pal 5 |
| BG2   | 0x1E83 | 0x0000   | 0xF000  | yes     | no           | sequential 0x190-0x1DD     |
| BG3   | 0x1F80 | 0x0000   | 0xF800  | no      | no           | -                          |

**The bar layer is BG1** — the only layer whose charBase (0xC000) covers the bar sheet
(VRAM 0xCCE0-0xD140, tile idx 103-137). BG0/BG2 sit at charBase 0x0000, so the bar-range
values the raw scan also saw at 0F08E/0F0C0 live in BG2's map and index tile data at
0x0000+, never the bar sheet: they cannot be the visible underlines. That resolves both
open questions — the 0E800-region runs (high byte 0x50) are BG1's map cells, and a fresh
fixed-tool dump shows the 0x67-0x89 runs in palette 5 at the correct map base 0xE800.

## Verdict: runtime-written (BG1) — not stage-editable

BG1's tilemap (VRAM 0xE800, 0x800 bytes) is **not a verbatim ROM blob** — re-confirmed
first-hand against the base JP ROM with the fixed tool (`map blob 0E800 verbatim in ROM:
no`); all four layers' maps fail the same check. The game assembles its BG tilemaps at
runtime, so no ROM byte range reproduces the bar's cells and a stage TSV (which patches
ROM bytes) cannot reach them.

The bar tiles' *pixel data* is DMA'd from the record at `0x083C2044` and is stage-editable
by painting the record (passes 86/97) — but the bar's *length* is set by BG1's
runtime-written tilemap cells, which no stage can extend. **Equal-length underlines remain
hook-only** (pass 102's trampoline at `0x087FC790`), now with the layer named.

No `patches/gfx_options_tilemap.tsv` ships and there is no equal-bar scratch shot. The
grid-line edge defect is not on a layer this decode can stage: bgmap reports "verbatim in
ROM: no" for every BG layer's tilemap at the options frame (BG0-BG3), so the grid, on
whichever layer it sits, is runtime-written and unreachable from a stage TSV. The task's
conditional is unmet and it is left as-is.

## Close-out — completed (pass 105)

1. DISPCNT decoded (0x1740); enabled-layer list above. Done.
2. `tools/bgmap.py` clamp (`VRAM_SIZE = 0x18000`) + map-base formula fixed, with logic
   tests (`tests/test_bgmap.py`, 4 passed). Done.
3. Each enabled layer's tilemap dumped; bar cells (idx 103-137) located in BG1 at map
   base 0xE800. Done.
4. BG1's map ROM-matched against the base JP ROM: not verbatim → runtime-written. Done.
   Case 4b: documented negative, layer named.

## Addendum — pass 106 (2026-12-08): the grid PALETTE is stage-reachable

Slice B probed the grid-line colors. The verdict above is about tilemap *cells*; the
palette is a separate matter:

- The options background grid is driven by **palette block 3** (a dark-gray gradient).
  Test patch: rewriting blk3 entries 2-13 to rainbow turns the whole grid rainbow
  (`work/gfx/p106/shots/blk3test.png`), so blk3 is the grid's palette.
- blk3 lives at ROM `0x0853EF1C` (32 B, 16 colors), **single copy and text-independent**
  (base==posttext) — stage-reachable. A lighter gray block 4 sits contiguously at
  `0x0853EF3C` (also single-copy + text-independent).
- This refines the "grid ... unreachable from a stage TSV" note above: the grid's
  *tilemap* is unreachable, but its *palette* is.

**No palette fix ships anyway.** blk3 is a smooth monotonic gradient (luminance
106->175, every step positive); blk4 likewise (180->255). There is no "too dark / too
light" outlier entry to swap — the reported unclean edges are not palette entries. The
known too-dark grid-line defect was tile-data strays fixed by pass 88
(`patches/gfx_plategrid.tsv`, 131 rows, applies cleanly to the base ROM, 0 mismatches).
Any remaining unclean edges are most likely tile-data strays that pass 88's majority-face
heuristic missed; a follow-up with a specific report (which lines, at what position)
should scan the plate sheet, not the palette.