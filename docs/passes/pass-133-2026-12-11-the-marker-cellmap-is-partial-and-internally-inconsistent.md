## Pass 133 (2026-12-11): the marker cellmap is partial and internally inconsistent

## What this pass was

Resuming the user's three-step options-plate pipeline (status Resume-here), attempt step 2: pin
the tile->screen map, then characterise D1/D2 at the byte level before touching pixels.

## What was done

- `tools/gfx_cellmap.py` marker-tagged a scratch ROM at the options frame; the pinned map is
  `work/gfx/p133/cells.tsv` (41 cells, `x<TAB>y<TAB>off`).
- `work/gfx/p133/decode.py` decoded the RENAME / ERASE DATA tiles, build vs JP base.

## Findings

- Map is PARTIAL: cell rows y23 (RENAME bottom) and y47/y55/y63 (ERASE DATA) are present;
  RENAME's glyph tops (cell row y15, glyph y17-22) are absent. `gfx_bandtext.py --text` needs a
  cell for every ink pixel (gfx_bandtext.py:129-136), so it cannot run on this map.
- Map is INTERNALLY INCONSISTENT: 0x3c2c00, 0x3c2c20 and 0x3c2be0 are each claimed by both
  RENAME's bottom row (y23) and ERASE DATA's top row (y47). One 8x8 tile cannot be one word's
  bottom bar and another word's top at once; the shared tiles decode empty, so whichever row
  they truly feed, the other row's attribution is wrong.
- D1 mechanism CONFIRMED at the byte level: the tiles feeding RENAME's last-E bottom bar -
  0x3c2c00 (x104-111) and 0x3c2c20 (x112-119) - are empty in the build; the JP base carries ink
  there. The bottom bar was zero-cleared (pass-128 lineage) and never restored. The intact
  R-E-N-A-M sit in 0x3c2b40-0x3c2be0.
- Format mismatch: cells.tsv emits `x y off`; `gfx_bandtext.py --tiles-map` parses `off x y`.

## Why no fix landed

Operating through a partial, self-contradicting map is guesswork. The regression record (six
user reports, passes 125-132, each fix regressing another row window) makes a speculative pixel
edit worse than the cosmetic defect. The pipeline's step 2 pins the map from the LIVE game at
the options frame (`tools/sentinel.py` / an `mgba_warp.py` snapshot) precisely because inferred
attribution is what produced the y48-vs-y53 confusion; marker tagging is inferred attribution.

## Next step

Pin the map with sentinel.py / mgba_warp.py at the options frame (the pipeline's prescribed
step 2), reconcile it against this partial map, then step 3: painter re-render of RENAME /
ERASE DATA, 4bpp encode, stage TSV + preview PNG, then the vision/gates/battery chain. D3 stays
engine-blocked (underline-blit.md). Release chain (0.7.9) still waits on a vision-clean plate.