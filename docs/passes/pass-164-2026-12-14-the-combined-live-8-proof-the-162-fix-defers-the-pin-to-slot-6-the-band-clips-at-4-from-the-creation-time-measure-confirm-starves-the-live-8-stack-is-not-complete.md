# Pass 164 (2026-12-14) - the combined live-8 proof: the 162 fix defers the pin to the slot-6 commit, the band clips at 4 from the creation-time measure, confirm starves - the live-8 stack is not complete

Slice owner: Name8Live. Scratch `work/gfx/p164/scratch.gba` = committed EN build `de313304...6410`
(pass-160 reorder hook) + cap-8 gate lift (1 byte each @ GBA `0x0801AA4E`/`0x0801AC82`/`0x0801AC8C`:
03->07, 03->07, 04->08) + pass-162 author content fix (6 bytes @ `0x082CEDE4`/`0x082CEDE8`/`0x082CEC34`).
Builder `work/gfx/p164/mkscratch.py` asserts the old bytes against the committed build. Routes
`route_v1.txt` (no nav) / `route_v2.txt` (nav+confirm); probes `p00_api.py`, `p01_poll.py`,
`p02_cursor.py`.

## Legs

| Leg | Verdict | Evidence |
|-----|---------|----------|
| (a) commits 5-8 take effect | Partial - commits 1-6 land (slot=6 at f5651); presses 7-8 produce zero object change (starved, not gate-rejected) | `p02_cursor.py` combined trace; `p01_poll.py` f5780-6100 quiet |
| (b) row geometry safe | Yes - no stomp; grid + band + OK cell intact at end frames | `shots_v1/scratch_gba_f008000.png`, `shots_v2/scratch_gba_f007600.png` |
| (c) confirm completes + scene exits | No - op-loop spin starts at the slot-6 commit (f5652) and starves every later press incl. nav holds and confirm; frames advance but the scene is never left | `shots_v2/scratch_gba_f007600.png`; `p01_poll` |
| churn signature | Present - frame-end PC never returns to idle `0x1F8` from f5652; lift-only control cycles 4 ops/frame (`082CEBAC/C4/CC/D4`) = live re-dispatch loop; magnitude per pass-158 ~880 ops/frame vs ~25 normal | `p01_poll` 5682-6100; `p02_cursor` liftonly trace |
| (d) band displays 8 glyphs | No - clips at 4 (`AAAA`) despite 6 commits | both end shots |

Controls: committed build + v1 = the slot-4 commit is the cap -> cursor snaps to OK (col13/row5), next
A confirms, scene exits (state 8 @ f5554), no spin - cap-4 escapes the pin via the snap. Lift-only
(cap 8, no fix): pin at the slot-5 commit. Combined: the 162 fix DEFERS the pin one commit (the
slot-5 commit parks the cursor at `082CEDE4` and idles; the slot-6 commit advances to `082CEDEC` and
pins from f5652) but does not remove it.

## (d) verdict + lead (unfixed)
The band cell count is capped by the creation-time measure: the row creator `0x08028424` stores
cap = seed glyph count at `row+0x12` (`strh r0,[r4,#0x12]` @ `0x0802850A`); measure `0x08028A64`
(`[sp+8]` full-width A, `[sp+0xc]` half-width B; counts half-width bytes, no SJIS validity stop). The
name-row creator call is the composer pad function `0x08025386` (pad loop `0x0802532C-0x08025346`
paints `81 40` filler into `0x0200DFF8` first); on the new-game path B154 is empty so the pass-160
hook gate leaves the original order -> cap 4 stored at scene init. Nothing re-measures: the
per-keystroke push (strcpy-class `0x060D10` via `bl 0x08025504`) + row setter `bl 0x08028B70` @
`0x0802551C` only re-point `row+8` and OR a flag; the printer honors the stale `row+0x12`. Safe shape
per pass-155: make creation see the live name (pad seeds from B154 when flagged, or reorder the typed
push ahead of the pad/creator at `0x08025386`) so the measure sees 8 half-width glyphs and width
scales from the same measure; re-measuring in the setter post-creation is unsafe (pool-A allocation
invariant -> BG stomp). Pin lead for (a)/(c): cursor field `[0x0200D440]`; combined pin entry = gate
op pair `0x082CEDE4`/`082CEDE8` taken no-advance when the cell-2 stage state != 5; lift-only entry =
the `082CEBAC` cluster; loop tail `0x08024C42`, type tree `0x08024616`, Z dispatcher `0x08022020`
(pass-158 addresses). The pattern is commit N walks to cell N-1's cluster, so commits 4..8 need
cell-3..7 gates + redirect edges unless a generic shape exists.

## Drafts
- Route draft `tools/routes/p164_type8.txt` (uncommitted; 8 presses + nav + confirm; header states the
  expected starvation until the pin fix).
- Stage TSV draft `work/gfx/p164/p164_stage_draft.tsv` (6 rows; old bytes verified vs the committed
  build and new bytes byte-exact vs `scratch.gba` via `tools/shared/tools/tsvverify.py`; generator
  `work/gfx/p164/mktsv.py`). Shipping it needs the (d) fix first (else an 8-char name renders as 4
  glyphs), plus the slot-6 pin fix (else chars 7-8 and confirm never land).

## Dead ends recorded, not hidden
- v1 without nav (confirm unreachable by construction); nav pressed after spin start (starved - the v2
  shot is the direct evidence); op-word byte4 discriminator micro-mechanics (pass-158 open q2/q4) left
  open as out of slice scope.

## Consequence
Live typing of 8 glyphs is NOT shippable yet; the cap<5 boundary stands in the committed build. The
full stack (gate lift + creation measure/width force + content gate-chain extension + 162 fix) is the
Live8Stack (166) slice, with the blob space survey as its feasibility gate.