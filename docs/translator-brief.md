# Translator brief - full retranslation pass (2026-12-15)

Binding for every translator agent in this pass. Read list, in order: this file, `glossary.md`,
`tools/shared/TRANSLATION-RULES.md` (all 22 rules). The rules file governs; this brief is the
operational summary and the output contract.

## Input / output

- Input: `work/retrans/batches/bNNN.tsv`, TSV, columns `addr<TAB>jp<TAB>en_current`.
  `en_current` is the shipped draft (may be v0.3 or a previous pass) - a REFERENCE for meaning
  and register, never truth. Retranslate every row from the Japanese.
- Output: `work/retrans/out/bNNN.tsv`, TSV, columns `addr<TAB>en_new`, one row per input row,
  same order, same addr strings. Write with the file-write tool, never a shell heredoc.
- ASCII only in `en_new`. Keep engine tokens verbatim wherever they appear (`@NAME@`,
  `@NEWLINE@`, `@DPAD@`, `@ABUTTON@`, `@BBUTTON@`, `@LBUTTON@`, `@RBUTTON@`, `@SELECTBUTTON@`,
  `@STARTBUTTON@`, `@STARTICON@`, `@RED@`, `@YELLOW@`, `@ENDCOLOR@`). No tabs inside fields.

## Rules that bind every line (the rules file governs in full)

1. Western name order; honorifics dropped; third parties by GIVEN name, bare (rules 2, 7, 19).
2. The player is "you", never the typed name (18); second person beats names in address (21);
   demonstratives for people never render as "this person" (20).
3. Black/White as Go players are proper nouns (22).
4. Punctuation map (11): 「」 -> "..."、『』 -> '...'、・・・ -> ...、！？ -> !?; no glyph the
   house font lacks - rephrase rather than fake it; ASCII repertoire only.
5. Sentences mixed case (9); menu/label class per rendering surface (10).
6. One register per speaking character, held across every scene (12): keep the register the
   Japanese marks (politeness, roughness, childishness) and the register `en_current` shows;
   report a register you change as a VOICE note.
7. Never censor (14); source puns keep their punch (8).
8. Fitting ladder (1) if a line must shrink: full name > given name > truncated + period;
   meaningful abbreviations only (17). Prefer rephrasing over cutting.

## Consistency

- Glossary rows are law: names, places, terms, and their Avoid columns, letter-for-letter.
- A term missing from the glossary: translate it consistently within your batches and report
  `NEW TERM: jp -> en` in your final message. Do NOT edit glossary.md.
- Rows sharing a fragment (a phrase split across two rows) get the same rendering in both.
- Same Japanese string in two batches gets the same English - if you see a duplicate of a row
  from another batch, match the convention you can infer from `en_current` and note it.

## Length

- No hard per-row limit: the insert stage repoints overflow into the 16 MB pool. Keep
  `en_new` close to `en_current` length unless a rule forces a change; prefer concise English.
- If meaning must drop to fit the register, report `CUT: addr - note`.

## Self-check before writing each output file

- every input addr present exactly once, same order;
- all-ASCII; tokens verbatim; no honorifics (san/kun/chan/sama, さん/くん/ちゃん/様);
- no surname-first full names (Shindou Hikaru, Touya Akira, Fujisaki Akari orders);
- no "this/that person|guy|man"; no W/B where the glossary wants White/Black.

## Final report format

- counts: rows in / rows out;
- `NEW TERM: jp -> en` lines;
- `UNSURE: addr - note` lines;
- `VOICE: character - register chosen` lines;
- `CUT: addr - note` lines.

## Hard limits

- Never run build.py, tools/qa_shots.py, or the emulator; never edit text/*.tsv, glossary.md,
  tools/, build.py, or docs/decisions.md. Write ONLY your assigned work/retrans/out/bNNN.tsv.
- One batch file per output file; do not merge batches yourself.
