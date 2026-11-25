## Pass 38 (2026-11-24): the ranked-match path is mapped cold; rank-up banner still unseen

- New route `tools/routes/match_start.txt` reaches a **live ranked 9x9 game** (vs 藤崎あかり,
  komi 3.5, Black to play) on every cold run: title -> name entry -> room hub -> go salon ->
  対局設定 ring (page 2, our English labels) -> komi submenu -> back to the top node -> `A`.
  The ring is a node graph, cursor anchored with `tools/dotfind.py` after every key:
  `B`(118,24)=GAME START, `C`(156,44)=BOARD, `D`(172,80)=COLOR, `E`(154,114)=HANDICAP,
  `F`(118,132)=BEGINNER SETUP, `G`(82,114)=KOMI, `A`(64,80)=AUTO SETUP, `H`(84,44)=FX;
  edges `B-down->F`, `F-left->G`, `G-up->A-up->H-up->B`, `B-right->C-right->D-down->E`.
  `A` on a node opens its submenu: KOMI = numeric pad (`無 / -3 / 3..8`, cursor starts on 5),
  HANDICAP = digit pad, plus 盤面選択, 手番選択 and 演出表示切替.
- Why every earlier pass concluded "the d-pad does nothing in a match": the opponent intro
  (portrait + speech lines) **eats d-pad keys**. `A` dismisses one line per press; the board is
  live only after the last line (verified f20900, hand cursor holding a ghost stone on tengen).
  Board geometry: intersections `x = 15+16c`, `y = 15+16r` (9x9), measured with
  `tools/boardcells.py`. `SELECT` opens the in-match action bar (tabs パス/終/投/中/待/初);
  any d-pad key closes it, `START` confirms the highlighted tab.
- `gfx.rankup.left` / `gfx.rankup.right` (0x4FFF04 / 0x4FFB04): **still not seen on screen** -
  not a paint defect, the scene was never reached. The wall is now one step: finish a won game.
  Recipe recorded for the next attempt (in progress): park on `E`, handicap >= 5; park on `G`,
  komi `無` (0) -> Black is ahead 5-0 with no moves played; `B` + `A`, clear the intro, then
  `SELECT` and walk to `終` with the **shoulders** (L/R untested) and confirm with `START`,
  confirm the 終局 prompt. Open question: whether the banner fires on a single rank step.
- New probe tools (documented in `tools/README.md`): `dotfind.py` (ring cursor centres - the
  only safe way to anchor route nav), `boardcells.py` (board grid / cursor / stones from a match
  shot), `ramgrab.py` (RAM + shots at several frames of one cold run), `vramtilewatch.py` (which
  frames a ROM block's tiles land in VRAM; default `--sig 0x4FFF04:0x800`), `routetl.py` (route
  file as a frame timeline). shortcut: `routetl.py --tail` with no count raises IndexError;
  pass it a number.
- Shots: `work/gfx/p39/{winb,keys2,keys3,winc}/*.png`; routes under `work/gfx/p39/routes/`.

