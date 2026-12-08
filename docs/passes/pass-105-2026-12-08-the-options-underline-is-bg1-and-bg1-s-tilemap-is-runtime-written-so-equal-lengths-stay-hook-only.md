## Pass 105 (2026-12-08): The options underline is BG1, and BG1's tilemap is runtime-written, so equal lengths stay hook-only

## The ask

Pass 104 (`docs/re/options-tilemap.md`) closed negative: the options-screen underline's
tilemap had not been decoded (the prior decode read host-process heap as a tilemap), so it
could not say whether the bar is stage-editable. Its close-out steps 1-4 are this pass's
contract: decode the display path at the options frame, fix the tool, locate the bar layer,
ROM-match it, then either ship a proven equal-length-bar stage or document the named
negative. Two user-visible defects ride on this: the unequal underlines (RENAME / END /
ERASE DATA) and the too-dark/too-light grid-line edges.

## Tool fix: bgmap.py read host heap and masked the map base

`tools/bgmap.py` had two bugs, both fixed and pinned by `tests/test_bgmap.py` (4 passed):

- **VRAM overread**: it read mGBA's VRAM for 0x20000 bytes. mGBA's VRAM is 0x18000
  (`GBA SIZE_VRAM`); the trailing 0x8000 is host-process heap - which is what the pass-104
  decode was decoding as a tilemap. Now clamped: `VRAM_SIZE = 0x18000`.
- **Map-base formula**: it computed `0x18000 + (BGCNT bits 8-9) * 0x800`, which lands past
  VRAM and masks ScreenBase to 2 bits. BGCNT ScreenBase is the 5-bit field at bits 8-12;
  mGBA's software renderer maps it to `vram[ScreenBase << 11]` = `ScreenBase * 0x800`
  (video-software.c). Now `map_base(bgcnt) = (bgcnt >> 8 & 0x1F) * 0x800`. The 2-bit and
  4-bit masks do not reproduce the options screen (BG1 would land at 0x800/0x6800, not the
  observed 0xE800); only the 5-bit field does, and it always lands inside VRAM.

charBase stays BGCNT bits 2-3 (0x0000/0x4000/0x8000/0xC000), per the calibrated map in
`docs/re/graphics.md`.

## Close-out, step by step

1. **DISPCNT decoded.** At f5300 it is **0x1740**, not the 0x1540 the old skewed register
   read reported. Mode 0. Using the calibrated bit map (`docs/re/graphics.md`: 8-11 BG0-BG3
   enable, 12 OBJ, 13 text window): **BG0, BG1, BG2 enabled; BG3 disabled; OBJ enabled; no
   window** (bit 13 clear). Bit 6 is set but is unused on GBA (mGBA keeps it).
2. **Each enabled layer dumped** at its correct map base (fixed tool,
   `work/gfx/p104/bgmap_bg[0-3].out`):

   | Layer | BGCNT  | charBase | mapBase | enabled | map verbatim | band content               |
   |-------|--------|----------|---------|---------|--------------|----------------------------|
   | BG0   | 0x1C01 | 0x0000   | 0xE000  | yes     | no           | all idx-0 (blank)          |
   | BG1   | 0x1D0E | **0xC000** | 0xE800 | yes   | **no**       | bar cells 0x67-0x89, pal 5 |
   | BG2   | 0x1E83 | 0x0000   | 0xF000  | yes     | no           | sequential 0x190-0x1DD     |
   | BG3   | 0x1F80 | 0x0000   | 0xF800  | no      | no           | disabled                   |

3. **The bar layer is BG1** - the only layer whose charBase (0xC000) covers the bar sheet
   (VRAM 0xCCE0-0xD140, tile idx 103-137, DMA'd from the record at `0x083C2044`). A raw
   scan of BG1's map region (`vram5300.bin` 0xE800-0xEFFF) finds **36 cells with tile idx
   103-137 in palette 5**, in runs at rows 3-6 and 13 - including the three offsets pass
   104 named (0E8CE / 0E916 / 0E990). BG0/BG2 sit at charBase 0x0000, so the bar-range
   values the raw scan also saw at 0F08E/0F0C0 are BG2 map cells indexing tile data at
   0x0000+, never the bar sheet: they cannot be the visible underlines.
4. **ROM-match: not verbatim.** BG1's 0x800-byte tilemap (VRAM 0xE800) is not a verbatim
   ROM blob (`map blob 0E800 verbatim in ROM: no`); all four layers' maps fail the same
   check against the base JP ROM. The game assembles its BG tilemaps at runtime.

## Verdict: runtime-written (BG1) - not stage-editable

The bar's *length* is set by BG1's runtime-written tilemap cells. A stage TSV patches ROM
bytes; no ROM byte range reproduces BG1's map, so no stage can extend a bar. The bar
tiles' *pixel data* is still stage-editable by painting the record (passes 86/97), but that
changes the bar's pattern, not its span. **Equal-length underlines remain hook-only** (pass
102's trampoline at `0x087FC790`), now with the layer named.

**No `patches/gfx_options_tilemap.tsv`, no equal-bar scratch shot.** The grid-line edge
defect is not on a layer this decode can stage: bgmap reports "verbatim in ROM: no" for
every BG layer's tilemap at the options frame (BG0-BG3), so the grid, on whichever layer
it sits, is runtime-written and unreachable from a stage TSV. The task's conditional is
unmet and it is left as-is. Per Main's ship gate (2026-12-08), a guessed display-path hook
or an unproven stage ships nothing.

## Notes

- `docs/re/options-tilemap.md` now carries the located layer (BG1) and this verdict.
- No build.py change, no stage TSV, no coordinator rebuild needed (no new ROM bytes); the
  commit is tool + test + docs only, so no commit-point ping was required.
- Nothing outside `tools/bgmap.py`, `tests/test_bgmap.py`, `docs/` was touched; the probes
  live in the gitignored `work/gfx/p104/`.