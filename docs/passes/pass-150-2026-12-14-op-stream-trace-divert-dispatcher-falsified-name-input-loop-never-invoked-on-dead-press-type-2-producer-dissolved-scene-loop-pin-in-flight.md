## Pass 150 (2026-12-14) - op-stream trace: divert dispatcher falsified, name-input loop never invoked on dead press, type-2 producer dissolved, scene-loop pin in flight

Investigation only - no build, no battery, no release. This closes the op-stream decode that pass
148 opened and pass 149 left open (the input side of the 8-char name question). ROM under test:
`work/gfx/p148/scr_s1b.gba` (stride-1 edit set + normal-cell gate `0x1AA4E` #3->#7); route
`work/gfx/p148/route_8char_v3.txt` (mode poke `f5300`, 5 alnum chars typed by f7311 -> slot=5, 6th
press dead at f7421). Probes and dumps live in `work/gfx/p149/` (gitignored scratch), all run via
WSL; the scratch trace file is titled "Pass 149 FINDINGS" because it was worked in the p149 dir
beside the render recon. Full trace with every register: `work/gfx/p149/FINDINGS.md`.

## Headline correction (supersedes the pass-148 / pass-149 framing)
Pass 148 recorded that with non-SJIS buffer bytes and slot >= 1 "the scene op stream stop[s] calling
the keypad dispatch entirely (zero hits, tick frozen)"; pass 149 repeated "the scene op stream skips
the keypad dispatch". **Both framings are wrong.** There is no branch, divert or gate that skips the
keypad dispatch. The name-entry scene's **input loop (`0x08019074`) is simply never invoked** during
the dead press - the whole scene update goes un-called and only the generic event dispatcher
(`0x08022052`) keeps spinning. The earlier "divert dispatcher" candidate (`0x08022052`, gated on a
scene-state byte `>= 0x11`) is **falsified** (kept struck-through at the bottom so no future pass
re-chases it). Pass-148's two op-stream blockers resolve as:
- **Blocker (1)** (state-2 consumes a non-zero queued type-2 op; producer latency): **DISSOLVED** -
  a misread; no per-key type-2 producer exists (see (b)).
- **Blocker (2)** (dispatch skipped on non-SJIS + slot >= 1): **REFRAMED** - not a skip branch but
  the scene-update *invocation* decision made in the main frame/scene loop, upstream of `0x08019074`
  (see (a)). The exact main-loop condition is **not yet pinned**; the scene-loop probe is chasing it
  (in flight at time of writing).

## Keypad struct ground truth (`0x0200B144`)
| off | field | live-typed (5 chars) |
|-----|-------|----------------------|
| +0x00 | state (u32) | 2 (flips 2->4->5->2 per char) |
| +0x04 | event-queue handle | `0x0200C32C` |
| +0x0F | **slot** (u8) | 0->1->2->3->4->5 at f6831/6951/7071/7191/7311 |
| +0x10 | **buffer** (8 B) | single hi-byte SJIS per char |

The scene-state region `0x0200B050-0x0200B080` is **static** across the whole typing window
(`probe_phase.py`): only keypad state/slot move, so no handler-selection word lives there.

## (a) The dispatch-skipping branch - CORRECTED: there is none; the loop is not invoked
Call chain while ALIVE (held-A press, `probe_callchain.py` / `probe_scenetick.py`):

```
scene-tick / name-input loop  0x08019074-0x080190C4
  0x08019098: bl 0x08017b60        ; name-input handler   [namecall]
  0x080190bc: bl 0x08017dc8        ; loop gate            [gatecall]
               cmp r0,#0 ; beq 0x08019098   (run name input iff gate==0)
name-input handler 0x08017b60 -> op-switch 0x080173AC -> case-12 0x0801759A
  -> bl 0x0801A988 (keypad dispatch, lr=0x0801759F)
```

Region hit counts, alive vs dead (`probe_scenetick.py`, 200000 steps, held A):

| region | ALIVE (TO=7300) | DEAD 6th press (TO=7420) |
|---|---|---|
| scene-tick loop `0x08019074-0x080190D0` | 122 | **0** |
| name-input call `0x08019098` | 18 | **0** |
| loop gate call `0x080190bc` | 36 | **0** |
| keypad dispatch `0x0801A988-0x0801A99E` | 80 | **0** |
| op-switch / case-12 | 72 / 24 | 0 / 0 |
| event dispatcher `0x08022052-0x0802206C` | 1014 | 28218 |

The dead press is therefore **not a branch that skips the dispatch** - the entire name-input scene
update is never invoked. The in-loop gate does NOT flip: gate `0x08017dc8` reads bit 1 of
`[0x0200B06A]`, which is `0x08` (static, `probe_phase.py`), so bit 1 = 0 constantly and the gate
always returns 0 (pass). It is not the blocker.

**Where the loop is invoked from** (`probe_traceinto.py`): the loop is entered via the main
frame/scene loop - path `0x0800104A-0x08001062` loop -> the small scene/system thunks at
`0x08000AD8 / 0x08000AEC / 0x08000AFC` -> into the loop. The loop prologue `0x08019074-0x08019096`
does **not** run; the loop is entered mid-function, i.e. invocation is driven by the main loop, not
a `bl 0x08019074`. The main-loop block carries a `0x0800104A: cmp r4,#3` scene/state check
(r4=`[sp,#0x5c]`) in the epilogue of the big scene-processing function - the leading candidate for
the selection that stops invoking the name-entry update after the 5th char, **not yet pinned**.

**Invocation mechanism** (`probe_stackcaller.py`): the region runs at a stable frame base
`sp=0x03007EFC` with `[sp]=0x080000F0`. That value is the halt-return the ARM reset stub leaves in
`lr`: reset vector `0x08000000: b 0x80000c0` reaches stub `0x080000C0`, which does
`ldr r1,[pc,#0x14]` (`r1=[0x08000100]=0x08019075`), `mov lr,pc` (`lr=0x080000F0`), `bx r1` ->
`0x08019075`. The only pointer to `0x08019075` in the ROM is at `0x08000100`. So the region is
reached by a **computed `bx`** from the reset/entry stub (not a `bl`) - consistent with the prologue
never appearing as a normal call site (and why static call-site hunting found nothing). Whether the
region is then re-invoked per frame or is a long-running loop, and why re-invocation stops after
slot=5, remains unpinned (same open item as above).

**(a) answer:** there is **no instruction that skips the keypad dispatch on buf[0]/slot**. The
dispatch is unreachable in the dead press because the name-input scene's input loop (`0x08019074`)
is not invoked; the in-loop gate reads a constant. The skip is a **scene-update-invocation**
decision made in the main frame/scene loop, upstream of `0x08019074`.

## (b) Type-2 event producer - blocker (1) DISSOLVES
`probe_deadpress.py` + `probe_press6.py`: the event queue `@0x0200C32C` is a **frozen batch of 9
records** (type-4 `0x0200CF60/0x0200CF78`, type-2 `0x0200D418/440/468/490`, ...), count **9 for the
whole window - never drained, never re-posted**. There is **no per-press type-2 push**; the
`bl 0x80215C4` type-2 check in state-2 (`0x0801AA04`) is a static gate that is always true against
this batch, not a per-key signal. Key input rides the physical query (`bl 0x930C`; KEYINPUT
`0x04000130`, A held ki=`0x03FE`). Live chars 1-5 flip state 2->4 on the press frame then back to 2
~10 frames later with slot++. The 6th press (f7421, slot=5) keeps state **2** (no flip) because -
per (a) - the name-input loop is never invoked, so the state machine never runs.

**Conclusion:** pass-148 blocker (1) ("state-2 consumes a NON-ZERO queued type-2 op; who posts
type-2, at what latency") is a **misread**: no per-key type-2 producer and no consumption latency
exist. The 6th press dies for the reason in (a).

## (c) Workable 8-char entry phase - not found
Both a poked ASCII entry and a live-typed ASCII buffer stop invoking the name-input loop by the 6th
press (slot=5), so neither can commit chars 6-8. The content/slot -> "stop invoking the name-entry
update" link is the unpinned main-loop decision (see (a)). Until it is named and avoided, no 6-8
char entry lands.

## Open item (scene-loop pin in flight)
Pinned: the dead press never invokes the name-input loop (`0x08019074`); the in-loop gate is
constant; the loop is entered from the main frame/scene loop (`0x08000Axx` / `0x0800104A` region) via
a computed `bx` from the reset stub. **Not pinned:** the exact main-loop condition that decides
whether to invoke the name-entry scene update, and why it stops after the 5th char (slot=5). The
scene-loop probe (tracing the big scene-processing function containing `0x0800104A` and the
`0x08000Exx`/`0x080010xx` frame loop during alive vs dead press, watching its scene-index / state
register r4=`[sp,#0x5c]`, `cmp r4,#3`) is in progress; this entry gets the pin when it returns.

Landing 8-char requires keeping the name-input update invoked through slot 5-8 (or re-entering it).
No workable phase found; no screenshot.

## FALSIFIED (kept so no future pass re-chases it)
The earlier model claimed the dead state "diverts to a separate jump-table dispatcher in the
`0x08022052` region" gated on a scene-state byte `sub_obj[3] >= 0x11`, tail-jumping via
`0x0802206A mov pc,r0`. **This is wrong.** `probe_divwrite.py` captured the CPU's actual registers
at the `0x08022052` byte load: r5 = `0x0200CF78 / 0x0200D418 / 0x0200D440 / ...` (the
**event-queue records**, 0x28 apart), and the byte read is `0x00` or `0xFC` in **both** the alive and
dead states - it never crosses `0x11`. `0x08022052` is a generic event dispatcher processing queued
events; its hot spin during the dead press is normal event processing, not a diversion that skips
the keypad. The real skip is the un-invoked name-input loop described in (a).

## Artifacts
`work/gfx/p149/FINDINGS.md` (full trace), probes `probe_callchain.py`, `probe_scenetick.py`,
`probe_phase.py`, `probe_rangehist.py`, `probe_traceinto.py`, `probe_divwrite.py`,
`probe_deadpress.py`, `probe_press6.py`, `probe_stackcaller.py`, `trace_opstream.py`, `rdis.py`;
dump `deadpress_6800_7450.txt`. All gitignored scratch.
