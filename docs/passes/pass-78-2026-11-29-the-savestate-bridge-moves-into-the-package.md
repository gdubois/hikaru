## Pass 78 (2026-11-29): the savestate bridge moves into the package

Game 2's pass 91 promoted the savestate lookers into `tools/shared`; this pass takes the same cut
here. The three files were **byte-identical in both repos** (`diff -q` silent before deletion) and
bake no game address.

### Deleted here

- `tools/mgba_state.py` → `tools/shared/tools/ss_save.py ROM --route R --shot F --out S`
- `tools/ss_disp.py` → `tools/shared/tools/ss_disp.py ROM STATE [--frame]`
- `tools/ss_obj.py` → `tools/shared/tools/ss_obj.py ROM STATE [--frame] [--box] [--rom-pool]`

New in the package (one commit, `e6a390d` on `origin/main`, 9 files):

- `ss_warp.py` - the runner the three share: boot, load a state (raw, or a mGBA >= 0.11 GUI quick save
  unwrapped in memory via `ss_png2raw.state_of`), run frames from a `mgba_env.plan_of` route or idle,
  return `Frame(number, image, memory, core)`; plus `save_state`, `region_bytes` (whole region - the
  palette-truncation fix the package README lists under "Known bugs") and `region_bytes_full` for
  `vramfull`.
- `ss_disp.py`, `ss_obj.py`, `ss_save.py` with `mgba_env`/mGBA imported inside `main()`, so `--help`
  and the pins boot nothing.
- `tests/test_ss_{warp,disp,obj,save}.py` (package suite: 100 passed, 1 skipped from game 2's root).

`ss_obj` still calls **this repo's** `objmap.py` (resolved through `mgba_env.TOOLS`) - `objmap.py` is
not promoted and both repos keep it. `tools/mgba_warp.py` stays repo-side.

Gitlink: `tools/shared` `82d08d4` → `e6a390d` (the doc line had drifted to `a63c609`; the checkout was
two commits further along).

Call sites updated: `AGENTS.md` (the mid-game-scene recipe now runs `ss_save.py` then
`mgba_warp.py`), `tools/README.md`, the `docs/status.md` savestate-hazard line.
`docs/re/freeplay-panel.md` and `docs/skill-gotchas.md` name `ss_obj.py` without a path - still
correct, the tool just lives in the package now.

### Seam inventory re-measured (it was 13 passes stale)

`python3 -X utf8 tools/shared/tools/coupling.py --tsv > docs/re/seam.tsv`. New: **107 tools / 20
generic-classed / 87 game-bound; 35 tests, 15 asserting shipped addresses; 89 of 142 files juggle
`sys.path`.** Rows the committed file was missing: `compliance gfx_platedrop kana_sheet kanahunt
nameentry_probe raw_sheet` and their tests.

`docs/re/tool-seam.md` carries a stay verdict for every generic-classed row now, including three the
2026-11-26 text didn't name:

- `gbagfx.py ramwp.py tbl.py` are ten-line **shims** forwarding to the package implementation;
- `compliance.py` imports this repo's `slots`;
- `kana_sheet.py` montages a `kana_ink` template map for the eye pass - generic, but this repo's hunt
  is its only caller, so it stays; it moves if game 2 asks.

`atlasmap.py` left the generic set (it names a ROM); `ss_disp.py` left it by moving.

### Equivalence proof

Run by game 2's worker on *its* build ROM, not here: `ss_save` wrote a state byte-identical to
`tools/mgba_state.py`'s (397,312 B), `ss_disp` printed the same 19 register rows, `ss_obj` wrote
byte-identical `vramfull`/`oam`/`palette`/shot dumps and identical objmap rows.

### Not checked

- Nothing game-1-specific was run through the new CLIs - this repo has no live `ss_*` shot after the
  cut (the pins and game 2's byte-identical dumps are the proof).
- A stale state warped against a rebuilt ROM prints garbage registers rather than failing; regenerate
  states after any ROM change.
