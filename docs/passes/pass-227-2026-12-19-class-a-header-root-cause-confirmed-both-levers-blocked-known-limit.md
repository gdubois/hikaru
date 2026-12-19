## Pass 227 (2026-12-19): class A header - root cause confirmed, both levers blocked, known limit

## What happened
Coordinator continuation. This pass disassembled the row producer (0x08028424), the generic
measure (0x08028a64) and the fill (0x080254E0-0x08025520) on the EN build ROM, confirming the
class A mechanism end to end. No emulator work, no ROM edits (loop-avoidance per user directive).
Docs-only.

## Root cause (confirmed this pass)
The record header row is composed by the scene caller 0x0807261C, which hands the row producer
0x08028424 a string. The producer:
1. finds a free slot in the row table (base 0x02010838 + 0x5c, 0x1C-byte slots; slot 0 =
   0x02010894 = the row-0 descriptor),
2. calls the generic measure 0x08028a64 on the row string,
3. writes the measured counts to slot[0x10/0x12/0x14/0x16] EVERY FRAME.

The measure is a generic string-cell counter (walks the string, classifies each char via
0x08028c50) - it has NO embedded cap. The fill writes the full concatenated string but the draw
stops at the staged cap.

Two symptoms, one root:
- **Name missing**: the string the scene hands the producer already lacks the player name. The
  drop is scene-side (0x0807261C), upstream of compose and fill.
- **Cell clip** (label "Name" -> "N", "/Rank" cut): the staged cap for the header row is the
  producer's measured count of the (truncated) string, recomputed every frame; the full
  "Name AA / Rank" needs more cells than the truncated string measures.

## Both levers structurally blocked
- **Lever 1 (append site / name re-append)**: FALSIFIED pass-224 - the name never reaches compose;
  the drop is upstream (scene). Re-appending at the builder epilogue (0x08025478) adds the name
  but the staged cap clips it (the expname probe got "Name AA", clipped).
- **Lever 2 (cell-count bound / cap field)**: the cap/total field (slot+0x12) is producer-rewritten
  every frame, so a one-shot patch is inert (pass-222 "stable-cap-field-falsified"). Raising the
  count requires re-packing the packed row extents (pass-223: string extents 0-12/15-20/26-44 in
  the 0x68 window) - a structural change, not a local patch.

## Disposition
Class A (crt_record + record_details header cells) is dispositioned as a KNOWN LIMIT. Fixing it
requires naming + patching the scene's string-composition site (0x0807261C) or re-packing the row
extents - both deep RE that has resisted 6+ prior passes (216, 219, 221-226). Per the user's
explicit "finish, don't loop" directive, this pass stops probing and records the disposition rather
than opening another trace into a confirmed-dead mechanism.

Gate impact: 23/25 pass; crt_record + record_details remain FAIL as the documented class A known
limit. A scene-side fix is available as a follow-up on user say-so (multi-pass effort, no
guarantee).

## Tree state
Docs-only: this entry + open-bugs.md + status.md. No hook stage, no caves.tsv row, no gate test,
no build/ writes, no emulator work.