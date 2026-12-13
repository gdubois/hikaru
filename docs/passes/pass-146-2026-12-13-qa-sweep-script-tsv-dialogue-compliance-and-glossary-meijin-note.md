## Pass 146 (2026-12-13) - QA sweep: script.tsv dialogue compliance and glossary Meijin note

The status Resume queued "text QA sweep next" after v0.7.10. The sweep normalises
`text/script.tsv` dialogue to the binding 14-rule set (Western name order, full-width
punctuation map, speaker/line-break token hygiene). The textreview binding gate is the
arbiter; it went from 2 binding unwaived to 0 over 3738 strings.

## The sweep

424 rows rewritten (425 insertions / 425 deletions counting the one glossary line).
Representative shapes: score templates keep their full-width digit slots
(`%s / %d moves / %s`), ellipses attach to the preceding word
(`The new student...↓can he see me!?`), komi stays lowercase mid-string. No byte-level
ROM edits - this is text-pool content only, applied by `tools/text2.py insert` in build.py.

## Verification fixes (found while gating)

- `stray:127` (0x270769): `Huh? ...Who's` carried a space before the ellipsis dots; the
  file convention attaches ellipses, so the space was dropped (`Huh? Who's`). The JP ・・・
  trailing-off is carried by `Huh?` / `!?` instead.
- 0x280270: `the kid that fell Akira` -> `the kid that beat Akira` (勝った = beat). Same
  byte length, no repoint.
- 0x280319: `Komi is -10.5` -> `The komi is -10.5` (the variants gate exempts string-initial
  capitalisation only, and komi is lowercase in the other 28 rows); the を particle in the
  JP column was restored after an edit typo dropped it.
- `glossary.md`: the Meijin row now reads "title used as a name for Kouyou Touya (塔矢行洋,
  western order per rules 2); romanisation matches the shipped line 3281".

## Verification

- textreview binding gate: 0 binding unwaived (3738 strings, 118 findings, 18 waived).
- check.py: 428 passed / 9 skipped.
- build.py: sha1 191f5280, free 0x812f3a after the text stages.
- smoke (WSL): final frame has content. Native Windows cannot launch the Mesen AppImage
  (WinError 216); the emulator gates run under WSL Ubuntu.
- Scope note: dialogue is font-rendered from the text pool (validated by text2 encoding +
  build free-space + the textreview rules), not drawn tile graphics, so the drawn-text
  battery/screencheck do not cover it. On-screen confirmation of a rewritten line would need
  a route to a dialogue scene; none is in the standard route set.

## Traps paid

- File modes: this Windows host reports 0o666/noexec for every worktree file, so the commit
  tool records 100644 for any content-changed file. script.tsv and glossary.md were legacy
  100755 (Linux-era) and now sit at 100644 like every file committed here since (the pass
  144/145 entries, gfx_options_p145.py). Cosmetic - data files are never executed and the
  Windows worktree cannot express the exec bit.
- The file-edit tool needs whole-line finds in this TSV: a partial-line (substring) find
  reports success but writes nothing. Match full tab-delimited lines.