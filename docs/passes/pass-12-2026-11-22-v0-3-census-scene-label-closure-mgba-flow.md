## Pass 12 (2026-11-22): v0.3 census, scene-label closure, mGBA flow
- **v0.3 change census** (JP vs `work/qa/pre_gfx.gba` = text bps only): 4509 runs,
  131 149 B. Clusters: text banks 0x270000-0x31FFFF (~110 KB) + graphics
  0x7E0000-0x7EFFFF (12 086 B) + scattered. **Zero** changed bytes in
  `0x348CF4-0x34B900` (type-04 family), `0x448CB4-0x44F000` (type-02/05),
  `0x3E4900-0x3E6300` (name-entry label atlas), `0x4FFB04-0x500704` (rank-up banner).
  Those families are outside upstream's knowledge, so RE is the only route to them.
- **Text format** (`docs/re/hikago/Script.java:234-314`): 2 bytes/glyph, NUL-terminated,
  read through a 4-byte pointer; translations overwrite in place, else written at
  `freePos` (end of ROM) with the pointer redirected; duplicate strings share one copy.
- `hikago.xml`: 3826 `<text>` nodes — **all** have translations, none contain CJK;
  25 `<graphic>` nodes. All 23 scene-label slots (`0x7E8948`-`0x7EE988`, 8x4 tiles,
  pal4, 4bpp planar) render **English** in the built ROM (`work/qa/slots.png`).
  Scene labels are done, not open work: the Japanese mode-menu shot that looked
  untranslated was the JP reference ROM. `patches/gfx_labels.tsv` needs no rows there.
- **Route census under mGBA** (23 routes, built ROM, f6000; `work/qa/inventory.png`):
  15 land on the name-entry screen, 6 on the title, 1 on options (RENAME / ERASE DATA /
  END — English, so the engine text path works), the rest blank or title. The routes are
  Mesen-era and mostly stale: never trust a route name for the screen it reaches.
- **Flow learned** (`work/routes/probe_flow.txt`, `work/routes/probe_room.txt`): title
  -> A@f900 -> name entry -> **start** -> Hikaru's room hub (f≈4500; JP blackboard, book
  and wall art in scope). A/right in the room type kana and land back on name entry
  (name box 「ええ□」). The room-interact probe never reached a mode menu.
- **RAM search**: `mgba_run.py --dump "wram:0:0x8000=..."` — offsets are *relative to the
  region base*; `wram:0x02000000:...` dumps nothing. Only one byte in the first 32 KB of
  EWRAM tracks the screen as a small int: `0x02007D50` (title 4, name 10, options 14,
  modes 10, hub 10, archive 10, board 15) — not a scene id. No byte/word in the first
  32 KB of IWRAM is distinct across 7 screens. Issue #1 (warp) needs EWRAM
  `0x02008000-0x0203FFFF` dumped before poking is plausible.
- Container grammar still open: type-04 payloads are **not** LZ77 (GBA LZ decode fails at
  every header) and render as noise as 2bpp/8x8/16 B-per-cell (`work/qa/t04_*.png`).
  Mutating the three type-04 containers at f6300 changes the whole 240x160 frame
  identically -> they are not that screen's paint.
- Running probe: `tools/mgba_sweep.py` zeroing 8 KB windows over `0x340000-0x460000` on
  the name-entry route (`work/qa/sweep_name.txt`) — locates the cyan sentence, the four
  buttons and the name box without assuming a codec.

