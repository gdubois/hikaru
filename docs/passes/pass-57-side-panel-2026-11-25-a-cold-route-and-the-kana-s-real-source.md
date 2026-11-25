## Pass 57 side panel (2026-11-25): a cold route, and the kana's real source

Worker `SideRoute` (30 min), all measurements on cold boots - no stage, nothing painted. New tools:
`tools/routes/freeplay_side.txt`, `tools/patchdiff.py` (named ROM patches + cold boot + changed-pixel
bbox/`--mask`). Report: `docs/re/freeplay-panel.md`. Logs: `work/gfx/p52/{layer_test,claimb,sweep_labelcells,
cold_obj,sent_val1,sent_val2}.log`. Index: `gfx.freeplay.panel`, ranges `0x3AA780+0x1C80`, status `open`.

- The panel needs **no key**: it is a permanent part of the in-match board screen (hub -> go salon -> 9x9 vs
  藤崎あかり, then idle; f14000). Cold boots reproduce to 0 px, which is what makes the sweep results
  trustworthy. JP-vs-EN at f14000 differs in 268 px frame-wide, 124 inside the panel - only `GAME` (shipped)
  and the engine name row (`Akari`). Label rows byte-identical: **still Japanese**.
- **Causal source (zero-window + `patchdiff` masks):** canvas pool **`0x3AA780`-`0x3AC3FF`**, `0x200` per 8
  screen rows; label bands `0x3AB000`/`0x3AB200` -> 1008 px at (176,80)-(240,100) and
  `0x3AB400`/`0x3AB600` -> 978 px at (176,96)-(240,116), each dropping plate *and* ink. Claim A
  (`0x63D5F0:0x3C0`) moves 0 px - its tile numbers were OBJ slot indices. Claim B's pool base is right in
  spirit, its copies wrong: `0x3A5BA4:0x200` -> 14694 px at (8,8)-(152,152) = the board, `0x3A73B4:0x200` -> 0,
  `0x3AC5A0`-`0x3ACE80` -> 0.
- The 8x8 4bpp pal-3 OBJ font feeds only values: `0x6E8DC+0x20` -> 32 px at (227,87)-(232,139) drawing a
  literal `0`, `0x6EB9C+0x20` -> 56 px (4 cells), `0x6F2DC+0x20` -> 72 px (3 uses), `0x6F3FC+0x20` -> 19 px
  (one name glyph); the duplicate copies `0x6ECBC`/`0x70BFC`/`0x717DC` -> 0 px. Zeroing the entire kana font
  region `0x6D000`-`0x71800` touches only engine-text cells - the labels are not font-drawn.
- Not decoded: the pool packing (each `0x20` = 32 px in one 8-px column, x advancing ~4 px per entry). Whether
  モクスウ is a toggle or a counter (its value reads `OFF`; watchpoint trail `0x07000236`/`0x03000450`) only
  matters if the value wording changes.

