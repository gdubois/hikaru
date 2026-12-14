# Pass 148 (2026-12-13) - 8-char stride-1: the "writer livelock" is FALSIFIED; executed 0xBF00 (nop) is the trap

No build, no battery, no release. Investigation pass on the parked half-width 8-char set
(`nameentry.8char` proposal, `docs/re/name-entry.md`). Scratch ROMs in `work/gfx/p148/`,
probe scripts `probe_onset.py` / `probe_spin.py` / `step_trace*.py` in the same dir.
Route `work/gfx/p146/route_del2.txt`, commit window frame ~4841-4848.

## What pass 143/144 concluded, and why it is wrong
Pass 143/144 bisected the keypad code edits and read every group containing a stride-1
writer edit (nop over the lo-store at `0x0801AD74`) as FREEZE: "the writer body's three
stores are load-bearing; nopping any livelocks". Verdict parked: static modeling
exhausted, next probe must trace at runtime. This pass ran that runtime probe - and the
freeze is real but its cause is NOT the game code:

**The shimmed mGBA traps on any EXECUTED `0xBF00` (Thumb NOP) halfword in game code.**
Control is routed through pc `0x00000008` -> `0x000001A8` and resumes AT THE NOP, so the
instruction after a nop never executes. Every bisect "FREEZE" group contained a `0xBF00`
edit; the stores were never load-bearing against the livelock - the nop encoding was the
trigger.

## Falsification matrix (same route, same commit frame, one 2-byte edit each)
Onset sampler (`probe_onset.py`, run_frame only, no stepping) frame-end pc, frames 4840-4869:

| scratch ROM                | bytes @0x1AD74      | onset                          |
|----------------------------|---------------------|--------------------------------|
| base JP                    | `10 70` strb        | clean                          |
| p143 `scr_WR_B`            | `00 bf` nop         | FREEZE from 4842 (4-cycle)     |
| `scr_nop2.gba`             | `00 21` movs r0,#0  | CLEAN (game code at 4848)      |
| `scr_nop3.gba`             | `00 00` movs r0,r0  | CLEAN (game code at 4848)      |
| `scr_nop4.gba` (nop @0x1AD76, lo store KEPT) | `00 bf` @0x1AD76 | FREEZE (same {8,1A8} pair) |

- `scr_nop2`/`scr_nop3` remove the lo-store exactly like `scr_WR_B` but without the
  `0xBF00` encoding: writer completes, handler tail and composer run normally.
  => the lo-store is NOT load-bearing; the freeze is not a geometry problem.
- `scr_nop3` keeps r0/flags identical to the nop case (movs r0,r0 leaves both) and is
  clean => the trigger is the halfword encoding `0xBF00`, not CPU state.
- `scr_nop4` moves the nop to `0x1AD76` with the store kept and the freeze reappears
  => address-independent: any executed `0xBF00` traps.

## The named livelock cycle (scr_WR_B, step-traced, `step_trace2.py`)
Caller chain (registers verified): op-interp case `0x0801759A` -> keypad dispatch
`0x0801A988` (`mov pc` off table at `0x0801A9A8`) -> state-4 handler `0x0801AC08` ->
cell-value `bl 0x0801AD4C` -> writer `bl 0x0801AD68` at `0x0801AC22` (lr=`0x0801AC27`).
Inside the writer (entry step 12901, identical step index in base/nop2 runs):

    0x0801AD72  strb r0,[r2]        hi store - runs
    0x0801AD74  nop (scr_WR_B)      runs
    0x0801AD76  movs r1,#0          step at this pc performs an environment-level
                                    transfer instead of executing: pc -> 0x00000008
                                    -> 0x000001A8 -> back to 0x0801AD74; r1 NOT
                                    zeroed by the "executed" movs, sp reads 0,
                                    lr during the pair = 0x0801AD76
    0x0801AD78..0x0801ADA0          writer tail (cmp, pad loop, pop, bx lr) - NEVER runs
    handler tail: composer bl 0x0801AC2E, tick reset, state=5 str 0x0801AC36 - starved

