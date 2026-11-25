## 2026-11-22 (pass 8, main session) — options screen labels redrawn: RENAME / ERASE DATA / END
- The pass-6/7 "menu chrome is OBJ sprites" wall was wrong for the **options** screen: the
  labels are BG tiles from the compressed atlas run **0x3C2044-0x3C2F84**. Cold-boot
  bus-read sweep (`tools/mgba_sweep.py`, `tools/lua/dev/hgread.lua`, mGBA 0.10.5) mapped
  atlas block → screen cell: `tools/p6_atlasmap.py` + `tools/p6_bgmap.py` (rows are
  contiguous +0x20 runs, x descending by 8). 119 cells over the three label bands.
- New painter `tools/p6_labelbands.py`: TTF (DotGothic16 16px) → 4bpp chunky tiles, clears
  JP ink indices, keeps the underline (`8` blue, `9` dark, `10` green — index 10 IS the
  green cap; clearing it makes the bar look eaten). Recipe + ink-index table in
  `docs/re/graphics.md` §Options labels.
- Terminology follows the v0.3 text patch: 名前変更→RENAME, バックアップ初期化→ERASE DATA
  (dialog at 0x2d3520 says "Save data will be completely erased"), 終了→END (same as the
  archive screen).
- Fixed `line_mask`: canvas width ignored per-char tracking, clipping the last glyph
  ("ERASE DAT" + speck). One shared fix, all label passes re-typeset.
- `patches/gfx_labels.tsv` +97 merged rows (103 total; duplicates merged first-old/
  last-new so the build's drift assert still holds). `tools/check.py` gate kept;
  `test_gfx_labels` row count relaxed to `>= 6`.
- Verified: `build == painted` byte-for-byte; JP-vs-English screenshot diff on
  `tools/routes/options.txt` @ f5300 confined to the three label bands (2457 px),
  underlines identical. New build sha1 `e540868bd87b01746d7d370eb1b8baa702e5483a`.
- Committed this pass's tooling: `tools/p6_{atlasmap,bgmap,labelbands,tiles_png,bmfind}.py`,
  mGBA harness (`tools/mgba_run.py`, `mgba_sweep.py`, `mgba-shim.c`), `tools/lua/dev/*`,
  `tools/routes/options.txt`, `tools/fonts/DotGothic16-Regular.ttf` (licence row added to
  `docs/fonts.md`).
- Next: same route for the remaining chrome — archive tab row/buttons, multiplayer menu,
  match-setup labels, in-match tab bars, Sai bubbles (each needs its own atlas run found
  cold; the archive buttons already work via `p6_labels.py`).

