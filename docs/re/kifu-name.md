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

## Code-hook falsification (the trampoline probe, withdrawn)

The natural code lever - a BL hook at `0x285BE` diverting to a stackless trampoline that ORs bit2
into the object's `+0x1a` on string-pointer match - was built and falsified on scratch ROMs:

- `Bclean` (string relocated to `0x7FC7C0`, no hook): name screen renders normally - the relocated
  string and the cave region are not poison.
- `Minim` (hook + minimal 3-instruction trampoline `ldr r0,[r7]; adds r1,#1; bx lr` at cave
  `0x7FC7A0`): name-entry screen BLACK at f4030.
- `Minim2` (same, trampoline at `0x7F1F04`): black again - not the cave, not live data at the code
  site.
- `ship`/`Honly` (full trampoline): black; the unhooked build renders.

Any BL hook on the printer path blacks the name screen even when the trampoline repeats the
original two instructions exactly; mechanism unexplained (suspect a runtime check/copy of that
code window). So no code hook on this path is shippable, and the probe stage
`patches/gfx_kifuname.tsv` was withdrawn: file deleted, `build.py` untouched.

Recorded for the next engineer - the THUMB BL encoding, calibrated with capstone as oracle:
`imm32 = (hw1&0x3FF)<<12 | (hw2&0x7FF)<<1 | (0x400000 if hw2 bit13) - (0x400000 if hw2 bit11)`;
encoder `hw1 = 0xF000 | ((imm>>12)&0x3FF)`, `hw2 = 0xD000 | 0x1000 | (((imm>>22)&1)<<13) |
((imm>>1)&0x7FF)` (J2 bit stays 0 for positive imm).

- `work/gfx/p100/Bclean/`, `Minim/`, `Minim2/` - hook falsification shots (f4030).

## Engine deferral (decision 2026-12-08): relocation, not a patch
FreeRegion's survey (`485408980b`) names both hooks (font swap via row +0x1A bit2; origin
shift/widen via the per-frame builder at 0x005EE2) and a hook cave at `0x087F1F04` (652 B,
0 pointer words), but the printer call site is hook-dead and the engine would be a relocated
program, not a patch: it stays out of the release cycle. Pass 113's repack started at
RELOC_FLOOR 0x7FC78C, above the cave, so the cave is still free.