So state stays 4 and the op loop re-enters case `0x0801759A` every frame budget: the
"livelock". The transfer `0x0801AD76 -> 0x00000008` is not producible by any game
instruction there (movs r1,#0 cannot branch); with the nop removed (nop2/nop3) the same
step falls through cleanly to `0x0801AD78`, the writer returns, and the composer
(`bl 0x0801AC2E` -> `0x08021648`) runs. Conclusion: pass 143/144's freeze bisect
conclusions are invalid for any group containing a `0xBF00` edit; the stride-1 route is
reopened.

## Composer NUL-termination (lead 2) - SOLVED by pinning, no code edit needed
The composer draws the name via a SWAR zero-search (`0x060D5C`) + byte-copy-until-NUL
(`0x060DA0`), called from `0x08025494`. An 8-byte half-width buffer (`0x0200B154..0x15B`)
is fully occupied, so the copy needs a terminator at `0x0200B15C` (obj+0x18).
Watchpoint `ramwp.py --range 0x0200B158:8 --type change` over the full type+confirm flow
(12000 frames, base ROM): exactly ONE hit - the writer's own hi-store (slot 2, inside the
buffer). **`0x0200B15C..0x0200B15F`: zero writes, no owner.** The buffer is also never
initialized by the game (first-ever write = first typed char; the empty-name display at
entry already relies on the boot-zeroed buffer: validator `hi==0` stop / copy-until-NUL
stop at byte 0). Therefore `0x0200B15C` stays 0 for the whole session and the copy stops
there naturally: 8 half-width chars display with NO cap edit and NO code cave.
(Real-hardware caveat: EWRAM power-on content is indeterminate, but the game's own empty-
name render already assumes boot-zero here, so the assumption is pre-existing.)

