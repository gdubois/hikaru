## Pass 30 (2026-11-23): plate label shipped, shared tools pinned by tests
- In-match top-right plate: the 対局 word is 16 OBJ blocks of 4bpp art (strip x176-239,
  y0-15 at that layer, 1024 plate bytes, 842 of them on screen). Located by a
  colour-tag sweep, not by window zeroing: `tools/gfx_platemap.py` re-runs
  `tools/mgba_sweep.py --step 0x20` over the block range with each candidate byte set
  painted a far-apart colour, then tags every screen pixel with the byte that produced it
  -> `tools/plate_map.tsv` (byte, byte-index, x, y). Painter `tools/gfx_plate.py` reads that
  map and writes English into those exact bytes; shipped as `patches/gfx_plate.tsv`
  (build.py stage), index rows updated in `docs/text-index.tsv`.
- Shipped repaint: 対局 -> GAME, 5x7 capitals 1x at (196,3) (23 px wide, 72 ink px).
  Bigger does not fit: the JP word is 16 px wide in a 36 px box, and 2x (43 px) runs past
  the panel/bevel; the letters keep JP's white-on-light look (index 5 ink, JP's own value).
  Four ink pixels (211,4) (212,4) (212,7) (217,3) stay panel-coloured - their plate bytes
  rendered a colour shared with another block, so the sweep could not separate them. Pinned
  as `KNOWN_UNPAINTED` in `tests/test_gfx_plate.py`: fixing it (finer tag set) or making it
  worse fails the test instead of shipping quietly.
- `tools/gfx_unstage.py`: turns a shipped stage back off against a ROM that does not carry
  that stage, regenerating the `old` column from the pre-stage ROM (the plate rows' `old`
  bytes come from the JP dump, since earlier stages already moved them). Exact, idempotent,
  leaves every other stage's bytes alone (`tests/test_gfx_unstage.py`).
- `tools/gfxpatch.py`: dead `selftest` branch removed, `main()` guard so the module is
  importable, arg-count handling restored. `build.py` applies the plate stage.
- `tools/gbagfx.py`: `lz77_decode` now stops at the header's declared length. Real blocks in
  this ROM have a back-reference run that crosses the end (block at 0x165B95 declares 1396
  bytes and the last run overruns it), so the walker used to hand back more bytes than the
  block - wrong window sizes in every probe that walks LZ. Verified: all 1396 blocks in the
  JP ROM now decode to exactly their header length, and the built ROM is byte-identical
  (sha1 2aec3a69... unchanged).
- Removed gbagfx's `objwin`/`objmap` subcommands and `oam_objs` (unused by any other tool,
  and their attr shifts disagreed with `tools/objmap.py` - bank/bpp/size). One OBJ decode
  path is enough, and `docs/re/multiplayer.md` already records that its size bits are
  unreliable for non-square entries: sizes come from sweeps, not attr bits.
- New tests pin the shared plumbing every graphics stage depends on:
  `tests/test_gbagfx.py` (tile bit order for gba/chunky/gba8 + round trips; LZ77 back-refs
  clamped at the declared length; every LZ block in the ROM decodes to its header length),
  `tests/test_gfx_font.py` (glyph tables in shape, no two characters collapse, the hand-drawn
  small caps actually used), `tests/test_gfxpatch.py` (row parsing, old/new length rule,
  every `patches/gfx_*.tsv` is in build.py's list, every shipped row matches the built ROM
  on one side or the other), `tests/test_gfx_platemap.py` (committed map is a clean
  byte->pixel map, colour tags far enough apart to separate), `tests/test_gfx_plate.py`
  extended (word ink lands on mapped bytes, stage stays inside the strip).
- `python3 -X utf8 tools/check.py`: 62 passed, 1 skipped. Build unchanged;
  `emu.py --smoke` on the rebuilt ROM: ok.

