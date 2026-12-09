## Pass 119 (2026-12-09): the ERASE DATA D-bar is container art, and a re-typeset lands as fragments

### What was asked
The options screen's last visible defect: "ERASE DATA" renders with a missing top (reported
across several playtests as "the top of the A letters"). Fix it, tool-first.

### Measurements (all on the shipped v0.7.6 build, clean `tools/routes/options.txt` route)
- Not animation: frames 5300/5600/6000/6400 have byte-identical ink rows for the word.
- The surviving defect is narrower than reported: only the **D** loses its top bar (word
  cells x112-127, ink rows y53-61). Every A apex, RENAME, END and the cursor ring are intact
  at 16x zoom. The older "A tops" reports match pre-pass-80 shots.
- The on-screen word tiles have **no verbatim 32-byte copy in the ROM**: palette-exact
  extraction (pal.bin -> index lut) at three word cells, full-`find` over the built ROM:
  zero hits. Consistent with pass 117's 0x5EC VRAM copy and the HG type-04/05 container
  conclusion in `docs/re/graphics.md` - the band is decompressed at runtime, never stored raw.
- No shipped stage row writes the blocks the wide marker map attributes to the D cells
  (`3943648`/`3943552` in no `patches/*.tsv`), yet the screen shows English D stems: the
  wide marker map misattributes the D cells, or the ink arrives from a container source no
  probe can separate. Unresolved either way.
- Zeroing sweeps for the hole sources come back empty above and below the label range:
  `tools/atlasmap.py 0x380000 0x3E0000` = 0 credited; `0x1000 0x200000` = 1 credited row,
  which is the cursor ring (42,56)-(53,67), not a word cell. `0x3C2000 0x3C3000` = 95 sources
  but `atlasgrid --box 40:12:120:72` pins only 29 origins (box crosses cell edges).

### The re-typeset, tried and rejected on evidence
`gfx_labelbands.py` on a scratch copy with pass-72's own parameters (`--box 56:51:152:16`,
`--tiles-from` a fresh atlasmap of the current build, `--only` the same box, DotGothic16 16 px
tracking 1, `--fg 1`): patched 41 tiles but warned **643 ink px fall where no tile draws
(shift -7,1)**, and the boot shot shows the word as scattered black/blue fragments - strictly
worse than the shipped pass-72 word, which stays. The atlasmap origins no longer match where
the ink draws after the pass-80/113 underline work; sub-tile shift -7,1 is the drift.
Scratch kept at `work/gfx/p119/scratch.gba`, preview `work/qa/p119/preview.png`.

### Causal probes: the staging is CPU stores, the codec is not in the repo
`tools/shared/tools/ramwp.py` (the write-watchpoint tracer, previously deferred as "needs a
live debugger" - it runs here) catches the word layer landing: two CPU stores per tile
address at **f4829** (VRAM 0x0600E000/0x0600E002, u32 stores from thumb PC 0x002EC6 and
0x0037E6, two sites of one staging routine). A separate DMA at f4803 copies ROM 0x0844FCEC/
0x0844FDEC verbatim to VRAM 0x06014100/0x06014200 (type-05 container region) - a different
layer, not the word. The word tiles themselves have no verbatim or nibble-swapped copy in
the type-04/05/01 container windows: the staging routine decompresses, and the codec is not
in the repo. Next step is disassembling the two thumb sites (0x2E00-0x2F00, 0x3700-0x3800)
in Ghidra to recover the format, then re-encoding the D tile into the payload.

### Correction, late in the pass: the defect is a map entry, not compressed art
The 74 unmatched VRAM blocks hold u16-pair patterns (e.g. `02000300` = cells idx2/idx3),
have no copy in the ROM under any byte order (identity, 16- and 32-bit swaps all zero), and
the glyph tiles themselves are the verbatim hits (vramfind 2005/2122). They are the
runtime-computed BG map, not tile art. The D top bar is therefore a map-entry /
tile-selection defect: the cell points at a tile row without the bar, while the same row's
other glyphs draw fine. The JP-vs-build map comparison at f5300 is not phase-aligned (JP
rows 46-50 empty, build populated), so the entry-level difference is still unmeasured;
measuring it needs the options route stopped at the same map phase on both ROMs.

### Verdict
The D top bar is a map-entry / tile-selection defect in the runtime-computed BG map (see the
correction above), not compressed container art - the earlier "compressed art" framing is
superseded by the byte-order and map-pattern evidence. Fix path: phase-align the options
route on both ROMs, diff the word-cell map entries, then fix the map builder's source table
(stageable if the table lives in ROM). No build change: the shipped word is better than any
re-typeset on offer.

### Traps added
- `gfx_labelbands --tiles-from` needs `--only` (selection box) or it asserts; the warning
  line "ink px fall where no tile draws" is the tool telling you the map drifted - believe it,
  the boot shot is fragments either way.
- Palette-exact tile extraction (shot RGB -> pal.bin index lut -> 32 B, `find` in ROM) is the
  cheap verbatim test before any marker sweep: zero hits here means the sweep can never find
  these cells' sources by zeroing alone.
