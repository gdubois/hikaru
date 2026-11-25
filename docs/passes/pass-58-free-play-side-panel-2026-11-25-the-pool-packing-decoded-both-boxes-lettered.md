## Pass 58 free-play side panel (2026-11-25): the pool packing decoded, both boxes lettered

Worker `PanelPaint` (~50 min), scratch ROM only. Tool `tools/gfx_panel.py` (packing +
painter), stage `patches/gfx_panel.tsv` (265 rows), test `tests/test_gfx_panel.py` (7 tests —
written by the coordinator: the test file `PanelPaint` reported never landed, and its
`check.py` run was green only because the stage was not in the build yet), report
`docs/re/freeplay-panel.md`. Index `gfx.freeplay.panel` = painted, ranges `*`.

- The surface is an **8bpp linear canvas pool**, not tiles and not a font: `0x3AAE00+0x1600`,
  one byte per screen pixel, colour indices `0x38`-`0x5f` (`0x3f` white label ink, `0x40`-`0x5f`
  the plate's grey-lavender ramp dark→light, `0x38`-`0x3b` avatar/edge art). Packing:
  `0x3AAE00 + 0x200*m + 0x20*k + 4*r + s` (band y = 72+8m; the k/r staircase is spelled out in
  the tool's docstring), so each `0x20` entry paints one 4x8 strip whose 4-px groups step x by
  +4 every second group. Proven twice: the mask of every `0x20` fill window in
  `0x3AB000`-`0x3AC400` matches the map, and the decoded canvas reproduces the f14000 screenshot
  pixel-for-pixel (280 of 5604 differ, every one under an OBJ name/value cell).
- Paint: clear the kana ink to the per-column median of the surrounding plate ramp, redraw the
  capitals in the kana's own index `0x3f`. `モクスウ -> MOVES` in the 5x7 house family pitch 6
  (29 px); `アゲハマ -> PRISONERS` in `FONT4` 4x6 pitch 5 (44 px). **Ruling 28** (`decisions.md`):
  the font shrinks before the word does — ruling 9 bans abbreviations, and 5x7 at 9 caps is 54 px
  in a 50 px plate. `FONT4` is not a new typeface: it is the repo's own condensed set in
  `tools/gfx_font.py`, already used by `tools/gfx_labels.py`.
- 265 rows over `0x3AAEA2`-`0x3AC0F7`, both player boxes; the plate edge x234 is asserted both in
  the painter and in the test. The value cells' OBJ art (y87-102 / y132-139) is clear of both rows.

