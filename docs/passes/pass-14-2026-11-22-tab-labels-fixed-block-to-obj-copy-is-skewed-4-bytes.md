## Pass 14 (2026-11-22): tab labels fixed — block-to-OBJ copy is skewed 4 bytes
- User report: SET UP rendered as "SFT UP" and the second line clipped.
- Cause: pass 13 wrote tile bytes at `base + 0x20*k`. The game copies
  `ROM[base-4, base+0x7C)` into the four OBJ tiles, so every row displayed one row too low and
  each tile's last row landed in a VRAM tile no OBJ displays. Settled by 64 single-pixel probes
  (`tools/mgba_sweep.py --step 4 --set 0x0F`, one changed pixel pair per window); map and
  evidence in `docs/re/graphics.md` §In-match SELECT-bar tab labels.
- `tools/p13_tabpaint.py` rewritten: paints the whole 0x80 block as one 16x16 canvas
  (index 0 transparent, caps solid ink 7). No per-cell ink/bg guessing — that guess had made
  the 初手 cell draw its letters in index 0 (transparent). `patches/gfx_tabs.tsv` regenerated
  from the unpainted build: 609 bytes / 87 runs (was 639/81).
- `tools/p13_oam.py` OAM decode fixed: attr0 = y/size, attr1 = x/double, attr2 = tile/prio/pal.
  It read x and tile out of the same word, which is why it kept missing OBJ entries.
- `tests/test_gfx_tabs.py`: run-range invariant now `base-4 <= off`, `off+len <= base+0x7C`.
- Verified: f13800 freeplay shot shows SET UP / UN DO / PA USE / GIVE UP / END GAME / PASS;
  JP-vs-English frame diff confined to the six cells; `tools/check.py` 19 passed 1 skipped.

