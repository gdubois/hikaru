## Pass 67 (2026-11-27): the ON/OFF value canvases letter at their siblings' size

User (screenshot of the match-setup menu): "redraw ON and OFF to use the same font and
rendering as the rest of the words/option they relate to" - ruling 35.

Two defects found:
- the AUTO-SETUP value OFF (32x16 cells) auto-picked scale 2 beside scale-1 AUTO/SETUP
  capitals (ruling 26 had no size control);
- a THIRD ON canvas - the 演出/FX value at 0x4EA9BC (+ byte-identical padstone copy
  0x7F0DC8) - is JP's own serif hand-drawn Latin, its own art, so ruling 26's twin sweep
  missed it and it shipped as Japanese lettering.

Fix:
- `gfx_matchlabels.py`/`gfx_begpage.py` records gained a max-scale field (`rec[10]`/`rec[7]`);
  small ON/OFF capped to scale 1, the 64x32 beginner big OFF capped to scale 1 (its old
  scale-2 box rationale - matching the big ON - died when the ON twin got capped),
  the FX ON repainted in the 7/1 cap family at cell-max 2 (the FX canvas letters at scale 3).
- gfx_unstage.py fixed: it used game 1's stale 0x2CF250 hgmap pairing table - now it
  regenerates every stage TSV from the current build (undo all -> restage all).

Proof: `tools/objfind.py --dupes` clean (no unpainted twins; both fxon copies bracketed);
test_gfx_matchlabels snapshot test updated + asserts the caps; new onoff nibble-set ==
"017" test (same rendering family as the menu labels); shots work/qa/p66/setup_top_z5.png
f012000 (AUTO SETUP / FX ON) and work/qa/p66/beg_left2_z4.png f013000 (beginner page
uniform). Smoke ok. Index + md updated (gfx.match.fxon row added).
