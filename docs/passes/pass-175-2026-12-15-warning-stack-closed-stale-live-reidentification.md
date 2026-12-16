## Pass 175 (2026-12-15): WARNING stack closed stale - live reidentification

- **Verdict**: open-bug 2 (WARNING word as an overlapping unreadable stack) is STALE on the
  current build. Closed with measurements; no repaint landed.
- **Identification**: OAM slot 6 at (208,72), tile 0x840 -> VRAM base 0x10800; the only window
  covering the word region (slot 5, small OFF at (176,100) 32x16, ends at x207). VRAM
  0x10800..0x10BFF == ROM 0x4EF3A4..0x4EF7A4 verbatim (210 ink bytes) in all six sweep dumps:
  the window reads exactly the gfx_begpage WARNING canvas. The coordinator addendum's "solid
  white band" read of 0x4EF3A4 was a misdecode; open-bugs carries the correction.
- **Decode**: `gfx_begpage.canvas()` row-major 4x8 chunky puts legible WARNING capitals at canvas
  rows 29-42 = screen (209,101)-(237,114): the 3 px set at scale 1 (pitch 4, 27 px in the 32 px
  box) stretched 2x vertically, the fit pass 47 ruled. On screen: edge 181818 / core A5A5A5 over
  the white value-cell plate; crisp in the 5x crop. The "~41 px in a 32 px box" arithmetic never
  described shipped art.
- **Sweep**: f12000-f14500 step 500, six shots / four distinct frames (cursor blink). Word-region
  crops (192,60)-(248,140) at 5x are byte-identical across all six frames (md5
  27a2fe3e7ad3669dd0e5b4524af20fda) -> legible word in every frame; full-frame eyeball of the four
  distinct frames shows no overlapping stack anywhere on the page.
- **Artifacts**: `work/gfx/p175/shots/Hikaru_no_Go__English__gba_f01{2000,2500,3000,3500,4000,4500}.png`,
  `warn_crop_s*.png`, `oam_1*.bin`, `vram_1*.bin`, `warn_canvas_decode.txt`, reproducers
  `render_cv.py` / `crop6.py` / `analyze_sweep.py` (scratch, untracked).
- **Changed**: open-bugs item 2 rewritten CLOSED STALE; text-index `gfx.match.begwarn` note carries
  the pass-175 close with status staying `painted` (a no-write status fails the stage-coverage
  assert in `textindex.check()`); md view unchanged (notes are TSV-only).
- **Tests**: tests/test_textindex.py 4 passed. No tool created or improved, so the test directive
  adds nothing.
- **Same-wave gate fixes**: pass-173 entry heading corrected to `## ` + slug match; Resume trimmed
  to the pass-bullet cap (pass 171/172 bullets removed - their detail lives in their entries).
