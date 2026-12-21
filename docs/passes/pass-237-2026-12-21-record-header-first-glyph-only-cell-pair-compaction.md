## Pass 237 (2026-12-21): record header first glyph only cell pair compaction

### Symptom (vision gate, build c54917da)

crt_record@8000/@9500, record_details@10400, route:name_type4@12109,
route:townmap@25369 all rendered "Name A" / "Name A" where the routes
enter "AA" (name_type4: six glyphs). Pass 234 proved "Name AA" on its
build; pass 235's re-read accepted "Name A" as clean - a misread that
the 2026-12-21 full vision re-shoot caught.

### Root cause

Pass 235's dance normalizer (`tools/build_nameentry_reorder.py`) writes
row-0 BUF (0x0200DFF8) as (glyph, attr) cell pairs padded with
0x81 0x40. The header hook's `shift` path (pass 234) shifted the 9 raw
bytes right by 5 and wrote "Name ", so the producer saw
"N a m e ␣ A 0x00 ..." and terminated on the first attr byte -
one glyph. Proven by elimination on scratches: forcing always-shift
and restoring the pass-234 TSV both still showed "Name A" on current
stages; a wram dump at f9600 showed DFF8 = "Name A\0" with the cell
pairs still in place.

### Fix (`tools/build_record_hdr_hook.py`, cave 0x08072900, 264 bytes)

- `shift` path: compact the first 8 cells to stride-1 glyphs in place
  (write pointer never passes the read pointer; stop at 0x00 or 0x81),
  NUL-terminate, then shift glyphs + terminator right by 5. r0/r1 are
  push/pop-preserved around the loops - the first version clobbered
  them and the header drew blank (DFF8 was correct, the producer got
  garbage flags).
- Gate: `ldr r2, [r1]` -> `ldrb r2, [r1]` - the probe only verified
  the byte r1[0], not the word. Not the cause here, but wrong.
- Band path unchanged.

### Vision proof (hard gate, real build 88a6ee2a6462)

- crt_record f8000/f9500: "Name AA" + "/Rank", Total 0W 0L 0D clean.
- record_details f10400: "Name AA" clean.
- route:name_type4 f12109: "Name AAAAAA" (all six entered glyphs).
- route:townmap f25369: "Name AA" clean.
- Band regression check: repro_rename f5450 with
  work/gfx/p235/save_a.sav - seed 'a' visible in the purple field.
- Full vision re-shoot: only the 5 class-A shots changed; verdicts
  re-recorded, gate clean (77 pass / 8 fail-with-known-open: 4 KEPT
  title kanji, beg_hint, rankup strip, repro_erase, win9 transition).
- check.py: 681 passed.

Class A is closed on all five gate surfaces. Tree state: builder +
regenerated TSV + caves.tsv length (240 -> 264). No build/ writes
outside the coordinator build; vision harness wiring (marked shoot
test, release vision gate) landed in the same session.
