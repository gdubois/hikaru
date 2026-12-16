## Pass 161 (2026-12-14) - the cursor writer is the name-scene confirm stage flip and the churn is a content-level closed cycle with no reachable match record
Slice owner: CursorWriterHunt. ROMs under test `work/gfx/p156/base5.gba` (base JP + 3-byte cap
gate) and `rom/Hikaru no Go (Japan).gba` for static scans; route
`work/gfx/p148/route_8char_v3.txt` (mode poke `f5300 0x0200B150=2`). Probes
`work/gfx/p161/probe_w.py`, `probe_w3.py`, `probe_w4.py` (slot-word ring watcher + setter/
caller hooks + per-gf counters), `scan_ops.py` (static type/stage/chain scan of the op blob);
traces `runW.txt`, `runW2.txt`, `runW4.txt`, `runW5.txt`, `runScan.txt` (gitignored scratch).
Cites pass-158 facts (churn mechanism, ladder addresses, sched structure), not re-measured.
No build, no commit, no status.md edit.

## Headline: the commit flips a script-state halfword, and the op blob has no record that can ever match it
The 5th-char commit is two independent events. (1) The name-entry scene update writes the
cell-2 script stage byte 4 -> 5 into the state table halfword `0x0200D1D4` via the shared
stage setter (`bl 0x08022CB8` at `0x0801AD16`, `strh` at `0x08022CC4`), gf 7307. (2) The op
walk for the cell slot `0x0200D440` then finds no F8 record whose stage equals 5 on the chain
it walks: the head chain covers cell-2 stages 0..4 and its terminal F5 operand points back at
the head, closing a cycle. The stage-5 records exist in the blob but for cells 0/1 and have no
incoming edge. So the re-dispatch loop is content-driven: the code (ladder skip, Z dispatch,
sched) is behaving as authored for states the data covers. Both pass-158 patch shapes fail on
this split: guarding the writer kills legitimate confirm logic shared by every cell, and
"fixing" the >= 0x2c ladder skip double-advances the self-advancing op family in every scene.
The shipped boundary stays cap < 5.

## q1 - the writers, pinned
State flip (cause): scene update block `0x0801ACF2..0x0801AD3C` (name-entry scene) makes five
setter calls per frame with index r0 = 0,1,2,4,3 (bl at `0x0801ACFE`, `0x0801AD0E`,
`0x0801AD16`, `0x0801AD1E`, `0x0801AD32`/`0x0801AD3C` branch); each passes the cell record's
stage byte (`ldrb r1,[r5,#0xd/0xe/0xf]`) or a computed stage. Setter `0x08022CB8` stores the
halfword at `0x0200D1D0 + 2*r0`. gf 7307 wall-watch on `0x0200D1D0..0x0200D1D6` shows four
halfword writes: D1D0 5->2, D1D2 0->0x58, **D1D4 4->5**, D1D6 1->0. The D1D4 write is the
`r0=2` site at `0x0801AD16` (stage byte from cell record +0xf): the commit is what makes that
byte 5; every pre-commit frame writes the same values (no change, no wall entry).
Cursor moves (slot word `0x0200D440`): first deviant store `0x08022C44` (`str r0,[r5]`,
r0 = cursor+8, Z tail) inside the Z dispatcher on the first post-commit Z call (caller
lr = `0x08024C62`, OPD tail region; gf 7308 step window - pass-158's per-frame dump labelled
the same commit frame 7307). Followed by: F5 operand-jump store `0x080227E4`
(`str r0,[r5]`, r0 = [r0+4] = the F5 record's operand word) C30 -> B9C; OPD tail +4 stores
`0x08024C3C..40`; the 22-record handler advance. Observed move chain: C28 -> C30 -> B9C ->
BA4 -> ... -> BCC -> BD4 -> BAC -> BC4 -> BC8 -> BCC (closed cycle; BCC is the value
pass-158 saw at frame end). Code path: slot `0x0200D440` = sched struct `0x0200C320` (table
`0x0200C32C`, count at +8 = 9, entries stride 12, gate `[struct]==1`) entry idx3, sel=2,
w2 = `0x082CEB9C`; OPD `0x080245FC` case from sched `0x08020FC2`; the op record is type F8,
byte2 = 01 (cell index 2).
Ring-buffer caveat: the probes record *reported* pcs; empirically 16-bit store instructions
report executed+4 (`strh` at `0x08022CC4` appears in the ring at `0x08022CC8`) and branch-
adjacent pcs run +2 past the executed instruction, so ring triples are read against a
disassembly of the site, not taken literally.

## q2 - what gates the loop post-commit but not pre-commit
Pre-commit (gf 7305-7307): OZC = 5/frame. Each cell's walk terminates because its F8 record's
stage word equals the state halfword the setter wrote (match -> Z returns 1, no advance).
The sched is still issuing entries (SENTRY 9, SCASE 5, SGATE 4). Post-commit the state halfword
is 5 while the head chain's cell-2 clusters cover stages 0..4 (F8 records `082CEBCC`,
`082CEBE4`, `082CEBFC`, `082CEC14`, `082CEC28`, all low16 = 0002): none matches, every F8 goes
to the advance path, and the stage-4 cluster's terminal F5 operand word (`0x082CEC34` =
`082CEB9C`) jumps back to the head. The sched stop (SENTRY 9->4->0, SCASE 5->2->0 at
gf 7307->7308) is a consequence of the frame never completing, not a cause: the spin is
OPD-internal re-dispatch (`0x08024C5E` -> type tree -> `0x08024C66`), which needs no sched.

