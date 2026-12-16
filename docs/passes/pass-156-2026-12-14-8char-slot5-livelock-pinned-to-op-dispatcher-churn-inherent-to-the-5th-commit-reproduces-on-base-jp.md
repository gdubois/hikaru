## Pass 156 (2026-12-14) - 8char slot5 livelock pinned to op-dispatcher churn inherent to the 5th commit, reproduces on base JP
Slice owner: LivelockHunt. Base JP ROM `rom/Hikaru no Go (Japan).gba` (sha1 a96299f5...3e65af);
ROM under test `work/gfx/p148/scr_s1b.gba` (stride-1 edit set + normal-cell gate); base comparison
`work/gfx/p156/base5.gba` (base JP + minimal 3-byte cap-gate patch, `mkbase5.py`). Route
`work/gfx/p148/route_8char_v3.txt`. Probe `work/gfx/p156/probe_livelock.py`; traces `runB.txt` /
`runC.txt` (scr_s1b) and `runBase.txt` (base5), normal-frame baseline `runNormal.txt`
(`probe_normal.py`). No build,
no commit, no status.md edit. Continues pass 153's next-steps 1-3 (register/stack dump at the
livelock, base-ROM comparison, patch-shape assessment); pass 152/155 facts cited, not re-measured.

## Headline: the livelock is a persistent 4x op-dispatch churn, NOT a frozen frame
Pass 153's framing - "the frame never completes, gf frozen at 7307, the main loop never re-enters
the name update" - is **falsified**. `gf` (0x02005154) keeps advancing. After the 5th-character
commit (gf=7307) every frame takes **~78.5k steps vs the normal ~19.4k (4.0x)** and never recovers:
every post-commit frame observed (gf 7308->7309 .. 7317->7318, 10 frames) takes 78450-79459 steps
(78552, 79267, 79459, 79368, 79376, 79280, 78482, 78479, 78450, 78479). The probe's "FREEZE" label is a calibration artifact: `stall_lim = 4 * max_spf =
77732`, and the 7307 frame completes 1128 steps *after* the probe gives up (77732 + 1128 = 78860 =
4x normal). The scene state is static across the churn (object chain, scene record 0x0200B060,
keypad 0x0200B144 all unchanged; "last healthy transitions" f7304..f7311 identical) and input is
dead (pass 150's dead 6th press), so it *looks* frozen to the player - but the CPU is burning 4x
cycles every frame, forever. The churn is steady-state, not runaway: the op-queue hit count is
near-constant across all 10 post-commit frames (18363-18752, a ~2% spread), i.e. the name scene
stably re-processes ~880 ops every frame - it neither drains the queue once nor grows it. That is
the non-terminating cycle.

The extra **~59k steps/frame** are absorbed almost entirely by the op dispatch/queue/setter
machinery (region hit counts: normal baseline `runNormal.txt` gf7247->7250, a consistent
19354-19433 steps/frame, vs the first churn POST frame gf7308->7309 in `runC.txt`):

| region (pc range)            | normal | churn   | delta    |
|------------------------------|--------|---------|----------|
| opq  0x08022C00 queue advance| 260    | 18694   | +18434   |
| Z    0x08022020 dispatcher   | 304    | 16944   | +16640   |
| rom? general ROM code        | 9335   | 21380   | +12045   |
| pcfrz 0x08008200 pos setter  | 0      | 6643    | +6643    |
| lrfrz 0x08024700 disp tail   | 0      | 5906    | +5906    |
| opd  0x08024600              | 60     | 2461    | +2401    |
| h93  0x08009300              | 293    | 2557    | +2264    |
| copy/fill/helper/keypad      | ~4277  | (small) | -few k   |

The named op dispatch/queue/setter regions (opq+Z+pcfrz+lrfrz+opd+h93) grow **+52.3k, ~88% of the
+59.2k net**; the general ROM code the op handlers call into (rom?) adds +12.0k and rendering/other
regions fall a few k to compensate. The op dispatcher iterates **56-72x** more per frame (Z 56x,
opq 72x).

## The failing cycle, pinned as far as a broad churn allows
- **Site:** op dispatcher `0x08022020` + queue advance `0x08022C40`. Reached through the name
  scene: the freeze stack carries `0x0801909D` (nameloop 0x08019074) and `0x08022074` (dispatcher);
  freeze pc = 0x0800827A (pos setter), lr = 0x0802472D (disp tail).
- **Per-op test:** `0x08022052 ldr r1,[r5]` (op ptr) -> `0x08022054 ldrb r0,[r1,#3]`
  (**type byte [op+3]**) -> `0x08022056 subs r0,#0x11` / `cmp r0,#0xEE` / `bls` (range-check
  type in 0x11..0xFF) -> jump-table `0x08022062 lsls #2` / `ldr [pc,#8]` / `mov pc,r0`
  (0x0802206A, tail-jump to the op handler).
- **Cursor:** `0x08022C40 ldr r0,[r5]` / `adds r0,#8` / `str r0,[r5]` (**[r5] += 8 per op**, op
  size 8) compared against the queue end `[sp+0x18]` at `0x08022C50 cmp r4,r0`.
- **Counter register:** `[r5]` (the op cursor). It **advances normally** (8/op) - it is NOT stuck.
  The pathology is the op *volume*: ~880 dispatcher dispatches per churn frame (stall-window pc
  histogram: the dispatch path 0x08022054..6C and the queue path 0x08022C4E..68 each ~882 hits
  over 77732 steps ~ 1 frame) - versus a normal frame where the entire dispatcher region (Z)
  totals only 304 hits and the op queue (opq) 260.
- **No single tight loop:** the stall-window pc histogram is flat - top pc 0x0802205A = 883 =
  **1.1%** of the 77732 steps. The churn is distributed op processing, not one spinning branch.

So pass 153's question "which loop counter fails to advance, and which byte/word it tests" is
itself answered in the negative: **no counter is stuck and the frame completes**; the tested byte
per op is `[op+3]`, the cursor `[r5]` walks it 8 bytes at a time, and the op count is what
explodes.

## Terminator hypothesis (assignment #2): FALSIFIED
Runtime chain walk at the freeze (`dump_chain`, sign-extended byte links from the scene object
head): **5 nodes, head=2, status TERM** -
`B=2 obj=02006598 next=3 | B=3 obj=020065C8 next=4 | B=4 obj=020065F8 next=1 | B=1
obj=02006568 next=0 | B=0 obj=02006538 next=-1`. Acyclic, properly terminated (tail next=-1). No
self-link, no pointer into garbage past a 4-slot table, no missing -1. Pre-commit (gf7300..7307)
the chain was 3 nodes `[2,1,0]`; the 5th commit grows it to 5 nodes `[2,3,4,1,0]`. The object list
is finite and clean - it is **not** the cause. (The chain is the scene object list; the churn is in
the separate op stream - the two are not linked by a bad pointer.)

## Base-vs-scratch verdict: inherent to slot=5, glyph-encoding-independent
`base5.gba` = base JP + the minimal cap-gate patch only (`mkbase5.py`: `0x0801AA4E` #3->#4 accept
gate, `0x0801AC82` #3->#4 increment gate, `0x0801AC8C` #4->#5 full-action fires at slot 5; three
bytes, zero stride-1 edits). It stores the 5 chars stride-2 (buffer 0x0200B154 = `82 60` x5, the
original JP encoding). `scr_s1b.gba` carries the full stride-1 edit set + normal-cell gate and
stores the same 5 chars stride-1 (buffer = `41` x5).

**The two ROMs churn at byte-identical per-frame step counts** (78552, 79267, 79459, 79368, 79376,
79280, 78482, 78479, 78450, 78479) with identical region splits (opq:18694, Z:16944, pcfrz:6643,
lrfrz:5906, h93:2557, opd:2461, iwram:2196, rom?:21380 on the first churn frame). The stride-1
edit makes **zero** runtime difference - the op count is set by the scene structure (5 objects / 5
chars), not the glyph bytes. Verdict: **the livelock is inherent to processing slot=5 (the 5th
commit), not an artifact of the stride-1 edit's data and not of the shimmed mGBA.** This also
retires the pass 148 `0xBF00` nop-trap caveat as a livelock cause: it reproduces on base under the
same shim, and it is game logic.

## Patch-shape assessment (assignment #4)
- **(a) terminate/fix the 5th object's link at the writer - moot.** The chain is already correctly
  terminated (`[2,3,4,1,0]`, tail next=-1, TERM). There is no bad link to fix; the terminator
  hypothesis is falsified above.
- **(b) bound 0x080078E4's walk - off-target and risky.** `0x080078E4` (the scene-update helper of
  pass 153) registers essentially nothing in the churn stall window - its loop body (0x0800790C..64)
  shows 1-2 hits total, i.e. it is entered at most once and exits immediately, not looping. The actual
  churn site is the op dispatcher `0x08022020` / queue `0x08022C00`, which is shared scene-op
  machinery: the name scene reaches it through nameloop `0x08019074` (on the freeze stack), and
  other scenes reach the same op stream through the slot table. Capping the per-frame op walk there
  would risk every scene with a legitimate multi-op frame. Bounding the *named* target (0x080078E4)
  does not touch the churn at all.
