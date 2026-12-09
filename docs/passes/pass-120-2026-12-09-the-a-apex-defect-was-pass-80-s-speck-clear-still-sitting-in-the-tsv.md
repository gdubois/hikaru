## Pass 120 (2026-12-09): the A-apex defect was pass 80's speck clear, still sitting in the TSV

**Measured.** The user's `erase_data.ss0` still showed the tops of the A's missing after pass 119
rejected a re-typeset. Probing the built ROM cell by cell (`tools/mgba_run.py` paint probes over
`0x3C28E0-0x3C29C0`, decoding every 32-byte block as a 4bpp glyph) found two blocks whose shipped
bytes are not an A at all:

| block (decimal) | on-screen cell | shipped `new_hex` decodes as |
|---|---|---|
| 3942660 | DATA's A (x120, y56-63) | eight identical column pairs `01001001` - legs only, no apex, no crossbar |
| 3942820 | ERASE's A (x80, y56-63) | diagonal garbage `11001011…` - a fragment of some other glyph |

The neighbouring A blocks (e.g. 3942628) carry the correct glyph: three `00111100` apex rows,
three leg rows with the counter, crossbar `01111110`, splayed feet `11000011`. `rom == new_hex`
at all three offsets, so the stage wrote these bytes: the defect is in `patches/gfx_labels.tsv`
itself, not in the runtime and not in the atlas.

**Cause.** Pass 80 generated these rows with `gfx_labelbands.py` and then "hand-cleared at byte
level": letter specks on the rule lines were zeroed **by nibble** (letter index `1` only) across
row bands. Two of those bands cut across the two A cells and nibble-cleared their apex rows -
the clear was aimed at specks on y32/y67-68/y103-104 but the blocks are stored +4 into the cell
grid, so the cleared band landed inside the glyph. Pass 119's probes looked at the runtime and the
VRAM map and never re-read the TSV against the shipped ROM bytes; that is why four dead
measurements missed it.

**Fix.** `patches/gfx_labels.tsv` rows 3942660 and 3942820: `new_hex` replaced with the correct
A block copied from row 3942628 (`0011110000111100001111001001100110011001100110011011110111000011`).
`old_hex` (the JP base bytes) untouched; no tool change - the generator's output was never the
broken part, the manual post-edit was.

**Proof.**
- Cold boot, `tools/mgba_run.py build/… --frames 5900 --route tools/routes/options.txt --shot 5900`;
  whole-screen diff against the pre-fix shot: 73 px, bbox (80,56)-(127,63) - exactly the two A
  cells, nothing else moved.
- Zoom crop of the word row: both A's render apex + counter + crossbar + feet, same shape as the
  untouched reference A in the same word.
- `tools/shared/tools/pillalign.py <shot> docs/qa/pillboxes.tsv`: `options menu 3 rows, indents
  1,1,1 spread 0 ok` (the EMPTY/OFF-CENTER rows are other screens' pills measured against the
  options shot; pre-existing noise, exit 1 from those only).
- `python3 -X utf8 tools/check.py`: 361 passed, 6 skipped, including the
  stage-row-vs-built-ROM gate.

Closes the "options DATA / ERASE DATA apex clip" open bug carried since pass 117.
