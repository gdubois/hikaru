## Pass 31-32 (2026-11-24): link-cable dialog message cracked and shipped
- The link-menu dialog's system message (three kana lines at (32,40)-(208,104), route
  `multiplayer.txt` f7970) is one HG type-04 `bpp=4` record: 74 64-byte blocks at
  **0x3C2FC4**, payload 0x3C2FD4, DMA'd verbatim to VRAM. Its first 32-byte tile is the
  container header (filling it moves 27185 px), so the first real tile is 0x3C2FF4;
  `tools/hg04.py` now accepts `bpp=4` records (`bpp=8` was assumed before), and
  `tools/hg04_png.py` renders them with the measured codec instead of planar noise.
- **Codec measured** (`tools/atlas_codec.py` + `tests/test_atlas_codec.py`): chunky 4bpp,
  low nibble = left pixel, row order = byte order, index 0 transparent. Probes: a 0x0F
  window lights even columns only (765 vs 462 lum), `enc(row0=15)` lights only y=0 of its
  cell, and zeroing a text tile reproduces the dialog frame there to within 40/255.
- **Cell map generated** (`tools/tilecells.py` -> `patches/gfx_link_cells.txt`): fill one
  window per cold boot with opaque index 15 and list the 8x8 cells it moved - 151 refs, 2
  tiles feeding 2 cells. `sentinel.py` cannot map this box: several palette indices render
  its greys, so sentinel credit is ambiguous and the map has holes.
- Shipped copy (`tools/gfx_link.py`, `patches/gfx_link_dialog.tsv`, build pass 32): three
  5x7 caps lines at y56/72/88, centred in the 176 px box. Ink = the whitest JP index at the
  cell, outline = the bluest, everything else index 0. Every variant that paints a plate
  colour leaves blotches, because the JP kana are anti-aliased (`work/gfx/p31/painted*.png`
  chain). Verified on-screen at f7970: `work/gfx/p31/ship2.png`.
- `tools/gfx_diff2tsv.py`: painted ROM -> gfx stage TSV. The documented pipeline
  (`gfx_unstage` -> `gfx_link` -> `gfx_diff2tsv`, see docs/re/graphics.md) reproduces the
  committed stage byte for byte; painting against the built ROM instead gives
  English-on-English rows (298 rows/741 B) and fails the drift assert.
- Tests added: `test_atlas_codec.py` (round trip, cell-row addressing, screen probe),
  `test_gfx_link.py` (row/tile alignment inside the record, the map is generated exactly by
  `tilecells.mapcells`, invariants over the swept run, the copy stays in the box and leaves
  the atlas outside the map alone, and undo-stage + repaint reproduces the shipped ROM).
- `check.py`: 72 passed, 1 skipped; `emu.py --smoke` on the built ROM: ok.
- Next: `gfx.linkname.plate` (kana name plate - codec unresolved, see
  docs/re/multiplayer.md §Repaintability), the rank-up banner (unrouted, issue #1), and
  the unreached `gfx.match.sizes` / `gfx.match.komi` labels.

