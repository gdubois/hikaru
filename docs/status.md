# Status

## Done
- Step 0 (repo setup): template, tools (skill.py, tbl/bps/romdiff), pre-commit hook (`core.hooksPath tools/hooks`), `rom.sha1` pinned (4 dumps), build.py + tests/test_text_patch.py identity test (base JP + `patches/hikago_v0.3_text.bps` == English v0.3 sha1), mesen (MesenQA AppImage + vendored dotnet 10.0.15), gba_bios, smoke boots the original ROM (KONAMI splash, frame 540).
- Recon head start: existing patch is open source — vendored to `docs/re/hikago/` (hikago.xml = all strings + pointer addresses; graphics/*.bmp = redrawn labels; menu.act).
- Phase 1 recon: SJIS (shift_jis) + 4-byte GBA pointers confirmed; pointer table `text/jp_ptrs2.txt`; free space 14 KB at 0x7FC739; graphics-text survey in `docs/re/graphics.md`; leftover JP list in `docs/re/untranslated.md`.
- Phase 3 identity build: `build.py` = base JP + v0.3 bps, sha1-gated by tests/test_text_patch.py.
- Phase 4 second-set text: `tools/text2.py` (extract/insert/selftest, 5-col TSV `text/untranslated.tsv`, 103 rows incl. repoint-to-free-space when en overflows a record, pointers verified before repatch). All HUD/gallery/menu/tsumego strings translated; score templates keep full-width digit bytes in place (`Black ２４ pts`). Only remaining JP runs are 3 known false-positive mid-record junk runs (ペ機/ヂ喫/麹高メ, `+1` pointers). `build.py` now applies the text2 stage; smoke boot ok (final frame has content); round-trip + overflow tests in tests/test_text2.py.

## In progress
- Phase 6 graphics (agent `Phase6Graphics`, RUNNING, second pass dispatched):
  tile/OBJ-drawn menu chrome → English. Deliverables when it lands:
  `work/gfx/retile.tsv` (offset/old_hex/new_hex, equal-length in-place) +
  `work/gfx/notes.md` + proof screenshots under work/gfx/. I then integrate:
  new build.py stage after text2 applying retile.tsv, check + smoke + shots.
- RESUME NOTES (if session restarts): full technical findings incl. the cracked
  OBJ-chrome encoding, offsets, ruled-out routes and the per-label recipe are in
  `docs/re/graphics.md` §Menu chrome. Worker brief = this status + graphics.md;
  re-dispatch a `task` agent with those two docs + "finish every label on
  options/archive/multiplayer/setup screens, verify each by screenshot".

## Next
- Phase 6 integration: apply work/gfx/retile.tsv in build.py (new stage after
  text2), re-run check + smoke, screenshot every fixed screen from states.
- Phase 7: romdiff vs v0.3 — review change ranges; commit.
- Phase 8 QA tour: qa_gate/jp_left/textcover + sheets over title, menus, match,
  tutorial; then user playtest.
- Phase 9 release: bps (patch + README zip only).

## Recent (committed 0d4c0110)
- Rows 104-107: save-corruption/integrity/uninitialized messages + ゲーム開始
  (in place, ptrs 0x2D5038/58/A4, 0x2D4FA4). jp_left limit-9000 had missed them;
  full scans in work/re/jp_ptrs_*_full.txt. Tutorial JP leftovers = dead tails
  (upstream XML covers 0x2D52A0+/0x2D59C8+; 0x2D08 block unreferenced) — see
  docs/re/untranslated.md. tools/tilefind.py + tools/routes/* committed.
- Phase 5 verified visually: Yes/No popup, dialogs, HUD fit; gallery tabs gated
  by story progress (rank/gallery names check in Phase 8 tour with real save).

## Open bugs
(none)

2026-11-21: review map live: text/script.tsv (3519 JP=>EN rows) — edit `en` column, rebuild; see docs/re/text.md §Script review. Generator tools/scriptmap.py; staleness gated by tests/test_scriptmap.py.
