## Pass 37 (2026-11-24): whole-build byte audit, duplicate text rows, full visual re-audit

- New `tools/audit.py` (+ `tests/test_audit.py`, so it gates commits): rebuilds the v0.3-only
  image, reads every declared write from `text/untranslated.tsv`, `text/script.tsv` and the
  nine `patches/gfx_*.tsv` stages, diffs base -> build (4518 ranges) and reports writes outside
  every declared window, records that overlap each other or the free area, gfx runs landing on
  a text record, and any record or repointed pointer that does not decode to its EN.
  3616 text rows + 447 gfx runs: 0 findings. Build is byte-deterministic (two runs identical).
- Audit finding, fixed: 10 text records were declared in **both** `text/untranslated.tsv` and
  `text/script.tsv` (`No`/`Yes`/`Don't`/`Pause` HUD pairs at 0x67AE8-0x68E60, 0x2D4E0B,
  0x2D4E10) - same EN, so the later stage silently owned them, and two rows carried the same
  pointer twice (`0x144ad8 0x144ad8`). Deleted from `text/untranslated.tsv` (107 -> 97 lines),
  deduped the pointer lists in `text/script.tsv`; byte-neutral, all ten still decode from
  `script.tsv`. `audit.py` now fails on a double-declared record, so the duplication cannot
  come back silently.
- Leftover-text scan (`jp_left.py --sjis --orig --gba-ptrs` on the build): one
  pointer-referenced JP run left - the known mid-record junk `0x440004 麹高メ`. 17 further JP
  runs sit in the HUD bank 0x66FBE-0x68DE2 (`通信エラーが発生しました`, `思考中です`, `いいえ`,
  `ウインク`, `数えます`, `どちらかを選んでください`, ...): no absolute 0x08 pointer anywhere in
  the ROM and no entry in `text/jp_ptrs2.txt` references them, so they are dead duplicate
  copies of strings already translated. shortcut: pointer-scan proof only, no zero-window
  sweep; upgrade to a `tools/mgba_sweep.py` pass over those ranges if a screen ever shows one.
- Visual QA, all 15 battery screens (`tools/qa_shots.py` = `qa_tour.SCREENS`), JP vs EN pairs:
  every painted label reads English -
  options (RENAME/ERASE DATA/END), archive (RECORDS + DETAILS/GAMES/END + `Name ああ /Rank /
  Total/Tmg./Comp.` board), name entry (marquee + HIRA KANA/KATA KANA/A-Z 0-9/OK), match setup
  (AUTO SETUP OFF, FX, 9 / 13 / 19 BOARD, BLACK, 5.5 KOMI, BEGINNER SETUP, HANDICAP, NONE), multiplayer
  dialog, freeplay/match_tabs bars, bubbles and the top-right GAME plate. No ghosting found.
  - Title-screen brush kanji 進藤: already kept-Japanese by decisions.md #8, but the catalogue
    had no row for it - added `gfx.title.brushkanji` (`kept-jp`). Not a paint miss.
  - Name-entry kana keypad: added `gfx.name.keypad` (`out-of-scope` - the grid is the kana input
    method, the A-Z 0-9 key is already English). Same reasoning as #8; veto if it should be
    romanized.
  - Ranked-match intro opponent splash (brush kanji 塔矢 / アキラ + face, `archive.txt` f3000,
    then a `GO!` circle at f4000): kept-JP by #8, but uncatalogued - added
    `gfx.splash.opponent` (`kept-jp`).
  - Polish only, not fixed: `AUTO SETUP`, `BEGINNER SETUP` and `HANDICAP` sit flush with the
    match-setup panel border (possible 1 px cap); freeplay tab cells stack `PA/USE` and `UN/DO`
    because the cell is 16x16.
  - Tool gap found: `qa_tour.SCREENS` had no `boot` or `archive` entry, so the battery only ever
    covered 13 of the routed screens. Both added (`boot` f150 KONAMI / f500 Konami Computer
    Entertainment Japan - all Latin; `archive` f8300 room chrome), both pairs SAME and read: no
    Japanese drawn art. `work/qa/battery.log` itself is a stale gitignored artifact - re-run the
    battery after every route or stage change and read the whole set of rows.
- Board-size selector fixed (this pass, shipped): the value cells composite **shared** digit
  tiles - units `0x4E6A74` (九: 9x9 + 19x19) and `0x4E6E74` (三: 13x13); tens `0x4E7074` (十:
  13 + 19), blank `0x4E6C74` (9x9); units OBJ at (175,2) <- VRAM 0x10400, tens OBJ at (143,2) <-
  VRAM **0x10600**. `十九` owns no cell, so an `NxN` label is impossible and the 19x19 plate read
  `19X9` after pass 24. `tools/gfx_matchlabels.py` now paints bare digits - 九 -> `9`,
  三 -> `3`, 十 -> `1` (3 rows: `5139060`, `5140084`, `5140596`), matching JP 九/十三/十九.
  Verified cold on the shipped build (`tools/routes/match_setup.txt` f11200/f14080/f15340,
  `work/qa/shots/p38/sizes_z4.png`): `9 / BOARD`, `13 / BOARD`, `19 / BOARD`, dot and chrome
  unchanged. Sizes ARE selectable - d-pad RIGHT to the 盤面選択 dot, A, DOWN, A - pass 23's
  "arrows change no cell" was measured with the cursor still on the top dot (corrected in
  `docs/re/multiplayer.md`). Earlier sections that write the plate as `9X9` describe pass-24 art
  and are superseded. Build sha1 `fb650364…`.
  Not re-checked: the link-menu path that reuses the 九 block (same windows/records, so it should
  render identically), and the komi/handicap value cells, still Japanese.
- Glossary audit: `glossary.md`'s **Characters** and **Places** tables were still the empty
  template placeholders, so "names match the glossary exactly" had nothing to check against.
  Filled both from the shipped text - 16 characters (Sai, Akari, Hikaru, Akira, Shindou, Touya,
  Meijin, Kaga, Tsutsui, Mitani, Kaneko, Kishimoto, Heihachi, Ishikawa, Inoue) and 2 places
  (Kutsuwa, Kaio junior high), JP forms read back out of the text TSVs, not guessed. A fuzzy
  sweep of all 1369 unique EN words in `text/*.tsv` against the glossary found no misspelled
  name - only ordinary English morphology (`plays`/`point`/`opponent`). Trap recorded: the
  upstream `docs/re/hikago/hikago.xml` has one speaker tag spelled `Tsitsui`; the ROM text only
  ever says Tsutsui (58 occurrences), so the typo must not be copied into new labels.
- Catalogue rows added for the two gaps the visual pass surfaced: `gfx.title.brushkanji`
  (`kept-jp`, decisions.md #8) and `gfx.name.keypad` (`out-of-scope`, kana input method);
  `docs/text-index.md` regenerated with `tools/textindex.py --md`.
- `AGENTS.md`: `work/qa/battery.log` marked as a stale gitignored artifact - the log had 13 rows
  while 16 routes exist (boot and archive shots were never logged), so a pass that trusts the log
  silently skips two screens.

