## Pass 170 (2026-12-15): compliance wave - 24 groups swept, 15 rows unified, the rest whitelisted

## What happened
The b01-b08 retranslation outputs folded into `text/script.tsv` (3232 en rows replaced in place by
`tools/retrans_merge`), and the JP->EN uniqueness sweep that gates the merge ran for the first time
over the folded corpus. It flagged 24 divergent duplicate-JP groups. Ruling per group (decision 49):

- **15 rows unified** (true drift, same surface): terminal punctuation (`Please wait.`,
  `%s +Res.`, `Choose: is Black alive or dead?`), closing speech quotes (`That's a good move!"`,
  `mostly over, right?"`, `game over?"` x3), contraction + majority style on the two Sai tutorial
  lines (`I'll show you how to play,↓…` x2, `Feel the flow of each of my↓moves.` x2),
  `Muuu.` over `Muuu...` (0x31c771), `Hmm, too bad.` over `Hmm, unfortunately.` (0x2ff368),
  and the majority Akari lament (0x314c91 -> `Aww, I can't believe I lost this↓many stones...`).
- **9 groups whitelisted** (sanctioned display splits, recorded in decision 49): record-capacity
  tsumego slots (the short `Correct. If White plays here,` rows sit in cap-30/31 record slots while
  the majority form lives in cap-45 slots - 0x7fdfa5/0x7fe182/0x7fdfe4/0x7fe023/0x7fe085/0x7fe143/
  0x2c0d57), plate-vs-box fitting ladder (0x6705c/0x2fc798, 0x67070/0x7ffcf5, 0x6707c/0x67a10/
  0x2fc747, 0x67b64/0x7fc71d, 0x684d8/0x7fc6f8), name-surface rungs (four name groups plus
  0x7fb151/0x7fc730), prompt-vs-menu (0x2e4dcd/0x2e60bd). Sweep re-run: 0 unwhitelisted
  inconsistencies, empty-JP groups skipped (they are button-glyph rows, not duplicates).

## Measurements and gates
- Build after the corpus edits: sha1 `a75409a16f714f2c1e0e079dfcc838016c750237`.
- check 443 passed / 9 skipped in 30 s; textreview --check: 3738 strings, 0 binding unwaived.
- **Dead measurement**: the first check run after the compliance edits hung ~12 min at 98% CPU and
  reported 2483 audit findings. Cause was not the edits' content but the stale ROM: gap-packed
  strings shift by every en length change, so auditing a pre-edit build against a post-edit corpus
  misaligns every following gap row. Rule: rebuild before audit, never after.
- Visual proof of the reachable string change: win9_record route frame 43099 (pass 107's win-card
  frame) renders `Black +Res.` / `9 Hd.` / `14 moves` cleanly - `work/qa/res151/`.
  `Please wait.` (0x683b8) has no routed surface (known limit d), punctuation-only change.
- Emulator venue corrected in `docs/skill-gotchas.md`: the vendored mGBA bindings are
  `lib.linux-x86_64-cpython-314` only, so smoke, battery and shots all run through WSL Ubuntu,
  not just Mesen smoke (probe kept at `work/probe_mgba.py`).

## Carried forward
- b09 (405) + b10 (101) delivered by RT2b, merge pending with rulings: 0x7fc730 keeps the corpus
  `Kishimoto` (decision-49 rung; RT2b's dup-JP unification to `Kaoru` rejected), and the にぎる
  pair (0x7fb17c / 0x7fb194, shipped as "nigiri") gets retranslated post-merge as
  `I'll take it.` / `Let me take it.`. RT3's b11 (471 gap rows) still running.
- Merge order when b11 lands: fold -> textreview --check -> uniqueness sweep -> build -> audit ->
  smoke/battery (WSL) -> notes.
