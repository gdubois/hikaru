## Pass 225 (2026-12-19): replay button target already repainted by pass 218 - fresh scratch reproved

Dispatch named the work dir `work/gfx/p224_replay/`; the pass number is 225 because pass 224
(class-A header lever 1) took 224 the same day.

## Ask
Slice dispatched from the ledger line `docs/passes/open-bugs.md` 2026-12-18 "pass-217 surfaced,
OPEN for fix" (owner: wave-2 slice): the EN GAMES page replay button draws 譜再生 (CJK art on
the EN build), JP source word 棋譜再生, glossary row 50 棋譜 -> GAMES with REPLAY the leading
action term. Proof surface named by the dispatch: `work/gfx/p217/s_fix/` + `s_fix_jp/` at f10400
(the pre-fix EN garble shot), route `tools/routes/record_games.txt`.

## Finding: the target was closed before the dispatch
- Pass 218 (`docs/passes/pass-218-2026-12-18-replay-button-word-repainted-as-replay.md`, folded
  into commit 689a31b) repainted exactly this run: one stage row `patches/gfx_replay_label.tsv`
  (0x4deb4c+0x180, 384 B, 12 8x8 4bpp chunky tiles row-major, OBJ word window obj#22/23),
  painter `tools/gfx_replay_label.py`, gates `tests/test_gfx_replay_label.py`, text-index row
  `gfx.games.replay` = painted. The REPLAY ruling (glossary row 50 action term; 35 px at pitch 6
  centred in the 48 px cell, no fitting-ladder step; KIFU fallback never needed) is recorded
  there. The dispatch's premise (button still draws CJK on the EN build) is stale: the p217
  s_fix shot was taken before pass-218 landed.
- The built ROM holds the row: `build/Hikaru no Go (English).gba` sha1 b808e927977d533945ef0560ae00d9804e9dbd27
  has the stage `new_hex` at 0x4deb4c (measured 2026-12-19, not old_hex). The join probe of
  2026-12-18 (open-bugs.md) already read REPLAY legible on a full-stage scratch at f10400.

## Fresh p224 proof (this pass)
- Scratch: `python -X utf8 build.py --scratch work/gfx/p224_replay/scratch.gba` -> sha1
  b808e927977d533945ef0560ae00d9804e9dbd27, byte-identical to build/ (same registry, same
  inputs); nothing in build/ touched.
- Route: `tools/routes/record_games.txt` (post-217 repaired row: down-tap lands the glove on
  GAMES, A opens the page) on the scratch under WSL mGBA, 11200 frames, no hang - corroborates
  the join-probe falsification of the "black/hang on any new-chain artifact" blocker for this
  frame. Dense shots f10200-f10600 in `work/gfx/p224_replay/s_en/`.
- 8x vision read EN (`work/gfx/p224_replay/en_btn_8x.png`, stability `en_btn_8x_f10600.png`):
  **REPLAY** legible in white, narrow 5x7 caps at pitch 6, centred in the cell, no clip, no
  overlap with the neighbouring panel bars or the END button below.
- JP pair, same route on `rom/Hikaru no Go (Japan).gba` (`work/gfx/p224_replay/s_jp/`, 8x crop
  `jp_btn_8x.png`): 棋譜再生 unchanged - the stage is EN-pipeline only.
- Full-frame collateral read (`work/gfx/p224_replay/s_en/scratch_gba_f010400.png`): GAMES page
  clean - GAMES tab, No record list, 1/24 pager, REPLAY + END buttons, glove on the button row;
  no other pixel changed.
- Seam re-verification: VRAM dump at f10400 (`work/gfx/p224_replay/vram_f10400.bin`): the 384 B
  at 0x111C0 == stage `new_hex` byte-exact - the word window is fed verbatim from the ROM run,
  so the stage-TSV row is the right seam (pass-218's mechanism re-confirmed, not assumed).

## Caves
None occupied: the stage writes only the 384 B art run; no code/cave bytes involved;
`docs/re/caves.tsv` has no span at 0x4debxx (grep `4deb` empty).

## Gates
- `python -X utf8 -m pytest tests/test_gfx_replay_label.py tests/test_stages.py
  tests/test_gfxpatch.py tests/test_textindex.py -q`: 23 passed - includes
  `test_no_stage_row_matches_neither_side_of_the_built_rom` against build b808e927.
- No stage/TSV/code/test change this pass, so no commit-point ping was required; the commit is
  the entry + its Pass-log line only.

## Resume state (for the next session)
- Nothing open on this target. The `open-bugs.md` 2026-12-18 replay line can be CLOSED at join
  (coordinator's call - pass 218 deliberately left it standing).
- If re-dispatched: proof artifacts under `work/gfx/p224_replay/` (scratch.gba, s_en/, s_jp/,
  en_btn_8x*.png, jp_btn_8x.png, vram_f10400.bin); proof frame f10400; route as above.
- Dead leads carried from pass 218 (still standing): tile-decode-vs-screen alignment is not a
  usable layout check here (4 glyphs in 48 px, not tile-aligned); the pass-211 OBJ palette-group
  indices do not transfer to this window (measured ramp 3..7 = 222..255). No new dead leads
  this pass.