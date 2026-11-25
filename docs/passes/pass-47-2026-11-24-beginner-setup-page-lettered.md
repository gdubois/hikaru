## Pass 47 (2026-11-24): beginner setup page lettered
- Tool/stage: `tools/gfx_begpage.py` -> `patches/gfx_begpage.tsv` (13 rows), self-contained like
  `gfx_matchlabels.py`: `RECORDS` table of canvas + word + set/scale, `block_get`/`block_put` ink
  transfer, `--tsv` regenerates the stage from the JP ROM, `--scratch ROM` paints a copy of the JP ROM
  (never touches `build/`), `--boxes` prints each JP ink box. Wired into `build.py`'s stage list and
  `tools/audit.py` `GFX_STAGES`; `tools/README.md` line added.
- Words (decisions.md 19-24): header `BEGINNER` across 初+心者 + `SETUP` in its cell (glossary's own
  初心者設定 ruling, no abbreviation); `COUNT` (目算, v0.3 prose "counting"); `HINT` + `NONE`;
  `WARNING` in the 3 px set (41 px at 5x7 does not fit 32); `NORMAL` scale 2 across ノ+ーマル;
  `TERRITORY` across 地合+表示 (v0.3's `Evaluated` is the record header, not this switch);
  `UNDO` scale 2 across 待+った (glossary); green breadcrumb `GAME` + `SETUP` (index row 63's
  "GAME SETUP" note, matches the shipped `gfx.namebuttons` breadcrumb); `YES`/`NONE` for 有/無. The
  JP's Latin `ON`/`OFF` canvases (six of them) are left exactly as drawn - they are already English.
- The two 32x64 stacked-kana columns (ヒント, 警告) are lettered **horizontally in the row of their
  value cell**, so the pairs read `HINT NONE` / `WARNING OFF`; stacking the caps fits vertically but
  splits label from value. Whole-cell clears only (pass 42's half-cell bug), body index 7 + 1 px edge
  at index 1, no palette entry invented.
- Twins: 有 written at `0x4EFBFC+0x80` **and** its byte-identical copy `0x7F18C8+0x80` in the padstone
  table; `tools/objfind.py --dupes` on the scratch now brackets that copy as painted by
  `gfx_begpage.tsv` and prints `none` for the other twelve canvases. No gfx stage range overlaps
  another (503 ranges checked, 0 collisions), including the twin.
- Verification, build-free: `python3 -X utf8 tools/gfx_begpage.py "rom/Hikaru no Go (Japan).gba"
  --scratch work/gfx/p47/scratch.gba` -> sha1 `cf01c784dd0161dceb1b1dc88e1abab331116d5c` (regenerated
  byte-identical). Canvas read-back out of the scratch with `tools/gfx_blocksheet.py OFF LEN --cols N
  --pal work/gfx/p47/f013400_palette.bin --bank 2` -> `work/gfx/p47/en_sheet{A,B,C,D}.png`: every word
  right, every cell whole, neighbouring art (metal panel, ring, cursor, padstones) intact.
  On screen: `tools/mgba_run.py work/gfx/p47/scratch.gba --route tools/routes/beg_page.txt
  --frames 13400 --shot 13000,13400` - page settled by f13000, held through f13400 (route input stops
  at f13380, so the page never left). `tools/objmap.py ... --rom-pool 0:0 --runs` at f013400 resolves
  every OBJ on the page to a painted run (obj#18-20 header, 16 COUNT, 14/13 HINT/NONE, 6 WARNING,
  3/4 NORMAL, 0/1 TERRITORY, 8/9 UNDO, 7 YES at both offsets, 10/11 green SETUP/GAME), and
  `work/gfx/p47/compare_f013400.png` is the JP-vs-EN pair. Frames proved: **f013000 and f013400**.
  Probe route kept: `tools/routes/beg_values.txt` (opens the page then hunts the value-cycling keys,
  which is how the HINT page's 三択 field `0x4F10AC` was pinned for the mapping pass).
- Index: the 10 `gfx.match.beg*` rows + both `begheader` ranges are `painted`;
  `tools/textindex.py --check` clean, `docs/text-index.md` regenerated. Tests
  `tests/test_gfx_begpage.py` (row shape/order, `old` == JP ROM, painter reproduces the shipped
  `new`, ink-only nibbles {0,1,7} in every painted cell).
- Not run: `build.py`, `tools/qa_shots.py`, `tools/audit.py` (they need the settled build; my stage is
  in both lists). Still Japanese on the page: the cyan ring-centre 対局設定 canvas
  (`0x4EC3EC`/`0x4F0864`/`0x4F0964`, `gfx.match.padtitles`) - not this page's own label.

