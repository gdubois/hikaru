## Pass 158 (2026-12-14) - op re-dispatch loop skips the cursor advance for op types 0x2c and above, pinning the 5-char name-scene churn
Slice owner: OpEmitterTrace. ROM under test `work/gfx/p148/scr_s1b.gba`; base comparison
`work/gfx/p156/base5.gba` (base JP + 3-byte cap gate, `mkbase5.py`). Route
`work/gfx/p148/route_8char_v3.txt` (mode poke `f5300 0x0200B150=2`). Probe
`work/gfx/p158/probe_q.py` (op-chain event tracer + per-frame slot/cursor/op dumps); trace
`work/gfx/p158/runQ.txt`. Supporting scratch under `work/gfx/p158/` (thumbdis.py, dis_regions.py,
branchscan.py, romdump.py, probe_emitter.py). Continues pass 156's open lead: explain the ~70x
op volume the 5-char name scene emits. No build, no commit, no status.md edit. Pass-156 facts
cited, not re-measured.
## Headline: the churn is a self-sustaining op re-dispatch loop that skips the cursor advance
The 5-char name scene's churn is NOT extra work issued by the scene scheduler. At the
5th-character frame (gf=7307) the sched **stops** (SENTRY 9->4->0, SCASE 5->2->0, SGATE 4->1->0
across gf=7307->7308) while the op re-dispatch tail **spins** (OZC 5->225->246 per frame,
~78.5k steps/frame vs ~19.4k normal). The loop is the opd type tree (`0x08024616`) -> loop
tail (`0x08024C42`) -> Z dispatcher (`bl 0x08022020` at `0x08024C5E`) -> back to the type tree
(`0x08024C66`). For op types **>= 0x2c** the ladder `0x08024624 bhi 0x08024658` ->
`0x08024660 bhi 0x080246b8` -> `0x080246C0 bhs 0x080246c4` -> `0x080246C4 b 0x08024c42` lands
on the tail **after** the cursor-advance store (`0x08024C3C ldr r0,[r7]` / `0x08024C3E adds
r0,#4` / `0x08024C40 str r0,[r7]`), so the cursor is never advanced and the same op is
reprocessed every iteration.
## There is no runtime op enqueue - the "emitter" is the cursor into a ROM-resident stream
The op stream lives in ROM (`0x082CEBxx`); no pc appends ops at runtime. What the 5th commit
changes is the slot's op **cursor** (`[0x0200D440]`), which the re-dispatch loop reads each
iteration. The type is extracted as `op_word >> 24` (`lsrs r0, r3, #0x18` at `0x0802461A`) -
the 4th byte of the 8-byte op - and matched against `0x2c`.
## Observed transition at the 5th commit (runQ.txt, slot 0200D440)
- Pre (window A gf=7247..7249; wB gf=7291..7306): cursor `082CEC28`, op
  `02 00 01 F8 04 00 00 00` (byte3 type 0xF8, byte4 0x04), OZC=5/frame, OEND=0, T22B=0.
- gf=7307 (5th char): SGATE 4->1, SENTRY 9->4, SCASE 5->2; OZC jumps to 225, OEND=223,
  ZEND=895, ZLOOP=893, T22B=221; cursor moves to `082CEBCC`, op byte4 04->00.
- gf=7308+ (churn): SGATE=0, SENTRY=0, SCASE=0; OZC=246, OEND=246, ZEND=984, ZLOOP=984,
  T22B=246; cursor pinned `082CEBCC`, op `02 00 01 F8 00 00 00 00`.
