## Pass 190 nameentry rename plate defects
Name-entry / RENAME plate defects D1-D8: root-cause + fix boundary.

Owner: PlateFix. 2026-12-17. Builds on the pass-189 repro
(`docs/passes/repro-189-nameentry-rename-plates.md`). This pass is REPRO/REPRO-FOLLOW-UP
only: it root-causes every defect with RAM dumps + disasm + vision, pins the exact fix
boundary, and lands **no** ROM bytes. The reason for not landing is stated per defect and
summarised at the end; the fix for the headline family is a coordinated multi-site edit
that pass-148 left explicitly inconclusive, so landing it blind would violate the
"every fix is proven by re-running the repro cold + reading every step shot" rule.

All measurements below are from the committed build
(`build/Hikaru no Go (English).gba`) and the pass-189 RAM dumps
(`work/gfx/p189/repro_plate/{w,rw,m}*.bin`), re-extracted with
`work/gfx/p190/extract_buf.py`. Vision crops are in `work/gfx/p190/*_band.png`.

## The storage/reader family: D1, D2, D6, D7 are ONE bug

### What the writer actually stores (RAM truth)
Keypad object `0x0200B144`; name buffer at `+0x10 = 0x0200B154`. Re-extracted buffers:

| dump | slot | buffer `+0x10..` | reading |
| --- | --- | --- | --- |
| w5080 (NE arrival) | 1 | `60 00 81 40 81 40 81 40` | one char `60 00`, then filler |
| w5140 (after 'A') | 2 | `60 00 60 00 81 40 81 40` | two chars, both `60 00` |
| w6100 (5 commits) | 5 | `60 00 60 00 60 00 82 81 57 00 ...` | mix of converted + raw pairs |
| w6500 (7 commits) | 7 | `60 00 60 00 60 00 82 81 57 00 81 49 81 96` | overrun past 8 bytes |
| rw6520 (RN) | 4 | `60 00 61 00 68 00 70 00` | `` ` `` `a` `h` `p` |

### Root cause 1 - the hook stores the SJIS trail byte, not the ASCII code (D6)
`tools/build_name_width_hook.py` caves at `0x08070938`; the site `0x0801AD72` becomes a
`bl` to it. The cave gates on `lead = r0&0xFF == 0x82` and `trail = r1&0xFF in
[0x20,0x7E]`, then stores `trail` at `[r2]` and `0` at `[r2,#1]`. It **assumes the row
cells are custom `(0x82, ascii)` pairs**. They are not: the row table holds **standard
JIS X 0208 full-width** codes. Measured commits vs the pressed cell:

| pressed cell | row-table code | hook stores | correct ASCII |
| --- | --- | --- | --- |
| `Ａ` (NE 'A') | `0x8260` | `0x60` (`` ` ``) | `0x41` ('A') |
| `Ｂ` (RN 'B') | `0x8261` | `0x61` ('a') | `0x42` ('B') |
| `８` | `0x8257` | `0x57` ('W') | `0x38` ('8') |
| `！` | `0x8149` | raw `81 49` (lead != 0x82) | `0x21` ('!') |

The JIS X 0208 alnum block maps to ASCII by subtracting a per-block constant
(`0x824F..0x8258` digits, `0x8260..0x8279` upper -> `-0x821F`; `0x8281..0x829A` lower ->
`-0x8220`), **not** by taking the trail byte. So every converted char is the wrong glyph,
and every non-`0x82`-lead cell (punctuation/symbols) is stored as a raw pair the band
cannot render. **This is D6.**

### Root cause 2 - the reader is stride-1 NUL-terminated, the writer is stride-2 (D1, D2, D7)
The band name is drawn by the composer `0x08025494`, which clears the display cell, then
does a **byte-wise copy-until-NUL**: SWAR zero-search `0x060D5C` + copy `0x060DA0`, called
from `0x08025494` (disasm confirmed this pass). It reads the buffer as a NUL-terminated
**stride-1** string.

The hook writes each char as `[byte, 0x00]` (stride 2). The first `0x00` sits at
`buffer+1`, so the copy stops after **one** byte. Net effect on screen:

- the band never shows more than the first stored byte, and
- that first byte is the wrong glyph (root cause 1), which renders as the small
  diagonal "tick" at the band's left edge.

Vision proof (`work/gfx/p190/`):
- `warpne_band.png` - frozen warp-NE state: a **legible** glyph + caret. The band renderer
  and tilemap ink path are healthy; a correct buffer would draw.
- `ne5140_band.png` / `ne5080_band.png` - cold NE after/before commit: only the tick +
  caret. No glyph ever lands, matching D1.
- The RN saved name (`0x2A0 = 61 00`) is seeded into the same buffer and hits the same
  truncation, so RENAME arrival shows caret/tick only - **D2**.
- When the single rendered byte is a raw-pair lead or the caret logic drops, the band
  degrades to a uniform "bar" or a lone tick - **D7**.

So D1, D2, D6, D7 are one family: **hook writes stride-2 `[SJIS-trail, 0]` per char into a
buffer the composer reads as a stride-1 NUL-terminated ASCII string, with a wrong
trail-as-ASCII mapping.**

### Fix boundary for the family (NOT landed this pass)
Two coordinated edits are required together; either alone leaves the band broken:

1. **Correct encoding.** Either (a) convert the hook cave to the JIS X 0208 -> ASCII
   alnum mapping above (and a symbol table for the `0x81`/`0x84`-lead cells), or
   (b) the pass-141 data-only row-table conversion so each alnum cell becomes
   `(0x82, ascii)` and the existing cave then stores the right byte. (a) is contained to
   the cave I own; (b) touches the shared row table and the cell-label art resolution.
2. **Stride-1 buffer.** The pass-148 edit set (writer geometry `0x1AD6C` `lsls #1 -> #0`,
   lo-store removal, pad-step 2 -> 1, blank byte `0x20`, cap `#4 -> #7` already present,
   validator stride-1) so the buffer is `ASCII ASCII ... 00` in `0x154..0x15C` and the
   composer's copy-until-NUL sees the whole name. Pass-148 verified the geometry live but
   its 8-char proof route stalled on "presses after the 2nd do not reach the write path"
   (an op/state-entry timing issue, plausibly the same window as D4/D8), so it was never
   landed.

Landing this is a scratch-build + cold-repro + per-step-vision exercise on its own; doing
it inside a diagnostic pass with no iteration budget would ship an unproven ROM change,
which the standing rule forbids. **Recommendation: land it as the next pass with the
pass-148 route re-run to first resolve the post-2nd-press stall.**

## D4 - cursor auto-jumps to the OK cell (root-caused, fix identified, not landed)
Disasm of the cap block (build vs base) at `0x1AC7E`:

```
base:  cmp r0,#3 ; bhi skip ; adds r0,#1 ; strb r0,[r5,#0xf]   (cap 4)
build: cmp r0,#6 ; bhi skip ; adds r0,#1 ; strb r0,[r5,#0xf]   (cap 7)
then:  ldrb r0,[r5,#0xf] ; cmp r0,#<cap> ; bne done ;
       movs r0,#0xd ; strb r0,[r5,#0xd]   (col = 13)
       movs r0,#5   ; strb r0,[r5,#0xe]   (row = 5)
```

When `slot == cap` the handler **forces the cursor to (col 13, row 5) = the OK cell**. The
cap-7 hook moved the trigger from slot 4 to slot 7. The repro sees the jump "on moves once
slot>=6" because the move handler re-enters this state and the forced (13,5) persists /
re-fires, so the next press lands on OK and commits (exits the plate) - matching ne f6342
(cursor on OK), ne f6402 / mode f5670 (plate gone, state 8).

Fix boundary: the forced jump is intended only as "name full -> park cursor on OK to
confirm". It must not fire on mere cursor moves and must not pre-empt a letter press. The
clean fix is to gate the (13,5) write on the commit path only (or drop it and let the user
navigate to OK), which is a keypad-state edit in the `0x1AC8C` window. Not landed: it
interacts with the D8 auto-repeat window and needs the cold-repro proof loop.

## D5 - hiragana/katakana modes unreachable
Mode byte `0xB150` is `0` in **every** dump of every run (w*, rw*, m*). The plate never
swaps; the old mode-code cells (row5 col7 / col9) can never be held because D4 forces the
cursor to (13,5) on row5 right-moves (mode probe m5610: col=13 row=5 state=6). So D5 is a
**downstream consequence of D4** plus the mode-swap path never being exercised on the
A-Z grid plate. Fixing D4 is a prerequisite; whether the mode cells still commit a usable
mode code after D4 needs its own cold proof. Documented, not landed.

## D3 - header marquee clips at the screen edge
The clipped header ("ENTER A NAME AND PRESS THE OK") is **not** ASCII in the ROM - a byte
search for `PRESS THE OK` / `PRESS THE` in both the built and JP ROMs returns nothing, so
it is a font/SJIS-encoded v0.3 UI-bank row (consistent with the repro doc's "not in any
tsv"). The clipping is the scroll window cutting the line at the right edge in most
phases (rn f5600, warp NE f60) and the left edge in tail phases (rn f6260). The arrival
frame the user sees is cut. Fix boundary: locate the UI-bank row by its font-encoded bytes
(and the marquee scroll-window bounds), then either shorten the retranslation via a stage
row or widen/re-phase the marquee window. Not landed: the offset hunt + window fix needs
the vision loop; recording the dead ASCII search here so the next pass does not repeat it.

## D8 - auto-repeat inconsistency on left holds (engine quirk, documented)
Three 4-frame left holds at the row4/row5 boundary moved the cursor 7 columns (col10 ->
col3, w6102) while right holds on the same row moved 1 column each. This is the engine's
auto-repeat cadence interacting with the row boundary / the D4 forced-jump window; it is
not a translation-introduced byte. Safe to document as an engine quirk with the
measurement above; a fix would require re-tuning the keypad auto-repeat timer, which is
outside the name-plate slice and risks the whole keypad. **Ledger proposal:** record D8 as
an engine quirk (auto-repeat asymmetry at row boundaries), not a translation defect.

## Status summary
| defect | root cause | status |
| --- | --- | --- |
| D1 typed letters never render | hook stride-2 `[trail,0]` vs composer stride-1 NUL-terminated read; wrong trail-as-ASCII | root-caused; fix = correct encoding + stride-1 (next pass) |
| D2 saved name invisible | same family: seeded `61 00` truncated by the same reader | root-caused; same fix |
| D3 marquee clips | font-encoded UI-bank row + scroll-window cut; ASCII search dead | root-caused (offset hunt next) |
| D4 cursor auto-jumps to OK | cap block forces (13,5) at `slot==cap`; cap-7 moved trigger to 7 | root-caused; fix identified, needs proof loop |
| D5 modes unreachable | mode byte always 0; D4 forces cursor off the mode cells | downstream of D4 |
| D6 garbled codes | hook stores SJIS trail, not the JIS->ASCII alnum mapping | root-caused; fix = correct mapping |
| D7 band artifacts | same family: single wrong byte / dropped caret | root-caused; same fix |
| D8 auto-repeat asymmetry | engine auto-repeat cadence at row boundary | engine quirk; ledger proposal |

No ROM bytes changed this pass. The next actionable step is to land the D1/D2/D6/D7
family (correct encoding + stride-1 buffer) on a scratch ROM, re-run the cold repro, and
read every step shot - resolving the pass-148 post-2nd-press stall first.