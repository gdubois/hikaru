# The options-screen underline blit (pass 102)

## Question

The options-screen underlines ship at each bar's physical maximum - RENAME 64 px
(x64-127), END 32 px (x64-95), ERASE DATA 152 px (x56-207) - because the underline
cells only exist where JP drew ink. Is the length patchable (a ROM-resident cell
count / tile-offset table we can extend), or runtime-bounded (hook-only)?

## Verdict: HOOK-ONLY

The bar length is bounded by the runtime blit's source->destination span, not by a
ROM-resident cell count. No record tile feeds the cells past x143, so extending a bar
to ERASE DATA's 152 px (x56-207) requires intercepting the blit, not painting bytes.
The smallest hook is a free-space trampoline at **`0x087FC790`** (the repo cave, used
by pass 68 and pass 98's repoint proof).

## The record is the source; the span is runtime

- **Record**: `0x083C2044`, ROM-resident, 122 tiles x 32 B = `0x3C2044`-`0x3C2F83`
  (free space resumes at `0x3C2FD0`). Painting a record tile changes the on-screen
  bar (pass 86/97; re-proven here). The record is NOT referenced by a direct pointer:
  a search for the LE word `44 20 3C 08` finds zero hits, so the blit addresses it via
  a scene-config base + fixed offset, and there is no `{pointer, count}` descriptor
  carrying a width field.
- **Tile -> cell map**: pass 91's `work/gfx/p91/am91.tsv` maps each record tile to the
  screen cell(s) its ink shows at, with sub-tile row windows. There is no plain u16
  cell grid - the bar is a sub-tile row-window composite (below).

## The bar is two tile-row windows per item, with structural gaps

Pixel-measured on the settled options shot (f5300), bar colours teal `(74,231,206)`,
blue `(0,107,255)`, purple `(90,16,148)`:

| item        | band rows (y) | lower rows (y) | span (px) |
|-------------|---------------|----------------|-----------|
| RENAME      | y30-31        | y32-34         | x64-127 (64)  |
| ERASE DATA  | y66-68        | y69-70         | x56-207 (152) |
| END         | y102-103      | y104-106       | x64-95  (32)  |

For RENAME (the shortest after END), the am91 map + probe show the bar is fed by:

- **Band row (y30-31)**: rows 6-7 of record tiles **87-97** -> x56-143 (11 cells).
  Pass 97 painted tiles 96/97 rows 6-7 and the band extended to x128-143 over plate.
  This probe painted tiles 98/99 rows 5-7 too: the band still stopped at **x143** -
  the band source range ends at tile 97; tiles 98/99's band rows are not sampled.
- **Lower row (y32-34)**: rows 0-2 of tiles **114-121** -> x64-127, with a structural
  hole at x80-87 (no tile feeds it; tile 119 is a x61-63 sliver). This probe painted
  tiles **108-113** rows 0-2 and the lower bar extended to **x136-143**, leaving a
  plate gap at x128-135 (no tile feeds those cells). Tile 108 is sampled twice:
  rows 0-2 -> the bar-extension cell (x136-143, y32-34); rows 4-7 -> its value-label
  cell (x136-143, y40-43). That double sampling is why painting rows 0-2 extended the
  bar without touching the value label - and why there is no single cell grid.

So the lower strip is effectively two source runs (114-121 and 108-113) with a gap,
and the widest cell any record tile reaches is **x143**. ERASE DATA's bar reaches
x207 only because its own item's record region is laid out wider; RENAME and END's
regions simply have no tiles allocated past x143.

## The table at 0x53F184 is not the length bound

`0x0853F184` holds a u16 run: `16,16,16,16, 24,25,26,...,40, 16,16,16,...` (a
consecutive tile-number run 0x18-0x28 surrounded by 0x10). It is **not** a live length
parameter:

- No LE pointer to it anywhere in the ROM (search for `84 F1 53 08`: zero hits).
- Its values (tiles 24-40) do not index the record's bar tiles (RENAME band 87-97,
  lower 108-121; ERASE band 33-51).

