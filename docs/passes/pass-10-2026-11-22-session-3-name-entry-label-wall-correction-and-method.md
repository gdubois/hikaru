## Pass 10 (2026-11-22, session 3): name-entry label wall — correction and method
- **Correction to pass 9:** "Hg03 cracked the name-entry label atlas" was overstated.
  `work/qa/codec/labelmap.tsv` maps BG2 map cells (rows 5-7, 10-12) to ROM offsets, but
  rendering those pairs (8bpp, or 4bpp at 16 px cells, any palette base from
  `pal6300.bin`) gives structured strokes in wrong colours, and the hardware-correct BG2
  render (`work/qa/codec/bgview.py`: DISPCNT 0x1740 bit 6, BG2 8bpp chars@0x4000,
  map@0xF000, 378 tiles) is garbled at f6300 while the composed shot at f6300 is clean.
  The cell pairing is therefore not a usable paint target. This matches Hg03's own
  §"What this does NOT unlock" (mutating the f6300 ramps changed 0 screenshot px).
- Rank-up banner re-proved unreachable: `tools/p9_bannerfind.py` writes two scratch ROMs
  whose banner blocks are re-encoded planar and 8bpp (same offsets) and runs 24 routes x
  6000 frames with `--find` on the first banner tile. **Zero load events for both
  signatures** -> the negative no longer depends on a codec guess. Still needs issue #1.
- New tools: `tools/p9_vramcodec.py VRAM ROM OFF:LEN...` (which byte-form of a ROM block
  reaches VRAM; label tiles match **verbatim**, no conversion) and
  `tools/p9_mutate.py --rom --route --frame --loud OFF:LEN...` (mutation attribution:
  fill a range, diff the shot, print the changed pixel box — ties ROM ranges to visible
  boxes with no codec assumption). 0x400-granularity pass over the label region on the
  built ROM, f6300:
  `3E4900 box x2-238 y40-114 | 3E4D00 x0-238 y48-119 | 3E5100 x0-238 y56-127 |
   3E5500 x0-238 y64-103 | 3E5900 x0-238 y72-103 | 3E5D00 x0-238 y80-95 |
   3E6100 x112-206 y88-95 | 3E6500 no change | 351874 (blank tile) no change`.
  The window never settles (f6300->f12000 keeps changing 1.4-2.4k px/frame: the kana
  wheel/cursor animate), so attribution must always compare base vs mutation at the same
  frame. Per-tile pass over `0x3E4900-0x3E6280` in progress -> `work/qa/mutate/tiles.txt`.
- Name-entry screen in the **shipping build is fully Japanese**: cyan instruction
  sentence, the four mode buttons (平仮名/片仮名/英数字/決定) and the name box are tile
  art, not v0.3 text (`docs/re/hikago/hikago.xml` contains none of those strings).
  `patches/gfx_labels.tsv` has **no** rows in `0x3E4900-0x3E6300`.

