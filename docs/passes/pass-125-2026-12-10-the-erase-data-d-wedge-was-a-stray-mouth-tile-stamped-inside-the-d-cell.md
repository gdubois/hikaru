## Pass 125 (2026-12-10): the ERASE DATA D wedge was a stray mouth tile stamped inside the D cell

**Measured.** The user-reported options-screen defect (open bug since 2026-12-08): in "ERASE
DATA" the D carries a stray black wedge (mouth/A tile ink at x121-126, y56-61) inside its bowl.
Cold options route (f5900) is byte-stable across frames 5300-7500, so not an animation artifact.
The D is one 8 px cell (x119-126); END's D (x81-88, y89-96) is the intact template and shows the
glyph fits a single cell. Column-profile diffs of the pre-fix shot: the mouth block sits inside
the D cell, the first DATA A (x127-134) is intact, RENAME/END/grid/underlines untouched.

**Cause.** Pass 80's typeset stamped the mouth/A tile into the D cell through
`patches/gfx_labels.tsv` row 59 (offset 3942660). Bisecting the two mouth-pattern rows by
zeroing separated the stray (3942660) from the ERASE-A feeder (3942820, kept): zeroing 3942660
alone removes the wedge with every other glyph intact; zeroing 3942820 alone removes the ERASE A
apex. The residual stemless D (right side of the bowl missing) is a pre-existing typeset omission -
the user-era shot's D is stemless the same way - and restoring it needs the container source
table decoded, not a stage row (documented in `docs/re/graphics.md` as future work).

**Fix + gates.** `gfx_labels.tsv` row 59 new column -> 64 zeros. New `options_data_d`
predicate in `tools/screencheck.py` (D top-bar ink present + no wedge ink; red on the pre-fix
build, green on the fix); `options_apex`'s second cell re-attributed x120 -> x128 (x120 sat on
the stray, silently gating its top; the true first DATA A is x127-134). Three synthetic tests in
`tests/test_screencheck.py`. Proof: options-route f5900 diff pre-fix vs fix = 34 px confined to
x120-127 y56-63; `tools/screencheck.py` red/green as stated; check.py green after the rebuild.