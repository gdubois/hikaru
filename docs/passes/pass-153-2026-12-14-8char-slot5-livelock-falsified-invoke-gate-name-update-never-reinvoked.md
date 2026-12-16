## Pass 153 (2026-12-14) - 8char slot5 livelock falsified invoke-gate, name update never reinvoked

No build, no battery, no release. Investigation pass closing the scene-loop-pin slice of
blocker #1 (live typing past 5 chars). Base JP ROM `rom/Hikaru no Go (Japan).gba`; ROM under
test `work/gfx/p148/scr_s1b.gba` (stride-1 edit set + normal-cell gate `0x1AA4E` #3->#7, per
pass 148/150). Route `work/gfx/p148/route_8char_v3.txt` (mode poke `f5300`, 5 alnum chars
typed by f7311 -> slot=5, 6th press dead at f7421). Probes/traces in `work/gfx/p153/`
(gitignored scratch): `pinA.txt` (slot-table + writer watch), `pinC_transition.txt` (step-level
control-flow trace through the commit), `dis_mainloop.txt` / `dis_thunk.txt` (disassembly),
`probe_pin.py` / `probe_pin3.py`. Facts from pass 148/150 are cited, not re-measured.

## Headline: the invoke gate is a livelock, not a predicate branch
Blocker #1 was framed as "the main-loop predicate that stops invoking the name-entry scene
update after slot=5". **There is no such predicate.** After the 5th character commit the game
livelocks: the frame never completes, so the main loop never re-enters the name-entry scene
update. The "0 hits on the dead 6th press" recorded in pass 150 is a consequence of the
freeze, not a skip branch inside or around the update.

### Measured facts (pinA / pinC - do not re-measure)
- Name-input loop `0x08019074` (loop body `0x08019098`..`0x080190C2`): hit 20x/frame while
  alive (gf 7296..7306), **last hit trace step 244327**, then 0 hits forever.
- gf (frame counter `0x02005154`) **frozen at 7307** from the commit onward; the frame never
  finishes, so no scene update is ever invoked again.
- 5th commit detected at trace step 243500 (gf=7307, pc=`0x0801AC8C`, lr=`0x0801759F`).
- Slot/character counter byte at `0x0200B144`: `02->04` (step 10023, writer pc=`0x0801AA58`,
  lr=`0x0801AA17`), then `04->05` (step 30341, **writer pc=`0x0801AC38`**, lr=`0x08025521`).
  The `04->05` store is the 5th commit.
- End-of-dead-press state (pinA): keypad `state=5 slot=4`, buf `82 82 82 82 82 40 81 40`;
  scene `0x0200B060..6F` = `03 00 00 00 05 00 00 00 00 00 08 00 00 00 00 00` (word at
  `0x0200B064` = 5 = char count; byte at `0x0200B06A` = 0x08, the always-pass gate input);
  CPU parked at pc=`0x02000158` (EWRAM) with lr=`0x00000194` (BIOS) - i.e. spinning in a
  BIOS/EWRAM cycle, not in any scene function.

## The livelock, pinned
The name loop's last iteration (step 244327) is inside the loop body. The body calls thunk
`0x08000AD8` at `0x0801909C` (`bl #0x8000ad8`); the thunk is `0x08000AD8: push {lr}` /
`0x08000ADA: bl #0x80078e4` / `0x08000ADE: bl #0x80013f4` / ... / `bx r1`. So the last name
loop iteration hands control to scene-update helper `0x080078E4`, which never returns.

`0x080078E4`'s non-terminating cycle (from the pinC tail, step > 245000):
- **Copy function `0x0800616C`**, invoked from inside `0x080078E4` (`bl 0x800616c` at `0x0800796E`,
  return `0x08007972`, lr=`0x08007973`; `movs r0,#0` at `0x0800796A` takes its bounded second
  path). The copy's own loop (`0x080061FC`..`0x0800621A`, counter r4 from 0x7F, `bge` to
  `0x080061FE`) is bounded at 128 iterations, so one copy run cannot livelock. But `0x080078E4`
  calls it exactly once and the first loop's thunk `0x08008AD8` does not directly call it (dead
  leads), so a "repeated copy invocations" reading has **no pinned repeat source** - the cycle
  that keeps the copy-loop PCs hot in the tail needs a register/stack trace to identify.
