## Pass 63b the setup and interrupted-data link dialogs (2026-11-25, agent `LinkSaved`, landed by the coordinator)
- Five records of the `0x2CF250` table lettered: `0x3CA3C4` SETTING UP THE / GAME. PLEASE WAIT.,
  `0x3CB094` GAME READY TO START., and the three 中断データ dialogs `0x3CB864` (SAVED GAME DATA EXISTS. /
  CHOOSING START OVER / ERASES THE SAVED DATA.), `0x3CCB74` (SAVED GAME DATA / EXISTS BUT THE OPPONENT /
  IS DIFFERENT) and `0x3CD8C4` (IF YOU DELETE THE SAVED / GAME, IT WILL COUNT AS A / DRAW. ARE YOU SURE?).
- Each live box measured at f7970 of `tools/routes/multiplayer.txt` on a scratch ROM with the box-script
  entry operand at `0x2CF59C` repointed at its table entry, then mapped cold with `tools/tilecells.py`;
  each record painted from **its own** roles frame (pass 61's trap, still true).
- Copy decisions: the pass-62 proposal `YOU CAN START THE GAME.` is 137 px and that record's one-line band
  is 128 px, so the line became `GAME READY TO START.` (119 px) - nothing abbreviated; the 中断データ record
  `0x3CCB74` re-wraps to three lines because its two-line wrap needs 149 px in a band 144 px wide;
  `0x3CD8C4` needed new comma and question-mark glyphs in `tools/gfx_font.py` (`78d78ae2be`). `初めから`
  (START) is nowhere in `text/*.tsv`, so `START OVER` stands as new copy.
- Landed: `patches/gfx_linksetup.tsv`, `gfx_linkstartable.tsv`, `gfx_linksaved{1,2,3}.tsv`; maps
  `patches/gfx_link{setup,startable,saved1,saved2,saved3}_cells.txt`; roles bases and build proof pairs in
  `docs/re/graphics/link_*_{forced,pair}.png`; report `docs/re/link-records-63b.md`; index rows
  `gfx.linkmsg.{setup,startable,saved1,saved2,saved3}` -> `painted`.
- Measurement trap that pass paid for: a luminance mask (`lum > 700`) counts the plate's white sheen band as
  kana and pulls every line ~17 px left. Promoted `tools/gfx_inklines.py` (kana `B-R > 40`, painted ink
  `B > 200 and B-R > 15`), recorded in `docs/skill-gotchas.md`.

