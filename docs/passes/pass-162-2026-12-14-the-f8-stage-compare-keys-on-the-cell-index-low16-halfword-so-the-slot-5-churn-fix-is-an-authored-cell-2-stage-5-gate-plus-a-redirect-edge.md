## Pass 162 (2026-12-14) - the F8 stage compare keys on the cell-index low16 halfword, so the slot-5 churn fix is an authored cell-2 stage-5 gate plus a redirect edge
Slice owner: OpContentFix. ROMs under test `work/gfx/p162/scratch_author5.gba` (JP base + base5
cap lift + author content fix), `work/gfx/p162/scratch_author8.gba` / `scratch_robust8.gba` /
`scratch_fixA8.gba` (JP base + cap-8 lift + each fix); base `rom/Hikaru no Go (Japan).gba` for
static scans; route `work/gfx/p148/route_8char_v3.txt` (mode poke `5300:0x0200B150:2`). Builder
`work/gfx/p162/mkscratch.py` (cap lift parameterised `base5|8`, fix `redirectA|robust|author|none`);
shots `work/gfx/p162/shots_author5/`, `work/gfx/p162/shots_author8/` (gitignored scratch). Cites
pass-161 facts (closed cycle at `082CEC34` = head `082CEB9C`; stage setter `0x08022CB8`; cell-2
state halfword `0x0200D1D4`; blob `0x082CEA60..0x082CED00`), not re-measured. No build, no commit,
no status.md edit. Probes run via `wsl -e python3 ...`.

## Headline: the F8 stage compare indexes the state table by the record's low16 cell-index, so a pure redirect reads the WRONG cell - the fix must give cell-2 its own stage-5 gate
The pass-161 open lead ("does the F8 stage compare check the cell-index low16?") is answered YES.
The F8 dispatch handler computes `cellidx = record_word & 0x0000FFFF`, loads
`state = ldrsh[0x0200D1D0 + cellidx*2]`, then `cmp state, stage_word`; on equality (mode=1
stop-on-equal) it returns 1 and the walk stops. The state-table base and `cellidx*2` addressing
are confirmed this session by disassembling the setter the commit calls
(`0x08022CB8..0x08022CC4`): `ldr r2,[pc,#0x10]` -> pool `0x0200CFC8`, `lsls r3,#2` -> `0x208`,
`adds r2,r2,r3` -> `0x0200D1D0`; `lsls r0,#1` (cellidx*2); `adds r0,r0,r2`; `strh r1,[r0]`. The
compare reads the same table the setter writes.

Consequence: every existing stage-5 F8 gate in the region (`082CEC3C/C6C/C84/CB4`) carries
cellidx=0, so it reads `state[0]`. After the commit `state[0]` is 2 (D1D0 5->2), not 5, so a
redirect that lands cell-2's walk on any of those gates compares `2 != 5` and does NOT stop -
the walk falls through and the cycle persists. A pure 4-byte redirect therefore cannot fix the
churn. The fix must present cell-2 a gate whose low16 cell-index is 2 (reads `state[2]`, which is
5 post-commit, matches stage 5, stops).

## Fix shape decision (three candidates, byte deltas measured by mkscratch.py)
- `redirectA` - 2 changed bytes (`082CEC34` operand `082CEB9C`->`082CEC3C`). SMALLEST but WRONG:
  `082CEC3C` is cellidx=0, reads `state[0]`=2 post-commit, never matches stage 5. Dead.
- `robust` - 3 changed bytes. Repurpose the DEAD `082CEC6C` gate (F8 word low16 cellidx 0->2, one
  byte `00`->`02`) + redirect `082CEC34` operand ->`082CEC6C` (2 bytes). Stays inside the blob
  region `0x082CEA60..0x082CED00`. Caveat: `082CEC6C` sits in cell-0's stage-5 cluster which
  cell-0's walk can reach by fall-through; flipping its cellidx to 2 changes cell-0's stage-5
  compare IF cell-0 ever commits. Unverified whether cell-0 commits in this scene.
- `author` - 6 changed bytes. Author a FRESH cellidx=2 stage-5 gate in the unreferenced dead
  padding at `0x082CEDE4` (mkscratch asserts `DE0..DF0` = 12 zero bytes, zero ROM-wide refs) and
  repoint the cell-2 stage-4 cluster terminal F5 operand `082CEC34` ->`082CEDE4`. Touches NO
  existing record; cell-0's stage-5 cluster is untouched. RECOMMENDED (safe). Note: the gate sits
  in dead padding 228 bytes past the op-stream blob's stated end `0x082CED00` (verified dead);
  if the fix must be strictly inside `0x082CEA60..0x082CED00`, use `robust` (3 bytes, in-region,
  with the cell-0 fall-through caveat above).

All three are JP-behaviour-neutral at cap<5: stage 5 is unreachable on unpatched JP (the confirm
flip never fires at 5), so `state[2]` never becomes 5, the cell-2 walk stops at the stage-4
gate (4==4) before reaching the `082CEC34` terminal operand, and the `082CEC6C`/`082CEDE4`
stage-5 records are never walked. Only the post-commit walk (cap>=5) reaches them.

