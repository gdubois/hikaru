## Pass 90 (2026-12-06): the bold arrives as in-place dilation, because re-typeset geometry drifts into the gaps

## The ask

The options-screen words (RENAME / ERASE DATA / END) were re-typeset bold in pass 87's attempt and
reverted: the bold footprint is wider than the mapped atlas cell and overflow offsets collide across
bands (pass 87 entry, `Next` at the time). This pass ships the bold that does fit.

## Why the font route cannot work here

`tools/gfx_bandtext.py --bold` re-typesets the word through `gfx_labelbands.line_mask` and stamps the
result into the box. Two independent measurements killed it:

- The shipped thin words were typeset by an earlier pass with its own tracking, so the re-typeset bold
  does **not** land on the thin footprint: ink-diffing the shot against the thin shot lost whole stems
  (`ED lost [(74,56)..(74,65), (79,58)..]`, `R lost [(74,24)..]`) - the thin stem columns were cleared
  but the bold mask had nothing at those columns, because the bold glyph sits 1-2 px right of the thin
  one. `--clear` plus a misaligned mask erases what it fails to replace.
- A re-typeset bold word is wider than the thin one (bold ERASE DATA measures 99 px vs 85 thin at the
  same size/tracking), and the atlas cells around the words are **not contiguous**: the tile map
  (`work/qa/opt_bgmap.tsv`, `work/gfx/p89/band_map_all.tsv`) has gaps where no tile is mapped, so any
  pixel the wider word needs lands on an unmapped screen column and simply does not draw. Pass 87's
  clip measurement is the same fact from the other side.

The mask dump settled it: the bold canvas from `line_mask` places R's stem at mask columns 11-12 while
the shipped thin R stem is at screen 74-75 = mask columns 9-10 of a box left at 65. The two geometries
never agree, and no `--box`/`--yoff` tweak reconciles them.

## The fix: `--thicken`

`tools/gfx_bandtext.py --thicken` uses no font at all. It reads the shipped thin ink out of the mapped
cells (`--ink`, default palette index 1), builds a screen-space grid of it across the mapped cells, and
writes each ink pixel into its right neighbour where that neighbour is empty. The bold footprint is then
exactly the thin footprint plus a 1 px right shift - never wider than thin+1, so it stays inside the
mapped cells and can never drift into a gap. Cell-boundary crossing works because the grid is built
over all mapped cells of the box before any write.

Run per word box, on the union tile map (123 cells; both maps' cells are either word ink or blank, so
the union is safe):

    python3 tools/gfx_bandtext.py ROM --box 64:16:64:16  --thicken --tiles-map MAP --tsv TSV   # RENAME
    python3 tools/gfx_bandtext.py ROM --box 64:48:104:24 --thicken --tiles-map MAP --tsv TSV   # ERASE DATA
    python3 tools/gfx_bandtext.py ROM --box 64:88:40:16  --thicken --tiles-map MAP --tsv TSV   # END

Bar rows (palette 8-10) are outside the ink set and untouched; the plate is untouched.

## Proof

Ink sets measured on the emulator shot at frame 5900 (`tools/routes/options.txt`), thin vs thickened,
region x60-200:

| word | thin px | thick px | lost | added |
|------|---------|----------|------|-------|
| RENAME | 207 | 349 | 0 | 142 |
| ERASE DATA | 242 | 408 | 0 | 166 |
| END | 105 | 174 | 0 | 69 |

Zero lost pixels is the contract this pass exists for: every thin pixel survives, thickness is pure
addition. The 4x crop `work/gfx/p90/thick_4x.png` shows the three words bold, positions unchanged.
(The stray grey ticks right of the words are pre-existing plate-grid artifacts, present in the thin
shot too.)

## Shipping shape

The 53 thickened cells are already owned by `patches/gfx_labels.tsv` (one row per offset is the stage
contract; `test_shipped_stages_do_not_collide` and the neither-side test both enforce it). So the
thickened bytes were folded into the owning rows' new column and **no new stage exists**: the build
list is unchanged and the built ROM is byte-identical (sha1 `97829668…`) to the scratch the shots
above were taken on. `tools/check.py` 232 passed / 1 skipped.

## Checks run

- `python3 -X utf8 build.py` - green, sha1 `9782966819e623324f44effb724bbb57cf5f66d2`, identical to
  the proven scratch (`cmp`).
- `python3 -X utf8 tools/check.py` - 232 passed, 1 skipped.
- Ink-set diff above on emulator shots of the scratch ROM.
- Screen battery (`tools/qa_shots.py`, 19 shots): SAME on boot/archive/title/modes/hub, DIFF only on
  translated screens (options 3366 px, the bold included); kana counts match `tools/qa_kana.tsv`.
  `tools/smoke.py` is green in the build.