## Pass 234 (2026-12-21): class-A keyboard-flow header hook landed, vision-proven (crt_record + record_details); named-save flow untouched

### Landed

`patches/record_hdr_name_hook.tsv`, built by `tools/build_record_hdr_hook.py`
(replaces the quarantined pass-209/210 `record_hdr_hook.tsv` builder; its
`--debug` probe test now skips). Registered last in `tools/stages.py`
(after `record_hdr.tsv`), frozen tuple extended in `tests/test_stages.py`,
`hdr_name_cave_72900` registered in `docs/re/caves.tsv` and the
`cap7_force_block` chain extended (the gate patch at 0x72602 writes inside
that cave; regions must not overlap, so no separate gate row).

Root cause (traces this pass, `tools/rowtrace.py`, EN build, read-only):
in keyboard flow the dance (0x080725B8, placed by `nameentry_reorder_hook`)
overwrites row-0 BUF (0x0200DFF8) with the bare player name before the
string producer 0x08028424 measures it, so the cached glyph count is the
name length (2) and the draw clips "Name AA" to "Na". The named-save flow
skips the dance (flag byte 0x0200B154 clear) and measures the FILL
template correctly. The clip is at the producer measurement, not the
compose, fill, or draw bound.

Fix: patch the marker-ext cave's first marker check (0x08072602, `bne`
-> `b` to cave 0x08072900). A non-marker BUF on the row-0 address is the
dance's bare name: shift the 9 dance bytes right by 5, write "Name ",
then call the producer with r2 = 0 (descriptor byte2 for row 0). The
marker-ext path would pass r2 = [BUF] word, whose bit1 sets the
producer's vertical-plot flag (first version rendered the string down
the left edge). Other rows keep the original producer call with r2
intact; r0 (BUF) and r1 (flags struct) are preserved through the chain.
80-byte cave; the generator asserts length, literal placement
(0x0200DFF8 at 0x0807294C), and both branch encodings.

### Vision proof (hard gate, cold routes on scratch then build)

Build sha1 `38aadd24bc20ef48bf2e85d6fd7c5b8b2a5fb950` (scratch and
`build/` identical).
- `crt_record.txt` f9600: header reads "Name AA" horizontally, "/Rank"
  right; Total 0W 0L 0D, Tsum. 0, Comp. 0% clean.
- `record_details_keys.txt` f10400 (gate frame): same header, clean.
- `record_panel.txt` f9600 (named save, fresh copy of
  `work/gfx/p140/name8.sav`): "Name AAAAAAAA /Rank", Total 1W 0L 0D,
  Comp. 3% - unchanged; the hook does not fire on the named-save path.

Gates after the last edit: `tools/check.py` 650 passed, 16 skipped.
`tools/rowtrace.py` carries the `--watch` trace additions used for the
measurement (112 insertions).

### Tree state

Committed: `tools/build_record_hdr_hook.py`, `tools/rowtrace.py`,
`patches/record_hdr_name_hook.tsv`, `tools/stages.py`,
`tests/test_stages.py`, `docs/re/caves.tsv`, this entry, status update.
Class A is closed on both gate surfaces. `tools/shared` submodule shows
a dirty marker from the environment; untouched by this pass.
