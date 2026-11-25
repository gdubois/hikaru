## Pass 43 (2026-11-24): komi/handicap value canvases mapped

- Every value the two numeric pads offer now has a pinned canvas, proven cold on the JP base ROM
  (`rom/Hikaru no Go (Japan).gba`, never the build). New routes `tools/routes/match_komimap.txt`
  (komi 5,4,3,6,7,無,-3,-6,-7 + the pad-open frame) and `tools/routes/match_hcapmap.txt` (handicap
  無,9,8,5,6,7,4,3,2 in cursor order + pad-open + title frame). Pass 39's blocker died here: the ring
  *node* cycles its own value under left/right, so no pad-ladder walk is needed. Per frame
  `tools/mgba_run.py --dump vramfull oam palette`, then `tools/objmap.py --runs` for the contiguous DMA
  source and `tools/gfx_blocksheet.py --pal FRAME_palette.bin --bank {2,1}` to read each canvas out as
  the digit it stands for (`work/gfx/p43/plates/{komiplates,hcapplates,stones}.png`),
  plus `tools/gfx_present.py` (new: ROM canvas x frame VRAM dump -> present/absent and the VRAM address
  it lands at; `tools/README.md` line added). Shots/dumps `work/gfx/p43/{komi,hcap,plates}/`;
  the table (canvas+len, OBJ box, tile size, palette bank, route + frame per row) is
  `docs/re/graphics.md` "Komi and handicap value canvases (pass 43)".
- Offered sets measured on screen: komi `無 -3 -6 -7 3 4 5 6 7` (cursor starts on 5), handicap
  `無 2 3 4 5 6 7 8 9` (the handicap cursor starts on 無, its committed default); no 1-stone handicap,
  no komi 8/9 (pass 38/39's note said komi `3..8` - the pad tops out at 7). The value cell is
  **32x32** (`+0x200`, OBJ (24,92) for komi, (172,126) for handicap) - pass 39's "32x16 canvases /
  32x8 digit cell" and its eight candidate offsets were tile addresses inside these records
  (0x4E9B14 = 0x4E9AF4+0x20 = tile 1 of 七). Komi negatives are not a minus sign: the ring writes
  逆 + digit + 目半 ("reverse komi"); only the pad stones carry a real minus.
- `tools/objmap.py` bug fixed: OBJ shape 00 / size 01 decoded as 16x8, it is **16x16**. That bug is the
  whole of pass 40's "the 手合割設定 title's lower half has no DMA source": the trailing 定 is one
  16x16 canvas `0x4EB854+0x80` (tiles 0x4EB854/74/94/B4 land in OBJ VRAM 0x11C80-0x11CE0, live at
  f016420 and at my `hcap_title` f024360), duplicate copy `0x4EBAFC+0x80`. Same bug produced the
  "16x8 half-stone" stones and the 16x8 pad-entry cells; the 九 (0x4EC60C) and colour-pad 無 (0x4ECE1C)
  rows painted in pass 42 write only `+0x40` of 16x16 canvases whose JP ink reaches the bottom row -
  reported to the owner of that stage, not fixed by me.
- `docs/text-index.tsv` (+ regenerated `docs/text-index.md`): new open rows `gfx.match.komirev` (逆),
  `gfx.match.hcapvalues` (the 7 unpainted handicap digits), `gfx.match.hcapwords` (子 / 置, 置 also
  live at 0x4E9534), `gfx.match.padstone.none` (the 無 stone, kanji, shared by both pads);
  `gfx.match.komi` re-ranged to its six digit/コミ/無 canvases with the proof in the notes;
  `gfx.match.padstones` re-ranged to the real 0x80 records (kept-jp for the Latin digit faces);
  `gfx.match.hcaptitle` ranges fixed to the full canvases.
- Still to do for the paint slice: a wording call on 逆 (REV?) and on the no-komi pair コミ+無, and the
  phrases must be lettered across cells - komi = 逆 (8,106) + digit (24,92) + 目半 (56,108), handicap =
  digit (172,126) + 子 (204,142) + 置 (220,142) - so `3.5` / `REV 3.5` / `9 stones` read as one unit.
  `一` (0x4E8004) is pinned by stride + decode only (never DMA'd: no 1-stone handicap on this pad), and
  `vramtilewatch.py --sig` cannot watch these cells at all - it converts its signature chunky->planar
  and they are already planar in ROM (0 hits over the whole komi route), so the presence matrix stands
  in for the timing check.

