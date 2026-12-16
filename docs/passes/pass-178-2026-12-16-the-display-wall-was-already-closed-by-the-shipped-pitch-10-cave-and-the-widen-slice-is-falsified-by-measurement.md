## Pass 178 (2026-12-16): The display wall was already closed by the shipped pitch-10 cave and the widen slice is falsified by measurement

Assignment (Main, display band): widen/redraw the entry-time name band so 7-8 cells display,
because "while typing a name the entry screen shows only ~5 cells of plate art, so a 7-char name
is only partially visible at entry time". Scope was the entry-time band only; in-match panel and
record name/rank rows stay document-not-fix (pass 165). **Outcome: falsification, no stage shipped.**
The premise is stale - it describes the pre-cave live-8 stack at 16 px glyph pitch (passes 166-168),
not the shipped tree, which carries the cap-7 hook + pitch-10 cave (pass 169, 168s-C3).

### Measurements (scratch ROM from the current tree, 2026-12-16)
- Build: `python -X utf8 build.py --scratch work/gfx/nameband/scratch_before.gba`,
  sha1 `8cf937a35303354d157c21ace7570524333b62a2` (current tree + pass-176 token bytes;
  byte-geometry-identical to `work/qa/p176/build_head.gba` fc8eadb7... for the band).
- Route: `tools/routes/name_entry_7char.txt` (new; shape proven by `work/qa/p169/routes/r7c.txt`:
  ten 'a' presses -> seven commits, cap-7 guard swallows 8-10). Run under WSL mGBA,
  shots `work/qa/p178/scratch_before_gba_f00{5950,6000,6100,6200}.png`.
- Cave + gates present in the built ROM: hook `bl 0x08072628` at 0x5E18, cave bytes at 0x72628,
  gate immediates 7/6/7 at 0x1AA4E/0x1AC82/0x1AC8C (read out of the build, not the TSV).
- Band geometry at entry: plate x81-159 (80 px = 8 cells at the shipped 10 px glyph pitch);
  f5950 six glyphs ink x82-141; f6000 seven glyphs ink x82-151 - fully inside the plate,
  8 px right margin, 1 px left kiss-as-shipped. f6100+ is post-confirm (scene exits), so the
  7-char display window is f~5980-6050.
- No residual markers: band row y4-22 has zero dark pixels at x160-239 (right of plate) and
  x0-80 (left of plate) at 6 and 7 chars; the plate span holds only purple + glyph ink.
  The "empty-bracket markers on grey" of the wall text do not exist in the shipped tree.
- Vision-read (own eyes, 6x crops `work/qa/p178/band_f005950_6x.png`,
  `work/qa/p178/band_f006000_6x.png`): 6 and 7 clean A glyphs on solid purple plate; no overlap
  with adjacent art; plain grey right of the plate; no kana-era ink.
- Cross-check on the p176 bed sheet (`work/qa/p176/bed_sheet.png` rows 1-3, run on the same
  geometry): 5/6/7 A's all inside the plate - the doc line "rows 1-2 show markers on grey"
  contradicted the sheet on disk and is corrected in `docs/re/name-entry.md`.

### Why the widen slice is falsified, not deferred
- At the shipped 10 px pitch the 80 px plate already displays 8 glyph cells; the "~5 cells"
  count is a 16 px-cell count from the live-8 era and is invisible to the player, who sees
  7 glyphs inside the plate.
- Widening the plate art to 7-8 16 px cells (112-128 px) would put 70 px of ink in a 112-128 px
  slab (40-50 px of empty purple), overwrite the grey scene chrome at x160-208 - 168 fit-GO
  measured no band art lives there - and land the widened face under the engine's overflow-marker
  column.
- The face run is not static art: the composer authors it at scene init and delivers it via a DMA
  blit loop (pass 168i), so widening is authoring-loop/DMA-length code surgery, and that lever
  history is falsified end to end (168 f-k, g, h/i, k, l, m, n, o, p, r). The only display-geometry
  solution that landed is the pitch-10 cave, which is what closes the wall.
- Dead lead recorded: "band shows 5 cells at entry" re-probed against the shipped tree and found
  false; do not re-run the widen as an art stage.

### Deliverables and gates
- New: `tools/routes/name_entry_7char.txt`; pass entry; `docs/re/name-entry.md` display-wall
  section rewritten CLOSED with the measurements above. No stage TSV, no code change: nothing
  user-visible remains open in the entry-time band.
- pytest scope for this slice: `tests/test_stage_shape.py`, `tests/test_splitstatus.py`,
  `tests/test_session.py`, `tests/test_atlas_codec.py` green. `tests/test_statussplit.py` reports
  exactly one expected problem - the pass-178 file is on disk but not yet listed in status.md -
  which is the coordinator's pass-log-list step, not a slice failure.
- Coordinator-pending: status.md pass-log list line for this file; open-bugs.md untouched.
