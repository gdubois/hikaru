## Pass 198 - banner ink landing

Slice: land pass-195's proven warn-banner ink ruling. The subagent proved it on scratch
(`work/gfx/p195`: candidate 5-row TSV + applier + pixel/vision gate) but left the stage file
uncommitted and its landing shape (a separate last stage) unbuilt here.

## What was on disk when this slice opened
- `patches/gfx_marquee.tsv` rows 5234348 and 5234860 (chunks 9 and 11) carried trailing-zero
  corruption from mis-copied whole-line edits during the pass-195 landing attempt: new column
  518/517 hex chars instead of 512, extra `0`s appended past the canvas. Rows 5234604, 5235116
  and 5235372 already carried the candidate bytes.
- `tools/gfx_marquee.py` still painted message B at ink index 9 - the superseded verdict.
- `patches/gfx_banner_colour.tsv` existed uncommitted, a duplicate of the candidate.

## Landing shape (decision)
Fold the ink into the marquee stage instead of shipping a second stage over it: the five rows
5234348-5235372 carry the candidate new column verbatim (old column stays the JP base slice,
which is what the chain sees at apply time), and the painter's ink ruling moves with it
(MSGS B fg 9 -> 15, docstring re-ruled with the pass-195 measurement: body nibble 15 dominant,
9 only the core highlight). The separate stage file is demoted to
`work/gfx/p195/gfx_banner_colour_dropped.tsv`; build.py never wired it.

## Repair method
Both corrupted rows replaced whole-line: the current line dumped verbatim to `work/tmp_fix/`,
the target line (`off` + JP old + candidate new) dumped from the candidate, both read back with
`:raw`, one whole-line find/rep each. Hand-counting zero runs is banned on this route - three
earlier attempts failed on transcription; a whole-line replace from a verbatim dump cannot drift.

## Verification
- All five rows: new column byte-identical to `work/gfx/p195/candidate_banner_colour.tsv`,
  512 hex chars; old column == the JP base slice (the build applies clean).
- `pytest tests/test_gfx_marquee.py tests/test_banner_colour.py -q`: 5 passed - painter and TSV
  back in step on nibble 15.
- `build.py`: sha1 `e55efce1ecf9d6c3553e80b57d3f3b2471eb71d0`, byte-identical to the subagent's
  proven `scratch_colour.gba`, so the shipped ROM is the proven one.
- Vision: `tools/routes/name_warn.txt` f8400 on the built ROM
  (`work/qa/p198/Hikaru_no_Go__English__gba_f008400.png`, read with vision): "NO NAME HAS BEEN
  ENTERED" in orange-red monoline, legible, keypad and name field untouched.

## Artifacts
- `work/tmp_fix/row9_cur.txt`, `work/tmp_fix/row9_new.txt` (repair dumps);
  `work/qa/p198/` (vision shot); `work/gfx/p195/gfx_banner_colour_dropped.tsv` (demoted stage).