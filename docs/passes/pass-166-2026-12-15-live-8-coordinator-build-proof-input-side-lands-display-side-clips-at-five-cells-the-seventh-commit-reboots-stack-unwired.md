## Pass 166 (2026-12-15): live-8 coordinator build proof — input side lands, display side clips at five cells, the seventh commit reboots; stack unwired

## What was proven

The wired tree (reorder-hook fold + live-8 force block, `patches/nameentry_live8_hook.tsv`) was rebuilt by
the coordinator and byte-compared against the agent-proven scratch: **0 differing bytes over 16 MiB**
(build sha1 `36bca247…` == `work/gfx/p166/scratch_force.gba`). The coordinator build therefore IS the
proven scratch; anything seen on it is the stack's behavior, not a rebuild artifact.

Routes run on it (WSL mGBA, `tools/routes/p164_type8.txt` and `p166_4char.txt`, plus a nav-only
new-game route):

* **Input side lands.** Eight `a` commits on p164_type8; at f5950 the EWRAM seed at row+0x12
  (`0x0200DFF8`, wram offset `0xDFF8`) reads `0x8260` x8 = eight full-width `A`. Commits 1-8 are in
  the buffer — the force gate and the copy path do their job.
* **Display side clips.** Pixel dump of the f5950 band: five `A` glyphs at 16 px pitch inside the
  80 px purple plate (screen x81-160); beyond the plate, four empty-bracket cell markers on grey at
  x175-227. Cells 6-8 never reach the band tilemap — the plate/tilemap width is still five cells.
  The 4-char route shows 4 glyphs + cursor bracket at cell 5 and no spill; the new-game route shows
  the cursor bracket at cell 1. So the band wall is the **name band plate width (5 cells)**, a
  different surface from the in-match panel row wall of pass 165.
* **The seventh commit reboots.** Route cadence puts p7 at f5980: the f5950 shot is scene-alive
  (5 glyphs + brackets), f6040 is a faded KONAMI splash and f6120 the full splash (`work/gfx/p166/
  pin_reboot/`): the reboot lands in (f5950, f6040], on the p7 commit. The route's OK press at
  ~f6200 lands on the already-rebooted game, and the f12500 title is the post-reboot boot sequence
  finishing — an earlier draft of this entry misattributed the reboot to confirm.
* **Committed baseline is clean.** The same route on the committed build (cap 4) never reboots:
  presses 1-4 commit, the auto-snap puts the cursor on OK, press 5 at f5780 confirms, and the
  bedroom story scene is up by f6100 (`work/gfx/p166/pin_base/`). Base flow healthy; the reboot is
  stack-induced, not base behavior.

## Verdict and what was reverted

live-8 stays **unwired**; the shipped behavior remains the committed HEAD build (cap 4, auto-snap).

* `build.py`: the `patches/nameentry_live8_hook.tsv` stage line removed.
* `patches/nameentry_reorder_hook.tsv`: restored to HEAD (the pass-166 fold copy lives at
  `work/gfx/p166/reorder_hook_live8_fold.tsv`).
* `patches/nameentry_live8_hook.tsv`: moved to `work/gfx/p166/` — `tests/test_stage_shape.py`
  requires every `patches/*.tsv` to be applied by build.py, and an unwired probe TSV in `patches/`
  fails that gate.
* Rebuild after unwind: sha1 `de313304…` == the committed HEAD build the scratch was made from
  (the shipped v0.7.11 build is `191f5280…`, which predates the committed pass-160 reorder stage —
  the two numbers differ by design). `tools/check.py`: 436 passed / 9 skipped.

## Next

1. **Pin the seventh-commit crash**: the reboot lands on p7 while the band tilemap is five cells
   wide — suspect the overflow write (cell-6+ marker/glyph collision) corrupting scene state. The
   stack is unwired, so this only gates a future reland.
2. **Band plate width**: if 8-char display is still wanted, the name band plate must grow 5 -> 8
   cells (tilemap + background art), distinct from the pass-165 in-match row ruling.
3. The pass-153/156 livelock finding on the commit path still stands; the force gate bypasses it on
   the input side but not on the commit-path side effect the reboot exposes.
