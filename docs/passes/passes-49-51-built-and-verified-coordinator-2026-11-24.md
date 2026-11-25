## Passes 49-51 built and verified (coordinator, 2026-11-24)
- Build `build/Hikaru no Go (English).gba` sha1 `e7824c6cf9465f5719777cb44fea5193be32349c` (free now
  `0x7fc78b`), `emu.py --smoke` ok (final frame has content), `tools/bps.py make` ->
  `dist/hikago_english_incomplete.bps` 199249 B sha1 `3db6656bbcc411a9f32b92270763fc5e70f4b460`,
  self-verified round-trip (base crc32 `5A6C7537` -> result crc32 `DBCA8C6D`).
- `tools/qa_shots.py` battery, 18 rows: SAME `boot` `archive` `title` `modes` `hub`; DIFF `name_entry` 2436,
  `name_warn` 2173, `options` 2457, `crt_record`/`record_games`/`record_details` 5392, `match_setup` 10230,
  `multiplayer` 10090, `freeplay` 1951, `match_tabs` 3937, `komi_values` 9338, `hcap_values` 9350,
  `beginner_page` 9962. Against the pass-48 baseline the only movers are `komi_values` (+352),
  `hcap_values` (+352) and `beginner_page` (+1504) - exactly pass 51's `ON`/`OFF` value cells, which live on
  those three screens too; every other row is byte-for-byte unchanged.
- Built-ROM beginner page read by eye (f013400, `work/qa/p51build/crop.png`): `ON` over `COUNT`, the big
  `OFF`, `OFF` over `WARNING`, green `GAME SETUP` centre, `TERRITORY` / `NONE` / `HELP` - one cap family,
  no JP-drawn Latin left in those cells. Cosmetic only, pre-existing, not caused by pass 51: the `HINT`
  label and its `NONE` value sit flush against each other (`HINTNONE`) - cell pitch, logged in case the
  user wants a spacing pass.
- The 5 SAME rows read as one montage (`work/qa/shots/same_five.png`): the Konami splash, the 進藤
  brush-kanji title splash (ruling 8, `gfx.title.brushkanji` = KEPT) and the tatami/club room scenes -
  no interactive Japanese art hiding in them.
- `tools/textindex.py --check` clean at 78 rows. The 18-warning state `RankupHunt-2` reported (and its
  rolled-back `--found` writes) was `OnOffStyle` regenerating `patches/gfx_begpage.tsv` mid-flight with the
  index not yet flipped - a dispatch race, not a repo break. Tell later workers to re-check before treating
  a dirty `--check` as a blocker.
- Commits: `0f43e1dcc6` passes 49-51, `55dfac1e80` pass 50 rank-up hunt, `917eb12c54` `mgba_sav` tests.

