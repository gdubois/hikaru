## Pass 235 (2026-12-21): rename-band invisible name fixed - band path shifts, measures, restores via row bytes [14..22]

Slice: user-reported bug (rename via OPTIONS -> RENAME: seed name invisible,
caret fixed). Route `tools/routes/repro_rename.txt` with the user's save
`work/gfx/p235/save_a.sav` (name 'a' at SRAM 0x2A0).

Result: **band path landed in `patches/record_hdr_name_hook.tsv`
(`tools/build_record_hdr_hook.py`), vision-proven on the real build
sha1 f2507ba5... end to end.** The r1[0] != 0x0D (non-record) fire now
shifts the bare dance row by 5 + "Name ", calls the producer with r2 = 0,
then restores the 9 bare bytes from a stash in row bytes [14..22] before
returning via the force-block epilogue (`b 0x0807261C`). Initial draw
(f5410) reads the bare name; the refresh fill (f5415+) re-measures the
"Name "-prefixed row and the seed stays visible (f5450/f5600). crt_record
f9600 and record_details f10600 re-read clean on the same build (header
"Name A /Rank", Total 0W 0L 0D). check.py 650 passed, 16 skipped; smoke ok.

### Why the first attempts blacked the scene (all vision-proven dead ends)
- `sub sp, sp, #16` before the producer `bl` -> black screen, any return
  path. The producer's frame is self-contained; touching sp is the trigger.
- Saving the 9 bytes in r4/r5/r6 -> dim scene: the producer faithfully
  preserves clobbered callee-saved registers into the composer
  (epilogue 0x0802854E pops {r4-r7} back verbatim).
- Shift only (no restore) -> "Name a" for ~16 frames until the fill.
- Row-byte stash [14..22] (past the shifted [0..13], below the producer's
  terminator scan) -> clean on every step shot.

Cave grew 88 -> 240 bytes; `docs/re/caves.tsv` hdr_name_cave_72900 len
updated. Build sha1 f2507ba5b352c23f65bea1d7b03f69908f6ee88c (scratch and
real build identical).

### Tree state
Builder + generated TSV + caves.tsv registry only. No other stage touched.
