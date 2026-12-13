## Pass 143 (2026-12-13) - 8-char commit path map and freeze bisect

No build, no battery, no release. Probe + docs session on the parked halfwidth
name-entry set (`nameentry.8char`, proposal in `docs/re/name-entry.md`).

## What was mapped (disasm, base ROM)

- Keypad state machine dispatches at `0x1A988` (jump table `0x1A9A8`, 9 states).
  State 4 handler `0x1AC08`: cell value via `0x1AD4C`, writer `0x1AD68`
  (buffer `r4 = r5+0x10`, slot `[r5+0xf]`, stride 2: hi `strb r0,[r2,#0]`,
  lo `strb r1,[r2,#1]`), then frame-counter reset and handoff to state 5 at
  `0x1AC30-0x1AC38`.
- The slot cap block `0x1AC80-0x1AC8E` (increment while slot <= 3, wrap fields
  `[r5+0xd]`/`[r5+0xe]` to 0x0d/05 at == 4) lives in state 5 (~2 frames after the
  write), which then sets state 2. Struct: `r5 = 0x0200B144`; `+0xd` col,
  `+0xe` row, `+0xf` slot, `+0x10` the 8-byte buffer.
- The state-4 handler's `bl 0x21648` walks type-8 objects and calls the composer
  `0x25494`: clears `[r7+0x11]` cells as 8140 pairs, then `0x60D5C` (SWAR zero
  search, NUL-terminated length) + `0x60DA0` (byte copy until NUL) into the map,
  then `0x28B70` scroll. Both utils are byte-wise NUL-terminated: an 8-byte
  fully-filled halfwidth buffer has no NUL inside the buffer.

## Bisect (scratch copies of the current build, route `work/gfx/p146/route_del2.txt`, 9200 frames)

| scratch | edits | slot @f6920 | buffer | outcome |
| --- | --- | --- | --- | --- |
| bis_row | row table only | 3 | 8140 x4 | pad loop clobbers every char pair (hi 0x00 reads as empty); band blank |
| bis_rowval | row + cap + validator | 3 | 8140 x4 | same clobber; commit progresses |
| bis_code | writer/pad/cap/val/literals, no row table | 0 | 60 40 81 40 ... | freeze at first commit |
| scratch (full) | all | 0 | 41 40 81 40 ... | freeze at first commit |

Freeze evidence: on both freezing scratches the state word `0xB144` = 4 and the
frame counter `0xB14C` = 271 stay frozen across f6380-f6500 (the first-commit
frame never completes); slot stays 0 with one byte written. The freeze therefore
isolates to the writer-geometry edits (`0x1AD6C/70/74/7C/7E/80/90/92/94`), not to
the row-table values.

## Why static modeling stopped

The writer's pad loop reuses `r3` as both the value pointer and the counter (its
bound is read as `[r0+0xd]` with `r0` = the row-table value pointer), so a
stride-1 edit changes what the pad loop walks; combined with the NUL-terminated
composer utils there are two interacting unknowns that only a runtime trace can
separate. Four dead leads from earlier passes were re-checked and stand dead.

## Next leads (ordered)

1. Runtime poke/shot bisect inside the writer edit groups (one group per run,
   dump slot + counter +20 frames per press) to name the exact hanging
   instruction.
2. Cap the composer copy length at 8 at `0x254F6-0x25500` (only 4 free bytes
   there: needs a code cave or a caller-side guard), or pin what owns `0xB15C..`
   to see whether a reserved NUL byte can live past the 8 buffer bytes.
3. Alternative encoding keeping stride 2 (e.g. BE16 `0x20XX` or an unused
   `0x81XX` range) after checking band/printer tolerance for invalid SJIS leads.
4. Pin the composer clear-count field `[r7+0x11]` source (object template chain
   at `0x2CEA60`) before touching geometry.

## Build-byte correction

`0x1AA9C` (B-delete filler literal) in the current build is `40810000` (= JP):
the "zeroed by a landed stage, B-delete writes 0x0000" claim from the pass-142
NameDisplay bullet applies to the parked pass-141 draft (`CODE_EDITS` row
`0x1AA9C`), not to any shipped stage. No shipped regression; status bullet
corrected.

## Gates

`tests/test_gfx_nameentry8.py` (new, 4 tests: grid coverage/order, per-cell
re-derivation, keypad anchors, code-table drift + no-op check) green; repo check
green before commit. Stage TSVs stay unwired: `build.py` untouched.