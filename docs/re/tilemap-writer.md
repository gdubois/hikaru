# The options-screen BG1 tilemap writer (pass 137)

## Question

The options panel's underline bars and labels are drawn by BG1 (BGCNT 0x1D0E, charBase
0xC000, tilemap at VRAM **0xE800**, 32x32 u16 cells, 4bpp). Pass 105 established the
tilemap is **runtime-written, not a verbatim ROM blob** (`map blob 0E800 verbatim in
ROM: no`), so no stage TSV can edit its cells. Two defects live in those runtime cells:

- **DATA-A1** - the apex cell of the "A" in "DATA" points at tile 0 (blank/background)
  instead of the real "A" glyph at tile 101 (DATA-A2, the other "A", is already 101).
- **D3** - the RENAME / END underline bars are shorter than ERASE DATA's (64px / 32px vs
  152px); the fix would widen their tilemap cell runs to ERASE DATA's.

This pass traces **what writes the BG1 cells** and decides, per defect, whether the
tile-index source is a **ROM-resident layout table** (patchable) or **computed in code**
(needs a hook).

## Verdict (TL;DR)

| defect | mechanism | patchable? |
|--------|-----------|------------|
| **DATA-A1** | BG1 tilemap is a **ROM-resident blob** the game row-copies into VRAM. The apex cell is a blob cell at ROM file offset **`0x33D844`**, currently `0x5000` (tile 0, pal 20). | **YES - 1-byte ROM patch** `0x33D844: 0x00 -> 0x65` (tile 0 -> 101, palette kept). No code hook. |
| **D3** | Tilemap cell runs are blob-derived (so a cell-run bar *would* be a blob patch), but the bar rows were **not isolated** by the grid probe, and pass 102 characterised the bar as a sub-tile row-window composite whose length is bounded by the runtime blit span. | **UNDECIDED - leans hook-only.** Needs the bar mechanism identified first (cell run vs window/composite). If a hook is required, the old cave `0x087FC790` is CONSUMED (pass 106); a new verified free cave is a precondition and was **not** found this pass. |

## The writer is a CPU row-copy from a ROM blob

**Instrument.** `tools/shared/tools/ramwp.py` sets VRAM write watchpoints but masks the
PC to 24 bits (`core.cpu.pc & 0xFFFFFF`), so a ROM writer shows as a bare offset. The
full-PC instrument built for this is **`tools/gfx_tilemap_writer.py`** (full 32-bit pc/lr,
per-pc histogram, old/new value, DMA registers). The options draw is ~f4830; the route is
`tools/routes/options.txt` (the tilemap docs use the options frame ~f5300).

**Finding.** Write watchpoints on the BG1 map region fire during the options draw with a
**CPU u16 store loop** writing tilemap cells into VRAM `0xE800+` (hits at the row starts
`0xE800 / 0xEA00 / 0xEC00`, value `0x00005000` = tile 0). The masked pc was `0037E6`
(lr `003561`) - a code-region store, not a DMA channel write. Decisively, the blob match
below shows the written cells are **verbatim ROM slices**, i.e. the loop copies a
ROM-resident layout table row-by-row into the map; it does not compute the indices.

**The blob.** `tools/gfx_tilemap_blob.py` decodes the map from a VRAM dump
(`work/gfx/p106/vram5300.bin`, the true 0x18000-byte VRAM at f5300) and matches each
populated row against the ROM window `0x33C000-0x33E200`:

