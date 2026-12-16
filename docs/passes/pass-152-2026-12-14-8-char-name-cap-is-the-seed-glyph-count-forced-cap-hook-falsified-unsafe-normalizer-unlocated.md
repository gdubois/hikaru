## Pass 152 (2026-12-14) - 8-char name cap is the seed glyph count, forced-cap hook falsified unsafe, normalizer unlocated

Slice owner: NameCapBoot. Base JP ROM `rom/Hikaru no Go (Japan).gba`; all work on scratch
`work/gfx/p150/patch1.gba` (+ shots `shots/run_p19*`). No build, no commit, no TSV change.
Companion slice: OpStreamTrace (blocker #1, op-stream/input). This pass covers #2 (creation-time
glyph cap) and #3 (boot-load name normalization).

## (a) Blocker #2 verdict: the cap is the seed's total glyph count - an 8-glyph seed needs NO hook
Disassembly of the shared row creator `0x08028424` tail (verbatim, base.gba):
- measure `0x08028A64` outputs three accumulators: `[sp+8] = A`, `[sp+0xc] = B`,
  `[sp+0x10] = C` (via the `[sp]` stash set up by SETUP at `0x080284A0-0x080284A6`).
- COPY8 `0x080284AC-0x080284BA`: `r8 = A+B+C` (**total glyph count**, class-independent),
  width `r7 = A*4 + B*2 + C`.
- `0x080284C4-0x080284C6`: `mov r0,r8; bl 0x080287FC` - space/size request scaled by the SAME r8.
- `0x08028508-0x0802850A`: `mov r0,r8; strh r0,[r4,#0x12]` - the cap IS r8 = total glyphs.
Consequence: a creation-time seed of 8 glyphs measures cap 8 naturally, and the width/space
request (r7, driven by the same measure) scales with it self-consistently. The "4-glyph clip"
observed in pass 149 happens only because the boot-load normalizer (#3) flattens an 8-byte ASCII
name to four `81 40` filler pairs BEFORE the row is created at scene init f4570. **Fix #2 = fix
#3; no creator patch is needed or correct.** Live-typed 8 chars remain blocked by #1 (cap is
never re-measured after creation - setter `0x08028B70` only re-sets +0x1A bit2).

## (b) Forced-cap hook: built three ways, FALSIFIED unsafe - do not ship
`work/gfx/p150/mk_cap_hook.py` builds `patch1.gba`: hook at `0x080284A0` (14 hw: push {r1,r3};
ldr r0,[pc,#4] literal->cave; bx r0), cave at `0x087F1F04` (push {r4-r7,lr}; relocated SETUP;
build resume->r1 scratch r4; build measure->r3 scratch r5; bx r3; verbatim COPY8; FORCE
r8=max(r8,8); pop; literal jump back to `0x080284BD`). Iteration history (all disasm-verified):
1. first cave clobbered r1/r3 (measure mode input / out-ptr input) building addresses -> wild
   store via measure's `[r9]` -> scene init crash (black f4600).
2. register-correct cave + `bge #0` mis-encoded (capstone target = PC+4+imm*2): self-loop at
   f58 when cap>=8 -> hang -> black.
3. register-correct cave + correct bge (imm 0 -> 0x87f1f5e) + FORCE max(cap,8): scene init f4568
   still black (f4500 identical to base 277 colors; f4600/4700/5400 = 1 color).
Interpretation: raising cap above what the width/space allocation (r7-driven, `bl 0x080287FC` /
`bl 0x080288E8` at `0x080284C6/0x080284D2`) reserved makes the cap-bounded printer overrun the
allocation -> BG stomp -> black. cap and width MUST come from the same measurement; a forced cap
breaks that invariant. Hook retired; `patch1.gba` kept only as an artifact.
Safety note for the "do dialog rows share the creator?" question: moot - the hook is unsafe for
ANY row (name row included), not just name rows, so the conditional-patch question never arises.

## (c) Blocker #3 status: normalizer address NOT located; dead leads recorded
Effect (pass 149, unchanged): valid save body + 8-byte ASCII name at SRAM `0x0E0002A0` -> by f100
SRAM `0x2A0` reads `81 40` x4 + NUL; first watched hit on `0x0E0002A0` is the f4568 pad flush with
old byte already `0x81` (watchpoint-invisible normalization window f0-f100).
New dead leads (this pass):
- Immediate-constant scan for `0x8140/0x81/0xFC/0x7E/0x40` over ROM 0x0-0x200000 with robust
  halfword stepping (capstone `disasm` alone silently stops at first invalid byte - use
  `disasm_one` in a step loop): ZERO hits. The normalizer does not use SJIS-range immediates in
  code; suspect table-driven lead-class lookup (cf. `0x081AD4C` / `0x0806C7FC` family tables) or
  a validity check via range compares against loaded constants.
- Save-load region scan (offsets 0x60000-0x63000, around the strcpy-class `0x08060D10`): only
  sp-offset noise, no SJIS constants.
Open leads for the next slice: (i) trace callers of `0x08060D10` in the boot window and disasm
each with table awareness; (ii) check whether the f100 "SRAM reads 8140" observation was SRAM or
the RAM struct copy (if struct-only, the intervention point is the struct normalizer, and an
EWRAM watchpoint on the struct would be visible); (iii) arm watchpoints at frame -1/BIOS if the
tool allows, in case the normalization precedes watchpoint arming; (iv) alternate intervention:
patch the f4568 scene-seed copy site to re-read SRAM `0x2A0` raw only if SRAM provably still holds
ASCII at f4568 (pass 149's old-byte-0x81 evidence says it does NOT - so (iv) is likely dead too).

## (d) What an 8-char proof run needs (combined, not per-blocker)
1. #3 fixed (seed survives as 8 ASCII bytes into scene init f4570).
2. Creator untouched: cap 8 and width/space scale together; printer NUL-stops and per-glyph lead-
   byte scale render 8 half-width glyphs in the band (pass 149 geometry: 64 px fits x81..159).
3. #1 (OpStreamTrace) only gates LIVE typing past slot 5; the boot-load path bypasses the op-stream.
Shot proof pending: needs a save with 8 ASCII bytes at `0x2A0` AND the #3 fix; cannot be produced
from this slice alone.

## Artifacts
`work/gfx/p150/mk_cap_hook.py` (cave builder, disasm-verified), `patch1.gba` (artifact, not for
ship), shots `shots/run_p19{h..n}/` (divergence evidence), sav `sv_{j2..n}.sav`. All gitignored.
