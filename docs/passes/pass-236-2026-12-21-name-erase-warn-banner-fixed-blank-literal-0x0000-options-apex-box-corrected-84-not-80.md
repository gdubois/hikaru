## Pass 236 (2026-12-21): name-erase warn banner fixed (blank literal 0x0000); options apex box corrected (84, not 80)

### Erase warn (test_erased_name_zeroes_slot_byte0 red)

Root cause, re-derived from the writer disassembly, not the pass-194
comment: the stride-1 writer at `0x0801AD68` stores the code's HI byte
at `buf[slot]` (`strb r0, [r2]` at `0x0801AD72`) and the LO byte at
`buf[slot+1]` (`strb r1, [r2, #1]` at `0x0801AD74`). The erase handler
(`0x0801AA80`) loads the blank code from pool `0x0801AA9C`, which was
`0x00002000` - so erasing wrote `0x20` at `buf[slot]` and `0x00` at
`buf[slot+1]`. Pass-194's reasoning ("0x2000 writes 0x00 into the
deleted slot") was backwards: it only zeroed the lo byte. The warn
validator `0x0801ADA4` early-breaks on `buf[0] == 0x00`, which never
fired. The literal's only loader is `0x0801AA80` (xref-scanned
`0x0801A800-0x0801B400`), so changing it is erase-only.

Fix: `patches/nameentry_ascii_hook.tsv` row 109212 and
`tools/build_nameentry_ascii.py` EDITS: `40810000 00200000` ->
`40810000 00000000`. Erase now writes `0x00` at both bytes; the pad
loop pads only slots `< slot`, so the erased slot stays `0x00`.

Vision proof (hard gate, not VRAM): cold `tools/routes/name_warn.txt`
on the rebuilt ROM, f8400 shot - "NO NAME HAS BEEN ENTERED" renders
in orange above the keypad; f7600 shows the emptied field with caret.
`tests/test_nameentry_plate_rootcause.py` 21 passed with
`test_screencheck.py` on the rebuilt ROM.

### Options apex (test_options_apex_passes_on_the_build red)

Not a rendering defect. ASCII-map + pixel dump of the f5900 options
shot: all three A's are identical (apex `##` at x86-87, x128-129,
x146-147; glyph span x84-89 / x126-131 / x144-149). `APEX_CELLS`
first box was `(80, 53, 8, 3)`, whose apex window `[82,85]` misses
the first apex at 86-87; the DATA cells passed only because their
windows caught the D/T top bars. Fix: first box -> `(84, 53, 8, 3)`.
The shipped A tile (`0x3C29A4`, VRAM tiles 1606/1627) is a complete
A with apex rows; nothing in the plate changed.

### Tree state

Source edits only: `patches/nameentry_ascii_hook.tsv`,
`tools/build_nameentry_ascii.py`, `tools/screencheck.py`, this entry
plus its status.md Pass-log line. Build re-run by coordinator
(sha1 c54917da); no qa_shots, no images committed.
