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

2026-12-15 (pass 172 probe, same three bugs): VRAM upload bases at f13400 (built ROM, linear
payload upload assumption, base = vram_hit - payload_slice_offset): 初心 0x12a00, 設定 0x11000
(+0x11500/0x12900 copies), 目算 0x13600, ヒント 0x11780, 無 0x11680, 警告 0x10800, マル 0x10200,
表示 0x13000, 待 0x10c80, 有 0x10c00, 対局 0x11100, ON 0x12800, OFF 0x10700 (+0x13400 copy).
Suspicion for bugs 1 and 3: 警告's span 0x400 from 0x10800 overlaps OFF's span 0x400 from 0x10700
(0x10800-0x10b00 shared) - if the scene uploads both, the later upload clobbers the earlier's
tiles, which is exactly the class of defect that leaves one object garbled (fragment) or blank
(erased column). Next step: pin the OAM entry layout, list every object window box for the scene,
and match the fragment box and the erased column box to the record whose upload overlaps theirs;
confirm by dumping VRAM at two frames or by poking one upload off.

2026-11-21: review map live: text/script.tsv (3519 JP=>EN rows) — edit `en` column, rebuild; see docs/re/text.md §Script review. Generator tools/scriptmap.py; staleness gated by tests/test_scriptmap.py.

