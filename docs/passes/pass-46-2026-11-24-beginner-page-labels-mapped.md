## Pass 46 (2026-11-24): beginner-page labels mapped

- Mapping only (no stage, no painter, no build - the paint slice's input). New cold route on the **JP
  base ROM**, `tools/routes/beg_page.txt`: ring cursor to `F(118,132)` = BEGINNER, `a`, hold the page
  open; settled by f~13000. Frame dumps `work/gfx/p46/jp/` (f011900..f013400 + `topoff_{jp,jt}.png`).
- 19 label canvases pinned, table in `docs/re/graphics.md` §Beginner setup page labels: header 初心者
  設定 (`0x4F29EC` 初 32x32 + `0x4F28EC` 心者 + `0x4F27EC` 設定), 目算 `0x4F1E8C`, ヒント `0x4F0C2C`
  + 無 `0x4F122C`, 警告 `0x4EF3A4`, ノ `0x4EDFD4` + ーマル `0x4EDBD4`, 地合 `0x4ED17C` + 表示
  `0x4ED07C`, 待 `0x4EFD7C` + った `0x4EFC7C`, 有 `0x4EFBFC`, and the green 対局設定 breadcrumb
  `0x4F0344+0x500` (設定 `0x4F0344+0x100` + 対局 `0x4F0444+0x400`). `gfx.match.begheader`'s old
  ranges `0x4F0464+0x1C0` / `0x4F0664+0x1A0` were per-tile hits *inside* that one run - corrected.
- Already Latin, status `kept-jp`, nothing to letter: ON `0x4F26EC`, big OFF `0x4F1F8C+0x400`, small
  OFF `0x4EF7A4` (they still ship as JP bytes, which is fine - the p42 shot only looks Japanese for
  the kanji rows).
- Shared art the paint slice has to write everywhere: small OFF has **5 byte-identical copies**
  (`0x4EF7A4`, `0x4EAEBC`, `0x4EB2EC`, `0x4F2BEC`, `0x7F0F68`) live in 3 screen boxes - 警告 row
  (176,100), 目算 row (70,4) and the AUTO SETUP ring value (121,55); ON has a twin at `0x4EAFEC`,
  next to the already-painted AUTO SETUP canvas `0x4EB0EC`; 有 has a copy at `0x7F18C8` inside the
  padstone table. Nothing here overlaps a stage write, so no painted canvas is being stepped on.
- Not beginner art: the cyan ring-centre 対局設定 (`0x4EC3EC` / `0x4F0864` / `0x4F0964`) is a separate
  canvas and already painted by `gfx.match.padtitles`; two OBJs on the settled frame paint nothing
  (obj#2 (208,34) 32x32, obj#12 (59,99) 16x16 - blank tiles, no ROM match), so nothing is unpinned.
- Tools: `tools/objfind.py` - canvas ranges x many frame dumps -> which frames paint each canvas and
  where (objmap answers one frame; objfind did 92 dumps in ~2 s), `--dupes` prints every byte-identical
  copy of a canvas and which stage already covers it. `tools/README.md` line added.
- Docs: `docs/re/graphics.md` §Beginner setup page labels (pass 46); `docs/text-index.tsv` 12 new
  `gfx.match.beg*` rows + fixed `begheader`, `--check` clean, `docs/text-index.md` regenerated; decode
  sheets kept in `work/gfx/p46/`.
- Gap left on purpose: pass 45 (ink colour -> OBJ palette index) is the other worker's section.
- Next: the paint slice letters the 10 `open` beginner rows (header, 目算, ヒント, 無, 警告, ノーマル,
  地合表示, 待った, 有, green breadcrumb); wording is its call, and it must honour the twins above.


