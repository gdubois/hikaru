## Pass 33 (2026-11-24): archive title contrast — RE tools calibrated, the wall is withdrawn
- `gfx.archive.records` (対局記録 -> RECORDS at 0x4FED74 + 0x4FEC74) ships legible but washed:
  light ink on a light plate. Eleven probe ROMs (`work/gfx/p33/`) tried to darken it; none
  gave dark ink (evidence in `docs/re/graphics.md` §Archive title contrast: OPEN):
  - the runs *are* the displayed art (flat fill blanks the left two kanji; the tiles appear
    verbatim in the f9500 OBJ VRAM at 0x10500/0x10400);
  - filling every tile with each of the 16 indices paints the plate colour in all 16 shots;
  - index 0 is the JP white keyline — transparent over a light backdrop, not black.
- **Two pass-33 readings withdrawn.** "No BG layer draws this screen (the map area is all
  tile 0)" was an artifact: `core.memory.vram` is 0x18000 bytes, so the documented
  `--dump vram:0:98304` never contained the BG screen maps; with `bgmap.py` fixed (its char-base
  and colour-depth bits were wrong too: CBB = BGCNT bits 2-3, 256-colour = bit 5), the BG0/BG1/
  BG3 maps at f9500 hold 53/32/59 distinct tiles while every layer-enable bit reads clear. And
  "the OBJ colour path is the only lever" went with the blank-map claim. Live model to test first:
  the JP kanji are *holes* — a light OBJ plate with the dark BG showing through transparent
  texels — so the repaint has to cut holes, not lay ink.
- **Register access is live; the bad bit maths was mine.** `core.memory.io.u16` is a live
  byte-indexed register file: writing 0x0000 at offset 0 blacks the frame, 0x0080 forces the
  display off (mGBA renders white), writing back what was read reproduces it, `io[0x130]` =
  KEYINPUT. Calibrated DISPCNT bits: 0-3 BG0-3 enable, 4 BG2 16bpp, 5 OBJ 1D, 6 BG3 16bpp,
  7 force-blank, 8-10 WIN0/WIN1/OBJWIN, 11 OBJ. Fixed `bgmap.py` (three DISPCNT bits; BGCNT
  map base `& 3` not `& 0xF`) and `ppu_regs.py` (dead `alt` column, BG2-16bpp bit);
  `mgba_run.py` gained `--dump vramfull` (the whole 0x20000, BG maps included).
- New `tools/regscan.py`: write 0 to one display register at a frame, print the box of pixels
  that moves — measures which register owns which art. Still needed: snapshots can't attribute
  art on this screen (DISPCNT reads 0x1140 through `io.u16[0]` but 0x1540 through
  `memory.u16[0x04000000]`, neither with an enable bit set while BG and OBJ data are live).
- `check.py`: 72 passed, 1 skipped (no new test: the register facts are pinned in
  `tools/ppu_regs.py`'s docstring; `regscan.py`'s own run is its check).
- Next: `regscan.py` at f9500 (`--route tools/routes/crt_record.txt --frame 9500`) to name the
  layer that paints the plate; then `objmap.py` over a `vramfull` + `oam` dump to read the
  label objects' attribute words (16bpp bit 10, bank bits 12-14); then the hole-model repaint.
  Unchanged otherwise: `gfx.linkname.plate` (codec unresolved), the rank-up banner
  (unrouted, issue #1), unreached `gfx.match.sizes` / `gfx.match.komi` labels.