The `docs/status.md` note "record tile-offset table at `0x53F184`" is a misattribution;
the live source is the record at `0x3C2044` (proven by painting) and the span is
runtime. (status.md is the coordinator's; correcting it here, not there.)

## Probe

`tools/gfx_underline_probe.py` - paints candidate extension tiles with the bar pattern
(band tiles rows 5-7 teal; lower tiles rows 0-2 teal/blue/purple), shoots the options
route cold on a scratch ROM, and prints per-row colour spans + a full diff bbox.
Run: `python3 -X utf8 tools/gfx_underline_probe.py work/gfx/p102/scratch.gba work/gfx/p102/shots`.
Result (shot `work/gfx/p102/shots/underline_probe_gba_f005300.png`, zoom
`zoom_rename_probe.png`):

```
band y30  [(64, 143)]            <- band caps at x143 (tiles 98/99 not sampled)
lower y32 [(64,79),(81,81),(84,127),(136,143)]   <- lower extends to x143, gap x128-135
lower y33 [(64,127),(136,143)]
lower y34 [(64,127),(136,143)]
END y102-106 [(64,95)]           <- control, unchanged
ERASE y66-70 [(56,207)]          <- control, the 152 px target
full diff bbox: (80, 29, 144, 56)  <- changes confined to the bar region
```

The gap at x128-135 is plate background `(206,198,198)`, identical to the clean build -
a real gap, no tile feeds it. The filled x136-143 is pure bar colour from the painted
tiles 108-113.

## The hook (if the coordinator re-scopes)

Equal-length underlines need all three bars at 152 px (x56-207). ERASE DATA already
ships that; RENAME (64) and END (32) must be widened. The record has no tiles for
x144-207, so widening is a code change, not a byte patch.

Smallest hook - free-space trampoline at **`0x087FC790`** (4-byte-aligned cave, the
repo's established hook point):

1. Intercept the options-screen underline blit (the routine that copies the record's
   band/lower row windows for RENAME and END).
2. Widen the destination width to 19 cells (152 px) and either
   (a) fill procedurally with the bar tile (band rows 6-7 teal, lower rows 0-2
   teal/blue/purple) across x56-207, or
   (b) build a 19-tile bar pattern in the cave and re-point the blit source to it with
       width=19.

Option (a) is smaller (no pattern data; the bar is a uniform 3-colour stack). This is
a design for the coordinator if equal lengths are re-scoped; **no speculative patch is
shipped here** (the record has no cells to extend, and a painted-only TSV cannot reach
x207).

## Note on "four underlines"

The settled options shot shows exactly **three** underlines (RENAME, ERASE DATA, END);
a full-screen scan for the three bar colours in runs >=15 px finds only those three
(y30-34, y66-70, y102-106). The task's "all four" appears to be a miscount. The
verdict and the hook are unchanged either way: every underline on the screen is
record-tile-bounded the same way.

## Follow-up (pass 102, hook build 2026-12-08): the record is DMA-uploaded to a VRAM tile sheet

The hook build set out to find "the blit" to intercept. It is not a CPU blit: the
record's RENAME bar tiles are uploaded verbatim by **DMA** to a tile sheet in VRAM.

Evidence, cold on `work/gfx/p102/scratch_hook.gba`, options route:

- **Read watchpoints** on record tiles 87-121 (`0x083C2B24`+,
  `tools/gfx_underline_blit.py`, output `work/gfx/p102/blit_out.txt`): 35 hits, all
  f=4830 (the options draw), `pc=0x1C` (RAM/BIOS - not a ROM blit loop),
  `lr=0x080042C0`, addresses stepping by exactly 0x20 (one tile each), with
  `r2=r5=0x040000D4` (the DMA3 source-address register) and DMA3 CNT=`0x80000000`
  (enabled). A DMA upload, not a CPU blit.
- **Block search** (re-run 2026-12-08): the 35-tile record block (`0x460` B) is found
  **contiguous at VRAM `0x0600CCE0`** in every dump at/after the DMA (tl4831, tl4850,
  tl5300, vramfull, fresh5300, vf5300, vramfull_opt) and in **none** before it
  (tl4700-tl4830). ROM->VRAM, verbatim, no transform.

So the chain is: **record (ROM `0x3C2044`) --DMA--> tile sheet (VRAM `0xCCE0`)
--[display stage]--> screen.**

### What this changes about the hook

The design's step 1 ("intercept the routine that copies the record's band/lower row
windows") is the **display stage**, not the DMA:

- The DMA copies **whole tiles**; the record has no bar tiles past x143 to widen into,
  so widening the DMA cannot reach x207.
- The bar's row pattern is fetched from the sheet by the **PPU** (measured below), not
  by a CPU routine, so there is no code window to widen.

The display stage was **located by probe** (`tools/gfx_underline_display.py`,
2026-12-08): 140 read watchpoints across the sheet (every 8 bytes - fine enough for the
band's offset-24 row reads) plus a WRITE control at `0xCCE0`, armed at frame 4700 and
run to 4950 on the options route. Result: the write control fired **once** (the DMA's
destination write at f=4830, `access=1`, `pc=0x1C`, `r2=r5=0x040000D4`) and **no read
watchpoint fired across 250 frames**. The record probe's read watchpoints print
`access=2` against this write's `access=1` (access bitmask 1=write, 2=read), so the lone
hit is the DMA write, not a read. Conclusion: **no CPU or DMA ever reads the sheet** -
the bar reaches the screen through the PPU (tilemap/char-base fetch), not a CPU
compositor. (mGBA watchpoints do not trap PPU fetches, so zero read hits is the expected
signature of a PPU-driven BG; the write control firing proves the VRAM watchpoints
themselves work, so the absence of reads is real, not a false negative.)

This falsifies the hook's premise: there is **no CPU blit to intercept**. Record -> sheet
is a hardware DMA and sheet -> screen is a hardware PPU fetch; a widen-to-19-cells fix
would have to edit the **tilemap cells** that reference the bar tiles (a stage TSV), not
divert code. But the options-screen tilemap decode is still unresolved
(`work/gfx/p102/bgmap_out.txt`: every cell garbage, 0/1 ROM match, and the sheet at
`0xCCE0` sits above the range that decode expects), so those cells are not yet located or
editable, and how the PPU's whole-tile fetch produces the bar's row pattern is open.

**No hook / no `patches/gfx_underline.tsv` shipped.** Main's ship gate (2026-12-08)
requires a stage-editable fix proven by an equal-un-clipped-bar scratch shot; the tilemap
is not decoded, so that bar is not met, and a guessed display-path hook is the same risk
class that blacked out name entry. No pytest gate (there are no shipped rows to assert).

One candidate direction, unproven: ERASE DATA's bar already reaches x207. If its tilemap
cells + sheet tiles hold a generic full-width bar, the fix is to give RENAME/END's
tilemap row the same cells (pointing at ERASE DATA's bar tiles) - a pure stage TSV, no
code. That needs the options tilemap decoded first.

## Close-out — pass 106 (2026-12-08): hook infeasible, cave consumed by text

Slice A (equal-length underlines) was attempted with this doc's trampoline design.
Three verified blockers close it negative:

1. **The cave is gone.** `0x087FC790` (the repo cave, pass 68/98) is consumed by the
   v0.3 text: posttext's trailing free run starts at `0x7FADD8`, so `0x7FC790` holds
   text bytes (`65 73 2E 00 52 65 73 2E 00 41 6B 61 72 69` = "es.Res.Akari", 62 of the
   first 64 bytes nonzero). A hook stage written there would clobber character strings.
   The hook site `0x3802` is itself text-independent (base==posttext), but the
   trampoline has no room. Posttext does hold other zero runs (e.g. file offset
   `0x09FE81`, ~8 KB), but the repo cave was chosen deliberately and the others'
   overlay-safety is unverified — and no design exists to place there (point 2).
2. **The premise is already falsified (pass 102, above).** There is no CPU blit to
   intercept: record->sheet is a hardware DMA (pc=0x1C), sheet->screen a PPU fetch.
3. **The fix target is runtime-written (pass 105).** Bar length = the BG1 tilemap cell
   run (map base 0xE800), not a verbatim ROM blob — no stage TSV reaches it. Its writer
   is unidentified; a write-watchpoint probe of BG1 map cells plus a verified free cave
   are the preconditions for any hook.

**Not shipped; no `patches/gfx_options_underline.tsv`.** The "candidate direction" above
(give RENAME/END the ERASE DATA cells) edits runtime-written cells, so a stage TSV cannot
do it; pass 104/105's decode (BG1, map 0xE800, runtime-written) supersedes the "tilemap
not decoded" note above. `tools/gfx_underline_hook.py` stays as a design artifact, still
targeting the consumed cave — it does not apply until re-pointed at a verified free space.