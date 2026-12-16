## Pass 172 (2026-12-15): the NORMAL cell tile-index collision and the CRLF stage trap

Symptom: the beginner_page battery pair showed a block-style word plus a second offset row of
glyphs and stray JP brush ink in the NORMAL cell (screen ~160,2 80x32). Stable across frames
13100-13700, so not an animation artifact.

Measurements that closed it:

- Format: chunky 8x8 decode (`tile_chunky`) of canvas 0x4EDBD4 = clean NORMAL; the same decode of
  the JP bytes = clean brush word; planar (`tile_gba`) decodes of both are near-empty ⇒ the game's
  art is chunky and my decode matches the hardware's.
- Upload: `--find 0x4EDBD4:512` hits VRAM at f13400; a distinctive payload slice (tile 8) sits at
  VRAM 0x10300 ⇒ OBJ window base 0x10200, 32-byte tile stride. The bytes on the ROM reach the
  screen verbatim.
- Cause: the RECORDS row for マル gave its second block a start index of 16 while the first block
  (8x4) already occupies indices 0..31, and the span is 0x500 = 40 tiles. So indices 16..23 were
  overwritten with the ノ column's pixels (landed mid-ーマル on screen = the offset block row) and
  indices 32..39 were never written - the tilemap still reads the JP bytes there (the stranded
  brush ink in the left column). Right-to-left storage means ノ lives at 32..39.
- Fix: start index 32; regenerate `patches/gfx_begpage.tsv`; the live cell reads NORMAL +
  TERRITORY clean (vision on the f13400 crop and the battery pair).

Trap paid for on the way: the generator wrote the TSV with host newline translation, so on Windows
every row landed CRLF and `tests/test_stage_shape.py` (no-CR, three-column hex) failed. Fixed with
`open(..., newline="\n")`; a stage generator must emit LF regardless of host.

Guard: `tests/test_gfx_begpage.py` now asserts each record's block indices tile its span exactly -
no shared index, no holes - the collision class this pass paid for.

Gates: check 449 passed / 9 skipped; battery 21 rows with kana counts 0; smoke green (WSL); build
sha1 `edb852ce7c41f22ae063179c42abc5a0bab4dd78` (the LF regen is byte-identical on the ROM).

Pre-existing defects seen while reading the cell, NOT fixed here (present in pre-fix shots too,
logged in docs/passes/open-bugs.md): a stray garble fragment at screen ~(137-161, 101-107); the
WARNING word squashed to an unreadable stack (3 px set, 7 letters ~41 px in a 32 px box); the JP
left-edge vertical column (x~3-18, y~96-158) with no EN replacement on the built ROM.
