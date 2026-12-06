## Pass 92 (2026-12-06): the kifu labels paint in a grey ramp, and every tile has a twin

## The ask

The post-game kifu archive screen still drew its three labels in Japanese - the header 棋譜 and the
棋譜保存 / 終了 buttons. Pass 91 ran out of budget with an unverified `gfx_kifu.tsv` and a pivot list;
this pass executes it. Copy per glossary: GAMES / SAVE / END.

## The sweep, widened

The pivot's VRAM windows (0x10400-0x104E0, 0x11240-0x112B0, 0x11740-0x117A0) were too narrow: the
first painted shot came back with the bottom halves of 棋譜保存 and 終 still on screen. The residue sat
in the middle row-2 cells (sv x202-217, end x210-217), i.e. exactly the tiles the window edges cut
off. Widening to 0x10400-0x10500 / 0x11180-0x11380 / 0x11700-0x11860 (`work/gfx/p92/sweepkifu.py`,
marker-poke per VRAM tile at the routed kifu frame, state `work/gfx/p91/kifu.ss0`) found the missing
tiles (VRAM 0x11300, 0x11320, 0x11800) and re-confirmed the rest. 46 tiles, log
`work/gfx/p92/sweep_kifu.log`.

## Two facts the old probes missed

- **Every label tile exists twice in ROM.** The sweep's `rom.find` lists two copies per tile
  (e.g. 0x4DC924 + 0x4DFD1C for the first header tile). `tools/gfx_labelpaint.py`'s `put` used to
  write the first match and return; with twins that would leave the other copy's Japanese ink on
  screen. It now writes every copy.
- **The labels do not render through the +0x200 OBJ half.** A nibble->RGB dump of the painted tiles
  (`work/gfx/p92/dumptiles3.py`) shows a 0-15 grey ramp: header ink 15 = (66,66,66) on plate 0 =
  (222,222,231); the buttons are white-on-grey emboss, ink 7 = (255,255,255) on plate 0 (189 for the
  save button, 165 for end). The pass-91 contract's "plate OBJ idx 1-2, ink 3" was wrong; the FACES
  table carries the measured indices.

## Tool knobs added

`gfx_labelpaint` FACES rows gained three optional elements: ink (palette index the word draws in),
glyph top (the word must stay in row 1's covered band - the buttons' row-2 tiles have x-span gaps, so
a centred word would fall into unmapped pixels), and blank (an explicit plate index; the header
tiles are ink-heavy, so their modal nibble is dark and blanking with it painted a grey slab over the
box). Blanking also skips pixels no label tile covers - those are button chrome, not ink.

## Proof

Cold route run of `work/gfx/p92/scratch.gba` and the TSV-applied copy, `--route win9_record.txt
--frames 33000 --shot`: GAMES / SAVE / END legible, no nibbled Japanese remnants, and the
base-vs-painted diff is 948 px, all inside the three label boxes (0 px outside). Shots
`work/gfx/p92/shot_base.png/`, `work/gfx/p92/shot_painted3/`. Stage wired last in `build.py`'s
GFX_STAGES as `patches/gfx_kifu.tsv`; text-index row `gfx.kifu.buttons`.

## Not fitted

The words sit in the top tile band of the button faces, not optically centred on them: the Japanese
they replace was two 8-px rows tall and the row-2 tiles' x-span gaps leave unmapped pixels below.
Legible and clean, slightly high on the face.