## Pass 144 (2026-12-13) - 8char freeze bisect: spin lives in writer plus bios

## Question
Pass 143 parked the 8-char keypad set: every single-edit poke group in the keypad writer
scene window (0x0200B144 base, code 0x0801AC00-0x0801AE00) had to be bisected to find which
edit freezes the game when the name is committed. Lead 1 of the parked probes: name the
hanging instruction; lead 2 was already answered by DisplayWire (all name surfaces render
half-width names narrow and clean).

## Method
- 11 scratch ROMs, one poke group each: `work/gfx/p143/bisect.sh` pokes the group into a
  copy of the build (`patches/` stage + scratch base) and runs route `work/gfx/p146/route_del2.txt`
  (boots, enters name entry, commits two chars) for 6800 frames, dumping WRAM
  (`y_<group>_6800.bin`) plus the state struct at 0x0200B144 (state byte, tick u32 at +8).
- Each dump then traced for 200 idle frames with `tools/mgba_pcprobe.py` (promoted this pass
  from `work/gfx/p143/pcprobe.py`): per-frame CPU PC + histogram. Healthy idle spins in the
  BIOS sleep at 0x1F8; a freeze shows a repeating cycle instead.
- Groups: CAP = cap `<=3`->`<=8` at 0x01AC82; LIT = blank filler 0x8140->0x2020 at 0x01AA9C;
  WR_A = store `r2`->`r1` at 0x01AD74; WR_B = nop the lo-byte store at 0x01AD74;
  PAD_B = `lsls #0`->`#1` at 0x01AD82; VAL = validator step/filler-test edits at 0x01ADB6-BA;
  PA_7C = `r6 = entry`->`0x20` at 0x01AD7C; PA_7E = nop `rsbs r0,r0,#0` at 0x01AD7E;
  PA_80 = nop `adds r6,r0` at 0x01AD80; PAD_A = PA_7E+PA_80+PA_7C; NONE = untouched.

## Result (table)
| group | verdict | state / tick at 6800 | spin cycle (200 frames) |
|---|---|---|---|
| CAP | no freeze | 4 / 4 | - |
| LIT | no freeze | 4 / 4 | - |
| WR_A | no freeze | 4 / 4 | - |
| WR_B | FREEZE | 4 / 271 | 0x0801AD74 x97, 0x0801AD76 x39, BIOS 0x1A8 x36, 0x8 x21 |
| PAD_B | no freeze | 4 / 4 | - |
| VAL | no freeze | 4 / 4 | - |
| PA_7C | no freeze | 4 / 4 | - |
| PA_7E | FREEZE | 4 / 311 | 0x0801AD7E x97, 0x0801AD80 x39, BIOS 0x1A8 x36, 0x8 x21 |
| PA_80 | FREEZE | 4 / 311 | 0x0801AD80 x97, 0x0801AD82 x39, BIOS 0x1A8 x36, 0x8 x21 |
| PAD_A | FREEZE | 4 / 311 | (via PA_7E/PA_80) |
| NONE | no freeze | 8 / 18 | BIOS 0x1F8 x192 |

So the freezing edit set is exactly {0x01AD74 (lo-byte store), 0x01AD7E (`rsbs`), 0x01AD80
(`adds r6,r0`)} - each one alone livelocks the scene when a char commits; the cap edit,
the filler literal, the pad shift and every validator edit are innocent.

## What the freeze looks like
- WR_B frozen struct: state 4, tick 271, +4..7 = 0x0200C32C, buffer slot 0 pair = (0x82, 0x40):
  the hi-byte store ran, the lo-byte store was nopped, so lead 0x82 sits on the stale pad lo
  0x40 - an invalid SJIS pair. Everything from 0x0200B15C up is zero.
- The spin is NOT inside one instruction: the cycle alternates the edited writer instruction
  with its successor and two BIOS addresses (0x1A8, 0x8), i.e. the writer body re-runs roughly
  every 2 frames while the per-frame BIOS SWI still fires. State never leaves 4 and the tick
  (0x0200B14C) never moves: a livelock, not a hang.
- Handler tail decoded from ROM words at 0x01ACBE-0x01ACFE: `bl 0x1ADA4` (validator) at
  0x01ACBA, `cmp r0,#0` at 0x01ACBE, `bne` to 0x01ACC8; the fall-through writes state 2 at
  0x01ACC2-4. The branch that keeps state 4 is still off-paper (handler head 0x01AC08-0x01AC6E
  not yet disassembled).
- [INFERENCE] mechanism: the writer emits a pair the downstream validity check rejects; the
  scene re-enters the writer every frame without advancing state. Consistent with all three
  freezing edits corrupting the emitted pair (WR_B: bad pair; PA_7E/PA_80: bad pad filler hi
  0x7F / 0x00 instead of 0x81) and with the validator edits being innocent (they change the
  check, not the emitted data). Not proven at instruction level yet.

## Next probes (lead 1 remainder)
1. Disassemble 0x01AC08-0x01AC6E (state-4 handler head) and trace the writer's return path to
   name the retry branch that keeps state 4.
2. Only then attempt the cap patch per the `docs/re/name-entry.md` verdict; the freeze means
   the writer-side edits are load-bearing and the patch surface is the cap/validator pair,
   not the writer body.

## Tools shipped this pass
- `tools/mgba_pcprobe.py` (+ `tests/test_mgba_pcprobe.py`, 4 green both envs): route-driven
  per-frame PC tracer + histogram; pure helpers (`mask`, `parse_route`) testable without the
  bindings; bindings load lazily in `main()` because importing them re-execs the process and
  would kill a pytest session.
- `tools/gfx_nameentry8_scratch.py` (+ `tests/test_gfx_nameentry8_scratch.py`, 8 green): builds
  one-edit scratch ROMs for the bisect (poke group -> scratch build).
- Dead ends kept: `work/gfx/p143/pcprobe.py` (superseded by the tools copy), `bisect.sh`,
  `hist.sh` (session glue, gitignored).