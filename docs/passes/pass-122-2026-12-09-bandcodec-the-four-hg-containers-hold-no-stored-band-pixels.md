## Pass 122 (2026-12-09): BandCodec - the four HG containers hold no stored band pixels

Follow-up to pass 121's lead: the lesson-band event record at `0x2D5150` (opcode
`00 00 00 F0`) names one container of each type. `tools/hgcontainer.py` parses all four
with the framing measured here; every hypothesis died on measured structure:

1. **type-02 is geometry, not pixels.** All 256 records of the `0x448CB4-0x44AD14` cluster
   satisfy `size == 16 + 8*A`; entries are small-integer pairs (second u16 `& 0x3FF` == B in
   every record checked). The target `0x4492CC` is A=1. No 4bpp/8bpp/RLE payload exists.
2. **type-06 is metrics only.** The target `0x5364BC` yields (0,0),(0,11),(1,10),(2,11),(3,10) -
   the 10-11 px widths measured on screen - and nothing else.
3. **type-05 is not a glyph canvas.** Target `0x48CD94`: 8 runs of 0x1000, payload mostly zero
   with sparse 0xE8-0xFD bytes; rendered at every tried width it is tick/stripe noise (a dithered
   plate texture). No LZ (`gbagfx.lz77_blocks` empty over `0x48CD94-0x495000`).
4. **type-03 is the ramp.** The band ink (57,65,74) is palette index 5 read as **BGR555**
   (0x1D09); the earlier "index 1 = ink" note was a channel-order slip.

Conclusion: the ルール band has no stored bitmap in any form - the engine rasterises it at
runtime from geometry + metrics. Remaining levers (unchanged from pass 121): playtest savestate,
story-unlock poke, or a causal hook on the F0 loader. New test `tests/test_hgcontainer.py` pins
the type-06/03 grammar and the magic check on synthetic containers.

Entry: `docs/passes/pass-122-2026-12-09-bandcodec-the-four-hg-containers-hold-no-stored-band-pixels.md`.