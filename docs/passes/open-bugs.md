## Open bugs

2026-12-15 (pass 172, beginner_page, pre-existing - present in pre-fix shots): three drawn-text
defects on the beginner setup page, measured but not fixed:
1. Stray garble fragment at screen ~(137-161, 101-107) (above the black stone, left of OFF).
   Not inside any gfx_begpage RECORDS box; unknown object or tile aliasing - next step: locate the
   OAM entry whose box contains it (OAM dump parse in mgba_run needs the entry layout pinned).
2. WARNING word (canvas 0x4EF3A4, box x208 y72 32x64, 3 px cap set) renders as an overlapping
   unreadable stack: 7 letters at the 3 px pitch are ~41 px in a 32 px box. Needs a narrower set
   or a wider box (the box is the OBJ window; widening touches the tilemap).
3. JP left-edge vertical column (x~3-18, y~96-158) is erased on the built ROM with no EN replacement
   - verify whether the word belongs to a canvas the begpage stage clears, then repaint or restore.

2026-11-21: review map live: text/script.tsv (3519 JP=>EN rows) — edit `en` column, rebuild; see docs/re/text.md §Script review. Generator tools/scriptmap.py; staleness gated by tests/test_scriptmap.py.

