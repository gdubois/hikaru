## Pass 82 (2026-11-29): The link dialog captions join the pill table and the READY line sits three pixels left

Pass 81 handed over the three surfaces its audit could not measure: the two HG-04 link-dialog captions
(`patches/gfx_linksetup.tsv` = link record n8, `patches/gfx_linkstartable.tsv` = n9) and the beginner-rule
page (`patches/gfx_begpage.tsv`). None of them is reachable by walking a route to a menu — the dialogs only
exist when a link record is the one the message dispatcher selects, and the page's labels are OBJ canvases.
The boxes needed no OAM dump: `patches/gfx_linksetup_cells.txt` / `gfx_linkstartable_cells.txt` (written by
`tools/tilecells.py` for the painter) list every repainted 8x8 tile with its screen rect, and the union per
label is the box `pillalign.py` wants.

**Shot recipe** (the same force pass 63b used, so the two audits read the same pixels): poke the link-record
table operand at `0x2CF59C` to `0x082CF2D0` (n8) or `0x082CF2E0` (n9) — `work/gfx/p63b/poke_n8.tsv`,
`poke_n9.tsv`, applied with `tools/shared/tools/gfxpatch.py patch` — then `tools/mgba_run.py <rom> --route
tools/routes/multiplayer.txt --frames 7970 --shot 7970`. Route f7970 is `設定対話中` on both ROMs, the frame
both handoffs named. Ink is flat `FFFFFF` on these two dialogs: the plate's gloss band at rows 48-56 is grey,
so it falls outside the mask (pass 63b recorded the same trap). Each row must be run with `--only`, since the
other dialog's bare plate sits inside the box otherwise.

**Measurement table** (h-margins left/right, delta in brackets; JP = the unpatched ROM with the same poke):

| surface | box | JP | EN shipped | EN repainted | verdict |
|---|---|---|---|---|---|
| setup dialog, n8, f7970 | `pl_LINKSETUP` (40,48)160x48 | 11/10 [1] | 28/27 [1] | — | ok — a shipped row; JP plate and both EN caption lines share centre x120 |
| start dialog, n9, f7970 | (56,56)128x32, comment only | 7/7 [0] | 4/11 [-7] | 7/8 [1] | **offender** — measured, fix recorded, not shipped (below) |
| beginner page, f13000 | none | — | — | — | documented exception (below) |

**The READY caption is the offender; the fix is measured, not shipped.** Pass 63b's painter put it at
`--line 68,60`, placing the 19 letters at x60..172 in a box that runs x56..183: 4 px of plate to its left,
11 to its right, where the JP kanji it replaces sits 7/7 — the EN line reads 3 px left of the art it stands
in. Repainting 3 px right is clean: ink x63..175, margins 7/8, centre x119 — exactly the JP kanji's own
centre (a 1 px trial at x62 measures 6/9, so x63 is the landing point). Lettering only, no art or engine
change. It is not shipped, because the rows that paint breaks the stage contract:
`tools/gfx_atlas_text.py` at x60 reproduces the shipped `patches/gfx_linkstartable.tsv` byte for byte, but
at x63 the 80 rows it emits disagree with `tests/test_gfx_linkmsg.py`'s own painter —
`test_stage_is_the_painters_output` diffs 317 bytes of the payload starting at `0x3CB264`, `0x11` where the
test's `canvas`/`roles`/`tile_for`/`enc` write `0x01`. The tool's raster is not the contract at an odd start
x; that is filed as an open bug in `docs/status.md` with the repro, and the READY shift has to be emitted
from the test's pipeline before it can land. Until then the box stays a comment in `docs/qa/pillboxes.tsv`
instead of a row that would put a known-failing surface in the table.

**The beginner page is written up as an exception, not a row.** Its 16 canvases composite through OAM cells
and the pixels `gfx_begpage.py` paints do not land where the canvas' screen box says, so any box read off the
f13000 shot measures a different surface than the one the stage writes. The evidence, both sides, is in the
`EXCEPTION` block of `docs/qa/pillboxes.tsv`: 目算/COUNT measures identical ink on the JP and EN shots
(x77..85, the same 16 pixels) — the repainted word is not on screen at that frame, what measures is JP's own
digits; NORMAL's patched canvas spans screen x167..231 while the composited word stops at x224; UNDO's value
row is off the bottom of the screen; BEGINNER and HINT each have another label's canvas laid over their right
end, so the shot cannot separate them. The seven canvases that *do* composite (SETUP, WARNING, TERRITORY,
NONE, YES, ON, OFF) are recorded with their JP and EN box-local extents as indications only, for the same
reason: TERRITORY's EN ink touches the right edge of its box, which is either its own last letter or the
neighbouring canvas bleeding into the window, and telling those apart needs the OAM dump this pass was told
not to chase. Nothing on the page is left to fix that the shot can prove, so it closes as a documented
exception instead of a green row that would be measuring the wrong surface.

`docs/qa/pillboxes.tsv` no longer carries a `NOT YET MEASURED` block: every redrawn label in game 1 is a
green row or this exception.
