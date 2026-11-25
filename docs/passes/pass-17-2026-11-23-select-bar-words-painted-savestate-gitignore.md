## Pass 17 (2026-11-23): SELECT-bar words painted, savestate gitignore
- `tools/p16_paint.py` promoted to `tools/gfx_barwords.py`: paints all six bar words,
  centred, and emits `patches/gfx_barwords.tsv` (6 rows x 896 B in-place swaps).
  `build.py` now applies that stage last of the four gfx stages; drift asserts pass.
- Words chosen from v0.3 prose + the tab glossary: PASS END RESIGN PAUSE UNDO FIRST
  (glossary row + decision note).
- `tests/test_gfx_barwords.py` guards offsets, equal lengths and that each new block is
  exactly what the painter produces for its word.
- `.gitignore` covers `save_states/` and `*.ss0`: the pre-commit hook refuses savestate
  binaries, so the three states stay regenerable artifacts (`tools/mgba_state.py`).