- **Cycle companions** seen interleaved in the tail pc histogram: `0x08008AD8` (a thunk called
  from `0x080078E4`'s first loop at `0x08007932`), `0x080058FE`, `0x0800561E`, `0x0805F25E`
  region, and the `0x080285B4`/`0x08028738` region.
- Tail histogram: copy-loop PCs (`0x08006200`..`0x0800621C`) dominate (~115 hits each), with
  `0x0805F270`..`276` (~14) and `0x080285Bx`..`0802873x` (~12-13) interleaved.

`0x080078E4`'s candidate loops (the exact failing one is not pinned by pc-only tracing):
1. First loop `0x0800790C`..`0x08007964`: `bge 0x0800790C` at `0x08007964` while a
   sign-extended byte at `[obj+0x18]` >= 0; calls thunk `0x08008AD8` at `0x08007932`.
2. Outer loop `0x080079B0`..`0x08007A12`: `bgt 0x080079B0` at `0x08007A12` while `[obj+0x14]`
   > counter; calls `0x08005D8C` and `0x080054F8`.

The tail lacks the outer loop's body PCs, ruling that loop out. Whether the failing cycle is
the first loop, the copy, or a loop between them is not pinned - the copy's repeat source is
unresolved (dead leads). The end-state pc (`0x02000158`, EWRAM, lr=`0x00000194` BIOS) shows the
cycle ultimately parks in a BIOS/EWRAM trampoline rather than in `0x080078E4` itself.

## Why slot=5 triggers it
The 5th commit stores `0x0200B144` 04->05 (pc=`0x0801AC38`) and fills the name buffer to
`82 82 82 82 82 40 81 40`, driving the scene char-count word at `0x0200B064` to 5. This puts
the scene into a state where `0x080078E4`'s iteration never terminates. The stride-1 edit
exposes slot=5 (the base JP ROM caps below it), but the non-terminating cycle is in the game's
own scene-update path, not in the edit's tile data.

## Patch assessment
**No safe patch exists** that "keeps the name-entry update invoked past slot 5" by flipping a
gate, because there is no gate to flip. Any fix must resolve the non-terminating cycle inside
`0x080078E4` (and its copy/thunk callees), which is shared scene-update machinery - other
scenes reach it through the same slot table, so patching the cycle risks breaking them. The
clean paths are (a) prevent slot=5 from ever being reached (cap the name below 5 at the input
handler), or (b) fix `0x080078E4`'s termination condition once the exact failing loop is
pinned. Neither is a one-instruction gate patch.

## Dead leads
- In-loop gate `0x08017dc8` (called at `0x080190BC`, reads bit of `0x0200B06A` = static 0x08):
  always passes (pass 150). Not the cause.
- Per-slot active flag `[slot+0x54]`: never cleared before the livelock (name loop hit 20x/frame
  through gf=7306); pinA end dump shows flagA=flagB=00 on all four slots both before and after.
- The copy function `0x0800616C` as an infinite loop: its counter is bounded (0x7F down = 128
  iterations), so the copy itself cannot livelock. "Repeated invocations from `0x080078E4`" is
  equally unsupported - `0x080078E4` calls it exactly once per invocation (the `0x0800796E` call
  is not inside a loop), and the invocation livelocked at step 244327 never returned to be
  re-called.
- The first loop's thunk `0x08008AD8` as a route to the copy: it calls `0x080058FC`/`0x0800561C`/
  `0x080054F8` (at `0x08008AF8`/`0x08008B1E`/`0x08008B40`); none directly calls `0x0800616C`, so
  "first loop -> thunk -> copy" is not a direct path (transitive reachability not exhaustively
  traced). The copy function itself calls `0x0805F25C` at `0x08006184`, but only on the r0!=0
  path - the livelocked call passes r0=0 and takes the `beq 0x80061f4` path instead.
- Outer loop `0x080079B0`..`0x08007A12` of `0x080078E4`: absent from the tail pc histogram;
  unlikely to be the failing loop.
- A skip-branch diverting around the name update: none found - the update is invoked normally
  (20x/frame) right up to the freeze; the frame simply never completes again.

## Next steps (if blocker #1 reopens)
1. Register/stack dump at the livelock (r0-r12, sp, `0x080078E4`'s stack frame) to pin which
   loop counter fails to advance and which byte/word it tests.
2. Base-ROM comparison: confirm the livelock is inherent to slot=5, not an artifact of the
   stride-1 edit's data or of the shimmed mGBA (pass 148's `0xBF00` nop trap caveat).
3. If a patch is required, target `0x080078E4`'s termination condition, not a call gate.
