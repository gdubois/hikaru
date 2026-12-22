## Pass 241 (2026-12-22): beginner pop-up labels English — landed, vision-proven

Slice: coordinator, resuming pass-240. Result: **landed**. The transient L/R
value pop-up on the beginner and match-setup pages now renders English on the
EN build; build `f613aef3…`; `tools/check.py` green; vision gate clean
(89 rows, pin f613aef3).

### What landed

- `tools/gfx_popup.py` + `patches/gfx_popup.tsv` (stage registered in
  `tools/stages.py` after `gfx_begpage`), `tests/test_gfx_popup.py`.
  16 node records (0x4EB3EC–0x4F2CEC): each entry is a 256-byte 4bpp bitmap
  painted with the pass-240 font (8×8, left/right halves, glyph = ASCII−33,
  11 px pitch, cyan bank 11). Entries already owned by `gfx_matchlabels` /
  `gfx_begpage` are left alone — the pad title serves as the pop-up wording.
  `split_text` distributes the wording over the free entries only.
- `docs/text-index.tsv` row `gfx.popup` (view regenerated).
- Routes `tools/routes/beg_all.txt`, `tools/routes/match_setup_pop.txt`
  (plus sweep probes `beg_sweep*.txt`); vision manifest re-shot.

### Key finding: the pop-up wraps to a second row

Pass-240's next-step assumption (find a dropped entry) was wrong. A marker
scratch (`ABCDEFGH` in the display-setup record) proved the renderer draws
entries 2,1 on row 1 and entry 0 on row 2, left-aligned. Long words are
therefore fine at 3+3+1: DISPLAY → `DISPLA`/`Y`, WARNING → `WARNIN`/`G`,
BEGINNER → `BEGINNE`/`R`. No entry is dropped; an earlier "missing Y" read
was a crop that cut row 2 (y > 85).

### Vision proof (cold routes, every step shot read)

- `beg_all` + `beg_long`: HINT, DISPLAY (2-row), WARNING (2-row), SETUP,
  START, GAME SETUP, BEGINNER (2-row).
- `match_setup_pop` + `pop_long`: NOVICE, BOARD, COLOR, HANDICAP SETUP,
  KOMI, GAME START.
- Terminal vision-manifest rows for `beg_all`, `beg_hint`, `beg_sweep`,
  `beg_sweep2`, `match_setup_pop` all pass.

Not individually shot: TRASH (trash-setup), SWITCH (area-display), AUTO
(auto-select), SELECT (chigai-display), DISPLAY SETUP (display-setup-2800) —
the directional ring-walk bounces among 3–4 nodes and A-presses exit the
screen, so these nodes were not reached by any route tried. They use the
identical painter path (same RECORDS loop, same split) as the 11 proven
words; residual risk is cursor geometry only, not painting.

### Tree state

Stage, builder, gate test, routes, manifest and this entry committed.
`work/gfx/p241/` scratch (marker ROM, sheets) stays untracked.
