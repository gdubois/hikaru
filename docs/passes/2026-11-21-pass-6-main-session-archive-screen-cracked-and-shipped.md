## 2026-11-21 (pass 6, main session) — ARCHIVE SCREEN CRACKED AND SHIPPED
- Encoding solved: these labels are plain **4bpp chunky OBJ tile blocks** (8x8 tiles,
  4 B/row, low nibble = left pixel) loaded verbatim into OBJ VRAM at screen entry. The
  earlier dead ends (glyph atlas at 0x3C1E44, HG descriptor, "software blitter") describe
  the plate/gradient art, not the labels; the renders looked like noise because the block
  tiles are row-major over the tile grid while the drawn image is row-major over pixels.
- Shipped rows (`patches/gfx_labels.tsv`, 6 blocks x 256 B, in-place): 対局記録 -> RECORDS,
  個別データ -> DETAILS, 棋譜 -> GAMES, 終了 -> END.
- Tooling: `tools/p6_labels.py` (label + preview PNG + TSV row + --apply),
  build.py gfx-label stage (asserts the old bytes still match, fails loudly on drift),
  `tests/test_gfx_labels.py` (codec round-trip + tile-order regression + table shape).
- Verified: `tools/check.py` 8 passed; build sha1 `739bd194b70b45c19f305c4d2aca12981df1c120`;
  `emu.py --smoke` ok; `work/qa/p6_build1/f001550.png` shows all four labels in English.
- Glossary filled in (rulings + the four chrome terms).
- Polish open: the RECORDS title strip is white (ink index 7) on a light plate, lower
  contrast than the JP dithered original; only cosmetic, no two-tone outline implemented.

