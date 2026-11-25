## Pass 16 (2026-11-23): sentinel mapper, real save states, chrome + compose RE
- New tool `tools/p6_sentinel.py`: paints each 4bpp window (one tile by default) with a
  distinct palette index 1-15, boots the route once, and credits the pixels the paint
  *moved* back to the window that owns them - 15 windows per boot plus one base frame.
  `python3 tools/p6_sentinel.py ROM --route tools/routes/options.txt --shot 5300
  --from 0x3C2040 --to 0x3C2480`; 34 windows in 4 boots, 6 s.
- GOTCHA: GBA colour is 5-5-5 **BGR**, blue starts at bit 10. `color_indexes` decoded it
  as `hi >> 3`, so PAL RAM appeared to contain none of the screen's colours and the mapper
  credited nothing while the frame looked plainly gray. Pinned by
  `tests/test_sentinel.py::test_color_indexes_uses_the_gba_bgr_format`.
- Save states are real now. The old `save_states/*.ss0` were 240x160 PNG screenshots, and
  mGBA's `load_raw_state` (buffer must be core-sized) silently no-opped - every "state
  warp" had been replaying the boot. `tools/mgba_state.py ROM --route R --shot F --out S`
  writes a state and proves reloading it reproduces the routed frame:
  `free_play_start` (freeplay f13400), `free_play_main` (f13850), `archive_main`
  (archive f8300). States freeze RAM, not the ROM - regenerate after code/font/gfx edits.
- GlyphCompose (`docs/re/compose.md`) kills the pass-15 kana-atlas theory: the bar word is
  six verbatim blocks - パス 0x4F5D4C, 終局 0x4F60CC, 投了 0x4F644C, 中断 0x4F67CC,
  待った 0x4F6B4C, 初手 0x4F6ECC - copied to OBJ VRAM 0x10500, canvas 112x16 at screen
  (64,61) = 28 tiles in four OBJ cells laid right-to-left. Repaint in place, no code
  change; `tools/p16_paint.py` shows English PASS / RESIGN / UNDO in place
  (`work/gfx/p16/mut/`). Sai's bubble: sentence strips at 0x4F7304, 0x4F7C34, 0x4F830C,
  0x4F8C34, 0x4F9134, 0x4F9434, 0x4F9534, 0x4F9CDC, 0x4FB204, 0x4FB904 (per-tile order
  not swept). Marquee: only the 16-entry RGB555 ramp at 0x37EFC0 is located.
- ChromeHunt (`docs/re/chrome.md`): the room hub is one HG-04 container (header 0x5C5630,
  payload 0x5C5640, 501 raw 8bpp tiles, tile i -> cell (8*(i mod 32), 8*(i div 32))),
  fully mapped, and it has no lettering. The vertical Japanese is in other HG-04 scenes:
  tatami scroll 0x592860/0x592870, club-room 将棋部 banner 0x5B1350/0x5B1360 (tiles cols
  1-3 rows 4-14) and its blackboard (cols 11-15 rows 5-8) - 8 bpp verbatim, paintable.
  The 対局記録 panel buttons are already English (0x4FF8CC renders GAMES).
- Tests: `tests/test_sentinel.py` (batching, nibble paint, marks/hits, BGR decode, OBJ
  half of the palette) and `tests/test_session.py` (emulator-backed: options boot,
  sentinel mapping, state warp). The latter three skip without the shim, so run
  `LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 -m pytest tests/test_session.py`

