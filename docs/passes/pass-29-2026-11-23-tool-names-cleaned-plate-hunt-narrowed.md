## Pass 29 (2026-11-23): tool names cleaned, plate hunt narrowed
- Tool/route renames: every `tools/pN_*.py` is now named for what it does
  (`p6_gfx`->`gbagfx`, `p12_labelpaint`->`gfx_labelpaint`, `p16_io`->`ppu_regs`,
  `p24_box`->`box`, `p22_sentinel`->`sentinel`, ...). `tools/README.md` is the map: one line
  per tool, a porting section (what is generic vs hikago's own), and the pre-rename name list,
  so the pass-prefixed names still cited in `docs/re/*.md` and the older sections resolve.
  Pass-named routes renamed the same way (`p16_crt`->`crt_record`, `p25_arc_btn`->
  `record_details_keys`, ...); `p25_st_arc`, `main2`, `main3`, `menu2` deleted (superseded by
  `boot`/`menu*`/the warp route); `tools/mgba_zero_sweep.py` deleted - `mgba_sweep.py` sweeps
  the same zeroed-window experiment in-process at ~2 s/window instead of ~25 s.
- Docstrings/usage lines updated to the new names; every argparse tool smoke-runs
  (`--help`); hand-rolled-argv tools (`gfx_labelpaint`, `blobs`, `cellmap`, `vramcodec`,
  `blockcopy`) treat `--help` as a filename - pre-existing, unchanged.
  `python3 -X utf8 tools/check.py`: 39 passed, 1 skipped.
- In-match top-right plate (対局 + clock + 黒番, x196-235 y4-31) hunt:
  `mgba_sweep.py --step 0x2000` over 0x68000-0x606000 on `freeplay.txt` f13850 (~700 windows,
  39 changed the frame, log `work/gfx/p29/full.log`): no window paints that 36x16 box tightly.
  Windows that do touch it change thousands of px (shared atlases): 0x33C000, 0x33E000,
  0x384000, 0x3A8000, 0x3AA000, 0x44A000, 0x606000. The old 0x0-0x68000 result ("every window
  changes all 576 px") was code corruption, not art. Byte-aligned planar ink matches
  (`work/gfx/p29/ink.log`, 29/435 tile signatures) sit at 0x48A06A..0x48B46A (stride 0x400)
  and 0x34D573/0x34DD43/0x350755 - zeroing those windows moves 0 px, so they are not the plate art.
- Next: sentinel (`--step 0x20`) over the five touching ranges -> `work/gfx/p29/sent.log` names
  each window's screen box. [hypothesis] if the digits still don't resolve, the plate is
  composed like the name record (8x8 OBJ glyphs from the system font + a BG frame), not label
  art: read `docs/re/compose.md` for the HUD path rather than sweeping more.

