## Pass 100 (2026-12-07): the name clip is the runtime row geometry and no ROM byte carries a scale flag

Route `kifu_saved` (saved-record summary, f43500), scratch ROMs `work/gfx/p100/`. Follow-up to
pass 98 and ruling 39's queued engine slice (status "Next" improvement 8: widen the field or
shrink the row font for the kifu-summary name row).

## What was done

Full engine trace of the name-row draw (`docs/re/kifu-name.md`): record pointer `0x67888` ->
string slot `0x679f8` (pass 98), object instantiation `0x28424` (f13094), per-frame row blit
`0x5DB0`/`0x5F08` through printer `0x28590`, per-object bounds `+0x12`/`+0x16` measured by
`0x28a64`. Probe series in `work/gfx/p100/` (string pokes `poke_af88`, repointed full name `s2`,
bound pokes `poke_long`, `poke_widen`, `s3`), all at f43500.

## Finding (why nothing shipped)

1. **The clip is the band, not a code constant.** The printer's code caps (char/width immediates,
   `#0x3f`) and the per-object measured bounds (14 / 56 for a 14-char name) are all above the
   observed ~12.6-char clip. Decisive: the repointed 14-char string (`s2/scratch2_gba_f043500.png`)
   still clips with a vertical mid-glyph cut at x~184 - a row-width clip, not a NUL or count stop.
   The field (~139 px, x45..x184) was sized for the JP full name (6 fullwidth = 12 cells).
2. **Widen-the-field is not a TSV row.** The field width lives only in the wram row table
   `0x0200551c+0x7c`, rebuilt every frame from the record by `0x5DB0`/`0x5F08`; a boot-to-build
   watch shows no ROM-blob copy into it (first nonzero writes at f8108 from per-frame code,
   pc `0x005EE2`). There is no ROM table for this screen to patch, and widening the map span would
   push the row into the card art - a layout change, not a same-length byte swap.
3. **Shrink-the-font has no patchable flag.** The blit supports per-object scale (bit2 of the
   object's `+0x1a` selects 8 vs 4 vs `0x10` tile rows; two half-width glyph tables, stride 32
   `0x0806CF7C` vs 128 `0x0808A584`), but bit2 is set at instantiation from the per-frame row
   entry, not from any ROM byte; flipping it screen-wide would shrink the other three card rows,
   which the task forbids regressing.

So no stage TSV (new `gfx_kifuname.tsv` or existing) can make the full name render, and none was
added; `build.py` is untouched. Ruling 39 stands (v0.3 single tokens) until an engine change lands:
rebuild the name row's layout in code (widen the row entry + map span, or wire a per-row scale flag
through `0x5DB0` -> `0x28424` -> `+0x1a` bit2), proven on a scratch ROM.

## Addendum: the trampoline probe stage was written, then withdrawn

A stage implementing the bit2 code hook (`patches/gfx_kifuname.tsv`: BL hook at `0x285BE` ->
stackless trampoline in the `0x7FC7A0` cave ORing bit2 into `+0x1a` on string-pointer match) was
written and wired into `build.py`, then WITHDRAWN after falsification probes: with a minimal
trampoline that only repeats the original two instructions (`work/gfx/p100/Minim/`, `Minim2/`,
trampoline at `0x7FC7A0` and at `0x7F1F04`) the name-entry screen is black at f4030, while the
no-hook control (`Bclean/`, string relocated to `0x7FC7C0`) renders normally - ANY code hook on the
printer path breaks that screen, mechanism unknown (suspect a runtime check/copy of the code
window). Final state: TSV deleted, `build.py` line removed, nothing ships. The falsification shots
and the calibrated THUMB BL encoding are recorded in `docs/re/kifu-name.md`.

## Acceptance deltas

- No before/after pair showing the complete name exists, because no patch ships; the "after" state
  is identical to the before by construction. Cited for the record: JP full name fits
  `work/gfx/p97/Hikaru_no_Go__Japan__gba_f043500.png`; EN token clips
  `work/gfx/p97/Hikaru_no_Go__English__gba_f043500.png`; repointed-name proof
  `work/gfx/p100/s2/scratch2_gba_f043500.png`; mid-glyph cut zoom `work/gfx/p98/row_zoom.png`.
- No pytest: no new invariant to gate (no patched bytes exist).
- No regression elsewhere: no bytes changed, so the card is unchanged by construction.

## Next

The slice needs a code change (row-layout rebuild or per-row scale wiring), not a stage row;
re-scope it as an engine task or leave ruling 39 as the shipped state.