- **(c) keep the input cap below 5 - SAFE, the recommended boundary.** base JP ships with exactly
  this (accept gate slot<=3, 4 chars). The churn is inherent to slot=5 in *unmodified* code
  (base5 reproduces it with only the cap-gate patched), so the cap is the designed, proven guard
  against the pathological state. Any "allow 5+/8-char" fix must first explain and fix **why the
  5-char name scene emits ~70x the ops per frame** (see Open lead) - that is deep shared
  scene/op-machinery work with cross-scene risk, not a minimal patch. Until then the cap stands.

## Dead leads (falsified this pass)
1. "gf frozen / frame never completes" (pass 153) - gf advances; frames complete at 4x cost; the
   FREEZE label was a stall_lim calibration near-miss.
2. "object list has no terminator / self-link / garbage at the 5th object" (assignment #2) - chain
   `[2,3,4,1,0]` terminates cleanly (TERM), acyclic.
3. "a single tight livelock loop / one stuck counter" - flat histogram (top pc 1.1%); `[r5]`
   advances 8/op; the op *count* is what explodes.
4. "stride-1 edit data dependence" - base5 (stride-2) is byte-identical to scr_s1b (stride-1).
5. "shimmed-mGBA 0xBF00 nop trap" (pass 148) - reproduces on base under the same shim; game logic.
6. "0x080078E4 scene-helper walk is the failing loop" (pass 153) - <3 hits in the churn; the churn
   is the op dispatcher reached via nameloop.
7. "the input-saturation clamp causes the livelock" - the clamp (cap 4) is a guard, not the cause;
   removing it (base5) reproduces the churn, so the churn is inherent to *processing* slot=5.

## Repro
Probe `work/gfx/p156/probe_livelock.py` - phase 1 runs the route to TO=7250 (mode poke
`f5300 0x0200B150=2` sets idle state-2 per the route header); phase 2 single-steps, calibrates
`stall_lim = 4 * max_spf`, declares FREEZE when gf stalls >= stall_lim, dumping regs / 1024-byte
stack / chain walk / scene-rec / keypad; phase 3 POSTs 800k steps printing per-frame region costs.
```
# stride-1 ROM under test (runC.txt)
wsl -e python3 work/gfx/p156/probe_livelock.py work/gfx/p148/scr_s1b.gba \
    work/gfx/p148/route_8char_v3.txt 7250 5300:0x0200B150:2:1
# base comparison (runBase.txt): build base5 first, then
wsl -e python3 work/gfx/p156/mkbase5.py
wsl -e python3 work/gfx/p156/probe_livelock.py work/gfx/p156/base5.gba \
    work/gfx/p148/route_8char_v3.txt 7250 5300:0x0200B150:2:1
# normal-frame baseline (runNormal.txt): pre-commit frames, 4 measured
wsl -e python3 work/gfx/p156/probe_normal.py work/gfx/p148/scr_s1b.gba \
    work/gfx/p148/route_8char_v3.txt 7250 4 5300:0x0200B150:2:1
```
Freeze detected at gf=7307 in both; the 10 post-commit frames (gf 7308->7309 .. 7317->7318) are
all ~78.5k steps in both, region-for-region identical. `runB.txt` is an earlier probe version (top-pc format) on the same scr_s1b ROM -
its churn top-pcs are 0x08022C50..5E (opq) and 0x08022054..5E (dispatcher) at ~970-985 hits each.

## Open lead (for the 8-char feature, not this pass)
The remaining question is *why* the 5-char name scene emits ~70x the ops per frame (~880
dispatcher dispatches vs ~25). Trace the op emitter on the name-scene update path (nameloop
0x08019074 -> op machinery) to find the count/loop bug that a 5th character triggers - e.g. an op
count or queue-end (`[sp+0x18]`) computed from a field the 5th commit corrupts. Until that is
found and fixed in a way that cannot affect other scenes, the input cap (shape c) is the safe
boundary for the livelock.
