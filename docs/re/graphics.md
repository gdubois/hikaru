# Graphics (recon)

Format (from upstream `Script.java` readGraphic/writeGraphic): plain **4bpp GBA tiles**, 8x8 tiles = 32 bytes, tile map row-major `width x height` tiles, linear (not tiled swizzle): byte `i + j*4 + ww*32 + hh*32*width`, pixel nibbles packed 2/byte low-nibble-first. Palettes: 16 colors, 5th-gen RGB555; upstream keeps them in `docs/re/hikago/menu.act` (per `<palette index="N">`).

Already redrawn by upstream v0.3 (`docs/re/hikago/graphics/_<name>.bmp`, inserted at these ROM offsets):

| offset | size (tiles px) | pal | element |
|---|---|---|---|
| 0x04ffb04 | 4x8 = 32x64 | 13 | rankup2 banner |
| 0x04fff04 | 8x8 = 64x64 | 13 | rankup1 banner |
| 0x07e8948..0x07eede8 | 8x4 = 64x32 each, pitch 0x460 | 4 | map/location labels: freeplay, story, multiplayer, archive, exit, tsumego, home, haze_school, hikaru_house, go_classroom, heihachi_house, downtown, internet_cafe, go_salon, kaio_school, bookstore, akira_house, residential, classroom, go_club, shogi_club, gym, residential_1 (23 total, contiguous) |


## Menu chrome = OBJ sprites (Phase 6 findings, 2026-11-21, two-agent effort)

The remaining JP chrome (options labels 名前変更/バックアップ初期化/終了, archive tab row +
buttons, multiplayer menu, match-setup labels, in-match action/tab bars, Sai in-match
bubbles) is drawn entirely with **OBJ sprites**: on these screens `DISPCNT=0x0040`
(all BGs off — probes: `tools/lua/dev/ui_probe.lua`, `ui_probe.lua` logs in work/gfx/).
The BG maps/864-tile sheet found at 0x5E90C0-0x5EC080 are ONLY the metal-plate background;
OAM dots are selector/grid dots. Planar-4bpp renders of 0x354xxx/0x37Fxxx VRAM matches
are garbled — those runs are not glyph sources.

Verified chrome tile encoding (proof renders: work/gfx/oa.png, obj_banks.png):
- 16-pixel-wide OBJ tiles, **8 B/row, 4bpp chunky, LOW nibble = LEFT pixel**, 8 rows
  = 64 B/tile; a 16-px-tall label = two consecutive tiles (row-major).
- OBJ VRAM windows match the JP ROM **verbatim** (raw, not LZ77 — full LZ77 scan 0 hits):
  archive-screen windows VRAM 0x10000-0x10050 / 0x10080-0x100D0 → ROM **0x4E0F84**,
  **0x50138C**. So equal-length in-place bitmap edits work.
- OBJ palettes: dump `pal.bin` bytes **>= 0x200**; bank varies per screen (archive tab
  labels = white). Sweep banks with tools/p6_gfx.py-style renders.
- Upstream's map bubbles (0x7E8948.., the table above) are 4bpp chunky **32 B/tile,
  4 B/row, low-left** — a different 8-px-tile variant, already EN.

Caution (Phase 6 worker, 2026-11-21): the **32x32** objects on the archive screen (header at
y=8 x=88/120 8bpp, bottom buttons at y=119 x=9/41/104/185 4bpp) do **not** follow this model -
their VRAM bytes decode to noise in every form tried, zeroing ROM windows around
0x4FF200-0x4FFE00 and 0x7E8900-0x7E9700 changed nothing on a freshly loaded archive screen,
and screenshot-derived tile bytes (4bpp and 8bpp) were not found in `ppu_000140.vram.bin`.
Those claims above were verified for the 16-px tab-row tiles only. See `work/gfx/notes.md`
for the full dead-end list and the mode 4/5 hypothesis to test next.

Recipe per label: ui_probe.lua OAM dump → pick label OBJs → OBJ VRAM window from
`ppu_*.vram.bin` → `rom.find(window)` (JP ROM) → render 64 B tiles, OBJ palette bank →
redraw English into the same tiles (style: white bevel) → equal-length patch on scratch
copy → boot state (`work/re/states/ui_{options,archive,archive_list,multiplayer,setup,
freeplay,title}.mstate`) → screenshot → `sheet.py --zoom 2` → verify → one row in
`work/gfx/retile.tsv` (`offset<TAB>old_hex<TAB>new_hex`).

Ruled out (don't retry): BG-layer `fit` on all map/base/pal combos (score ~0/38400),
mode-4/5 framebuffer at VRAM 0xA000, RAM→ROM verbatim staging search, absolute-pointer
search, ROM-wide chunky-run scan.

Still open: in-match action-bar/bubble strings (パス/終局…, 「1回パスします」) — パス SJIS
absent from ROM, LZ77 scan found no verbatim OBJ match there ⇒ likely inside LZ77 blocks;
needs decompress→patch→recompress.
Title screen needs NO work (start/option already English; logo kept JP per decisions.md #8).
Brush-kanji name splashes and background signage/props: KEPT Japanese (decisions.md #8).
Integration plan: apply retile.tsv in build.py after the text2 stage; see docs/status.md.

## Corrected chain, 2026-11-21 (main session) — supersedes parts of the section above
- Old `work/gfx/options/` and `d_ui_*` dumps = TITLE content (route-arg bug): all
  OBJ-region/VRAM scans on them are worthless. Fresh true-options probe:
  `work/qa/opt2` (route `work/route_opt.txt`, shot/probe f5300, ui_probe.lua).
- Bus reads ARE reliable (calibrated vs ROM header): true options screen shows
  DISPCNT=0040 yet full label art + OAM only has 25 small 8x8 objs (dots, offscreen
  grid) ⇒ game reprograms the PPU mid-frame; register snapshots don't describe the
  visible frame. Don't rebuild screens from regs+VRAM dumps.
- OPTIONS LABELS SOURCE CRACKED (fill test): raw region **0x5E90C0..0x5EA080** in JP
  ROM; filling 0x5E9140..0x5EA080 with 0x88 on a scratch copy corrupts all three JP
  labels on COLD boot (proof work/qa/fill3/f005300.png vs clean
  work/qa/st_ui_options/final.png). Equal-length in-place edits to that region edit
  the labels. Encoding of the region = only unknown; brute-force render guesses
  failed, Phase6b worker is solving it by bit-probing (byte pattern → moved pixel).
- 0x4E6634 fill test corrupts the NAME-ENTRY kana grid (region confirmed real; it is
  the on-screen keyboard, not setup labels).
- 0x4E0F84/0x50138C = title/cursor props (pass-2 zero tests) - NOT option labels.
- JP-vs-EN full-ROM diff: upstream v0.3 + our text2 touch only text 0x270000-0x320000,
  bubbles 0x7E8A49-0x7EED6A, rankup area, free space - no label-chrome regions at all.
  (0x7FADE0-0x7FC77B = big repoint/free-space region.)
Full probe history: work/gfx/notes.md (scratch, gitignored).
