# Kifu-summary name row: what clips, and why no TSV row can fix it

Probe pass 100 (2026-12-07), route `tools/routes/kifu_saved.txt` (saved-record summary at
f43500), scratch ROMs in `work/gfx/p100/`. Follows pass 98 (the row draws ONE NUL-terminated
string in place at the JP slot `0x679f8` through the record pointer at `0x67888`; the band edge
clips at ~12 chars). Ruling 39 kept v0.3's single tokens until this engine slice.

## The draw path (measured)

- The summary card's objects are instantiated by `0x28424` (`add_object`), filled around f13094;
  the name object's string pointer lands at `[obj+8]` (store at `0x28512`, wram object base
  `0x02010894`, watched).
- Every frame `0x5DB0`/`0x5F08` walk the object list and blit each row through the generic text
  printer `0x28590`, writing the BG map rows from the wram row table at `0x0200551c+0x7c`
  (12-byte row entries: x byte `+0x7c`, y `+0x7d`, width u16 `+0x7e`, more fields `+0x80..0x83`).
- The printer's per-char loop caps at two per-object bounds in the object: `+0x12` (glyph count)
  and `+0x16` (weighted cell width), both measured from the string by `0x28a64` at instantiation.
  Code-side immediates sit far above: char cap `#0x3f` (63) at `0x286cc`-area and an index cap;
  neither is the observed clip.

## What the clip is

**The band, not a constant.** For a 14-char EN name the object bounds measure 14 / 56 - above the
observed clip - yet the row still stops at x~184. Decisive probe: repoint the record string to the
full 14-char name (`work/gfx/p100/s2/scratch2_gba_f043500.png`) - the draw still clips at ~12 chars
plus a partial 13th glyph cut vertically at the band edge, identical to the shipped single-token
row. A vertical cut mid-glyph at a fixed x is a row-width clip, not a NUL stop and not a char-count
cap. The row's cell-grid field is ~139 px (x45..x184) at ~11 px/char = ~12.6 chars; the JP full name
(6 fullwidth glyphs = 12 cells) is what the field was sized for.

## Why the two sanctioned fixes can't ship as TSV rows

- **Widen the field**: the field width lives only in the runtime-built row table
  (`0x0200551c+0x7c`), rebuilt every frame from the record by `0x5DB0`/`0x5F08`. Watched from boot:
  first nonzero writes at f8108 come from per-frame code (pc `0x005EE2`, lr `0x005DAB`), never from
  a ROM-blob copy - there is no ROM table for this screen to patch. Widening also needs the map row
  to grow into the card art past x184, which is a layout change, not a byte swap.
- **Shrink the row font**: the blit *does* support per-object scale - the printer reads bit2 of the
  object's `+0x1a` (`0x28626`-`0x2863a` picks 8 vs 4 vs `0x10` tile rows; two half-width glyph
  tables, stride 32 `0x0806CF7C` vs 128 `0x0808A584`, selected at `0x28bc0`/`0x28bfa`). But bit2 is
  set at instantiation (`0x28486`-`0x28498`) from the per-frame row-entry flags, not from any ROM
  byte; flipping it would take a code rebuild of the instantiation parameters, and flipping it for
  this screen would shrink every card row, regressing the other three rows (which the task forbids).

## Verdict

No same-length byte row in any stage TSV changes this field or this row's scale. The improvement-8
slice needs an engine change: rebuild the name row's layout (widen the row entry + map span, or wire
a per-row scale flag through `0x5DB0` -> `0x28424` -> `+0x1a` bit2) in code, proven on a scratch ROM.
Ruling 39 stands (v0.3 single tokens) until then.

## Evidence index

- `work/gfx/p97/Hikaru_no_Go__Japan__gba_f043500.png` - JP full name fits the field.
- `work/gfx/p97/Hikaru_no_Go__English__gba_f043500.png` - shipped EN single token.
- `work/gfx/p100/s2/scratch2_gba_f043500.png` - repointed 14-char name, still band-clipped (decisive).
- `work/gfx/p100/poke_af88/`, `poke_long/`, `poke_widen/`, `s3/` - probe variants (string pokes and
  bound pokes; none moved the clip).
- `work/gfx/p98/row_zoom.png` - the vertical mid-glyph cut at the band edge.