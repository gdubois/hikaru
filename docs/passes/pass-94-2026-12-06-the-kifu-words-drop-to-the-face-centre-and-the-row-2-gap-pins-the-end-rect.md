## Pass 94 (2026-12-06): the kifu words drop to the face centre, and the row-2 gap pins the END rect

## The ask

Pass 92's own proof flagged it: the three words ride row 1 of their button faces and sit
slightly high - the Japanese they replaced was two 8-px rows, and the row-2 tiles' x-span
gaps leave unmapped pixels below the band. Recentre each word on the *visible* face
(pass 89's OK-button centring is the in-repo precedent), move nothing that is not off, and
prove 0 px moved outside the label boxes.

## Measure the face, not the tile band

The sweep bboxes are the Japanese text band, not the face - the chrome face extends past
it. Grey-classifying the routed shot (`work/gfx/p92v/Hikaru_no_Go__English__gba_f033000.png`,
the pass-92 build): SAVE face y99-136 with its label band y111-126 inside, END face
y139-155 with band y141-154. The shipped words sit high: SAVE y112-117 leaves margins
13/19 on the face; END y142-147 x205-221 leaves 3/8. GAMES y16-21 is centred in its band
y11-26 (margins 5/5) and was left alone.

## The repaint

`tools/gfx_labelpaint.py` FACES, using the per-face knobs pass 92 landed:

- SAVE keeps rect (186,112,48,14) but takes an explicit glyph top 115: face y99-136 then
  gives 16/16 margins. The word's bottom rows y119-120 sit on row-2 tiles that the widened
  sweep found at x218/x226, so the E's bottom bar lands covered (ink-map verified).
- END's rect moves to (194,141,32,14): rect-centring puts the word at x201-217 y145-150
  (margins 6/5), and the bottom rows y149-150 stay clear of the row-2 gap x218-225. The
  old rect would have dropped the D's bottom rows into that gap.

Repainted on `work/gfx/p94/scratch.gba`; the diff went into `patches/gfx_kifu.tsv` (old
bytes match the shipped build image), text-index row `gfx.kifu.buttons` note updated,
ranges unchanged (words stayed inside their recorded tile regions).

## Proof

Cold route run (`win9_record.txt`, frame 33000), shot
`work/gfx/p94/shot/scratch_painted_gba_f033000.png`: SAVE / END legible and centred on
their faces, no nibbled remnants. Screen diff against the pass-92 build shot: 164 px
moved, **0 px outside the three label boxes**, 0 px in the GAMES box.

Twin risk closed: pass 92 wrote every ROM copy of each tile, so a moved word could in
principle leave the old placement in a copy the sweep never mapped. An ink-layout search
over the whole ROM (nibble==7 mask per 32-byte window, cumulative-sum candidate filter)
finds no copy of the moved word outside the 24 touched tiles and their known log twins -
no screen keeps the old placement.

The stage rows first landed stacked (pass-92 block, then a pass-94 block over the same
offsets); the build drift gate and the stage-collision test both rejected the stacked
form, so the coordinator coalesced them into one block against the pre-kifu base - 168
disjoint runs, old = base bytes, new = the final state including this repaint.

Before/after crops kept beside the shot: `work/gfx/p94/p94_sv_compare.png`,
`p94_end_compare.png`, `p94_col_pair.png` (reference left, repaint right).