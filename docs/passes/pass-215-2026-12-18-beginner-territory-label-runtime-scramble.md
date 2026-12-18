## Pass 215 (2026-12-18): beginner TERRITORY label runtime scramble

Slice: BegTerrRuntime (subagent). Owner files: tools/build_caret_hook.py,
patches/caret_u5_hook.tsv, tests/test_caret_gate_conjunctive.py, this entry, and the
U6 ledger hunk in docs/passes/open-bugs.md (U7/U8 lines are DoorIntroGarble's, pass-214).

## Root cause (pin)

The pass-206 shipping caret cave at 0x0809FF00 (site 0x08005814, bl) gated on
object0 alone (r5 == 0x02005F98) and applied caretX' = (caretX + 90) >> 1 to every
object0 store. The builder's object0 store path also transports the beg page's
TERRITORY label slot: OAM slot X 192 (192 & 15 == 0, NOT caret family). The
unconditional transform drew it at (192 + 90) >> 1 = 141, overlapping the neighbour
slot into the "TORY|IERRY" garble (8x work/qa/shots/_beg_terr8b.png, built ROM
b4caf937, cold route tools/routes/beg_page.txt f13400).

Already proven before this pass (not re-probed): pass-213 - stage row 5165180
(canvas 0x4ED07C+0x200) decodes to a centred left-to-right TERRITORY and the hooked
scratch chain draws it clean (region md5 110662a722); pass-174/175 - beg OAM layout
slots 12-15 X = 59/27/2/0 and the VRAM upload bases. Stage art and slot-X pin were
therefore dead leads for U6; the writer was the caret hook itself.

## Fix

Conjunctive gate in tools/build_caret_hook.py build_cave(): transform runs only
when r5 == object0 shadow AND the raw newX is caret family (newX & 15 == 10, since
90 mod 16 == 10 and the 16 px step vanishes in the low nibble). Measured absent from
every other object0 X seen on scratch: beg 172/192 -> 12/0, ring 130-148 -> 2-4,
options 8, 7-char band-full 89 -> 9. The gate is 16-bit Thumb-1 only.

## Dead measurements / failed attempt (recorded)

- First gate draft used keystone's `ands r2, r1, #15`. keystone encoded it as a
  32-bit pair (0xF011/0x020F-class encoding); ARMv4T/ARM7TDMI traps on 32-bit Thumb
  encodings, so the scratch black-screened at f13400 (and f9500 on the peer's chain).
  Replaced with `lsls r2, r1, #28` + `lsrs r2, r2, #28` (unambiguous 16-bit), and
  build_cave now asserts every disassembled instruction is 2 bytes;
  tests/test_caret_gate_conjunctive.py pins the same on the shipped TSV.
- Interpreter-side dead ends while writing the pin test (all in-test, not shipped):
  16-bit register mask broke lsls #28; capstone ldr operand is ops[2] not ops[1];
  bne fall-through needed `continue`. Recorded so the next reader does not
  re-debug the model.

## Cave (shipped, patches/caret_u5_hook.tsv regenerated from the builder)

    0809ff00: ldr r2, [pc, #0x14]   ; 0x02005F98
    0809ff02: cmp r5, r2
    0809ff04: bne 0x809ff12
    0809ff06: lsls r2, r1, #0x1c
    0809ff08: lsrs r2, r2, #0x1c
    0809ff0a: cmp r2, #0xa
    0809ff0c: bne 0x809ff12
    0809ff0e: adds r1, #0x5a
    0809ff10: lsrs r1, r1, #1
    0809ff12: orrs r0, r1
    0809ff14: strh r0, [r5, #2]
    0809ff16: bx lr

CAVE_LEN 28 (24-byte code + word literal). CAVE zero run at ROM 655104 is 7816 B.
docs/re/caves.tsv row caret_cave_9ff00 extended 20 -> 28 in this commit (the registry
row follows the stage that changed it; tests/test_cave_map.py pins the straddle).

## Proof (scratch work/gfx/p215/scratch.gba, sha1 61d4d0cc003c17340e1dd82aa2717c1cf895e047)

- beg f13400: 8x crop work/gfx/p215/terr8_fixed.png reads TERRITORY centred
  left-to-right; full page (work/gfx/p215/page_fixed.png) clean vs JP base pair
  (work/gfx/p215/shots_jp/Hikaru_no_Go__Japan__gba_f013400.png).
- Black-frame check on the same scratch: door f9500 (repro_door.txt) and intro
  f17800 (match_start.txt) non-black (dark px 0.1% / 0.0% / 2.4%) and vision-clean
  (door L1 "The game is ending."; intro "Akari "Alright, I'll do my best!").
- U5 caret proof stands: tools/caret_pitch.py --expect 8 green on shots
  work/gfx/p215/shots_caret/ (f5220 caret left 106, f5400 left 114).
- tests/test_caret_gate_conjunctive.py (5 tests) + tests/test_caret_debug_cave.py
  green under WSL: 16-bit legality of every cave halfword, semantic execution of
  the TSV cave (family skip vs transform vs non-object0), TSV == builder output.

## Coordination

TSV regenerated in the same edit as the builder (Main ruling). DoorIntroGarble
messaged the moment the TSV landed; U7/U8 (pass-214) ride the same push.
Per coordinator ruling this commit carries docs/passes/open-bugs.md WHOLE (the
U7/U8 hunks ride it, attributed in the commit body - git cannot split a file by
hunk) and docs/status.md (both owners' pass-log lines); docs/re/caves.tsv row
caret_cave_9ff00 extends 20 -> 28 here because the stage that changed it is here.