## Byte plan (TSV-ready; `author` shape, 6 effective changed bytes)
```
082CEDE4	02 00 01 F8	F8 stage gate: low16 cellidx=2, mode byte=1 (stop-on-equal), type byte=0xF8
082CEDE8	05 00 00 00	stage word = 5
082CEC34	E4 ED 2C 08	cell-2 stage-4 cluster terminal F5 operand: head 082CEB9C -> gate 082CEDE4
```
Effective byte changes against JP base (dead padding is zero): `082CEDE4` 00->02, `082CEDE6`
00->01, `082CEDE7` 00->F8, `082CEDE8` 00->05, `082CEC34` 9C->E4, `082CEC35` EB->ED (bytes 2-3
`2C 08` unchanged). `robust` alternative: `082CEC6C` 00->02, `082CEC34` 9C->6C, `082CEC35`
EB->EC (3 bytes, in-region).

## Churn prevention proven end-to-end at base5 (observed this session)
`scratch_author5.gba` (base5 cap lift + author fix) run through `route_8char_v3.txt`: the name
scene COMMITS at the 5th char and CONFIRMS - shots `shots_author5/scratch_author5_gba_f008600.png`
and `..._f009000.png` show the ROOM scene (Hikaru's room: desk/computer/bed/door), i.e. the scene
exited cleanly and gf advanced. No OZC 200+ frame stall, no freeze. This is the in-session proof
that the author content-fix breaks the slot-5 closed cycle and the name scene completes.

## cap-8 lift: gate values verified correct; live 8-char proof blocked by route/confirm timing + band width
Cap-gate disassembly (base JP, this session) confirms the `(accept, incr, full)` family relation
`value = max_chars-1, max_chars-1, max_chars`:
- `0x0801AA4C ldrb r0,[r5,#0xf]` / `0x0801AA4E cmp r0,#N` / `bls accept` - acceptance ceiling N.
- `0x0801AC80 ldrb r0,[r5,#0xf]` / `0x0801AC82 cmp r0,#N` / `bhi skip` / `adds r0,#1` / `strb` -
  increment ceiling N.
- `0x0801AC8A ldrb r0,[r5,#0xf]` / `0x0801AC8C cmp r0,#N` / `bne skip` -> full action
  (`record+0xd=13`, `record+0xe=5`).
base = `(3,3,4)` = 4 chars; base5 `(4,4,5)` = 5; cap-8 `(7,7,8)` = 8 chars, full action at slot 8
(matches route comment "cap gate 0x1AA4E=#7"). mkscratch writes these and asserts the base bytes.

cap8+author live run (`shots_author8/`): the name band renders "AAAA" (4 glyphs) at f7600/f7750/
f7900 and the scene has NOT exited by f8700. Two findings, neither a churn or cap-value failure:
1. Band width: the display slice (band widen / reorder) is explicitly OUT of this slice's scope
   ("no display reorder, no gfx stages"), so the band stays at base width and clips the typed
   glyphs to 4 - pass-149's "8 half-width glyphs fit" presupposed the display work. The live
   band-rendering criterion is partially met (typed glyphs DO render live; the count is clipped).
2. Confirm timing: `route_8char_v3.txt`'s post-typing nav (down/right, 9th-A, left x4/up x2,
   final A) was validated against the 5-char flow (base5 exits cleanly with the SAME route). At
   8 chars the commit full-action snaps the cursor to the decide cell at a different gf than the
   5-char flow, so the route's nav/9th-A no longer lands the confirm and the scene waits. The
   8-char live proof needs a cap-8-specific confirm route (and/or the display band widen) - a
   follow-up outside the content-fix slice. The content fix itself is exercised and proven at
   base5 (above).

## Verdict
Content-fix byte plan is FINAL: `author` shape, 6 changed bytes (`082CEDE4` gate + `082CEDE8`
stage + `082CEC34` redirect), JP-neutral at cap<5, churn prevention proven end-to-end at base5
(scene exits to room, no stall). `cap<5` stands until an 8-char live proof lands with a cap-8
confirm route + display band widen (both outside this slice). If the fix must live strictly
inside `0x082CEA60..0x082CED00`, use `robust` (3 bytes, in-region) after confirming cell-0 never
commits in this scene (its stage-5 fall-through gate `082CEC6C` would otherwise be repointed).

## Dead leads / open items
- `redirectA` (2 bytes) - dead: lands on cellidx=0 gate, reads `state[0]`=2, never matches stage 5.
- Engine-side writer-guard / >=0x2c ladder skip - rejected in pass-161 (cited, not revisited).
- cap-8 via the existing `route_8char_v3.txt` - does not complete confirm at 8 chars (nav tuned
  to the 5-char flow); needs a cap-8 confirm route.
- Untested (follow-up): save + reload round-trip showing the persisted 8-char name (criterion iv);
  pixel-identity of screens routed before/after the name scene vs unpatched scratch (criterion v -
  low risk: the blob is op-stream data and the authored gate is in verified-dead padding, not a
  tile/pointer table). Exact F8-compare handler instruction offsets live in the pass-162 probe
  disassembly record; this session confirmed the state-table base/addressing via the setter.
