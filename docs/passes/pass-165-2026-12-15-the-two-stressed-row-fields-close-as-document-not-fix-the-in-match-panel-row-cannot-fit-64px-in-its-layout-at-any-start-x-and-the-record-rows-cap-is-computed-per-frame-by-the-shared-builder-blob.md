## Pass 165 (2026-12-15) - the two stressed row fields close as document-not-fix: the in-match panel row cannot fit 64px in its layout at any start x, and the record rows cap is computed per-frame by the shared builder blob

Slice owner: RowFields. Read-only on the committed build `de313304...6410` (sha1 verified). Probes and
shots under `work/gfx/p165/` (`oam_writer.py`, `oam_dump.py`, `zoom_row.py`, `decode_map.py`,
`scratch_b13.gba`). Feeds the known-limits bullet of the resume block.

## Surface A - in-match right panel name row: needs-art-repaint, and even repainting cannot fit
| Element | Source | Value |
|---|---|---|
| Glyph start x | printer code constant, shared by all panel rows | x195, 8 px pitch |
| Stone icon | separate OBJ, art | x178-190 |
| Field right edge | panel art (inner border) | x234; screen edge x240 |
| Glyph count | the printer already draws all 8 (p163 f19500: F clipped mid-glyph at x239) | 8 |

8 half-width glyphs = 64 px vs ~40 px field. The start cannot move left (stone icon + border art at
~176, which caps the best case at ~58 px), and the pitch is printer-wide. JP 4-kana names (~36 px)
fit today and render sanely (`shots_match_kana/...f019500.png`). Verdict: an 8-glyph name cannot fit
this row's layout at any start x; the only shapes left are art repaint of the whole panel band
(still short of 64 px) or a per-row pitch override in shared printer code (the falsified surgery
class). Document.

## Surface B - record Name/Rank row: the cap is computed per-frame, not stored
| Step | Address | What |
|---|---|---|
| rich name buf | wram `0x0200B154` | `Name ABCDEFGH\0\0` (pass-160 hook) |
| scene block | `0x080725B8` | 3-word+1-byte copy to DFF8; `bl 0x28424` |
| DFF8 fill | `0x08025024-0x0802504A` | 0xFF fill of `0x0200DFF8` (256 B) |
| row builder | `0x080251C8-0x0802538C` | descriptor +0x08=DFF8, +0x0C=13, +0x12=7, +0x16=28; calls `0x080725B8` at `0x25386`; calls row-renderer `0x08028560` at `0x25298` |
| creator | `0x08028424` | stores fields at `0x284F6-0x28520` (watch-confirmed r4=`0x02010894`, +0x12=7 at f6144) |
| converter | `0x08028A64` + classifier `0x08028C50` | segment scan; special chars advance +2 |

The glyph cap is computed per frame by the shared builder/creator/converter blob - not a table, not a
constant, not the 73 px field, not the save length. The `+0x12` count field is NOT the lever:
`scratch_b13.gba` (0x28508 `40 46` -> `0D 20`, force 13) is masked every frame by the builder rescan
(`shots_b13/...f007500.png` still shows `Name AB`). The same blob renders the name-entry 8-glyph band
and other row types, so the ruling-39 / pass-100 precedent applies (row geometry rebuilt per-frame in
wram; no ROM byte carries the clip; the withdrawn `0x285BE` trampoline falsified this surgery class).
Document per the ruling-42 class.

## Proofs and regressions (committed build)
- Kana regression both rows sane: `shots_rec_kana/...f007500.png` (`Name ああ`),
  `shots_match_kana/...f019500.png` (4 kana fit the panel); zooms `zoom_rec_kana.png`,
  `zoom_match_kana.png`.
- A geometry proof: `zoom_match_rows.png` (8 glyphs drawn, F clipped at the edge; the stone art pins
  the start).
- B no-lever proof: `shots_b13/scratch_b13_gba_f007500.png` + `zoom_b13.png`.
- Draft TSV `work/gfx/p165/stage_draft.tsv`: zero shippable rows; rejected candidate offsets with
  OLD bytes read back from the committed build; the neutrality argument is vacuous - any future
  authored segment-scan fix must re-argue JP neutrality because JP runs the same builder.

## Dead ends
- Watchpoints on seed row `0x02010894+0..0x16` from boot: fields written once at scene construction
  (f6144), never per-frame - the cap is not a stored count.
- `0x0200E000` watch: only the `0x744C` clear + 0xFF fill, not the row line.
- Static full trace of the builder scan loop abandoned at budget; runtime watches + the masked-patch
  experiment resolved the cap origin instead.
- The first bl-xref scan compared file offsets against `0x08xxxxxx` (never matched); fixed offsets
  gave the xrefs above.

## Consequence
Both 163 defects are known limits, not shippable fixes: the resume block gains the limits bullet
(e). The name band (entry scene) and the save/RENAME seed path remain the 8-char surfaces.
