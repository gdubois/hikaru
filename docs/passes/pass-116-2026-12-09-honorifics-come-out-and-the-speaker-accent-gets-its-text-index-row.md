## Pass 116 (2026-12-09): honorifics come out and the speaker accent gets its text-index row

User ruling 2026-12-08: **remove all honorifics** - the v0.3-era "keep -san/-sensei/-kun"
ruling (decisions.md 3) is superseded. Same session: the yellow speaker-name accent
(`patches/gfx_dlgnames.tsv`, pass 114/115) needed its text-index row or the catalogue gate
failed; both land in this release (v0.7.5).

## Honorifics sweep

- Rules rewritten in the shared package (`tools/shared` @ `deee0a3`, gba-re-tools):
  - rule 7 is now **drop** -san/-kun/-chan/-sama/-sensei/-senpai even where the source carries
    them; the name form is the bare name rule 2 selects.
  - rule 2's honorific-attached example, rule 18's "with or without an honorific", rule 19's
    "with the honorific the source carries" and rule 20's bullet all reworded to bare names
    (`進藤くん` renders `Hikaru`, never `Shindou` or `Hikaru-kun`).
- `docs/decisions.md` 3 flipped to **Drop**; `glossary.md` rulings line, the あかり row
  (`Akari`, never `Akari-chan`) and the イノウエ row (`Inoue`) follow.
- Sweep tool `tools/drophon.py`: rewrites column 4 (en) only - column 3 records the pre-patch
  string and is never touched - and prints every changed row for the audit trail.
  Result: **28 rows in `text/script.tsv`** (e.g. `Kaga-kun?` -> `Kaga?`, `Heihachi-san?` ->
  `Heihachi?`), 0 in `text/compliance.tsv`, 0 in `text/untranslated.tsv`. Every length only
  shrinks, so no repack was needed.
- `tools/textreview.py --check` unchanged by the sweep (its findings are the pre-existing
  GAME/OV banner and punctuation families, not name forms).

## The speaker accent's catalogue row

`tools/check.py` failed two tests: `test_index_agrees_with_the_stages` and
`test_probes_can_record_findings` (which rolls back and re-raises), both because
`gfx_dlgnames.tsv` writes four 2-byte palette words - BG bank 0 entries 3/7 of the two scene
banks at `0x323d10`/`0x325d80` (violet `0x71af` -> yellow `0x7fe0`), addresses
`0x323D16/0x323D1E/0x325D86/0x325D8E` - and no text-index row covered them. Added
`gfx.dlgname.palette` (ranges = the four words, status shipped) and regenerated
`docs/text-index.md` (`textindex.py --md`; `test_markdown_view_is_current` gates the view).

## Housekeeping

- `tests/test_text2.py` carried a stale **staged** copy of two tests that HEAD already holds
  (index-only duplicates); `git restore --staged` cleared it - worktree was already correct.
- `patches/gfx_options_underline_hook.tsv`: missing final newline restored.

## Verification

- `python3 -X utf8 tools/check.py`: 348 passed / 6 skipped.
- `python3 -X utf8 tools/smoke.py`: ok on the 16 MB cart.
- Battery `tools/qa_shots.py` on `fe9c0c90`: 21 shots, kana gate matches all 21; the DIFF set
  is exactly the translated screens (options 4718 px, match_setup 11951 px, name_entry 11308
  px, freeplay_panel 754 px - the side-panel pair reads clean), boot/archive/title/modes/hub
  SAME as the kept-JP record.
- Build sha1 `fe9c0c90…`; released as v0.7.5 (`dist/hikago_en_gfx_addendum_v0.7.5.bps`,
  cumulative from the JP base, self-verifying).
