## Pass 15 (2026-11-22): SELECT-bar word and 対局 column — RE, not yet painted
- New tool `tools/p14_layermap.py`: cold-boot with one BG left enabled, match each 8 px
  shot cell of a band against every 4bpp tile in VRAM (any of 16 palettes, any flip,
  <=10 bad px through the live palette) and grep the ROM for that tile's raw bytes.
  `--band x,y,w,h --keep <bg>`; replaces the throwaway scripts in `tmp/`.
- The blue-bar word (パス, box x104-135 y62-77) and Sai's bubble are assembled at runtime
  from a **kana glyph atlas** and drawn as OBJ: four 8x8 tiles per 16x16 glyph at unrelated
  ROM offsets (`work/gfx/bar_probe.txt`, table in `docs/re/graphics.md`), with the same
  glyph art reused by the bubble (パ's TL tile appears at VRAM `0x10488` *and* `0x106A8`).
  No -4 skew here, unlike the tab blocks. So there is nothing to repaint per word and no
  per-word block to sweep for — the English fix is finding those runtime strings
  (`パスします`/`1回` = zero SJIS hits) plus the glyph index, which also fixes the bubble.
  Nearest structural lead: `HG\x05\0` record boundaries bracket the atlas
  (`0x4F593C` -> `0x4F5C7C` = strip plate + six tab blocks).
- Top-right 対局 column (x196-235, y4-31): unfound. Nothing in `0x4EE000-0x4F5900` or
  `0x4F6100-0x4F7B00` maps there, `p13_oam --box` finds no OBJ, `p14_layermap` only
  map-region coincidences. `0x4E1980-0x4E1AA0` (`work/gfx/taiku2.txt`) is the **sword
  cursor** on a rotated/scaled BG0 (5 px advance per 8 px tile), not the label.
- Verified current build: freeplay frame 13800 JP-vs-English diff is confined to the six
  tab cells; smoke ok.

