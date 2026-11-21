# Text (recon)

Source of truth: `docs/re/hikago/` (upstream patch source, applied into `patches/hikago_v0.3_text.bps`).

Upstream revisions: `patches/hikago_v0.3_text.bps` is the applied base (matches `rom/Hikaru no Go (English v0.3).gba`). `patches/upstream/hikago-2017-07-18.zip` holds an older `_hikago.ips` (1817 records; 1549 byte-identical to the build, the rest are strings relocated into free space in v0.3). Same translation lineage — do NOT mix wordings.

- Encoding: game text is **Shift-JIS** (2-byte units; ASCII kept), NUL-terminated. Upstream `readText` emits byte pairs to `.sjs` files. `jp_left.py --sjis` works on this game.
- Pointers: 4-byte little-endian GBA pointers (`0x08xxxxxx` → ROM offset − `0x08000000`) in tables; `hikago.xml` lists **3826 `<text pointer="…">`** elements — the pointer locations themselves.
- Long-string overflow: upstream writes replacements into free space `0x7fade0..0x7fffff` (~2 KB, tight) and repoints.
- Control strings (XML token → bytes):
  - `@NAME@` player-name variable; `@NEWLINE@` = 81 AB;
  - `@DPAD@` 84 42; `@ABUTTON@` 87 55 84 43 87 54; `@BBUTTON@` 87 56 84 44 87 54;
  - `@LBUTTON@` 84 47; `@RBUTTON@` 84 46; `@SELECTBUTTON@` 84 48 84 49; `@STARTBUTTON@` 84 4A 84 4B; `@STARTICON@` 84 4C;
  - `@RED@` 87 55; `@YELLOW@` 87 56; `@ENDCOLOR@` 87 54.
- Text is already fully translated in the build. Do NOT re-extract/insert text unless fixing a bug or overflow; if needed, rebuild the tbl around the `hikago.xml` pointer list rather than rescanning.

## Script review + corrections (user-facing)
`text/script.tsv` (generated): one row per string in play —
`en_offset<TAB>max_len<TAB>jp<TAB>en<TAB>ptr locations`. 3519 rows; the 193
unmapped XML pointers are RAM (0x082D…) runtime-composed strings.
To correct text: edit the `en` column and run `python3 -X utf8 build.py` —
`text2.py insert` applies edits (repoints to free space if too long; hard-fails
if the row is stale). Keep odd SJIS glyphs intact — 0x81AB/0x84xx/0x87xx pairs
are game tokens (newline/buttons/colors). Regenerate after editing
`text/untranslated.tsv`: `python3 -X utf8 tools/scriptmap.py`
(tests/test_scriptmap.py gates staleness + byte-identical no-op insert).