## q4 - termination in normal play, and who emits type >= 0x2c
Normal termination is a stage match (ret 1) or an F0 end record. The >= 0x2c ladder skip
(pass-158: `0x08024624 -> ... -> 0x08024C42` lands after the cursor-advance stores) is
deliberate for the self-advancing family: F5 operand jump, 22 advance, 08 pointer records,
F0 end, plus flow types. Static scan of `0x082CE000..0x082CF000` (4-aligned): types present
00, 08, 11, 20..2B, 3F, 40, 60, 61, 62, 64, F0, F5, F8 - the family is common, the skip is
load-bearing, and no >= 0x2c op ever fails to advance by itself in a terminating walk.
Record layout decoded from the blob dump: per-stage cluster
`[22/29][data][F8 typeword][stage word][F5][operand word]`; head `082CEB9C` is an F8 stage-2
record whose F5 chains the stage clusters; the stage-4 cluster's F5 operand is the head.
Stage-5 F8 records exist (`082CEC3C`, `082CEC6C`, `082CEC84`, `082CECB4`, stage word = 5) but
their cell-index words are 0/1, and the chase table over the whole region shows their only
inbound pointers are intra-stage-5 (`082CEC78 -> 082CEC3C`, `082CECCC -> 082CEC84`). Nothing
authored routes a cell-2 stage-5 state anywhere but the head cycle. The cycle is content; the
code never sees a state its data cannot answer.

## q3 - the dispatch-count gap, ZENT=0, and the second Z call site
Per-gf counters (runW4/runW5): OZC (external OPD -> Z calls) 5 pre / 226, 241 post; ZENT2
(range hook at the Z entry) 7 pre / 227 post = OZC + 1 - pass-158's ZENT=0 was a hook-address
artifact of exact-pc matching on a bl target, not a missing dispatch. ZINT (internal Z
re-dispatch) 898, 966 post = ~4 per external call; ZQP (internal Z iterations) 12141, 13043
= ~54 per external call; ZTBL (type-table walks) 9915, 10620. The ~880-vs-246 gap in
pass-158 is therefore two nested loops, not two emitters: external OPD-level calls vs
internal Z-level re-dispatch. The second Z call site `0x08020F98` is confirmed as the sched
Z-loop (`0x08020F8C..0x08020FA0`: load entry ptr, type = [r4+3], F8/F0 compare, loop until
ret != 0 or type F0); it fires per sched entry pre-commit and stops with the sched, leaving
OPD re-dispatch as the only post-commit Z caller. Carry-over re-confirmed: sched fn entered at
`0x08020ED0` (bl from the name loop `0x08017BC2`; SGATE hook `0x08020F10` fires with
lr = `0x08020EE1`/`0x08022043` under the +2 report quirk), struct `0x0200C320`, count at +8,
entries at +0xC stride 12, gate `[struct]==1`, 9 entries, the five sel=2 entries being the
character cells (w1 = slot address, w2 = script pointer).

## Patch-shape verdict
(a) Cursor-writer guard: REJECTED. The D1D4 4->5 flip is legitimate confirm logic; the setter
and the five scene call sites are shared by all cells and all stages. Guarding the setter or
the call site breaks every cell's confirm animation, not just the 8-char case.
(b) Ladder fix (make type >= 0x2c advance): REJECTED. The skip is the self-advancing family's
contract; a +4 tail at `0x08024C3C` double-advances every F5/22/08/F0/3F/40/60-64 op in every
scene sharing the dispatcher (region histogram alone lists them all).
(c) No safe fix yet. The correct fix is content-level and scene-local: a cell-2 stage-5 record
plus an edge into it (redirect `0x082CEC34`, or the head, at the stage-5 cluster head
`082CEC3C`/`082CEC6C`), i.e. authoring into the name-scene script blob
`0x082CEA60..0x082CED00`. Not attempted: the blob is format-surgery without a full record-
format decode, and whether the compare handler checks the cell-index low16 word is unknown
(stage-5 clusters cover cells 0/1 only). **cap < 5 stands.**

## Dead leads
(i) First scan run read all zeros: cart address typed 9 digits (`0x0802CEC28` for
`0x082CEC28`), file offset landed at 0x782CE000 (out of an 8 MiB ROM); an od cross-check
caught it, not the scan. (ii) Chasing chains via `[addr+4]` as pointers: +4 is the stage word
on F8 records; operand words live on F5/08 records. (iii) hwv/w1 record fields computed from
the cursor instead of the op word produced plausible-but-wrong halfword values; the wall-watch
op dump is authoritative. (iv) Treating ZENT=0 as evidence Z was not entered: hook artifact.
(v) Hunting the ~880 count as a second external emitter: it is the internal Z loop (ZINT).

## Repro
`wsl -e python3 work/gfx/p161/probe_w4.py work/gfx/p156/base5.gba work/gfx/p148/route_8char_v3.txt 7250 5300:0x0200B150:2`
(env P161_START/P161_END/P161_STALL; setter hook range `0x08022CB8..0x08022CBC`);
`wsl -e python3 work/gfx/p161/scan_ops.py "rom/Hikaru no Go (Japan).gba"`.

## Open leads
(i) Does the F8 compare handler check the cell-index low16 word? If not, a redirect edge to
`082CEC3C` terminates the cycle with one 4-byte content patch; if yes, authoring is required.
(ii) Whether other scene blobs (other sched w2 regions) contain the same closed-cycle shape
under state flips - one static scan per blob region would answer. (iii) The `F7 03 0002`
record at `082CEC44` (stage-5 cluster body) - action/animation semantics unknown.