- **Every populated row's non-blank run matches a verbatim ROM offset.** The matches span
  roughly `0x33D280-0x33DA A0` (~0x800 bytes, the map's own size) and are roughly
  row-ordered, with consecutive rows' source offsets a small fixed stride apart.
- This is what pass 105's "verbatim in ROM: no" missed: the *whole* map is not one
  contiguous blob match, but **each populated row is a verbatim ROM run** (blanks are
  re-inserted around the run). The tile indices are therefore **ROM-resident and
  patchable** - re-pointing a cell is a ROM byte edit, not a code hook.

So the tile-index source is a **ROM-resident layout table** (the blob), copied in by the
row-loop writer. DATA-A1 is a wrong index in that table -> patchable.

## DATA-A1: patchable, 1-byte ROM patch

The "ERASE DATA" text row is tilemap row **r06**. Its blob source region
(`0x33D834-0x33D84E`, re-read fresh from the base ROM this pass):

```
0x33D834  tile=121   0x33D836  tile=120   0x33D838  tile=119   0x33D83A  tile=118
0x33D83C  tile=117   0x33D83E  tile=116   0x33D840  tile=115   0x33D842  tile=114  (D)
0x33D844  tile=  0   <-- DATA-A1 apex (DEFECT: tile 0, should be 101)
0x33D846  tile=102   (T)
0x33D848  tile=101   (DATA-A2, the correct "A")
0x33D84A  tile=100   0x33D84C  tile= 99   0x33D84E  tile= 98   ...
```

All cells carry palette 20 (`0x50` high byte). The **A-T-A pattern** is unambiguous:
`[0, 102, 101]` at `0x33D844/46/48` reads A1-T-A2; re-pointing A1 to 101 gives
`[101, 102, 101]` = A-T-A, matching DATA-A2. `0x33D844` is the **only tile-0 cell in the
r06 text run**, sandwiched between non-blank glyph tiles (`114` left, `102` right).

**Fix:** ROM file offset **`0x33D844`**, low byte **`0x00 -> 0x65`** (tile 101 = 0x65),
keeping the palette byte `0x50` -> cell becomes `0x5065`. This is a stage/ROM byte edit;
the row-copy writer will then place tile 101 in the apex cell. **No code hook, no cave.**

*Caveat:* the exact apex **column** was inferred from the tile-index pattern and the task's
defect framing (DATA-A1 = the first "A", DATA-A2 = tile 101 at `0x33D848`). The mechanism
(blob cell, 1-byte patch) is verified; a visual confirm (render the patched options screen
and read the "A") is advisable before shipping, per the pair-sheet protocol.

## D3: undecided - leans hook-only

The tilemap cell runs are blob-derived, so *if* the bars are plain cell runs, widening
RENAME/END to ERASE DATA's 152px (x56-207 = cells 7-25) is a blob patch (extend the run).
But this pass could **not isolate the bar rows**:

- The decoded grid rows are text-like (descending tile runs), with **no bar-length runs**
  (8 / 4 / 19 cells) of record-range tiles (103-137) where the underlines should be.
- A window-register probe at the draw frame was **inconclusive**: win0 disabled, win1
  enabled-but-empty extents (`WIN0H=0x1D0E` merely mirrors BG1's BGCNT value - suspect
  stale read). The bars are therefore probably not a simple PPU window either.
- Pass 102 (`docs/re/underline-blit.md`) already ruled the bar length **bounded by the
  runtime blit's source->destination span** ("no record tile feeds the cells past x143"),
  and characterised the bar as a **sub-tile row-window composite, not a plain cell grid**.

**Next step to decide D3:** identify the bar mechanism - render the options screen and read
the tilemap cells (and window registers) directly under the underline at a known x (e.g.
RENAME x64-127). If the bar is a tilemap cell run -> blob patch (extend the run in the
blob). If it is a window/composite or blit-span-bounded -> a code hook is required; the
old cave `0x087FC790` is CONSUMED by v0.3 text (pass 106), so a **new verified free cave
(zero-run, overlay-safe) is a precondition** and was not found this pass.

## Instruments kept

- **`tools/gfx_tilemap_blob.py`** - decodes the BG1 tilemap from a VRAM dump and matches
  each populated row's full/run against the ROM window; this is the blob-vs-computed
  verdict tool. Logic pinned by **`tests/test_gfx_tilemap_blob.py`** (decode, longest-run,
  attr-bit masking, verbatim run match, blank-row skip).
- **`tools/gfx_tilemap_writer.py`** - full-PC write-watchpoint tracer for the BG1 map
  region (the ramwp sibling that recovers the unmasked pc/lr the 24-bit mask hides).
- Probes/scratch live under `work/gfx/p137/` (gitignored): `decode_map.py`,
  `compare_blob.py`, the f5300 VRAM/PNG.