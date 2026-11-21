# Status

## Done
- Step 0 (repo setup): template, tools (skill.py, tbl/bps/romdiff), pre-commit hook (`core.hooksPath tools/hooks`), `rom.sha1` pinned (4 dumps), build.py + tests/test_text_patch.py identity test (base JP + `patches/hikago_v0.3_text.bps` == English v0.3 sha1), mesen (MesenQA AppImage + vendored dotnet 10.0.15), gba_bios, smoke boots the original ROM (KONAMI splash, frame 540).
- Recon head start: existing patch is open source — vendored to `docs/re/hikago/` (hikago.xml = all strings + pointer addresses; graphics/*.bmp = redrawn labels; menu.act).
- Phase 1 recon: SJIS (shift_jis) + 4-byte GBA pointers confirmed; pointer table `text/jp_ptrs2.txt`; free space 14 KB at 0x7FC739; graphics-text survey in `docs/re/graphics.md`; leftover JP list in `docs/re/untranslated.md`.
- Phase 3 identity build: `build.py` = base JP + v0.3 bps, sha1-gated by tests/test_text_patch.py.
- Phase 4 second-set text: `tools/text2.py` (extract/insert/selftest, 5-col TSV `text/untranslated.tsv`, 103 rows incl. repoint-to-free-space when en overflows a record, pointers verified before repatch). All HUD/gallery/menu/tsumego strings translated; score templates keep full-width digit bytes in place (`Black ２４ pts`). Only remaining JP runs are 3 known false-positive mid-record junk runs (ペ機/ヂ喫/麹高メ, `+1` pointers). `build.py` now applies the text2 stage; smoke boot ok (final frame has content); round-trip + overflow tests in tests/test_text2.py.

## In progress
:- Phase 6 graphics, remaining screens: options (名前変更/バックアップ初期化/終了),
  multiplayer, match-setup, in-match action bars and Sai's bubbles. The archive screen
  is done and shipped (pass 6 below) — same tool and recipe apply; those screens' label
  blocks are still unlocated, use the screenshot-diff-a-zeroed-scratch-ROM trick.

## Next
:- Phase 6 remaining screens (see In progress); in-match strings may live inside
  LZ77 blocks (パス SJIS absent from the ROM) — needs decompress/patch/recompress.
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

## 2026-11-21 (pass 6, main session) — ARCHIVE SCREEN CRACKED AND SHIPPED
- Encoding solved: these labels are plain **4bpp chunky OBJ tile blocks** (8x8 tiles,
  4 B/row, low nibble = left pixel) loaded verbatim into OBJ VRAM at screen entry. The
  earlier dead ends (glyph atlas at 0x3C1E44, HG descriptor, "software blitter") describe
  the plate/gradient art, not the labels; the renders looked like noise because the block
  tiles are row-major over the tile grid while the drawn image is row-major over pixels.
- Shipped rows (`patches/gfx_labels.tsv`, 6 blocks x 256 B, in-place): 対局記録 -> RECORDS,
  個別データ -> DETAILS, 棋譜 -> GAMES, 終了 -> END.
- Tooling: `tools/p6_labels.py` (label + preview PNG + TSV row + --apply),
  build.py gfx-label stage (asserts the old bytes still match, fails loudly on drift),
  `tests/test_gfx_labels.py` (codec round-trip + tile-order regression + table shape).
- Verified: `tools/check.py` 8 passed; build sha1 `739bd194b70b45c19f305c4d2aca12981df1c120`;
  `emu.py --smoke` ok; `work/qa/p6_build1/f001550.png` shows all four labels in English.
- Glossary filled in (rulings + the four chrome terms).
- Polish open: the RECORDS title strip is white (ink index 7) on a light plate, lower
  contrast than the JP dithered original; only cosmetic, no two-tone outline implemented.
