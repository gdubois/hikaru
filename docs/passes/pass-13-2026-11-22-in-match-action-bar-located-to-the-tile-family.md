## Pass 13 (2026-11-22): in-match action bar located to the tile family
- New route `tools/routes/freeplay.txt` (title -> A@900 -> A@3000 -> Down@5000 -> A@6000)
  reaches the **in-match free-play screen**; EWRAM `0x02007D50` = 11 there. Shot at
  `work/gfx/p13shot/f013800.png`. Frame 13800: `DISPCNT 0x1F40` (OBJ on, 2D mapping),
  BG0 map@VRAM 0x0000 (160x160), BG1 @0x1800, BG2 @0x3800 (0x1FD/0x200 cells blank),
  BG3 map@0x10000 32x32.
- **The six tab buttons are tile art, chunky 4bpp, 2x2 tiles (16x16 px) per character,
  pitch 0x80, ROM `0x4F5980-0x4F5C60`** (verified two ways: `+0x20` fill sweep
  `work/gfx/bar_sweep.txt` and per-tile ROM matching of the live OBJ/VRAM tiles in
  `tools/p13_objs.py`). Indices used: 0-7 plus 15 -> chunky, not planar (planar decode
  of the same bytes uses all 16 and is noise).
  | kanji | screen box | tiles |
  |---|---|---|
  | パス | (34,26)-(49,42) | 0x4F5C00 0x4F5C20 0x4F5C40 0x4F5C60 |
  | 終局 | (63,26)-(79,42) | 0x4F5B80 0x4F5BA0 0x4F5BC0 0x4F5BE0 |
  | 投了 | (93,26)-(109,42) | 0x4F5B00 0x4F5B20 0x4F5B40 0x4F5B60 |
  | 中断 | (133,26)-(147,42) | 0x4F5A80 0x4F5AA0 0x4F5AC0 0x4F5AE0 |
  | 待った | (162,26)-(178,42) | 0x4F5A00 0x4F5A20 0x4F5A40 0x4F5A60 |
  | 初手 | (192,26)-(208,42) | 0x4F5980 0x4F59A0 0x4F59C0 0x4F59E0 |
  Plate furniture: 0x4F5940 (fills the whole band, bbox (33,26)-(208,42), 1269 px) and
  0x4F5C80 (1973 px, bbox down to y=77). Shared right/bottom tiles (0x4F59E0, 0x4F5A60,
  0x4F5AE0, 0x4F5B60) have wide bboxes -> they carry plate shading too, repaint with care.
- The sword over the bar is **OBJ entry 13: 32x32 at (40,2), OBJ tile 0x280, palette bank
  12**; its 16 tiles are gathered from scattered ROM (0x4E19CC-, 0x7EF0A0-, 0x4E1044-).
  OBJ entries 14-19 are 8x8 at y=26, x = 33/63/93/132/162/192, OBJ tiles 0x10..0x24
  (stride 4) -> the same `0x4F59xx` family. OAM parse: y=attr0&0xFF, x=attr1&0xFF,
  tile=attr1>>8, size=attr1>>14 (my first pass used the wrong nibbles and found nothing).
- **Type-02 record fields corrected**: word order is `OBJ tile index, tile count,
  source selector, flag` — e.g. `0x449A94: idx 0x10 cnt 0x50` and
  `0x4499D4: idx 0x280 cnt 0x10` match the live OAM tile indices exactly. The records
  table `0x449900-0x44A600` is still **not** this screen's paint (fine `+0x40` sweep:
  zero changed pixels in the bar rows).
- `0x5E9EC0-0x5EC180` verbatim copy is **tilemap data, not glyphs**: only
  `0x5E9EC0-0x5EA0BF` is 4bpp tile art (plate furniture); from `0x5EA0C0` the copied VRAM
  span is the BG screen map (u16 entries). The four `work/gfx/mpool_*.png` sheets contain
  no glyph ink at all (0/480 tiles). Dead end closed.
- Zero-window sweeps: `0x448CB4-0x45C000` @0x800 = no change on this screen; only
  `0x3E4800-0x3F7800` and `0x5E4000-0x5ECC00` (map data) react. So the bar's ROM source
  is outside the type-02/04/05 record region: it is read directly at `0x4F5xxx`.
- Right-edge vertical strip at (224,16)-(232,64) = 0x385440 + 0x180-pitch triplets
  (0x385580/5A0/5C0, ... 0x385D00/D20/D40) — not text (paper strip).
- Vertical 対局 label at top-right (184,4) is still Japanese; pass 4 put it at
  BG1 ROM `0x4F0934` (unverified this session).
- Blue action-bar word (128,62)-(134,69): tiles 0x4F5DC0, 0x4F5DE0 (partial ink).
- New tools (promoted): `tools/p13_objs.py` (OBJ montage from dumped VRAM/OAM/PAL with
  2D OBJ addressing + per-tile ROM source match), `tools/glyphhunt.py` (bright-pixel
  component boxes + tile grid for a screen region).