The cursor read is direct (`[0x0200D440]` in the ozc dump), not a correlation. Note the
pre-commit op is ALSO type 0xF8 yet does not churn (OZC=5) - so the trigger is the commit
changing the cursor/scene state, not merely the op type being present (open question 2).
ZEND/ZLOOP=984=4x OZC=246: the Z dispatcher does ~4 internal dispatches per bl-Z reach;
pass-156's "~880 dispatcher dispatches/frame" is the same order (different hook scope).
## Consumer chain (static, capstone)
nameloop `0x08019074` -> `bl 0x08017b60` -> `bl 0x08020ed0` -> sched `0x08020EEC` (struct arg,
gate `[struct]==1`, 9 entries at +0xc stride 12) -> case `0x08020fc2` calls opd `0x080245FC`.
The opd holds `r7`=slot and `[sp+0x18]`=queue end; the Z dispatcher advances `[r5]+=8` at
`0x08022C40-44` and compares the end at `0x08022C50`. The tail's end compare
(`0x08024C46 cmp r1,r0` / `0x08024C48 beq`) should exit when the cursor reaches the queue end,
but the pinned cursor never does.
## The field the 5th commit changes
The slot's op cursor `[slot]` moves `082CEC28` -> `082CEBCC`; this is the value the re-dispatch
loop reads. Once it points at the type-0xF8 op the no-advance class is selected and the loop is
entered. **The write that stores `082CEBCC` into `[0x0200D440]` is NOT pinned** - the exact
writer pc is an open question. The post-commit cursor is near the sched entry that feeds slot
0200D440 (`w2=082CEB9C`), suggesting the cursor is sourced from a sched/scene field rather than
enqueued at runtime.
## Open questions (not fully pinned)
1. **Writer pc**: what stores `082CEBCC` into `[0x0200D440]` at the 5th commit.
2. **Pre-commit no-churn**: the pre-commit op is also type 0xF8 but OZC=5 - what differs (cursor
   vs queue-end relation, or scene state) that gates the loop.
3. **ZENT=0**: the `bl-Z` target is `0x08022020` (capstone) but the Z entry hook never fires
   while OZC=246 - Z returns before the hook pc, or a probe artifact.
4. **T22B=246 with type 0xF8**: the `T22B` subpath (`0x0802472E`) is gated on byte3==0x22 yet
   fires 246x while the churn op's byte3 is 0xF8 - reach path unresolved.
5. **Loop termination**: why ~246 iterations/frame rather than infinite given the pinned cursor;
   the exit condition is not pinned.
6. **Sched stop vs spinning loop**: SENTRY/SCASE drop to 0 at the commit while the re-dispatch
   spins - the loop appears to outlive the sched call that entered the opd.
## Dead leads
- The pos setter `0x08008258` writes a display table (`[r2+0x10]/[r2+0x12]`), NOT the slot
  cursor; it does not reset the cursor.
- Pass-156 verdict (a) "fix the 5th object link" remains moot (chain acyclic, TERM -).
- Pass-156 verdict (b) "bound `0x080078E4`" remains off-target (it barely runs).
- The Z dispatcher's common advance (`0x08022C40`) does not apply to the pinned type-0xF8 op.
## Patch-shape verdict: no safe name-scene-only fix; cap<5 stands
The re-dispatch loop and the cursor-advance skip live in the **shared** opd/type-tree, and pass
156 showed the churn reproduces byte-identically on base JP (`base5.gba`) - a base-ROM defect
exposed by the 5th character, not a translation artifact. Any correction to the type-tree /
cursor-advance path touches every scene sharing the op machinery. No name-scene-only bound on
the emitter was found, and the emitter/write pc itself is unpinned (open question 1). **The
shipped boundary therefore remains the base JP's designed input cap < 5** (pass-156 verdict c).
Lifting the cap to 8 first requires explaining and fixing the re-dispatch loop in a way that
cannot affect other scenes.
## Repro
`wsl -e python3 work/gfx/p158/probe_q.py work/gfx/p148/scr_s1b.gba work/gfx/p148/route_8char_v3.txt 7250 f5300 0x0200B150=2`
(TO=7250 stops phase 1 pre-5th-char; env knobs P158_NPRE/P158_SKIP/P158_NPOST/P158_STALL).
Window A = normal frames, window B = the commit + churn frames. Traces and scratch under
`work/gfx/p158/` (gitignored).
