## Recent (retro fixes, pass 16)
- `tools/qa_shots.py`: shots every routed screen on base JP vs the build and prints
  SAME/DIFF - the only gate for drawn Japanese (`jp_left` sees text tables only). It found
  the name-entry prompt above.
- `tests/test_gfx_namebuttons.py`: shape test + every byte must stay inside the button-art
  tiles mapped by `tools/p12_tiles.txt` (the other two shipped tables already had this).
- `mgba_run.py --shot` now names files `<rom>_fNNNNNN.png` (four shots used to overwrite one
  another); `mgba_sweep.py` gained `--out` for the base frame. Fixed the dependent path in
  `tools/p13_where.py`.
- `docs/re/graphics.md`: corrected the `HG\x05` record format (4-byte tag, plate pixels
  mistaken for header fields) and recorded that `0x4EE000-0x4F5900` is unloaded at f13800.
- Phase 5 verified visually: Yes/No popup, dialogs, HUD fit; gallery tabs gated
  by story progress (rank/gallery names check in Phase 8 tour with real save).

