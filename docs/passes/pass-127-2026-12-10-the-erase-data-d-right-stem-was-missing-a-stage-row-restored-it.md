## Pass 127 (2026-12-10): the ERASE DATA D right stem was missing - a stage row restored it

**Measured.** Pass 125 zeroed the stray mouth tile at stage row `3942660`
(gfx_labels.tsv row 59), removing the wedge but leaving the D stemless: the cell
(x119-126, y56-63) kept its left stem, but the right stem / bowl closure was missing -
the D read as an open shape. END's D (x81-88, y89-96) is the intact template and proves
the full glyph fits one 8 px cell. The options route at f5900 is byte-stable (frames
5300-7500 identical), so this is not an animation artifact. Pass 125 closed by claiming
restoring the right stem "needs the container source table decoded, not a stage row."
This pass tests that claim on a scratch ROM (build + byte patch; no build.py).

**Finding - the claim does not hold.** Stage row `3942660` - the tile position that
renders in the D cell's right region, where pass 80's stray mouth had been stamped and
pass 125 wrote zeros - is the feed for the right stem. Writing the stem/bowl pattern
`01 00 10 01` x8 (32 bytes) to that offset closes the bowl; the D renders full (left
stem + top bar + right stem/bowl), no wedge. The pattern is not a verbatim 32-byte copy
anywhere in the ROM (full-ROM `find` over the build and the JP base: zero hits), so it
is synthesized rather than copied from an existing plate tile - consistent with pass
119's "no verbatim word tiles / the band art is fed by the container codec." That does
not block the fix: the stage row writes the tile source that feeds the D cell directly,
so the right stem is stage-row reachable without decoding the container source table.

**Fix + gates.** `gfx_labels.tsv` row 59 (offset 3942660) new column -> the 32-byte
stem pattern; old column unchanged (the base JP bytes, dumped not invented).
`options_data_d` in `tools/screencheck.py` gains a right-stem term:
`RIGHTSTEM_BOX = (125, 56, 2, 6)` must carry dark ink (`rstem > 0`), alongside the
existing `wedge == 0` and `topbar > 0` - red on the current build (rstem 0, stemless D),
green on the patched scratch. Synthetic tests in `tests/test_screencheck.py`. Proof on a
scratch ROM (build + the 24-byte patch): options-route f5900 diff vs the current build =
24 px confined to x120-126 y56-63 - RENAME/END/grid/underlines byte-identical; ROM diff =
24 bytes, all inside the D tile [0x3c2904, 0x3c2924); a vision-read crop of the real f5900
shots shows the open D close into a full D with a clean interior. Sharing: the confined
on-screen diff proves no other glyph on the options screen draws from this tile; a full
cross-screen map-user scan was not run (the label-band plate is the options-screen label
set) - noted as a residual check.