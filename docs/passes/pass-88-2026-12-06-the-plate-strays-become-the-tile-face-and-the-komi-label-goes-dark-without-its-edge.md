## Pass 88 (2026-12-06): the plate strays become the tile face, and the KOMI label goes dark without its edge

Two user complaints closed, one found on the way and closed with them.

## The options background's dark grid lines and right-edge strays

The complaint measured (pass 87): grid lines at (139,131,139) against a plate face of
(180,172,180), plus stray dark marks at the panel's right edge. Causal test: zero the
864-tile plate sheet `0x5E90C0-0x5EC080` on a scratch ROM and re-shoot - the grid lines
and the strays vanish together and no label art moves, so all three are one palette
index: 52, 8 bpp, inside that sheet (the sheet is shared by every plated screen).

A blanket `52 -> face` rewrite is wrong: scattered index-52 art lives at the sheet's
right edge and would go with the strays. `tools/gfx_plategrid.py` rewrites **per tile** -
every byte equal to `--idx 52` becomes that tile's own majority non-idx byte, so each
tile keeps its gradient step and loses only the line/stray pixels. 85 tiles touched,
staged as `patches/gfx_plategrid.tsv` (last entry of `GFX_STAGES` in `build.py`),
catalogued as `gfx.plate.gridstray` in `docs/text-index.tsv`. The 8 px plate texture
itself is the game's art and stays; what is gone are the strays that measured darker
than every face byte in their own tile.

## The KOMI label: white ink with no edge, on a light plate

Shooting the plate screen after the stray rewrite left the match-setup KOMI label
(`目半` -> `KO`/`MI`, two lines in the 3 px `FONT3` set at `0x4E9CF4`) barely readable:
white body, no dark edge. Two measurements say why, and what to do:

- **The source is the canvas we paint.** A 128-window causal sweep at 0x20 over
  `tools/routes/match_komimap.txt` f18060 (streamed to the terminal, no log kept):
  windows `0x4E9CE0-0x4E9DE0` move pixels inside bbox (60,110)-(67,137) - exactly the
  painted cell - and every other window in the region moves 0. The label is not hidden
  under a twin record; it is the canvas, rendered thin.
- **The JP kanji in that same tile carries its weight in the dark ramp.** Nibble dump of
  the JP tile at `0x4E9CF4`: core strokes at indices 1 and 3, highlights at 6 and 7, on
  transparent 0. JP reads on this light plate because its core is dark; our white body
  only read because the pass-26 recipe added a 1 px edge at index 1.
- **The edge cannot come back for the 3 px set.** At pitch 4 the inter-letter gap is
  1 px: an edge fills it, and between the two lines the 1 px row gap fuses `KO` and `MI`
  into one blob - that is the garble pass 87 saw when the outline was first tried.

So the body itself goes dark: `tools/gfx_matchlabels.py` gained per-record colours
(rec[9]) and both KO/MI records (`0x4E9CF4` on the menu, `0x4EA894` beside NONE on the
komi-values screen) now paint `(OUTLINE, FILL)` - dark body, no edge. The gw==3 branch
keeps dropping the edge for any future 3 px record; records on the 5 px set keep the
white+edge recipe (`7.5`, `NONE`, `BEGINNER` are unchanged and still read). Regenerated
the stage from the verified pre-image `work/gfx/p87/base.gba` (every `old_hex` in the
shipped TSV matches it byte for byte): exactly two rows changed, `0x4E9CF4` and
`0x4EA894`. Shot on the new build: `work/gfx/p88/komi_lbl8x.png` (label, 8x) and
`work/gfx/p88/komi_region4x.png` (label beside `7.5` and the komi ball) - dark on light,
legible, nothing else on the screen moved. Build sha1 `89851f894ac4b996ae9a360465344a399bfc1129`.

`docs/text-index.tsv` row `gfx.link.komi` records the new palette column and the reason.

## Traps paid here

- `mgba_run.py --shot-out` is a **directory**: it writes `<dir>/<rom>_f<frame>.png`
  inside it, and a stale same-named directory makes PIL fail with IsADirectoryError.
- A sweep whose output only streamed to the terminal leaves no artifact: if the numbers
  may matter later, redirect them into `work/` at dispatch time.

## Still open (unchanged from pass 87)

- Bold/legible options words: the bold stamp clips at the mapped atlas cell edge; needs
  the zeroing sweep on `options.txt` f5900 for the per-band overflow columns, or a
  narrower bold face. `tools/gfx_bandtext.py --bold --clear 1-7 --tiles-map` is ready.
- Name-entry OK not centred: ink sits in the bottom two tile rows of a button whose box
  starts above the record's tiles; needs the record that owns rows y128-143.