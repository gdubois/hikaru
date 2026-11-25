## Pass 42 (2026-11-24): ring pad titles and pad entries painted

- Every pad word sourced in pass 40 is now English, painted with the existing stage machinery
  (`tools/gfx_matchlabels.py` +21 rows -> `patches/gfx_matchlabels.tsv`, 43 rows). Titles: 盤面 ->
  `BOARD`, 手番 -> `COLOR`, コミ -> `KOMI`, 演出/表示/切替 -> `EFFECTS` (+ two blanked siblings),
  自動/設定 -> `AUTO SETUP`, 対局/設定 -> `GAME SETUP`; the unused 選択 / 設定 sibling cells are
  painted blank because JP ink there would read as garbage next to an English word. Pad entries:
  九/十三/十九 -> `9`/`13`/`19` (same digits as the shipped value plates), 黒番/白番/ニギリ/無 ->
  `BLACK`/`WHITE`/`NIGIRI`/`NONE`. Titles draw in bank-2 nibbles 15/8, entries in bank-1 7/1.
- Proof, all on the built ROM (`sha1 5a5e6ae701e7745598163b2bf1ae8ca338ecc9b8`): `objmap.py
  --runs --rom-pool 0:0` resolves the *new* bytes as each OBJ's contiguous DMA source
  (`work/gfx/p42/{en-pads,en-titles,en-auto,en-auto2,en-hcap}/` - frames f012100 f013960 f012900
  f014800 f018900 f020400 f022200 f016900), `gfx_blocksheet.py --pal --bank` reads every canvas out
  of the ROM bytes as its English word (`work/gfx/p42/painted_cmp.png`), and the screenshot sheet
  (`work/gfx/p42/shots_cmp.png`) shows the ring, each pad, the beginner page and the link-cable
  menu: no regression on the shipped value cells, the handicap pad and the digit stones are untouched.
- Tests pin the new rows: bank-2 ink pair per title row, blank siblings carry no ink, the seven
  entry rows resolve to the pad cells the fill probes proved live, JP ink outside each paint box
  is either untouched or blanked, no two rows overlap. `docs/text-index.tsv`: `gfx.match.padentries`
  and `gfx.match.padtitles` -> `painted`; two open rows added for what is left on this screen -
  `gfx.match.hcaptitle` (handicap pad 手合割設定, 4 canvases; pass 43 pinned the 定 as one 16x16
  canvas 0x4EB854+0x80 with duplicate 0x4EBAFC+0x80) and `gfx.match.begheader` (beginner page big
  対局設定 header, 0x4F0464+0x1C0 / 0x4F0664+0x1A0 - per-tile hits, not one contiguous run).
- Next slice on this screen: the 初心者 pad (big header + 目算 / ヒント / 警告 / ノーマル /
  地合表示 / 待った body cells, all OBJ cells of the same frame - pin them at
  `work/gfx/p42/en-titles/f022200`), then the handicap pad title. Same recipe as this pass:
  fill-probe the live copy, one row per canvas, bank-2 ink.
- Correction after that build (pass 43's probing found it): objmap's OBJ size decode was wrong - attr0
  shape bits and attr1 size bits pick a **pair** - so 九 (0x4EC60C) and 無 (0x4ECE1C) were logged 16x8
  while they are 16x16 cells; those two rows cleared only their top halves and the kanji's lower
  strokes stayed on screen under the English. Both rows now span 0x80 (four tiles, ink box 0,0-15,15),
  which also lets `9` blow up x2 like its `13` / `19` neighbours and `NONE` sit centred in its 16 px
  cell. Read-back with no build involved: `gfx_matchlabels.py rom/… --scratch` writes a JP image with
  only this stage applied, and `gfx_blocksheet.py SCRATCH 0x4EC60C 0x80 --cols 2 --bank 1 --pal
  FRAME_palette.bin` (same for 0x4ECE1C, frame palettes f012100 / f013960) decodes the stage bytes as
  `9` and `NONE` filling their cells - `work/gfx/p42/halfcanvas_cmp.png`; the scratch image's bytes at
  both offsets are exactly the TSV `new` columns. Engine-side, `objmap --runs` reports each whole cell
  as one contiguous 4-tile DMA source at the painted offset (`work/gfx/p42/en-pads2/f12100` /
  `f13960`) - that dump came off `sha1 092cd69aacc85bc1074186aeb5b6ca52de255d8e`, which also carries
  RankupPaint's rank-up rows, so treat the scratch decode as the paint proof; the canvas bytes in that
  build are byte-identical to the stage output.

