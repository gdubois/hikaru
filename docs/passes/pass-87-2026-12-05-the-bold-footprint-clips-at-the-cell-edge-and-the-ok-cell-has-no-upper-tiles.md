## Pass 87 (2026-12-05): the bold footprint clips at the cell edge, and the OK cell has no upper tiles

Two user complaints from the v0.4.3 playtest were chased to their bounds and stopped there with
measurements, not fixes. Both stay open tasks in `docs/status.md` with their measurements.

### The bold words clip (options band)

`tools/gfx_bandtext.py` (new this pass) paints band text from a tiles-map TSV with `--bold`,
`--clear {1..7}` (clear the thin word's ink idx in the stamp cell first) and `--tsv` (emit stage
rows). Regenerated RENAME / ERASE DATA / END bold on the **staged** ROM (rows appended to
`patches/gfx_labels.tsv`, built from the pass-86 image `8842ffad…`), shot f5900 through
`tools/routes/options.txt`: the words render **clipped** - `RENAM|` cut at the cell edge, `ENC`
for END, dotted bars where DATA should be.

Cause: the bold glyph footprint is **wider than the mapped atlas cell**. The stamp writes the
bold canvas only into the cells listed in the tiles-map; overflow columns are lost. The overflow
columns' atlas offsets cannot be extrapolated: per-row stride magnitude is 32 but the **sign
varies per row** (RENAME @16 ascends with x, ERASE @56 descends), and extrapolated offsets
collide with slots belonging to other bands (RENAME @16 x144 and ERASE @56 x152 both land on
3942532), so writing there would corrupt neighbours. A safe fix needs a zeroing sweep on the
options screen to map the overflow columns - not run.

**Reverted**: `patches/gfx_labels.tsv` restored to HEAD (pass-86 rows), rebuilt = `8842ffad…`,
re-shot: thin words + straight underlines + aligned END bar, as shipped. The thin house style is
an outline font; the "missing pixels" complaint is inherent to it. Legibility work resumes only
with a sweep-mapped overflow map or a narrower bold face.

### The OK cell cannot be centred with the tiles on hand

Name-entry shot (route `name_entry.txt`, f5000): the OK ink occupies y145-158 / x214-237 (ascii
map in `work/gfx/p87/`), i.e. the **bottom** two tile rows of a button whose visible box is
y125-156 (dark-82 borders at y124 and y156, divider at x208). The HG-04 record at `0x3E9044`
(payload `0x3E9054 + 0x20k`) carries **only** tile rows y144-151 and y152-159 (pass 75's
`CONFIRM` list), so the 14 px label cannot move up within the record - it always overhangs the
bottom border, which is the "overlaps" the user saw.

Sweep B (`tools/mgba_sweep.py` 0x3E9694-0x3E9A34 step 0x20, f4600, `work/gfx/p87/sweepB.log`)
probed the next record block: rows y128-143 map to **x0-104 only** (plus x224 at y120); the OK
column x208-232 in those rows is blank there. So the upper tiles of the OK button live in a
record not yet found. Centring OK vertically needs that record (sweep the 0x3E8xxx-0x3E9xxx and
0x3DAxxx ranges on the payload grid), or an engine art swap.

### Kept

- `tools/gfx_bandtext.py` (band text painter; reusable for any band redraw), and the bar-alignment
  changes in `tools/gfx_bar.py` / `tools/gfx_labelbands.py` that produced the shipped aligned END
  bar. Gate green: 232 passed / 1 skipped.