## Concrete stride-1 edit set for the next pass (NO 0xBF00 anywhere)
Writer `0x0801AD68` (stride-1, blank byte 0x20, NUL tail not needed per above):
  - 0x1AD6C `53 00` -> `13 00`   (lsls r3,r2,#1 -> lsls r3,r2,#0; slot*1)
  - 0x1AD74 `51 70` -> `00 00`   (lo-store removed; movs r0,r0 filler - PROVEN clean)
  - 0x1AD7C `7f 20` -> `26 20`   (movs r6,#0x20: half-width blank; halfword 0x2026)
  - 0x1AD7E `40 42` -> `00 20`   (movs r0,#0 filler)
  - 0x1AD80 `06 1c` -> `00 20`   (movs r0,#0 filler)
  - 0x1AD90 `55 70` -> `00 00`   (second pad store removed)
  - 0x1AD92 `02 32` -> `01 32`   (pad ptr step 2 -> 1)
  - 0x1AD94 `02 31` -> `01 31`   (pad counter step 2 -> 1)
Cap block: 0x1AC82 `03 28` -> `07 28`; 0x1AC8C `04 28` -> `08 28`.
Validator `0x0801ADA4` (stride-1, blank = 0x20 byte):
  - 0x1ADAE `02 32` -> `01 32`   (offset step 2 -> 1; cmp #7 at 0x1ADB0 unchanged)
  - 0x1ADBC `81 28` -> `20 28`   (blank test 0x81 -> 0x20)
  - 0x1ADC0 `48 78` -> `f5 e7`   (b 0x1ADAE: blank -> continue; halfword 0xE7F5)
  - 0x1ADC2 `40 28` -> `00 00`   (dead)
  - 0x1ADC4 `f3 d0` -> `00 00`   (dead)
Delete literal pool: 0x1AA9C `40 81 00 00` -> `00 20 00 00` (blank "char" = 0x2000,
hi byte 0x20 stored by the stride-1 writer).
Row table (data-only, pass-141 proposal): in-place conversion of the 85 alnum cells at
`0x0806811C` (7x15 BE16) to `(ascii << 8) | 0x00` so cell-value `0x0801AD4C`
(ldrsb + lsls #8) yields the ASCII char in the hi byte the stride-1 writer stores;
cells without a half-width glyph -> `0x2000` (space).

## Landing attempt (same pass): stride-1 geometry VERIFIED ACTIVE; 8-char run inconclusive
`work/gfx/p148/scr_s1a.gba` = base + the edit set above + row-table conversion (rows 0/4
read back as `ABCDEFG abcdefg` / `0123456789!?:;/`). On route_del2, struct dump at f5000
after one typed char:
  base:    buf = 82 a0 81 40 81 40 81 40 ...  (BE-SJIS pair, stride-2)
  scr_s1a: buf = 82 40 81 40 81 40 81 40 ...  (single hi byte, stride-1; tail = boot garbage)
=> the stride-1 writer geometry is live and correct; onset on del2 is clean (no trap).
Cap discriminator at f6700 on route_del2 (5 presses): base = slot 4 + cursor wrapped to
(5,13) + state 8 (old cap+wrap); scr_s1a = slot 4, cursor (0,0), state 2 - with the
cmp #7 edit press 5 should have incremented slot to 5, so the cap block (or the state
that runs it) is NOT reached on presses >= 5 in the scratch: the divergence is in the
keypad op/state-entry timing, not in the edited bytes (writer geometry above proves the
window is live).
The 8-char proof route (`work/gfx/p148/route_8char.txt`: 8x `20 a` + OK, mode poked to 2
at f4800) ran but did NOT land: at f8000 the field shows 2 hiragana glyphs, slot=4,
mode=0 despite the poke, and tick reset at ~f6510 (press #3 hit a non-typing state: the
keypad op-map / state-entry timing after a typed char is not yet decoded - presses after
the 2nd do not reach the state-4 write path, and the mode poke is overwritten by scene
init). Buffer did hold 4 single hi bytes (82 82 82 82) + garbage tail, consistent with
stride-1 writes then state loss.

## Next probe (the whole remaining job, unblocked)
1. Decode the keypad op-map: which key/op enters state 4 (type), state 5 (settle),
   state 6 (OK) - disassemble handlers 0x1A9E0/0x1A9FE/0x1ABE4 + the op dispatch that
   consumes key codes; then rebuild the 8-char route (correct inter-press gap so each
   press re-enters typing, mode poke late enough to survive scene init, or poke mode
   after entry and verify with a struct dump before typing).
2. Confirm the cap edit live: ramwp `0x0200B153` (slot) across presses on scr_s1a;
   expect 0..7 then wrap at 8 (old cap stops at 4).
3. Then shots: type 8 chars, confirm, screenshot the name (half-width render depends on
   the glyph-patch scale flag - the open item in `docs/re/name-entry.md`).
Also re-run the pass-143
bisect groups that contained nop edits with non-nop fillers if their verdicts are ever
needed again. Optional confirm of the trap: run a `0xBF00` scratch WITHOUT
LD_PRELOAD=mgba-shim.so (if headless vblank permits) to show the trap is shim-level.

## Landing attempt 2 (s1b = edit set + gate `0x1AA4E` #3->#7): live typing proves the geometry, op consumption kills presses >= 6

`work/gfx/p148/scr_s1b.gba` adds the normal-cell gate edit (`0x1AA4E: 03 28 -> 07 28`) to
the s1a set. Route family `work/gfx/p148/route_8char_v3..v8.txt`. Struct dumps + `step_trace.py`
pc windows + `probe_freeze.py` (dispatch-hit counter + pc histogram). Routes v3-v6 and v8
(v7 skipped):

- **Live typing works up to 5 chars**: buf fills with single hi bytes (`82 x5`, stride-1),
  slot increments 0..5 through the edited gate (`cmp #7`) and the state-5 cap block
  (`cmp #7`/`cmp #8`). Writer geometry, gate and slot-increment are LIVE and correct.
- **Presses >= 6 die silently, deterministically** (identical on gaps 100/300/400 and
  holds 20/60): step-trace at the dead press shows state-2 consuming a NON-ZERO queued op
  (`0x1AA0A` bne taken) while every physical-level query `bl 0x930C` returns 0 at the
  consumption frame: all six bit branches (A/B/mode/right/left/down) fall through to the
  handler exit. The op is consumed when the key is NOT held, so the press's own event is
  either consumed late (after the hold window) or sits behind stale type-2 events; the
  producer side of the queue (who posts type-2 events and at what latency) is NOT decoded.
  The B deletes never fire for the same reason (slot never decremented).
- **Named non-blocker**: the `0xBF00` trap above already falsified the old "writer
  livelock"; s1b/s1b-onwards onset is clean.

## Poked-entry commit attempt: the scene stops dispatching the keypad op

Because key ops cannot be trusted, the 8-char proof was poked in directly during idle
state-2: buf=`41 42 43 44 45 46 47 48` (`0x0200B154`/`0x0200B158` u32 words), slot=8
(`0x0200B153`), cursor (5,7) (the OK cell is code 0x52/0x54/0x56 = (5,7)/(5,9)/(5,11);
code 0x58=(5,13) is only the settle cell: `0x1AA3A beq 0x1AA44` -> tick=0 -> state 5).
State dispatch table at `0x0801A9A8` (ARM words): 0=`0x1A9CC` 1=`0x1A9E0` 2=`0x1A9FE`
3=`0x1ABE4` 4=`0x1AC08` 5=`0x1AC3A` 6=`0x1ACB6` (validator+commit tail) 7=`0x1ACD8`.

Findings (`probe_freeze.py`, dispatch = pc 0x1A988-0x1A99E hits over 20-40k steps):

- Poking state=3 or state=6 directly leaves the state word UNCHANGED forever: the
  state-3/state-6 handlers never run because the dispatch itself is never called.
- Dispatch liveness vs pokes (route v8, idle): no pokes -> dispatch ~10 hits/20k steps
  (tick live); buf words only (slot 0) -> dispatch live, tick live; buf words + slot >= 5
  (tested 5,6,7,8) -> **zero dispatch hits, tick frozen**. The pc histogram of the dead
  window shows the interpreter looping a finite SWAR byte-copy pass in IWRAM
  (`0x030010A4..0x030010D0`, ~9-iteration string copies, the composer-family copy loop)
  and scene BG redraws - the scene keeps drawing the grid/cursor from the poked col/row -
  but the op that calls the keypad dispatch is skipped from the scene op stream.
- Interpretation: the scene's op stream (bytecode interpreter, IWRAM; op case
  `0x0801759A` -> dispatch per the pass-143/144 register traces) takes a phase/branch
  on the name object contents once the buffer holds non-SJIS bytes and slot >= 1 (or
  >= 5), skipping the keypad-input op entirely. That phase condition lives OUTSIDE the
  keypad window (interpreter script), so neither typed OK presses nor poked state words
  can reach the validator/commit with an 8-char ASCII buffer today.
- Consequence for the cap: with slot >= 5 AND a non-blank non-0x81/0x20 byte in the
  buffer, input and confirm are both unreachable; the entry screen is a dead end until
  the op-stream phase condition is decoded. (Live-typed hiragana/ASCII-hi-byte buffers
  keep dispatch alive - v5 at slot=5 - so the condition is content-sensitive, not slot-only.)

## Concrete next probe (replaces the list above for the commit half)

1. Trace the interpreter op stream at f6000-6100 on s1b with buf+slot poked vs without
   (`probe_freeze.py` histogram extended to IWRAM op-dispatch pcs; the op stream lives at
   IWRAM ~0x03001000-0x03001100 and case `0x0801759A`): name the branch that skips the
   keypad-dispatch op when buf[0] is ASCII / slot >= 5.
2. Same trace on the LIVE-typed 5-char buffer at the dead press frame to explain the
   op-consumption latency (who posts type-2 events, when) - the two traces probably share
   the same op-stream phase logic.
3. Only after (1)+(2): rebuild the route (or a poke-only entry that matches a phase the
   op stream accepts, e.g. slot=8 with buf bytes that look like the game's own hi-byte
   encoding) and take the 8-char confirm shots.

## Rules reminder for future passes
Never encode filler as `0xBF00` in pokes under the shimmed mGBA. Use `0x0000`
(movs r0,r0) or a real instruction. This invalidates "nopping any livelocks" from
pass 143/144 wherever nop was the filler.