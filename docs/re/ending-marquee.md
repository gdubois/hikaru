# The ending marquee: three lines of drawn Japanese no input has ever opened

The terminal screen after a banked win is the kifu summary (SAVE / END, glove on END). Past END
the game would show a drawn marquee - `ゲームを終了します / 電源をお切りください /
B：タイトルに戻る` ("ending the game / please turn off the power / B returns to title") - and
that marquee is drawn art no pass has repainted, because no route or input has ever put it on
screen.

## Inputs tried, all inert

- Pass 96: three route variants, frames to f47000, both ROMs (route header of
  `tools/routes/credits.txt`).
- 2026-12-07 coordinator probe: `tools/routes/p100_marquee.txt` keeps the credits tail (summary
  settled, glove on END) then applies one input at a time with settle time: `b`, `start`,
  `select`, `a`, `a` again, held `b` (10 frames), `start` again. Ten shots at 2000-frame
  spacing (`work/qa/marquee2/`) are byte-identical to each other (one md5); an earlier
  six-frame probe on the plain credits tail (`work/qa/marquee/`, f48000-f68000) is the same
  screen throughout. The END press itself changes nothing: the screen never leaves the summary.

## Reading

Either the marquee belongs to a flow no route reproduces (a full story clear, most likely) or
its trigger is not a button on this state at all. Either way it is **dormant art**: the player
cannot reach it with any input tried so far, so it is not an untranslated screen in play. It is
not in `docs/text-index.tsv` because the catalogue rows carry ROM ranges and the marquee's tile
range is unknown until something reaches it; `textindex.py --check` would reject a row without
one.

## If a flow ever reaches it

The redraw target is the three marquee lines (same OBJ-chunk family as the name-entry marquee,
`docs/re/marquee.md`); the probe route and shot sets above are the before/after harness, and the
battery can then take a `credits`-style row at the marquee frame. Keep
`tools/routes/p100_marquee.txt` - it is the reproduction harness, not scratch.