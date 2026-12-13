# Graphics (recon)

Format (from upstream `Script.java` readGraphic/writeGraphic): plain **4bpp GBA tiles**, 8x8 tiles = 32 bytes, tile map row-major `width x height` tiles, linear (not tiled swizzle): byte `i + j*4 + ww*32 + hh*32*width`, pixel nibbles packed 2/byte low-nibble-first. Palettes: 16 colors, 5th-gen RGB555; upstream keeps them in `docs/re/hikago/menu.act` (per `<palette index="N">`).

Already redrawn by upstream v0.3 (`docs/re/hikago/graphics/_<name>.bmp`, inserted at these ROM offsets):

| offset | size (tiles px) | pal | element |
|---|---|---|---|
| 0x04ffb04 | 4x8 = 32x64 | 13 | rankup2 banner |
| 0x04fff04 | 8x8 = 64x64 | 13 | rankup1 banner |
| 0x07e8948..0x07eede8 | 8x4 = 64x32 each, pitch 0x460 | 4 | map/location labels: freeplay, story, multiplayer, archive, exit, tsumego, home, haze_school, hikaru_house, go_classroom, heihachi_house, downtown, internet_cafe, go_salon, kaio_school, bookstore, akira_house, residential, classroom, go_club, shogi_club, gym, residential_1 (23 total, contiguous) |


## Menu chrome = OBJ sprites (Phase 6 findings, 2026-11-21, two-agent effort)

The remaining JP chrome (options labels 名前変更/バックアップ初期化/終了 — now solved, see
§Options labels; archive tab row +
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

Resolved (see **SOLVED** below): the archive-screen 16-px-tall labels/buttons ARE ordinary
4bpp chunky OBJ tile blocks at ROM 0x4FE000-0x4FFB00, loaded verbatim into OBJ VRAM at
screen entry. The earlier "decodes to noise in every form tried" came from reading a block
with the wrong tile order (see the row-major/tile-major trap), not from a hidden blitter.

Recipe per label (the working one, see SOLVED): dump the screen, locate the label block by
screenshot-diffing a zeroed scratch ROM against the clean shot, then
`python3 -X utf8 tools/p6_labels.py label <scratch.gba> --off 0x… --w 32 --h 16 --fmt chunky
--bg 0 --fg 7 --pal <pal.bin> --palidx 18 --tsv patches/gfx_labels.tsv --apply --text WORD`
→ one row `offset<TAB>old_hex<TAB>new_hex` in `patches/gfx_labels.tsv` → boot scratch ROM →
screenshot → verify. Keep every block the same byte length (in-place swap).

Ruled out (don't retry): BG-layer `fit` on all map/base/pal combos (score ~0/38400),
mode-4/5 framebuffer at VRAM 0xA000, RAM→ROM verbatim staging search, absolute-pointer
search, ROM-wide chunky-run scan.

Action-bar words (パス 終局 投了 中断 待った 初手) are SHIPPED: verbatim 4bpp OBJ strips,
no LZ77 (see docs/re/compose.md (a)). Still open: Sai's in-match bubbles (「1回 パスします」)
= baked sentence strips at 0x4F7304+, tile order not yet swept (docs/re/compose.md (b)).
Title screen needs NO work (start/option already English; logo kept JP per decisions.md #8).
Brush-kanji name splashes and background signage/props: KEPT Japanese (decisions.md #8).
Integration: done — the `build.py` gfx stage applies `patches/gfx_labels.tsv`,
`patches/gfx_platedrop.tsv`, `patches/gfx_tabs.tsv` and `patches/gfx_barwords.tsv`
(equal-length in-place swaps; asserts the old bytes still match) after the text2 stages.

## Corrected chain, 2026-11-21 (main session) — supersedes parts of the section above
- Old `work/gfx/options/` and `d_ui_*` dumps = TITLE content (route-arg bug): all
  OBJ-region/VRAM scans on them are worthless. Fresh true-options probe:
  `work/qa/opt2` (route `work/route_opt.txt`, shot/probe f5300, ui_probe.lua).
- Bus reads ARE reliable (calibrated vs ROM header): true options screen shows
  DISPCNT=0040 yet full label art + OAM only has 25 small 8x8 objs (dots, offscreen
  grid) ⇒ game reprograms the PPU mid-frame; register snapshots don't describe the
  visible frame. Don't rebuild screens from regs+VRAM dumps.
- FILL TEST RETRACTED (pass 3, Phase6b): filling 0x5E9140..0x5EA080 changes ONLY
  the metal plate/panel pixels (28 992 px); the three labels are pixel-identical
  (work/qa/p6b/base/f005300.png vs fill3). Zeroing alternating 32B blocks there:
  2048 px changed, 0 label-ink px. 0x5E90C0..0x5EA0C0 = PLATE art only.
- LABELS ARE SOFTWARE-RENDERED: zeroing ROM 0x3C1E00..0x3C2000 (CODE) per byte-mask
  changes 1937-2082 of 2091 label-ink px (runs t0-t8, only 2 distinct signatures) -
  that region is the glyph blitter, not art. Glyph bitmap source still unmapped.
- End-of-frame state (work/qa/opt3/ppu_005299): BG0 8bpp, charbase 0x04000000,
  mapbase 0x04001800 32x32, tiles under label boxes = plate gradients only; OAM has
  4 active OBJs. Labels in neither → rendered per-frame between frames.
- tools/lua/dev/iowrite.lua: per-frame DMA0 ROM->WRAM staging (src 0x08xxxxxx via
  0x3000xxxx, pc 0x0805EExx) + DMA3 WRAM->OAM every frame; NO CPU writes to VRAM
  (0x06000000+) and NO DMA DAD=0x0600xxxx ever traced (f3810-5300) - Mesen on_write
  may miss bus/DMA writes, or VRAM art truly static.
  Next lever: WRAM staging dump at f5300 (work/w.lua) - glyph bitmaps should appear
  in 0x0300xxxx; match back to ROM = encoding solved.
- 0x3C1E00 raw = `00 BBBBBB 00 CD 0000 xN` - reads as color-ish (0xBBBB=white RGB555) but
  u16 alignment is odd; zeroing bytes 0..63 changed ink pixels' COLOR (2 signatures) =>
  label color table, NOT the glyph source. Glyph bitmap source still unmapped.
- Menu labels are NOT SJIS strings (名前変更 absent from whole ROM in any alignment) =>
  custom glyph art, the text-engine shortcut is dead.
- EWRAM/IWRAM dump at f5300 (tools via L.dump_ram, work/w.lua): IWRAM holds verbatim ROM
  copies: ROM 0x1FE0-0x25D4 -> IWRAM+0x360.., ROM 0x486DC-0x4899C, ROM 0x5EFC0+; EWRAM+0x72C0
  <- ROM 0x145CEC (dialog text, not menus). No glyph-lookalike matches.
- Mesen on_read/on_write callbacks fire only for I/O space: ROM fetch reads and EWRAM/VRAM
  writes are NOT hooked (0 events in windows incl. screen entry). For write-breakpoints on
  VRAM/OBJ use a different emulator (BizHawk memoryaccessbreakpoints) or Ghidra static RE.
- 0x4E6634 fill test corrupts the NAME-ENTRY kana grid (region confirmed real; it is
  the on-screen keyboard, not setup labels).
- 0x4E0F84/0x50138C = title/cursor props (pass-2 zero tests) - NOT option labels.
- JP-vs-EN full-ROM diff: upstream v0.3 + our text2 touch only text 0x270000-0x320000,
  bubbles 0x7E8A49-0x7EED6A, rankup area, free space - no label-chrome regions at all.
  (0x7FADE0-0x7FC77B = big repoint/free-space region.)
Full probe history: work/gfx/notes.md (scratch, gitignored).

## Atlas crack attempt, 2026-11-21 (pass 4, main session) — not cracked
- True-options probe re-run (route to options screen, work/qa/opt3 dump, f5300):
  - DISPCNT=0040, BG2CNT=0083 (4bpp, charbase 0x0000, mapbase ~0x2000); OAM has 4
    objs at x=40 (y=18/54/90) — the label anchors; 3 icons NOT in OAM (blitter-drawn).
  - VRAM 0xC000 (descriptor base, 4480 B = 0x1180): VERBATIM copy of ROM 0x3C1E44
    (4480 bytes, 0 diffs). Renders as 8bpp/4bpp/16bpp streaks+gradients — NOT legible
    glyphs. Region holds the plate/panel gradient art (like 0x5E9140), not the label
    glyph source. The HG descriptor at 0x3C1E34 ("HG" | 4 | 70 | 4 | 0xc000 | 0x1180)
    describes this exact region — it is a data blob, not a font.
  - VRAM 0xE000: `02 00 03 00 ...` u16 pattern (4B-aligned, 1 per ~8px) — NOT a tilemap
    (opt_probe/title dump had misled an earlier read). Not glyph data.
  - WRAM staging dump at f5300 (work/qa/wram_probe/ram.bin, EWRAM 0x00000-0x40000 +
    IWRAM 0x40000-0x48000): 1408 small nonzero runs (game state); NO glyph bitmaps in
    any staging region. The 4 cells matching 0x1008 in WRAM (offsets 651, 263824,
    266463, 294051) are title-screen remnants.
- Descriptor decode (LE u16s at ROM 0x3C1E34): "HG" | 4 | 70 | 4 | 0xc000 | 0x1180 | x2 zeros.
  - 0xC000 matches the VRAM atlas region (0xC000-0xD180, 4480 B = size 0x1180). But the
    region renders as gradient art, not glyphs — so the atlas is NOT the label source.
  - HG descriptor drives the label blitter (fill-test: zeroing it kills all 3 labels,
    7749px changed / 2265px ink lost; zeroing 0x3C1E00-0x3C2000 = same).
- WRAM dump found NO glyph bitmaps → the glyph source is NOT in WRAM staging either.
- Confirmed still open: the glyph bitmap source. The 0x3C1E00-0x3C2000 region is
  DATA (color table + HG descriptor + 4480-byte atlas copied to VRAM 0xC000 verbatim),
  NOT blitter code — the "static RE of 0x3C1E00" lever is dead. Remaining: find the
  actual blitter code (Thumb, elsewhere in ROM) that loads the HG descriptor / the
  0x3C1E44 region — e.g. search for u32 refs to 0x3C1E44, or use a VRAM on_write
  hook from another emulator (BizHawk memoryaccessbreakpoints); Mesen does not hook
  CPU VRAM writes.

## Assumptions audit, 2026-11-21 (main session) — solid vs unverified

**Solid (documented + re-verified this session):**
- VRAM 0xC000 == ROM 0x3C1E44 (4480 B, verbatim) and the HG descriptor at 0x3C1E32
  ("HG" | 4 | 70 | 4 | 0xc000 | 0x1180) — pass 4.
- Zeroing 0x3C1E00–0x3C2000 kills the labels (fill tests, 1937–2082/2091 ink px;
  descriptor alone: 2265px ink) — pass 3/4. Region is load-bearing for labels.
- No literal-pool refs to 0x3C1E44 / 0x3C1E32 / 0x3C1E00 (LE u32 byte search over
  the whole ROM, 2026-11-21) — addresses are not loaded via immediates/pools.
- True-options screen: labels not in OAM, not in BG tiles (BG0 only holds plate
  gradients), not in VRAM 0xE000 (pass 4).
- iowrite trace at f5298–5300 (2 frames): no DMA with dst in VRAM — the ROM→VRAM
  copy happens at screen entry (outside the window), per notes.md.

**Not solid / unverified (do not treat as conclusions):**
- "Atlas is NOT the glyph source" — inferred from one decode scheme (4bpp/8bpp/
  16bpp: streaks, not legible glyphs). The atlas IS copied to VRAM and IS
  load-bearing; "not the glyph source" was never proven. Pass 4 is the record.
- "WRAM has no glyph bitmaps" — one f5300 snapshot (EWRAM 0x0–0x40000 + IWRAM
  0x40000–0x48000). Mesen does not hook CPU VRAM/EWRAM writes, so absence in the
  dump is weak evidence, not proof.
- "0x3C1E00 region is NOT blitter code" — true only in the sense that zeroing it
  kills labels via the data path (color table/descriptor). It does NOT rule out
  that blitter code elsewhere in ROM reads the descriptor — that code is still
  unidentified. The phrase "static RE of 0x3C1E00 is dead" overstates what was
  done; actually NO static analysis of the region has been completed (Ghidra
  import succeeded 2026-11-21, no reference/analysis run completed yet).
- "No literal refs" — solid for a literal-pool mechanism only. The descriptor/
  atlas address could still be computed at runtime (register base + offset);
  that mechanism is unexplored.

**What would settle it:** (a) Ghidra static search for the HG descriptor /
atlas address in code (in progress 2026-11-21); (b) iowrite.lua over the screen-entry
window — find the DMA/code copy with dst 0x04000000–0x040007FF, note src + count + PC;
(c) VRAM on_write hook from another emulator (BizHawk memoryaccessbreakpoints).

## SOLVED — archive-screen chrome is plain OBJ tile art (2026-11-21, main session)

The blitter/atlas detour above describes the *options*-screen probes. The archive screen's
title, tab buttons and screen labels are ordinary OBJ tiles, patched and shipping.

- Encoding: 4bpp **chunky**, 8x8 tiles, **4 B/row, low nibble = LEFT pixel**, 32 B/tile.
- Tile order: a label is a w×h block whose tiles are stored **row-major over the tile grid**
  (a 32x16 label = 8 tiles: 4 across, then 2 down). Drawing into a row-major w×h image and
  encoding tile-by-tile without that conversion is what made every earlier render look like
  noise on hardware while the preview PNG looked right — `block_get`/`block_put` in
  `tools/p6_labels.py` now do the conversion (guarded by `tests/test_gfx_labels.py`).
- The blocks are DMA'd into OBJ VRAM **verbatim** at screen entry: no transcode (no planar
  copy of any block exists anywhere in the VRAM dump), no LZ77.
  ROM→VRAM: 0x4FEC74→0x10400, 0x4FED74→0x10500, 0x4FF6B4→0x10600, 0x4FF7B4→0x10700,
  0x4FF8CC→0x10C00, 0x4FF9E4→0x10D00.
Measured 2026-11-24 (pass 33), see §Archive title contrast: WALL below — there is NO
index→colour table for these two blocks that makes a dark ink reachable: filling every
tile of both blocks with each of the 16 index values in turn (two probes, 16/16 values)
renders every cell at the panel plate colour. The old "7 and 6 ≈ white, 4 mid grey, 2
dark" line came from reading the JP palette banks, not from the panel.
- Shipped rows (`patches/gfx_labels.tsv`, all 32x16 = 256 B, in-place): 対局記録 → RECORDS
  (0x4FED74 + 0x4FEC74, title strip, scale 1 — scale 2 would be 82 px in a 64 px slot);
  個別データ → DETAILS (0x4FF7B4 + 0x4FF6B4); 棋譜 → GAMES (0x4FF8CC); 終了 → END (0x4FF9E4).
- Nav for this screen without playing: `--state-in work/re/states/menu_try2.mstate` then
  `--route-str "60 -;20 left;120 -;20 left;120 -;20 left;120 -;20 left;120 -;15 up;120 -;20 a;650 -"`,
  shot at f1550 (the labels appear after the archive entry animation).

## Why the menu-chrome labels resist the archive method (2026-11-21, pass 7)

Locator tool: `tools/p6_zero_sweep.py` — zero one ROM window, re-run the screen, diff a
box, print changed-pixel count + bbox. Sensitivity proven on known art: zeroing
0x4FF600 changed 620 px and 0x4FF800 491 px of the archive DETAILS/GAMES buttons.

**The method's blind spot (measured, not assumed):** with `--state-in
work/re/states/ui_options.mstate`, zeroing ROM 0x0-0x4000 (header + entry point) changes
*nothing* — the screenshot is byte-identical. The game stages its code (and any art it
copies at boot) into RAM, and the savestate restores that RAM, so a state-based run is
immune to ROM edits. Only art re-read from ROM while the screen runs responds — which is
exactly the archive blocks, and why they respond. Consequence: hunting the options /
multiplayer / setup chrome needs **cold-boot route sweeps** (`--route-str` from boot),
never `--state-in`.

Results so far (state-based, so negative results are method-limited, not evidence):
- options labels: no response from any 8 KB window of 0x4E0000-0x520000, nor any 16 KB
  window across the whole 512 KB ROM.
- setup screen: only 0x4E1D40/0x4E1D80/0x4E1F40/0x4E1F80 respond, all at bbox
  (113,18)-(124,29) = the yellow cursor ball, not text.
- exact-mask matching of screenshot windows against VRAM tile blocks is a dead end here
  (tool written and deleted): the labels sit on a plate whose own pixels are as bright as
  the ink, so no window equals a block's nonzero mask.

`HG` container families in ROM (magic `48 47`, 272 type-03 blobs):
- **type 02** — OBJ maps: entries of tile index + flags + x/y (0x4496F4, 0x44970C,
  0x4E1C30, 0x4E1CB0, 0x4E1D60 use indices 0x80..0x8F).
- **type 05** — tile-index maps into a **raw 4bpp chunky pool** (low nibble = left pixel;
  8 B/row at 16 px wide → 16x16 tile = 0x80 B). The cursor ball lives in such a pool
  around 0x4E1DC0.
- **type 03** — label-sized bitmaps (16x16, 32x16, 64x16, 192x16 …) clustered at
  0x3225C0-0x325xxx. Payload is *not* raw pixels: a run of 2-byte codes, monotonic in the
  first blob, terminated by 0x7fff, payload ≈ 1/6 of the raw size → compressed or
  run-length coded. A codec must be written before these can be redrawn.
- 5-word descriptor entries pair them: `[flags][OBJ-map ptr 0x0844xxxx][art ptr
  0x084D-0x084Exxxx][HG-03 label ptr 0x08324xxx][next 0x082CExxxx]`, tables at
  0x2CE310-0x2CE430 and 0x539920-0x539A80, plus code-side refs at 0x68588-0x689C0
  (stride 0x24). These tables are where a screen's chrome items are enumerated.

Resolved: cold-boot route `tools/routes/options.txt` localized the labels — see below.

## Options labels: SOLVED (pass 8, 2026-11-22)

The pass-6/7 OBJ conclusion was wrong **for the options screen**: its labels are plain BG
tiles fed by a compressed atlas. Everything above still stands for the archive/multiplayer
/setup chrome until re-tested cold.

Locator that worked (cold boot, no savestate): run the route to the screen, then bus-read
sweep the atlas range while single blocks are zeroed — `tools/mgba_sweep.py` +
`tools/lua/dev/hgread.lua` (mGBA 0.10.5, `tools/mgba_run.py`).
- `tools/p6_atlasmap.py` → `OFF X0 Y0 X1 Y1` per changed atlas block (bbox of the change).
- `tools/p6_bgmap.py` → `OFF X Y`: each block's BG cell. The runs are contiguous
  (+0x20 per block) with x descending by 8 along each tile row, so a row is one ROM run.
- Options label art: **ROM 0x3C2044-0x3C2F84** (~4 KB), 119 BG cells over the three label
  bands (x 56-207; name y8-39, backup y44-75, quit y80-111).

Redraw: `tools/p6_labelbands.py` (TTF → 4bpp chunky tiles, `--fmt chunky`). Per label, two
passes — a band clear, then the typeset line:

| label | clear box / tile-only extent | text box (size 16, `tools/fonts/DotGothic16-Regular.ttf`) |
|---|---|---|
| 名前変更 → RENAME | 56:15:96:21 / 56:8:96:32 | 56:16:96:17 |
| バックアップ初期化 → ERASE DATA | 56:51:152:21 / 56:48:152:24 | 56:52:152:17 |
| 終了 → END | 56:87:48:21 / 56:80:48:32 | 56:88:48:17 |

Ink indices to clear (this tileset): `1,2,3` outlines, `4,5` anti-alias, `6,7` glyph bodies
(7 = white 0xF8F0F4), `11-15` residue. Never clear `8` (blue 0x1661DB), `9` (0x222152) or
`10` (green 0x5EC098) — those three ARE the underline; clearing 10 erases the green cap and
the bar looks eaten. `--only` must span one tile row above and below `--box`, or clearing
skips rows and the shift search starts shifting the line off-centre to dodge holes.

Gotcha fixed in `line_mask`: the canvas width must add per-char tracking, not just
`font.getlength(line)` — otherwise the last glyph is clipped (ERASE DAT."A"→ speck).

Result (re-cut pass 72, 2026-11-28): the pass-8 pass mis-centred the words and ate the bars
(pass-8 had claimed byte-identical underlines; that was false until this pass). Fix in
`patches/gfx_labels.tsv`: the eight stage rows feeding the bar rows are DROPPED (JP bytes
survive), the 21 kanji-removal rows stay as pass-8 shipped (re-clearing from raw JP with
`--shot` protection does not reproduce pass-8's removal - the label sheet is staged verbatim
into VRAM 0xC0BF+ and runtime-blitted at sub-tile offsets, so tilemap/palette pinning fails),
and the three words are re-typeset with boxes centred on the measured bar spans
RENAME x60-126 y32-34, ERASE DATA x60-203 y67-70, END x60-94 y103-106:
`56:15:72:17`, `56:51:152:16`, `60:87:32:16`, `--tiles-from` an atlasmap sweep of the CURRENT
build at f5300. 89 band rows; battery `options` diff 2504 px.
Pass-72 gotchas: `--tile OFF:0:0` poisons the crop (screen coords land outside the box, the
pass silently rewrites nothing); atlasmap origins are only SELECTION hints for partial kanji
cells; mGBA screenshots expand palettes `(v5*255+16)>>5` - compare 5-bit to 5-bit.

**Pass 86 (2026-12-05): the bars themselves are now straight.** `tools/gfx_bar.py`
rectangularises every contiguous 8/9/10 tile run in the record into uniform bar rows
(modal colour per row, full 8px wide, strays cleared) and merges the result into the
existing `gfx_labels.tsv` rows - 39 of the 43 tiles already had a pass-80 row at their
offset, so the stage rows were edited in place, not appended (two writers per offset fail
`test_shipped_stages_do_not_collide`). Proof the record is the live source: zeroing all
8/9/10 in it on a scratch ROM and diffing the f5300 shot changes exactly the three
on-screen bar bands and nothing else. The tilemap route (`p6_bgmap` mapBase/scroll vs a
live VRAM dump) reads all-zero cells here - dead end, don't retry. The small blue dash
under the RENAME/END bars is a separate JP accent tile, untouched.
Entry: `docs/passes/pass-86-2026-12-05-the-three-options-underlines-are-rectangularised-and-the-zero-ink-diff-proved-the-record.md`.

**Pass 113 (2026-12-08): uniform bar length, trampoline dropped.** The playtest asked for
all three bars at the ERASE DATA length. `tools/gfx_underline_hook.py` generated a six-row
stage (teal windows + band cells + a tilemap-writer trampoline at 0x08003802 with a cave
copy at 0x7F1F04); a per-row smoke bisect showed the trampoline row alone leaves the final
frame flat, and band slot 140 is a grid tile, so the teal fill never rendered (filling the
teal windows with an existing mid-teal tile dashed the bar). Shipped stage = the two
blue-row windows only (tsv offsets 3397562 and 3398102):
blue/violet bar uniform at the ERASE DATA length on all three labels, teal under-word
runs stay word-width like the JP original; frame-identical to the full five-row variant,
smoke ok, audit 0. Palette dumps of the options screen do not contain the on-screen teal
(74,231,206) - do not trust them for tile-index hunts; bisect rows by smoke instead.

**Underline completion + hook design (UnderlineHook2 slice, 2026-12-08, finishing pass 113).**
Pass 113's two blue-row windows stopped at col24 (x56-199), 8 px short of the ERASE DATA span
(x56-207), so the three bars were not yet equal. This slice extends both windows by one cell
(col25, 38 B each, extended with each row's own bar cell - 0x5082 / 0x5011) so all
three underlines span x56-207 identically; cold-boot f5300 confirms. The hook is a **data patch into
the tile source the display reads**, not a code trampoline: the three green underlines are BG1
tilemap rows the runtime DMAs from a ROM blob at draw time (no CPU blit to intercept), so the
stage rewrites the two row blobs the options page composes from - cols 7-25 set to the bar tile,
RENAME/END glyph cells (cols 8-14) preserved - and the DMA carries the patched cells to screen.
**Cave 0x087F1F04** (652 B zero run, pass 100's old trampoline home) stays free and unwritten:
the code-trampoline route was falsified (a trampoline row at 0x08003802 leaves the final frame
flat, and band slot 140 is a grid tile so its fill never renders - pass 113), so the shipped
stage is pure data. `tools/gfx_underline_hook.py` regenerates that abandoned tile-140+trampoline
six-row variant, **not** the shipped stage: it is a design record only - do not run it against
`patches/` (it would overwrite the hand-trimmed TSV with the boot-breaking file). `build.py`
applies the hand-trimmed `gfx_options_underline_hook.tsv` through GFX_STAGES and never runs it.

**Pass 128 (2026-12-10): the stray tick right of RENAME was leftover JP glyph ink.** The
options band still carried a small dark tick right of the RENAME word (bar y23 x112-118,
diagonal x119-122 y25-26, stroke y29 x112-117): the last glyph of the JP label 名前変更
spans cells past the EN word's right edge and the pass-80 typeset never cleared them. The
three stage rows carrying that ink (3942404, 3943428, 3943460 - the band cells at x112-127)
go to all-zero in `patches/gfx_labels.tsv`: the band layer is transparent at index 0, so
the BG2 grid shows through and the seam runs clean; the cyan/blue underline is DMA'd from
the row blobs (pass 113) and stays untouched. Proof: scratch ROM (build + zeroed blocks)
f5900 shot has 0 dark px in TICK_BOX (112,23,16,9); predicate `options_rename_tick` red
pre / green post. Entry:
`docs/passes/pass-128-2026-12-10-the-rename-tick-was-leftover-jp-glyph-ink.md`.

## Options screen, ERASE DATA top bar: pass-119 measurements (2026-12-09), resolved pass 125 (2026-12-10), right stem restored pass 127 (2026-12-10)

- Defect on the current build (clean options route, frames 5300/5600/6000/6400 byte-identical
  ink rows -> not an animation artifact): in "ERASE DATA" only the D loses its top bar
  (word cells x112-127, ink rows y53-61). A apexes intact, RENAME intact, cursor ring intact.
  The older "top of the A letters" reports match pre-pass-80 shots; on the shipped build the
  surviving defect is the D bar alone.
- The on-screen word tiles have no verbatim 32-byte copy anywhere in the ROM (palette-exact
  extraction at f5300 for three word cells, full-ROM `find`): consistent with the close above -
  the band art is fed by the undecoded HG type-04/05 container codec, not raw tiles.
- No shipped stage row writes the blocks the wide marker map attributes to the D cells
  (`3943648`/`3943552` absent from every `patches/*.tsv`), while the screen shows English D
  stems: either the wide marker map misattributes the D cells, or the ink reaches them from a
  container source no stage touched. Unresolved.
- `tools/atlasmap.py 0x3C2000 0x3C3000`: 95 sources; `atlasgrid --box 40:12:120:72` pins only
  29 origins (box crosses cell edges). `atlasmap 0x380000 0x3E0000`: 0 sources - no hole
  source above or below the label range. The pass-118 marker/paint probes over 0x3C0000-
  0x3C6000 credit 80 word cells; the uncredited holes include (128,48) and the D top-bar row.
- Causal (pass 119, `ramwp` watchpoints + byte-order sweeps): the 74 unmatched VRAM blocks
  are the runtime-computed BG map (u16-pair patterns, no ROM copy under identity or 16/32-bit
  swaps); the glyph tiles are the verbatim hits (2005/2122). The thumb loop at 0x002E40 is a
  DMA-descriptor builder, not a tile codec. The D top bar is a map-entry / tile-selection
  defect, not compressed art.
- Resolved (pass 125, 2026-12-10): the wedge is not a map-entry defect. The D of ERASE DATA is
  one 8 px cell (x119-126; END's D at x81-88 y89-96 is the intact template) and its container
  tile never carried the right stem - the user-era shot shows the same stemless D. The stray
  wedge is the mouth/A tile pass 80's typeset stamped inside that cell (x121-126, y56-61)
  through stage row `3942660` (gfx_labels.tsv row 59, new column); bisecting the two
  mouth-pattern rows by zeroing separated the stray (3942660) from the ERASE-A feeder (3942820,
  kept). Zeroing row 59 removes the wedge; the options-route f5900 diff vs the pre-fix shot is
  34 px confined to x120-127 y56-63 - RENAME/END/grid/underlines byte-identical. Gates: new
  `options_data_d` predicate (red on the build, green on the fix) and `options_apex`'s second
  cell re-attributed x120 -> x128 (x120 sat on the stray, silently gating its top; the true
  first DATA A is x127-134). The D's missing right stem is a pre-existing typeset omission,
  present in the user-era build too. Pass 125 closed by saying restoring it needs the container
  source table decoded, not a stage row - pass 127 falsified that (next bullet).
- Restored (pass 127, 2026-12-10): the right stem is stage-row reachable after all. Stage row
  `3942660` - the tile that renders in the D cell's right region (where pass 80's stray mouth
  had been and pass 125 wrote zeros) - is the feed for the right stem. Writing the synthesized
  stem/bowl pattern `01 00 10 01` x8 there closes the bowl; the D renders full (left stem +
  top bar + right stem/bowl), no wedge. The pattern is not a verbatim 32-byte copy anywhere in
  the ROM (full-ROM `find` over build + JP base: zero hits) - consistent with the container-codec
  close above - but the stage row writes the tile source directly, so no container source-table
  decode is needed. `options_data_d` gained a right-stem term (`RIGHTSTEM_BOX (125,56,2,6)`,
  `rstem > 0`): red on the build, green on the patched scratch. Scratch f5900 diff = 24 px
  confined to x120-126 y56-63; ROM diff = 24 bytes, all inside the D tile [0x3c2904, 0x3c2924).

## Name-entry screen (pass 9, 2026-11-22): blocked on the atlas codec

Route `tools/routes/name_entry.txt` (title -> A, START, then A twice; screenshot
`work/qa/p6b/base-route_name.txt/f006300.png`). Japanese chrome:
tab row (top, y0-24), instruction line (y24-38), keyboard grid, bottom key labels
(平仮名 / 片仮名 / 英数字 / 決定, y152-159).

The zeroing sweep is the wrong instrument here (`tools/p6_atlasmap.py`,
`work/qa/am_name.tsv` / `am_name2.tsv`): almost every box it reports for this screen is a
multi-cell union (`0x3C2080@12,26..83,38`) and `p6_bgmap.py` pins only 28 of 350 to one
cell, so its attributions here are noise, not evidence.

**Deterministic answer (pass 10, same day): dump VRAM, match blocks to ROM.**

    python3 tools/mgba_run.py "rom/Hikaru no Go (Japan).gba" --frames 6400 \
        --route tools/routes/name_entry.txt --probe 6300 \
        --dump vram:0:98304=work/qa/vram_name/vram.bin          # ~3 s
    python3 tools/p6_vramfind.py work/qa/vram_name/vram.bin ROM  # -> work/qa/vram_name.tsv

- 2175 of 2300 distinct non-blank 32-byte VRAM tile blocks exist **verbatim** in the ROM:
  the plate, cursor and scene art is raw. The Japanese glyph tiles are in the ~125 that
  are not.
- `tools/p6_bgrom.py` walks the BG map in the dump (f6300: DISPCNT `0x1740`; BG0 `0x1C01`
  screen `0x19800` chars `0x18000`; BG1 `0x1D82` screen `0x18800` chars `0x10000`;
  BG2 `0x1E09` screen `0x19000` chars `0x0000`; BG3 `0x1F80` screen `0x19800` chars
  `0x10000`). BG1/BG3 are plate fill (every cell the same raw block `0x44AD54`); the
  label bands are BG0/BG2, and *every* cell there has no ROM copy.
- So this screen's glyph art is produced at runtime by the unknown HG container codec —
  the type-03 family. The `0x3DA000-0x3DC000` window probed in pass 9 is unrelated to it
  (not LZ77 — no header covers it; not raw 4bpp — 9.97 bits per 32-byte block, the same as
  a control window of random data).
- The name-entry strips are the confirmed graphics targets by string absence: 入力, 平仮名,
  片仮名, 英数字 and 名前を入力 occur **zero** times anywhere in the ROM (名前 only as the
  "Name" field label at `0x68418`), so those labels are bitmaps. The `HG\3\0` (type-03)
  containers loaded with them turned out to be **palettes, not pixels** (below); the pixel
  containers (type-01 index maps, type-04/05 payloads) are still undecoded, and are now the
  gate for the remaining graphics text.
- Retracted: "hub speech bubbles are graphics". They are first-set text and already
  English in the build (user playtest 2026-11-22: **Story / Free play / Exit**;
  `text/script.tsv` row `0x6730c  ｽﾄｰﾘｰ対局 -> Story`, pointer `0xd140`). The claim came
  from an SJIS-only byte scan, which cannot see first-set strings: their kanji are
  `0x8xxx` game tokens, not Shift-JIS. Only the second set (menus/system) is plain SJIS.

Not a blocker for playability: the keyboard has a 英数字 (alphanumeric) tab and a 決定 key,
so English names can be typed once the labels are readable. 決定 refuses an empty name.

## Screen -> ROM mapping recipe (pass 10, 2026-11-22)

Replaces the zeroing sweep as the first move on any screen (100x faster, no guesswork):
1. `tools/mgba_run.py` runs a route in ~3 s for 11 000 frames (Mesen `emu.py` needs
   20-45 s); `--probe F` prints the PPU register snapshot, `--dump REGION:ADDR:LEN=out`
   writes vram/wram/iwram/palette/oam, `--shot F1,F2,...` writes PNGs,
   `--find OFF:LEN` stops when ROM bytes appear in VRAM (watch a blob being DMA'd).
2. `tools/p6_vramfind.py VRAM.BIN ROM` says which tile blocks are raw in ROM (verbatim
   match) — raw means paintable in place, no match means the container codec made them.
3. `tools/p6_bgrom.py VRAM.BIN ROMMAP.TSV --screen S --chars C --box X:Y:W:H` gives
   exact per-cell ROM offsets for one BG (shared glyphs show up as one ROM block at
   several cells, which is the information the zeroing sweep could not give).
4. `tools/p6_montage.py out.png --cols 3 shot.png ...` packs 4-8 route shots into one
   image, so exploring a screen is one read instead of eight.

Routes added: `tools/routes/modes.txt` (name entry -> 決定 -> the room/hub),
`tools/routes/hub_a.txt`, `tools/routes/hub_desk.txt`, `tools/routes/hub_left.txt`
(hub cursor wandering; hovering an object pops a text bubble - Story / Free play / Exit).

### Live type-03 palette banks per screen (`tools/p6_blobs.py`)

`WxH` in the table is the header's two u16 fields and `h` is a **colour count**, so these
are palette banks, not label bitmaps: the pairing says which palette groups a screen owns.

PAL slots are never cleared between screens, so a route's set is cumulative over the
screens it passed through; to sample one screen stop the run at a fixed frame
(`--frames N`, the dump happens at the end of the run).

| screen | live blobs |
|---|---|
| name entry (`name_entry.txt` @ f6300) | `0x3229C0` 32x16, `0x3229F0` 32x16, `0x322A20` 16x16, `0x322A50` 240x16, `0x322A80` 16x16, `0x3258F0` 224x32, `0x325940` 208x16, `0x325970` 64x32, `0x3259C0` 48x16, `0x3259F0` 96x16 |
| hub (`hub1.txt` @ f11300) | `0x322A20`, `0x322A50`, `0x322A80` (leftovers from name entry), `0x324E30` 32x16, `0x3259F0` 96x16, `0x53E68C` 48x48 |

On the hub only the last two are new; which label each carries is unknown until a blob is
decoded (the mode bubbles are text, so they are not these strips).

Reading the name-entry bands off `work/qa/labels_sheet.png`: instruction line
名前を入力し、決定ボタンを押して…; kana keys あ..〜 / つ..。; bottom row
平仮名 / 片仮名 / 英数字 / 決定.

## Type-03 = palette ramps, not bitmaps (subagent `Hg03Codec`, 2026-11-22)

Grammar measured over the whole set: `48 47 03 00`, u16 `w`, u16 `h` = **colour count**
(always a multiple of 16, 16-224), 8 zero bytes, then exactly `h` u16 RGB555 colours. Size
is exactly `16 + 2h` for 270 of 272 containers (`0x323CD0` has 24 bytes of padding;
`0x326AE0` is the last, the type-01 region starts at `0x326B70`). There are **272**
well-formed headers, not 273 — the extra magic run sits inside another container's payload.
`0x7FFF` is not a terminator; the ramps simply end in white, and the "mostly monotonic
codes" are gradient steps (`+0x21` = +1 green, `+0x421` = +1r+1g).

Proof (byte-exact against palette RAM, name-entry route at f6300):

    LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 tools/mgba_run.py \
        "rom/Hikaru no Go (Japan).gba" --frames 6340 --route tools/routes/name_entry.txt \
        --dump palette:0:1024=work/qa/codec/pal6300.bin
    python3 tools/hg03.py verify "rom/Hikaru no Go (Japan).gba" work/qa/codec/pal6300.bin

10 whole payloads land at 0x20-aligned palette bases (`0x322A80` -> pal+0x20 …
`0x3259F0` -> pal+0x2C0); the `48x208` bank at `0x322810` lands partially (first 160
colours at pal+0x60). `tools/hg03.py encode` rewrites a ramp at equal size and survives a
round trip through the emulator. The transfer routine is a chunked DMA pump at
**ROM 0x0800540C-0x080054C0** (writes the `0x40000B0/B4/B8` triple, <=0x4000 halfwords per
chunk, busy-waits on control bit 31). Asset tables `0x2D14E0-0x2D1520` /
`0x2D30AC-0x2D30F8` hold 4-pointer records: type-01 (tile-index map, **also verbatim**,
`2*w*h` u16 entries — 5 matched in the f6300 VRAM dump), type-04, type-03 ramp, null.

What it does **not** unlock: forcing all 15 non-backdrop colours of the four ramps loaded
at f6300 (BG groups 1-2, OBJ groups 1-2 and 15) to saturated red/green/blue changed **0
pixels** of `f006300.png`. The label pixels are still unaccounted for; `p6_vramfind` rules
out ordinary planar tiles anywhere in the ROM, so the layout must differ (chunky 8bpp with
BIOS `SWI 0x0E` / DMA C2K conversion, row-major linear strips, or RLE over the type-04
payloads — the all-`FF` and all-`11` payloads are solid fills). Types 02/04/05/06 have a
different header shape (`+8..+12` non-zero, `cd cd` markers) and are undecoded.

## Name-entry label atlas (pass-9 blocker): 8bpp tiles, verbatim in ROM

The pass-8 conclusion "label pixels are unaccounted for" was an addressing
artifact, not an unknown codec. With real hardware addressing (DISPCNT `0x1740`
bit 6 -> **BG2 is 8bpp**, char block `0x4000`, 64-byte tiles, map `0xF000`):

- 254/378 BG2 tiles are **verbatim 64-byte ROM copies**; the label text rows
  (map rows 5-7 and 10-12) sit in contiguous ROM tile runs
  `0x351874`-`0x3E6234`. Cell map: `work/qa/codec/labelmap.tsv`, ROM-side
  render: `work/qa/codec/labeltiles.png`.
- The 40 tiles that are not verbatim (VRAM `0xE800`-`0xF4FF`) are a **60-of-64
  stride**, not compression: 40 DMA jobs (f4568) copy 60 ROM bytes from
  `0x33FF14` into 64-byte VRAM slots, 4 trailing bytes implied zero. Verified
  40/40 byte-exact against the f6340 VRAM dump.
- 7 tiles at VRAM `0xE000`-`0xE1FF` are RAM-built fill/padding (halfword memset
  loop at ROM `0x08007468`), not glyphs. No LZ77/LZSS stream in the ROM
  decompresses to them (164k candidates, decoder validated).
- HG type-03 (`48 47 03 00`) containers are **u16 RGB555 colour ramps** DMA'd
  verbatim into palette RAM, not art (`tools/hg03.py verify` matches 10 payloads
  against a palette dump). Editing a ramp cannot recolour label pixels.

Caveat on the offsets: the map is built with `rom.find` first-hit, so highly
repetitive tiles could match a coincident copy elsewhere. Confirm any single
offset by diffing a repaint before trusting it.

## Rank-up banner: chunky 4bpp, not planar (`0x4FFF04` + `0x4FFB04`)

`docs/re/hikago/hikago.xml` slots `rankup1`/`rankup2`: a 64x64 left block
(`0x4FFF04`) and a 32x64 right cap (`0x4FFB04`). The XML records **no codec**, and
decoding with the pass-8 default (GBA planar 4bpp) produced garbage, which is what
made me doubt the offsets for a while. The real layout is **chunky 4bpp** (low
nibble = left pixel), 8x8 tiles, tile order row-major.

Proof, reproducible with `tools/p9_codecfind.py` - re-encode every tile of a known
good render and count verbatim ROM copies (`work/qa/rk_{A,B}_1x.png` are the
grey-ramp index renders of the two blocks, from `p6_tiles_png`):

| codec | `0x4FFB04` 32x64 | `0x4FFF04` 64x64 |
|---|---|---|
| **chunky 4bpp** | **20/20** | **49/49** |
| gba planar / planar_outer / planar_lsb | 2/20 | 2/49 |
| chunky_hi | 2/20 | 5/49 |
| 8bpp (`gba8`) | 0/20 | 0/49 |

Alignment settles the location: the 64 distinctive tiles (>=3 colours) occur at
`mod 32 == 0` offsets only inside `0x4FFB04`-`0x500704`; the 7 matches elsewhere
(`0x4F9A1C`, `0x4FAE44`, `0x4FBEEC`, `0x4FCD2C`, `0x4FD22C`, `0x4FD314`, `0x501284`)
are misaligned shifted reads, not duplicate copies. No absolute or relative pointer to
either offset exists anywhere in the ROM, so upstream derived these offsets - the
tile-identity + alignment test is what pins them. `p9_codecfind` prints first hits
without checking alignment, so trust its counts, not its offsets.

Rendering caveat: `p6_tiles_png` needs `--tw 8 --th 8` for these blocks (its default
tile height is 16, which renders noise and looks like a wrong codec).

Every non-chunky hit is a flat/solid tile. ROM holds chunky, VRAM holds planar, so
the game converts on load (C2K / `SWI 0x0E` class); the conversion itself is not
traced. Pass-8's menu windows really are planar, so both are right - the codec is
per asset, and `tools/p9_codecfind.py` is how to tell.

Art content: one big bubble (strip rows 0-35) holding the kana `ランクが上がりました` ("your rank
went up") **baked into the art**, split across the two objects, plus three small bubbles (rows
43-56) each holding one pop SFX mark - those need no lettering.
Retraction (pass 41): this section used to say "no kana, so they need no lettering". Wrong -
rendering the block chunky with `--tw 8 --th 8` (`work/qa/rk_A_z4.png`, 4x) shows `った` and more
kana inside the bubble. The sentence is tile art and is in scope.

The SRAM save layout (pass 53, read off the loader at ROM `0x264`; `tools/mgba_sav.py` now implements
it): header magic `"ABBACKUP"` at `0x0000`, then a **checksum table** `0x0104`-`0x01FF` - one byte per
`0x80`-byte data block, entry `k` = `sum(block k) & 0xFF` for the block at `0x0200 + 0x80*k`. Blocks this
ROM uses: `0x0200` settings, `0x0280` player stats, `0x1080` game-record list, `0x1600` kifu body,
`0x6880`/`0x6900` profile/name, `0x6C00`/`0x6C80` last match. Every `mgba_sav.py --set` is followed by a
full recompute of that table, so a patched block survives the load-time check and hand-writing table
bytes never works.

Pass 50's reading was wrong in exactly the place that mattered, and pass 53 corrected it: **`0x00121` is
not rank points** - it is table entry `k=29`, the checksum of the record-list block at `0x1080`. That is
why it moved +1 per banked *record* (77 after one win, 78 after an unfinished second match) and why
patching it "came back zero". Likewise `0x00105` is entry `k=1`, the stats block's checksum, which is why
it equals `0x82 + n` for `n` = games-played at `0x0288`; `0x0284` = `0x32FB4828` in every dump, a constant
in the stats block, not a checksum. So pass 50's "the validator rejected my patch" had no mechanism
behind it - it was writing table entries. The real rank/points field is somewhere in `0x0280`-`0x02FF`
and is still unmapped.

What pass 53 did establish: the **rank oracle is on screen** - a save-present boot (`20 a / 4700 - / 20 a`,
then `record_games.txt`'s hub nav) opens 個別データ on the player's own profile, `Rank ★` and
`Total 1W 0L 0D` (`work/gfx/p53/recp_sheet.png`); the post-game score card prints both players' star ranks
(`work/gfx/p53/w9/…f032000.png`), so a fresh profile starts at 0 stars and **one win = one star**. The
**0->1 star promotion does not load the banner**: `vramtilewatch.py --sig 0x4FFF04:0x800` across
`win9_record.txt` gives 0 hits in 43050 frames, and the detector converts chunky->planar byte-granular, so
it would have seen the art. `tools/routes/rankup3.txt` does reach a live match from a save-present boot,
but the AI never resigns there (both boards open with the same 9-stone handicap and diverge by f20000);
frame-aligning the prefix to win9's own timing gives a byte-identical SRAM outcome - win9's move block is
tuned to the fresh-profile AI. What is left: the points -> star ladder, and which event actually fetches
`0x4FFF04`. Levers, in order of cost - the stats block is patchable now that the table recomputes;
`tools/pcbreak.py` (new) single-steps to a PC and dumps callers/pointers; the mGBA Python core also exposes
`GBAAttachDebugger` + `CLIDebuggerRunCommand`, so `bpw e000121 2` on the loader would name the validator
exactly; and no absolute immediate in the JP ROM points into `0x084FE000`-`0x08501000`, so the banner
canvas is fetched through a pointer table (`0x4C07B4` / `0x4C0804` / `0x4C0824` point at
`0x084E7B20` / `0x084FAB80` / `0x084EF770`) - walking that table's consumers finds the promotion handler.

The pass-8 plan (`tools/p8_rankup.py`, since renamed `tools/gfx_rankup.py`) was never staged: its
renders `work/qa/rk_{left,right}_en.png` shipped nothing. A copy of its lettering *was* shipped, as
two rows in `patches/gfx_labels.tsv` - pass 44 removed them, they mangled the outline and read
`RANK / UP!` + three sparks (see "Painted (pass 44)": the sparks were a stride bug, not art).

### Painted (pass 44): `patches/gfx_rankup.tsv`, `YOUR RANK / WENT UP`

`tools/gfx_rankup.py` reads both objects as one 96x64 strip and writes two in-place rows:
`0x4FFF04+0x800` (64x64, 395 of 2048 bytes changed) and `0x4FFB04+0x400` (32x64, 84 of 1024).
Copy: `YOUR RANK` / `WENT UP` - 5x7 caps, pitch 6, index 1 = the kana's own stroke index. The
banner's palette has never been seen, so the paint keeps JP indices throughout: body 15,
outline/tail gradient 5-14, stroke 1-4, 0 transparent.
Fit: the JP kana occupy strip rows 7-32, x 9-81, centred on x=45; the two line bands are rows
7-18 and 21-32 and the body interior at those rows spans x 2-88, so 53 px (`YOUR RANK`) and 41 px
(`WENT UP`) centred on x=45 land at x 21-69 (rows 9-15) and x 27-63 (rows 23-29) - the full
sentence fits, so no abbreviation is taken (house style, `glossary.md`).

Method, every step asserted in `tests/test_gfx_rankup.py`:
- `strip_get` decodes both objects with `block_get(..., "chunky")` into one canvas;
  `kana()` keeps the 8-connected components of pixels that are neither transparent (0) nor body
  (15). The one component touching the canvas border is outline+tail; the other 11 (618 px) are
  the kana strokes and fragments, cleared to body.
- Caps are drawn centred in each JP line band and the blit asserts every pixel it touches was body
  after the erase, so ink can never nick the outline.
- **Chunky encode proof**: `block_put(block_get(rom, off, w, 64, "chunky"))` reproduces both JP
  blocks byte-for-byte (all 69 tiles) - the same tile-identity argument as the table above, now
  inside a gated test, so the stage bytes are provably chunky row-major 8x8, low nibble left.
- **Ink-only proof**: every canvas pixel outside the erased kana set keeps its JP byte (outline,
  tail, body, transparency), and the English canvas has no index 1-4 pixel except the 224 drawn
  letter pixels - so no kana ink survives and nothing else moved.

Pass-44 correction to this section: there are no "three small bubbles (rows 43-56) each holding one
pop SFX mark" in the art. Every non-outline component in the JP pair sits in rows 7-32; rows 43-53
hold only the bubble's own tail. What *was* shipped at these offsets - two rows in
`patches/gfx_labels.tsv`, 543 differing bytes of unreadable `RANK UP!` - was pass 8 painting through
a sheared canvas (`p8_rankup` concatenated the 64- and 32-wide pixel buffers and re-read them 96 px
wide); pass 44 deleted those rows.

Read-back - the scene is unreachable, so the built bytes are the verification:

    python3 -X utf8 tools/gfx_rankup.py "build/Hikaru no Go (English).gba" \
        --dump work/gfx/p44/en_strip.png

renders both shipped blocks as a grey ramp (index x 17) at 5x: `YOUR RANK / WENT UP` over an intact
bubble, no kana (`work/gfx/p44/jp_strip.png` is the same render before painting).

### Pass 54: the field map, and where the banner actually lives (measurement only)

Save record directory (`tools/ramwp.py --dump 31000:0x0E000000:0x220`): under `ABBACKUP`, SRAM
`0x000C`+ holds 4-byte entries `[in-use, table, first-block, block-count]` - `01 00 04 01`
(settings, block 4 = `0x0200`), `01 01 05 27` (records, block 5 = `0x0280`, 0x27 blocks),
`01 02 2C B6` (kifu, block `0x2C` = `0x1600`, 0xB6 blocks). ROM `0x04F8 (table, index, size,
dest)` resolves the record as `0x0E000000 + (entry.block << 7) + index` and reads it through the
validating reader at `0x05F090` - which is why patching a block in place survives the loader.

The player record is table 1 / index 0 = **SRAM `0x0280`, 0x2c bytes**, fetched by
`bl 0x19234(0xff, buf)` (ROM 0x19234-0x19264):

| record | meaning | proof |
|---|---|---|
| `+0x0c` u16 | wins | 0 -> 1 at f=30753 on `win9_record.txt`, `--range 0x0E000280:0x40:0x4` |
| `+0x0e` u16 | losses | copied to `buf+6` |
| `+0x10` u16 | draws | copied to `buf+8` |
| `+0x01` u8 | result-scene script var5 (RAM `0x0200D1DA`) | copied to `buf+0xa`, stored by `0x22CC8` |
| `+0x04..07` | fixed stamp `28 48 FB 32` | dump |
| `+0x08`, `+0x20..27` | `01`; `82 A0 00 40 81 40 81 40` | dump |

There is **no points field anywhere**: pass 50's "rank points at `0x0121`" is a byte of the
`0x0104`-`0x01FF` block-sum table, and the star rank is a function of W/L alone (pass 53's oracle:
0 W = 0 stars, 1 W = 1 star). W/L/D itself is decided by `bl 0x19C64` - margin against a 3-entry
threshold table, entry picked by the handicap (`9 -> 0`, `13 -> 1`, else `2`) - and applied by
`0x19C04`, which bumps wins/losses/draws in *both* players' structs (IWRAM `0x03007C34`,
`0x03007C44`); SRAM is rewritten by the byte loop `0x28DDA-0x28DE6` (caller `0x28EFD`).

Result-card scene script variables live in the "record block" struct at RAM `0x0200CFC8`, one
halfword each at `+0x208` (so `0x0200D1D0` ... ~250 vars): written by `0x22CC8`, read by
`0x2249C`/`0x22CE2`. After the win: var2 = `7` (result code - win by resignation), var4 = 1,
var5 = record `+0x01`, var9 = 9, var10 = 1.

Negative results, all on `work/gfx/p54/scratch.gba` with
`LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 -X utf8 tools/ramwp.py ... --range
0x084FFB04:0xC00:0x200 --type read`: **zero hits** over frames 30000-32400 of
`tools/routes/win9_record.txt` (win at f=30753), and still zero with SRAM `0x0281` forced to 1
every frame (`--poke-each 30000:0x0E000281:1:1`, confirmed picked up: var5 read back as 1 at
f=31560). The scene-mode struct at `0x0200B060` (`+4 = 2` in free play while the result handler
tests `== 3`; `+0xc = 1` is the index handed to the 20-byte table at ROM `0x067874`, which is the
*opponent* table - name pointer plus small ints - not a player ladder) is not written at match end.

**The banner is not dead art, and it is in the win scene.** ROM `0x321E00`+ is that scene's object
table: `0x14`-byte records `(objDef, art-END, blob, ...)`, because the copy loop `0x2844C-0x2847C`
copies `r7` dwords with `r4` *decrementing* - the table stores the end of the block. The record at
`0x321E14` is `(0x0844A894, 0x08500704, 0x08325B30, 0, 0)` and `0x08500704 = 0x4FFF04 + 0x800` -
the banner object. Its neighbours are objects that do render: `0x08501324` (kifu card, `0x321E2C`),
`0x0850190C` (`0x321E40`). The scene spawns objects with `bl 0x283A8(0x60, idx)`; the result
script calls it for idx `0, 1, 3, 4` (ROM `0xE5F2`-`0xE60C`) and **never for idx 2** - and the
banner sits third in the table. So the trigger is not a save field at all: it is a spawn the
result-card script does not issue in this flow. Caveat for the next pass: `idx 2 == banner` is an
inference, not measured - the RAM copy of this table was *not* at `0x0200CFC8` at f=31000 (that
address held a palette array), so pin the base first (`--dump` the struct whose records carry
`0x08500704` at `+0x1c`) before trusting an index.

Next lever (not run, out of budget): in `work/gfx/p54/scratch.gba` change `movs r1,#4` to
`movs r1,#2` at the `bl 0x283A8` site (Thumb `movs r1,#n` = `0x2001 | n<<3`) and rerun
`tools/vramtilewatch.py work/gfx/p54/scratch.gba --route tools/routes/win9_record.txt --sig
0x4FFF04:0x800 --tiles 4 --shot`. Gotcha for that work: the debugger prints GPRs masked to 24
bits, so `r5 = 007C2C` means IWRAM `0x03007C2C` - a watchpoint at `0x00007C2C` matches nothing
(EWRAM is `core.memory.wram`, `0x02000000`; IWRAM `0x03000000`).

### Never observed on screen: the trigger is a rank-up *event*, not a screen (pass 41)

Watching the proven win route (`tools/routes/rankup.txt`: 9 handicap stones + a row-1 wall ->
the beginner AI plays into atari and resigns; the kifu card proved `14 moves / B +Res`) for
60410 frames produced **0 tile hits** for both blocks:

    LD_PRELOAD=tools/mgba-build/mgba-shim.so python3 tools/vramtilewatch.py \
        "build/Hikaru no Go (English).gba" --route tools/routes/rankup.txt --frames 61000 \
        --sig 0x4FFF04:0x800 --tiles 4

(`mgba_run.py --find` cannot see these blocks at all: ROM is chunky 4bpp, VRAM planar, so the
watcher's tile-signature route is the only working detector.) Same 0 hits for `0x4FFB04:0x400`.

Why nothing fires, with the evidence gathered:
- A fresh save is Rank 1 star / Total `0W 0L 0D` (`tools/routes/record_details_click.txt` f8000),
  and the scripted resignation wins never move a win counter: replaying the win changes only a
  checksum byte (SRAM `0x0105`) and a flag (SRAM `0x0288`).
- A counted draw (2-move double pass, `tools/routes/neg_komi.txt` recipe) prints `SCORE:760`; the
  only EWRAM u16 that goes 0 -> 760 is `0x0200003E`, and that is display scratch — poking 30000
  there at f300/f15000/f24200 never moves the on-screen number, the engine recomputes it. `760`
  appears nowhere in the 32 KB SRAM save.
- The rank-up banner is therefore gated on a rank/points transition, and that field is still
  unidentified. The chain that would bank a win (post-game kifu card -> `終了`) is also unmapped:
  moving the hand DOWN,DOWN from the kifu NEXT arrow lands on `棋譜保存`/`終了` (f31600/f32500) but
  `A` on `終了` did not close the panel, so no second match, no accumulated result.

How to attack it next: find the code that DMAs `0x4FFF04` (chunky->planar, so search for the
`SWI 0x0E` decompression call sites feeding OBJ VRAM near a scene-id branch), read the branch
condition, then force it with `mgba_run.py --poke FRAME:ADDR:VAL` (new flags this pass:
`--poke`, `--findram`, `--ramdump`, `--sav` for SRAM persistence across cold runs — `--sav`
writes SRAM back unconditionally at run end, never point it at a real save).


### Pass 55: it does render - and here is the gate (scratch ROMs only, nothing shipped)

Correcting pass 41/54 first: **the 0-hit results were a detector artifact.** These blocks reach
VRAM *verbatim*, not chunky->planar-converted, so `vramtilewatch.py --sig` (which converts its
signature) can never see them, while `tools/mgba_run.py --ramdump FRAME:vram=FILE` plus a per-tile
ROM walk finds them at once:

    python3 tools/vramromscan.py work/gfx/p55/base_f31900.bin work/gfx/p55/base.gba \
        --range 0x4FFAE4:0x2F00 --hits 40

base (unpatched) f=31900: 11 raw tiles from `0x501F64..0x5021E4` at OBJ VRAM `0x10200..`, 0 from
`0x4FFAE4..0x501324`. Whole-ROM control at the same frame: 949 raw tiles, 0 converted.
(`gfx_present.py`, which needs the whole canvas contiguous, reports `-` for every one of these
canvases - the game loads only part of each block.)

So the object table at `0x321E00` *is* live in the win9 flow (its score-card art loads from f=31500
on); only the two bubbles are absent. Pass 54 read the record's art field as an END pointer; it is a
**START** pointer, which is why the win record (`0x321E50`, pointer `0x08501EF4`) loads tiles *above*
`0x501EF4`. Corrected map (records `0x14` apart):

| record | art | what it is |
|---|---|---|
| `0x321E00` | `0x4FFAE4..0x500704` | `ランクが上がりました` rank-UP bubble - **the block `patches/gfx_rankup.tsv` repaints** (`0x4FFB04`, `0x4FFF04` sit inside it) |
| `0x321E14` | `0x500704..0x501324` | `ランクが下がりました` rank-DOWN bubble - still JP kana in the shipped build |
| `0x321E28` / `0x321E3C` | `0x501324..0x50190C` / `0x50190C..0x501EF4` | mode-8 (draw) variants |
| `0x321E50` / `0x321E64` | `0x501EF4..0x5029E4` | the post-game score card - the only one the win9 route ever loads |

Only two pointers into this art exist anywhere in the ROM: `0x084FFAE4` at `0x321E04`, `0x08500704`
at `0x321E18`; nothing points at `0x084FFB04`/`0x084FFF04`.

The spawn op is the script opcode `20 <record-addr>` (position follows as `22 <y<<16|x>`), *not*
`bl 0x283A8` - pass 54's `movs r1,#4 -> movs r1,#2` lever is a dead end: all 14 `bl 0x283A8` sites
(`tools/blsites.py ROM 0x283A8 --back 4`) pass `(0x20|0x40|0x60|0x80, ?, 0x20|0x40|0x80|0xE0)` and
none of them touches this table.

Gate chain, measured cold (win9 route, `tools/routes/win9_record.txt`):

- The result dialog is opened by `bl 0xE440` (4 sites: `0xA260`, `0xA27A`, `0xA2CA`, `0xA466`), which
  stores `mode -> [0x02008780+8]`, `val -> [0x02008780+0xa]`. The `0xA466` caller is the post-game
  one: `mode = 7/8/9` by the sign of the score halfword `[0x0200002A]` (win/draw/lose,
  `0xA43C-0xA44C`), and `val = 1` if `[0x02000023]==1`, `2` if `==2`, else `0`
  (`0xA44E-0xA464`, `r6 = 0x02000000`). Watchpoint proof: f=31438 writes `mode=7, val=0,
  handler=0x0800D449` (`work/gfx/p55/wp_dialog.log`).
- `0xE4CC-0xE4FC` maps `mode in {7,8,9} -> script 0x08321E80`; `0xE508`/`0xE518` then set script
  var2 = mode and var3 = `[struct+0xa]` (`0x22CB8` = setScriptVar).
- Script states (head `0x321E80`): state `0x08322104` is a flat FC switch - `FC 3 1 -> 0x08322154`,
  `FC 3 2 -> 0x08322148` (idle loop), `FC 2 7 -> 0x08322154` (spawn `0x08321E50` at (0x46,0x49)),
  `FC 2 8 -> 0x0832216C`, `FC 2 9 -> 0x08322148`. State `0x083221A0` is the bubble switch:
  `FC 3 1 -> 0x083221CC` (spawn `0x08321E00`, rank-UP, at (4,8)), `FC 3 2 -> 0x083221E4`
  (spawn `0x08321E14`, rank-DOWN, at (4,0x20)).

Scratch pokes (`work/gfx/p55/`, **scratch-only, never shipped**):

- `scratch.gba` - script word `0x3221B8: 00000002 -> 00000000` (state-5 switch key matches
  `var3==0`). No effect: state `0x083221A0` is never entered in this flow. Forcing `var3` in code
  instead (`0xE514: 29 5e -> 02 20`, `ldrsh r1,[r5,#0xa] -> movs r1,#2`) does worse - `var3==2` is
  caught by the *first* FC switch and parks the script in the `0x08322148` idle loop before the win
  score card even spawns. Poking RAM (`0x0200878A`) from a frame boundary cannot work at all: the
  `strh` that clears it and the `ldrsh` that reads it run in the same frame.
- `scratch2.gba` - `0x32212C: 08322154 -> 083221E4` (win branch spawns the rank-DOWN record):
  renders, 69 raw tiles from `0x500C24..0x500DE4` at OBJ VRAM `0x10B00..`; shot
  `work/gfx/p55/rec2/scratch2_gba_f031900.png` shows `ランクが下がりました` - JP kana, still in the EN build.
- `scratch3.gba` (EN) / `scratch3_jp.gba` (JP pair) - `0x32212C: 08322154 -> 083221CC` (win branch
  spawns the rank-UP record). Same route, frame 31900:
  `work/gfx/p55/panel/scratch3_gba_f031900.png` (EN), `.../scratch3_jp_gba_f031900.png` (JP), zoomed
  pair `work/gfx/p55/panel/en_vs_jp.png` (EN top, JP bottom); VRAM presence 35 (EN) / 64 (JP)
  distinctive raw tiles of the `0x4FFAE4..0x500704` block at OBJ `0x10B00..`.

Verdict on the shipped lettering: **correct, ship as-is.** `YOUR RANK / WENT UP` sits in the same
bubble, same place and pitch as `ランクが上がりました`, fully in-bounds, no kana left, outline/tail/body
untouched, text colour matches. The distinctive-tile count drop (64 JP -> 35 EN) is pass 44 replacing
dense kana with flatter latin tiles, not missing art.

**Can a player ever see it? Not through any route in `tools/routes/`.** `val` comes from the byte
`[0x02000023]` of the EWRAM session block at `0x02000000`, and across the whole 43050-frame win9 run
that byte is never written (`work/gfx/p55/wp_flag.log`: 72 write hits over `0x02000020..2F`, none at
`0x02000023`), so `val=0` and neither bubble spawns; the bubble *state* of the script is not entered
in that flow at all. `val` is a rank-change status (0 none / 1 up / 2 down) written by the ranked-play
flow, which no shipped route reaches - the win9 card proves the ladder did not move (`SCORE:-50`,
stars unchanged). Keep `patches/gfx_rankup.tsv`: it is provably the bytes that reach VRAM when that
branch runs, and the render is right. Flag the pair record `0x321E14` (rank-DOWN, `0x500704..0x501324`)
as the same class of art, still JP kana and painted by nobody - it needs the same treatment if the
ranked flow ever gets a route.

Next lever, cheap and testable: the *other* dialog caller, `0xA250-0xA260`, does
`bl 0x19234(0xff, sp+8)` and passes `val = [sp+8+0xa]` - i.e. **SRAM player-record byte `+0x01`**
(SRAM `0x0281`) - with `mode=6` (script `0x08321220`). A scratch run with SRAM `0x0281 = 1`
(`tools/mgba_sav.py` + `--sav`) plus a `record_*` route is the only save-fed door to this art.

### Pass 56: the rank-DOWN bubble lettered - `patches/gfx_rankdown.tsv`, `YOUR RANK / WENT DOWN`

`tools/gfx_rankdown.py` (mirror of `gfx_rankup.py`, ruling 27 copy) paints record `0x321E14`'s art.
The record's art field addresses an `HG` container header (magic `48 47`) at `0x500704+0x20`, and the
96 canvas tiles follow it. Same shape as the rank-UP block - its pointer `0x084FFAE4` is its own header,
which is why `patches/gfx_rankup.tsv` starts at `0x4FFB04`:

| span | what | paint |
|---|---|---|
| `0x500704+0x20` | `HG` container header, **byte-identical to the up-block's at `0x4FFAE4+0x20`** | untouched |
| `0x500724+0x400` | 32x64 right cap | 96 of 1024 B changed |
| `0x500B24+0x800` | 64x64 left part | 389 of 2048 B changed |

Decode confirmed the same way as pass 44's table: chunky 4bpp, row-major 8x8, low nibble = left pixel
- `tools/gfx_rankdown.py "rom/Hikaru no Go (Japan).gba" --dump work/gfx/p56/jp_dump.png` renders
`ランクが下がりました` cleanly (grey ramp, index x 17, 5x). The two JP blocks share their header and
21 of their 96 canvas tiles - blank/body/outline tiles of one shared bubble shape - which is a second
codec check.

Index map identical to the up-bubble's: body 15, outline+tail gradient 5-14, kana stroke 1-4 with an
8-14 antialias halo, 0 transparent. Exactly one non-transparent, non-body component reaches the canvas
edge (outline+tail); the other **12** components (617 px) are the kana strokes and fragments, all inside
canvas **rows 12-38**, columns 9-81, centred on x=45 - i.e. the JP text sits five rows lower than the
up-bubble's 7-32 (the tail hangs on the other side of the bubble). The two line bands are rows 12-23 and
26-38.

Fit: both lines are 9 characters, 53 px at pitch 6, centred on x=45 -> x 21-69; `YOUR RANK` lands at
rows 14-20 and `WENT DOWN` at rows 29-35, inside the body. Nothing else in the block moves: 34 of the
96 canvas tiles change and the EN canvas holds exactly 265 index 1-4 pixels, every one of them a drawn
letter - no kana stroke index survives, and the header, outline, tail, body and transparency keep their
JP bytes (`tests/test_gfx_rankdown.py`, including a per-tile assert over the whole header + 96-tile block).

On screen - scratch ROMs only, the poke never ships (`work/gfx/p56/poke.tsv`, applied with
`tools/gfxpatch.py`; a scratch carries text + this one stage, so other stages' JP art in the shot says
nothing about the build):

    python3 -X utf8 tools/bps.py apply "rom/Hikaru no Go (Japan).gba" \\
        patches/hikago_v0.3_text.bps work/gfx/p56/pre_gfx.gba
    python3 -X utf8 tools/text2.py insert work/gfx/p56/pre_gfx.gba text/untranslated.tsv work/gfx/p56/pre_gfx.gba
    python3 -X utf8 tools/text2.py insert work/gfx/p56/pre_gfx.gba text/script.tsv work/gfx/p56/pre_gfx.gba
    python3 -X utf8 tools/gfx_rankdown.py work/gfx/p56/pre_gfx.gba \\
        --tsv patches/gfx_rankdown.tsv --png work/gfx/p56/en_preview.png
    python3 -X utf8 tools/gfxpatch.py patch work/gfx/p56/pre_gfx.gba patches/gfx_rankdown.tsv work/gfx/p56/stage.gba
    python3 -X utf8 tools/gfxpatch.py patch work/gfx/p56/stage.gba work/gfx/p56/poke.tsv work/gfx/p56/scratch.gba
    python3 -X utf8 tools/gfxpatch.py patch "rom/Hikaru no Go (Japan).gba" work/gfx/p56/poke.tsv work/gfx/p56/scratch_jp.gba
    LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 -X utf8 tools/mgba_run.py \\
        work/gfx/p56/scratch.gba --route tools/routes/win9_record.txt --frames 32400 \\
        --shot 31900,32400 --shot-out work/gfx/p56/en            # and ..._jp.gba -> work/gfx/p56/jp
    python3 .agents/skills/translate-retro-game/scripts/sheet.py work/gfx/p56/en/scratch_gba_f031900.png \\
        --compare work/gfx/p56/jp/scratch_jp_gba_f031900.png --crop 0,25,130,100 --zoom 3 \\
        --out work/gfx/p56/bubble_pair.png

Shots: `work/gfx/p56/en/scratch_gba_f031900.png` (EN, poke `0x32212C: 08322154 -> 083221E4`, i.e. the win
branch spawning the rank-DOWN record `(4,0x20)`), `work/gfx/p56/en/scratch_gba_f032400.png`, the JP pair
`work/gfx/p56/jp/scratch_jp_gba_f031900.png` (same poke on the untexted JP ROM), zoomed compare pair
`work/gfx/p56/bubble_pair.png`: same bubble, same position, `YOUR RANK / WENT DOWN` where
`ランクが下がりました` was, tail and outline unchanged. Grey-ramp read-backs: `work/gfx/p56/jp_dump.png`
(JP block), `work/gfx/p56/en_preview.png` (the paint, before staging) and `work/gfx/p56/en_dump.png`
(`--dump` of the staged ROM - the stage bytes read back, so the built rows are the ones proven here).

This shot finally **shows the bubble's palette**, which passes 44/55 could only assume: body light cream,
outline purple, ink near-black - so index-1 ink is the right colour choice on screen, not just in the
index map.

Containment: `python3 -X utf8 tools/gfx_stagescan.py diff work/qa/pre_gfx.gba work/gfx/p56/stage.gba` ->
**157 changed runs (485 bytes), 0 outside a declared stage row** (485 = 389 + 96, exactly the two rows);
`overlaps` -> 513 stage rows, 0 collisions, so nothing crosses into the rank-up block
(`0x4FFAE4`-`0x500704`). The next family record (`0x321E28`, mode-8 draw art `0x501324..0x50190C`, and
`0x321E3C` `0x50190C..0x501EF4`) is still unpainted JP - same table, same codec, unregistered.

## Name-entry label blocks: verbatim copy with a constant shift

The `HG`-less label blocks around `0x3E3400` are copied into VRAM **byte-for-byte but
shifted**: the block at `0x3E3400` lands at VRAM `0x0B0CC`, i.e.
`ROM = VRAM + 0x3D8334` for that block, and a 32-byte ROM chunk reads as
`[20 zero bytes][12 bytes of tile data]`. In VRAM those 12 bytes sit at the *start* of a
tile slot (`0x4000 + 32 * t`), so ROM chunk *k* feeds tile *k+1* (verified for tiles
902-933: VRAM `0x0B0E0` starts with the trailing 12 bytes of ROM `0x3E3400`, `0x0B100`
with those of `0x3E3420`, and so on).

Consequences:
- `p9_vramcodec`'s "label tiles match verbatim" was right, but the match is at a
  non-tile-aligned VRAM address, so decoding the ROM block as if it started on a tile
  boundary renders noise - that is the whole reason passes 9-11 saw "structured strokes
  in wrong colours" and gave up on the atlas.
- Each VRAM tile slot in these blocks carries only 12 non-zero bytes = **3 pixel rows**
  of a 4bpp 8x8 tile, so the label ink is ~8 px tall and the 12 px sweep box
  `(5,145)-(233,156)` merges that map row with the next.
- The shift is *per block*: it comes out of the loader, not a global rule, so any new
  block needs its own `v.find(rom_chunk)` to recover the delta (one line, no codec
  assumption).
- Sweep windows step `0x400` across `0x3DB000-0x3E2FFF` move the box top by exactly 8 px
  each: that span is one map row of 32 tiles per kilobyte, rows stacked downward.

## Name-entry mode buttons (pass 12): tile-aligned fill sweep, then a byte diff

The four mode buttons (平仮名 / 片仮名 / 英数字 / 決定; screen x112-239, face rows
y144-155) are plain 4bpp 8x8 BG tiles, one 32-byte ROM window per 8 px screen cell, laid
out x-descending on the grid `addr % 32 == 0x14`: `0x3E3654 + 0x20*k` covers rows y144-151
and `0x3E3354 + 0x20*k` rows y152-159. They are *not* the 12-byte shifted blocks of the
section above (those sit on `addr % 32 == 0x00`); these windows hold whole tiles.

- Map without any codec: `tools/mgba_sweep.py --step 0x20 --set 0xFF --from 0x3E32D4
  --to 0x3E3854` on `tools/routes/name_entry.txt`; each window's changed-pixel bbox is its
  screen cell. Partial cells report an origin *inside* the cell (pixels that already held
  the fill value show no diff), so bboxes are floored to the 8 px grid. Committed map:
  `tools/p12_tiles.txt` (44 windows, 42 usable).
- Two JP windows are drawn **twice**: their bbox spans 40 px, i.e. cells 136+168 and
  128+160 share one tile (the JP art reuses blank tiles). Verified: a probe pixel painted
  at (138,150) also lit (170,150). Repainting is safe only because the letters in those
  columns agree (`A`/`A` on line 1, `N`/`N` on line 2).
- The tile row above (cells y136-143, ROM `0x3E2C14`-`0x3E2F74`) is a different layer with
  a different palette — index 15 renders white there, 14 renders dark — so label ink cannot
  go above y144; the JP kana occupy y146-155 and the face has 12 usable rows.
- `tools/p12_labelpaint.py` blanks each face pixel with that tile's **modal** index (the
  face colour is not the same palette index in every tile) and draws each word from
  `gfx5x7.FONT6` (5x6). The words sit in `FACES` as `(x, y, w, h, lines)` rects, so any
  word can go at any pixel position the sweep map covers, centred in its rect (pass 26:
  `HIRA`/`KANA`, `KATA`/`KANA` - the second line reads as a word, not as the tail of one -
  and `OK` centred vertically). Writing `*.tsv` emits the byte-run diff in
  `patches/gfx_labels.tsv` format (460 bytes, 101 runs); `build.py` applies it after the
  labels stage, same drift assert.
- Effect verified against the same route unpatched: diff bbox (114,144)-(235,156), nothing
  else moves. (Rows y26-39 differ between frames 5500 and 6000 on the *unpatched* ROM:
  that band animates, it is not patch fallout.)

## In-match action bar (pass 13, 2026-11-22): tabs, blue action label, Sai bubble

`tools/routes/freeplay.txt` reaches a 9x9 match vs Akari; **SELECT** opens the action bar
(visible f13400-14070; any d-pad key closes it, R does nothing). D-pad right cycles the tab,
the blue bar shows that tab's full word and Sai's chibi bubble restates the action.
`tools/routes/match_tabs.txt` walks the whole row.

| tab glyph | full word (blue bar) | English |
|---|---|---|
| パス | パス | Pass |
| 終 | 終局確認 | End game (count) |
| 投 | 投了 | Resign |
| 中 | 中断 | Pause |
| 待 | 待った | Take-back |
| 初 | 初心者設定変更 | Beginner settings |

Sai's bubble lines (`1回 パスします`, `対局を中断します`) are **not** SJIS runs in the ROM:
`対局` occurs 9 times and none is those sentences, so they live inside compressed blocks
(the known open RE problem). `中断する` / `投了です` / `終局です` etc. are ordinary records,
already translated in `text/untranslated.tsv`. The top-right HUD corner also carries a JP
対局 label.

## Scope correction: v0.3 already ships the location / mode label art

`docs/re/hikago/hikago.xml` has a `<graphics>` node: 23 labels (8x4 tiles, 1024 B, at
`0x7e8948 + 0x460*k` for k=0..22, palette index 4 of `menu.act`) + the rank-up banner
(`0x4FFF04`, `0x4FFB04`). Decoding those ranges **from our build** with that palette renders
English (Free play, Story, Multiplayer, Archive, Exit, Tsumego, Home, and every location
banner), and all 25 ranges differ from the JP base: the v0.3 BPS contains this tile art. So
these labels are NOT our scope - check that node before spending a sweep on a screen.

## Room-hub navigation (hand taps)

The hub hand moves with d-pad **taps that need >=100 idle frames between presses**;
back-to-back taps are silently dropped (`work/routes/hub_door.txt` did nothing,
`hub_door2.txt` moved). 4 left + 2 up from the entry position lands on the computer
monitor; A opens the player-record screen (Name / Rank / Total / Trg ... with drawn
DETAILS / GAMES / END buttons, already English) whose top-right 「棋譜」 box is **not** SJIS
(0 hits in the ROM) -> drawn tile art, same treatment as the other chrome. Door and book
hotspots are still unlocated.

## In-match SELECT-bar tab labels (pass 13, done)

Six 16x16 labels, one 0x80 ROM block each, read **directly** (no atlas/type-02 record):

| JP | block | EN |
|---|---|---|
| パス | `0x4F5C00` | PASS |
| 終局 | `0x4F5B80` | END / GAME |
| 投了 | `0x4F5B00` | GIVE / UP |
| 中断 | `0x4F5A80` | PA / USE |
| 待った | `0x4F5A00` | UN / DO |
| 初手 | `0x4F5980` | SET / UP |

- Format: 4bpp **chunky** (low nibble = left pixel), four 0x20 tiles per block in the
  order TL, TR, BL, BR — but the copy into OBJ VRAM is **skewed four bytes**: the cell
  that reaches the screen is `ROM[base-4, base+0x7C)` read as 32 four-byte rows.
  Single-pixel probes (`mgba_sweep.py --step 4 --set 0x0F` at f13800) pin it:
  `0x4F5AFC -> (93,26)`, each `+4` one row down, `0x4F5B18 -> (93,33)`,
  `0x4F5B1C -> (101,26)` (TR), `0x4F5B3C -> (93,34)` (BL), and the next block's
  `0x4F5B7C -> (63,26)`. So cell screen origins are x = 33, 63, 93, 132, 162, 192;
  y = 26 (pass 13 read the first byte as (x,27): it painted one row low and the last
  row of every tile landed in a tile no OBJ displays — "SET UP" rendered as "SFT UP").
- Canvas: index 0 is transparent (the strip's plate is BG furniture at `0x4F5940`),
  7 is the JP plate/label colour, 1-6 the dithered kanji strokes.
  `tools/p13_tabpaint.py` writes the whole block: transparent canvas + solid caps in 7.
  The JP plate colour equals the BG plate colour, so dropping the OBJ plate pixels is
  invisible (JP-vs-English frame diff is confined to the six cells).
- Lettering: `gfx5x7.FONT3` — 3 px caps at pitch 4 (16 px fits 4 letters); N U V E S
  are hand-drawn in `HAND3` because column-dropping the 5x7 set mangles them
  (`_narrow` turned N into W and E into F). Two lines at cell rows 2 and 9.
- Shipped as `patches/gfx_tabs.tsv` (609 bytes, 87 runs), last stage of `build.py`
  with the usual drift assert; verified on the frame-13800 freeplay shot.

## SELECT-bar word, Sai bubble and the 対局 column (pass 15, open)
- The blue-bar word and Sai's in-match bubble are **not** fixed label blocks: they are
  assembled at runtime from a **kana glyph atlas** and drawn as OBJ. Row probe
  (`mgba_sweep.py --from 0x4F5D40 --to 0x4F60E0 --step 4 --set 0x00` at f13800 ->
  `work/gfx/bar_probe.txt`) puts パス in a 32x16 box at x104-135, y62-77 — four 8x8 tiles
  per 16x16 glyph, and each glyph's four tiles sit at unrelated ROM offsets:

  | glyph | TL | TR | BL | BR |
  |---|---|---|---|---|
  | パ | `0x4F5EF4` | `0x4F5F10` | `0x4F5F6C` | `0x4F5F8C` |
  | ス | `0x4F5F30` | `0x4F5DD0` | `0x4F5FAC` | `0x4F5E4C` |

  Those tiles land in OBJ VRAM (`0x10000+`: パ's TL at both `0x10488` and `0x106A8`), and
  the duplicates are the bubble's パス — the same glyph art serves both strings. Unlike the
  tab blocks there is **no -4 skew**: each 4-byte window draws the row it sits in.
- Consequence: repainting atlas glyphs cannot work (it would corrupt every other word using
  that kana), and there is no per-word block to find by sweeping. The English fix is the
  text path: find where these runtime strings come from (`パスします`, `1回`, `１回` have zero
  SJIS hits in the ROM, `します` has 87 hits and they are all story dialogue) plus the
  atlas glyph index. That one task covers the bar word *and* the bubble.
- `HG\x05\0` is a **4-byte tag; the data starts immediately after it**. Verified on the tab
  record: `0x4F593C + 4 + 0x340 = 0x4F5C7C`, the next tag, and `0x340` is exactly the strip
  plate (`0x40`) plus the six `0x80` tab blocks. The bytes that read like header fields in
  an earlier note (`04 CD`, the trailing `CD CD`, the "u8 pair = tile w/h") are plate
  pixels. No length field: a record ends where the next tag starts (~0xD0-0x500 apart
  across `0x4EE7D4-0x4FFAE4`). The glyph atlas is the record at `0x4F5C7C`; how a runtime
  string picks its glyph tiles is still uncracked, and that is the task.
- Top-right 対局 column (x196-235, y4-31): not the tab family, not pass 4's `0x4F0934`, and
  nothing in `0x4EE000-0x4F5900` or `0x4F6100-0x4F7B00` maps there. `tools/p14_layermap.py`
  (cold-boot, one BG enabled, 8 px cell -> VRAM tile -> ROM grep) returns only map-region
  coincidences, and `tools/p13_oam.py --box 190:0:52:40` matches no OBJ in the box. The
  `0x4E1800-0x4E1C80` sweep (`work/gfx/taiku2.txt`) answers only at `0x4E1980-0x4E1AA0`,
  which the crop shows is the **sword cursor** (x40-55, y2-34, tile rows advancing 5 px per
  8 px tile = a rotated/scaled BG0 plane). The label's own art is still unfound; the
  rotated-plane sweep below `0x4DE000` was abandoned at ~120 s/window under emulator
  contention.
  A fine sweep confirms the range is dead at this frame: `--from 0x4EE000 --to 0x4F5900
  --step 0x20` (608 windows, ~4-8 s each under contention, cut off at 1500 s) changed **no
  window** - that 30 KB is unloaded at f13800, so do not re-sweep it.

## Name-entry prompt (pass 16, open)
- 「名前を入力し、決定ボタンを押して」 (about x43-230, y42-56) is still Japanese in the
  shipped build: the base-JP and English shots of `tools/routes/main.txt` at f5790 are
  byte-identical, so no stage of our patch touches it. `p14_layermap.py --band 44,44,180,12`
  matches nothing on BG0/BG3 and only 9-10 bit coincidences on BG1/BG2, and no OAM entry
  covers the band - but the same probe fails to match the *kana grid* below it, which is
  certainly tiles, so the layer-map method (or the band) is wrong for this screen and the
  "composited, not paintable" conclusion is **unconfirmed**. Re-map the name-entry layers
  before planning a repaint. Found by `tools/qa_shots.py`, the drawn-text battery.

## Main-menu row and archive panel chrome (pass 25, 2026-11-23): closed - already English
Both items on the "unswept chrome" list resolve to nothing to paint. Evidence, per row.

**Title/menu row (`start`, `option`).** The JP base draws it in Latin letters: the base-ROM
shot of `tools/routes/modes.txt` at f4400, cropped `0,100,240,60` with the `p25_grid.py`
overlay, reads `★ start` at x88-128 y148-162 and `option` at x163-200 y148-162. No stage of
our patch touches it (nothing to touch), and `hikago.xml` has no slot there - upstream left
it alone too. The logo above it is keep-Japanese (ruling #8).

**Mode / location banner row.** The seven mode labels (freeplay, story, multiplayer, archive,
exit, tsumego, home) plus the sixteen location plates live in the `hikago.xml` slots
`0x7E8948-0x7EEDE8`, 8x4 tiles, palette bank 4. `tools/p25_locsheet.py OUT.png JP EN` renders
all 23 straight out of both ROMs, one per row, JP left / EN right
(`work/gfx/p25/loc_labels.png`): every one is English in the build - the v0.3 BPS carries the
art. Live check: `p6_sentinel.py "build/…" --route tools/routes/p16_crt.txt --shot 7000
--from 0x7E8948 --to 0x7EE188 --step 0x400` = "23 windows, 3 boots, **0 on screen**", i.e.
the room hub does not display them; they are story/mode intro plates. So the row is English
art but the hub frame is not where it shows - do not spend a route hunting it there.

**Room hub (the game's real "main menu").** Its labels are the glove's bubble words, which
are Shift-JIS text rows (`text/script.tsv`: `ランク` row 100, `通信対局` 109/3513, etc.), not
tile art. The computer monitor's desktop (books/files on shelves) carries pseudo-labels:
zoom `28,24,40,52` x10 of a hub frame and the "labels" under the icons are 3-4 px dashes -
decorative marks, not glyphs, and the JP base and the build are pixel-identical there.
Nothing in the hub is paintable chrome.

**Archive / record panel** (`tools/routes/archive.txt`, panel stable at f8400): the JP-vs-EN
frame diff is 5417 px in exactly five bands - `y8-23 x90-150` (title 対局記録 -> RECORDS),
`y37-52`, `y56-71`, `y75-90` (the three stat rows, text-table strings) and `y119-134`
(個別データ/棋譜/終了 -> DETAILS/GAMES/END). The art bands are the pass-6 rows in
`patches/gfx_labels.tsv`; the stat rows are translated text. The panel is done, contrary to
the "no cold route for the archive panel" note - `archive.txt` reaches it in one cold boot.
- New dead end on the *deeper* tabs (ランク/ギャラリー/イベント/ちびキャラ):
  `tools/routes/p25_arc_btn.txt` walks the glove onto 個別データ (it moves, unlike pass 16's
  taps) and A does nothing - the button is drawn dimmed because the record list is empty.
  The gallery is gated behind played games, so those tabs stay unreachable cold. Their names
  are text-table strings (`text/untranslated.tsv` rows 94, 97-98-99 -> Rank/Gallery/Events/
  Chibi), so they are text, not tile art; no label block exists to sweep.

**Warp tooling (fixes a stale claim).** `save_states/*.ss0` DO load:
`tools/p25_state.py ROM STATE --route ROUTE --shot F,.. [--save S.ss0]` warps and then drives
keys (`Session(rom, plan_of(route), state)`), and `--save` writes a fresh `.ss0` at the end.
Frames count from the load and the state freezes RAM, not the ROM - a looker, never proof;
confirm any edit cold. The Nov-21 `work/qa/nav/*.mstate` files are MSS v1 and still reject.

`tools/p25_grid.py SHOT OUT --crop x,y,w,h --zoom N` overlays a 16 px grid with coordinates -
use it instead of guessing crop boxes when reading label boxes off a shot.

## Match-setup labels enlarged + OBJ position patching (pass 26, 2026-11-23)

The pass-24 labels read as thin 5x7 capitals in the JP ink colour: too light next to the
JP kanji. The cell's palette bank (OBJ palette 1, `tools/p6_blobs.py` on a palette dump)
says what the kanji actually use: **index 0 transparent** (the metal panel BG shows
through), 1..7 an outline-to-fill ramp with **7 = the kanji body** (white on the menu
bank, yellow on the two centre buttons 対局/開始) and **1 = the darkest entry**
((33,33,33) grey on the menus, orange on the buttons). Repainting body 7 + 1 px edge 1
reproduces the weight of the JP word and matches the `OFF`/`ON` art the ROM already
draws in Latin.

`tools/gfx_matchlabels.py` now:
- clears the JP ink box (rec[4]) and may paint anywhere in the cell - `rec[8]` is the
  English box, default the whole canvas, not the JP ink box;
- picks the largest whole-number scale that fits (3, 2, 1), 1 px letter spacing first,
  centred in the box: `FX`, `5.5`, `START` come out at 2x, the board-size digits at 3x,
  the longer words at 1x;
- stretches the 3 px `FONT3` set 2x taller than wide, because 目半's cell is 16x32:
  `KOMI` is 15x12 instead of 15x6.

**Label position is patchable.** Every used-OBJ placement record carries its on-screen
x,y as two u16s (docs/re/multiplayer.md pass 25; the eight option dots appear with the
same layout in three tables at 0x2C7DD0 / 0x2C8310 / 0x2CA850). `POSITIONS` in the same
tool patches such a pair; the rows land after the 18 label rows of
`patches/gfx_matchlabels.tsv`. Patching the 路盤 record at **0x2C984C** (x,y = 207,0 ->
170,0) moved `BOARD` from the top-right corner to under the size digit, beside the dot
at (148,36): `work/gfx/p25/cur3/3x.png` (route `match_setup.txt`, f11200) against the
pass-24 shot `work/gfx/p25/cur2/3x.png`. Only one copy of that (x,y) pair exists in
0x200000-0x300000 of the post-text image, unlike the dots' three.

Limit (shortcut): painted text must stay inside the run's own canvas - its tile count -
because the run's VRAM window is what that OBJ draws. A word needing more room than its
cell has needs a bigger run (or the record's tile-grid fields, never swept) or a code
patch. Auto-scale plus the full canvas covers every word in this table.

Test: `tests/test_gfx_matchlabels.py` pins the rows against the painter, the body/edge
index pair, that no Japanese ink outside a record's JP box moves, that the size digit really is
scaled up, and that every position row patches the x,y of a cell this table knows and
leaves it on screen.

**OAM decode fixed** (`tools/p13_oam.py`, 2026-11-23). Pass 13 read shape from attr0
bits 12-13 and size from attr1 bits 13-14 and treated attr0 bit15 as an off flag. The
GBA layout (gbadoc `sprites.md`, matching mGBA's `GBAObjAttributes*` accessors) is
attr0 `y:0-7 rot:8 dbl:9 mode:10-11 mosaic:12 256col:13 shape:14-15`, attr1
`x:0-8 rotidx:9-13 yflip:12 xflip:13 size:14-15`; shape `11b` = not drawn, and there is
no separate disable bit - unused entries are parked with `x >= 240` (this game uses
x=256) or `y >= 160`. Re-decoded, the in-match freeplay OAM at f13850 has 41 live
entries: six 16x16 at y26 (x33,63,93,132,162,192, pal 8) - the right-edge in-match HUD
row, whose tiles match no ROM blob, so they are the system font decompressed into VRAM
(see the flagged `i` in docs/status.md: fix the font/table, not a tile search); the
right-column name/stat rows at x193-233 in 8x8 pal 0 prio 3 (y71, 87, 103, 116, 132,
148), which do match ROM at 0x6D094-0x715FC; and five 256-colour blocks (32x16, 64x32,
64x64) at x96-183 y61-129. Nothing paints the vertical 対局 plate (x190-242, y0-40) -
the only OBJ reaching that box is the HUD cell at (192,26), so the plate is BG.

### Match-setup board-size digits (pass 37, 2026-11-24): 十三 / 十九 are shared tiles

対局設定's 盤面選択 value is not one label but a **tens + units pair**, each a 0x200 block cut
from one 4bpp family chained at **0x4E6A74**: `九 | blank | 三 | 十` (0x4E6A74, 0x4E6C74,
0x4E6E74, 0x4E7074). The game DMA's a pair into OBJ VRAM whenever the setting changes, and
`tools/objmap.py` over `--dump vramfull`/`oam`/`palette` at a size frame names the two OBJs (their
printed 32x8 size is the under-report noted above - each draws its full 32x32 block):

| size | tens OBJ at (143,2), VRAM 0x10600 | units OBJ at (175,2), VRAM 0x10400 |
|------|-------------------------------------|------------------------------------|
| 9x9 | blank block 0x4E6C74 | 0x4E6A74 (九) |
| 13x13 | 0x4E7074 (十) | 0x4E6E74 (三) |
| 19x19 | 0x4E7074 (十) | 0x4E6A74 (九) |

Frames: the tail of `tools/routes/match_setup.txt` (RIGHT onto the size dot, A opens the submenu,
DOWN steps it, A confirms; the submenu's words are tile art after all - see the pass-40 section at
the end of this file) at f11200 / f14080 / f15340,
crops in `work/gfx/p37/en2/plate_*.png`.

So 十九 owns no cell of its own: it shares its tens block with 十三 and its units block with 九.
That rules out `9X9` / `13X13` / `19X19` - the 9x9 and 19x19 plates would end in the same art and
`9X9` is not a suffix of `19X19`. The cells carry bare digits the way the Japanese does (九 /
十三 / 十九): 九 -> `9`, the 9x9 tens cell left blank as in JP, 十 -> `1`, 三 -> `3`, reading
`9` / `13` / `19` over `BOARD`. The English boxes hug the shared cell boundary - tens (15,0,29,31),
units (0,0,14,31) - so the pair sits 3 px apart instead of one digit per half-cell.

### Match-setup value plates: the 手番 colour cell (pass 40, 2026-11-24)

The 手番選択 (COLOR) node at (172,80) - reached cold with `tools/routes/match_color.txt`
(prefix of `match_start.txt`, then `right right` from the top node, `A` opens the pad,
`DOWN` steps it, `A` commits) - drives one 64x32 OBJ cell, (192,62), OBJ tile base 0x140.
It DMAs one of two sibling canvases that are byte-parallel records of the same size:

| colour committed | canvas DMA | index row |
|------------------|-----------|-----------|
| 黒番 (default) | 0x4E729C+0x400 | gfx.link.black -> `BLACK` |
| 白番 | 0x4E769C+0x400 | gfx.link.white -> `WHITE` |

`tools/gfx_matchlabels.py --boxes` decodes both JP canvases to the same ink box (2,2,30,62),
so `白番` is a straight mirror of the `黒番` record. Proof frames: f11800 (ring, plate reads
`BLACK`), f12220/f12840 (colour pad open: 黒番 / 白番 / ニギリ), f15060 after `DOWN`+`A`
(plate reads `WHITE`) - `work/gfx/p40/color/{tour,plate2}.png`.

**Retracted the same day:** the pad's contents are **tile art**, not runtime text. The node title
手番選択 and the three entry words are 32x16 / 16x8 OBJ canvases DMA'd from the bank at
0x4EB400-0x4ED000 - offsets, frames and proof in "Match-setup ring pad titles" at the end of this
file. Nothing on this screen is engine-rendered text.

**Komi values other than 5.5 - measured, not painted.** Commit ladders on
`tools/routes/match_commits.txt` (`work/gfx/p40/cmt*`, chained with `work/gfx/p40/chain.py`)
reload the komi plate cells - 16x8 minus at (8,106), 32x8 digit at (24,92), 32x32 目半 at
(56,108) - from other blocks of the 0x4E9A74-0x4EA674 family: blank + 0x4E9B14/0x4E9B34,
0x4E9E14/0x4E9E34, 0x4EA014/0x4EA034/0x4EA054, 0x4EA494 (the painted 五 canvas), with
0x4E9A74/0x4E9A94 lighting the minus cell for the negative values. `work/gfx/p40/canvas.py`
decodes them as 32x16 kanji on a non-uniform stride. Which block belongs to which value is
not pinned (the digit cell is 32x8 while its canvases are 32x16, and a wrong guess paints a
wrong number into a shipped plate), so `gfx.match.komi` stays `open` with only 五 / 目半
painted.

## Link-cable dialog message box (pass 32, 2026-11-24)

`tools/routes/multiplayer.txt` f7970: the "no cable" system message - three lines of kana
inside the dialog plate at (32,40)-(208,104). Art is a run of **chunky 4bpp** tiles at
**0x3C2FD4**; the run's first *tile* is at 0x3C2FF4 - the window at 0x3C2FD4 is the HG
container header, filling it moves 27185 px (the whole frame), which is how it was recognised.
**Corrected (pass 60):** `0x3C43B4` is not a separate container - it sits *inside* the payload of
the next record (header `0x3C4254`, payload `0x3C4264`-`0x3C4724`). From `0x3C09A4` the whole band
is a **chain of HG-04 dialog records**, each paired by a 16-byte table at `0x2CF250` with an
`HG4848` 24x8 BG map - `docs/re/multiplayer.md` §Atlas RE.

**Codec, measured not assumed** (`tools/atlas_codec.py`, pinned by
`tests/test_atlas_codec.py`): one byte = two pixels of one row, **low nibble = the even
(left) screen column**, byte order = row order, **index 0 draws transparent**. Probes: a
`0x0F`-filled window lights even columns only (765 vs 462 mean lum), an
`enc(row0=15, rest=0)` tile lights only y = cell top, and clearing a text tile to zero
reproduces the dialog frame there to within 40/255. `dec`/`enc` round-trip all 154 swept
tiles byte-exactly. A planar read explains 24% of the colour variance at the cell; chunky
explains 99%.

**Mapping the tiles to cells.** `sentinel.py` loses credit wherever a palette renders the
sentinel colour through more than one index - the message box shows the same greys from
several banks, so its map had holes. `tools/tilecells.py` instead fills **one window per
cold boot** with opaque index 15 and lists every 8x8 cell the paint moved: 151 cell refs,
only 2 windows feeding more than one cell, so these tiles are 1:1 with cells. Rows found:
y40/y48 (x64-168, the upper band) and y56,64,72,80,88,96 - six 8 px rows = three 16 px
text lines. The "wide bboxes" from the earlier 0x80-step sweeps were window-size
artifacts, not multi-cell tiles. Map committed as `patches/gfx_link_cells.txt`.

**Colour roles come off the shipped screen, never a table**: `roles()` measures what each
JP index in a tile actually paints at its cell in `docs/re/graphics/link_box_shipped.png`;
ink = the whitest index, outline = the bluest, everything else becomes **index 0**. A
painted plate colour always leaves blotches: the JP kana are anti-aliased, so the tile's
most common index, its corner index, or the index closest to the box grey all turn out to
be a glyph tone (every variant tried is in the `work/gfx/p31/painted*.png` chain).

Copy lives in `tools/gfx_link.py` (`LINES`, box-fit assert), three caps lines at y56/72/88,
centred in the 176 px box. Regenerate:

    python3 tools/gfx_unstage.py "build/Hikaru no Go (English).gba" \
        --tsv patches/gfx_link_dialog.tsv --out work/gfx/p32/pre.gba
    python3 tools/gfx_link.py --rom work/gfx/p32/pre.gba --out work/gfx/p32/painted.gba
    python3 tools/gfx_diff2tsv.py work/gfx/p32/painted.gba patches/gfx_link_dialog.tsv \
        --base work/gfx/p32/pre.gba

(run as written: it reproduces the committed 106-row TSV byte for byte; the unstage step
matters, because `roles()` needs the JP tiles still in place)

`patches/gfx_link_dialog.tsv` (106 rows, 3625 bytes) is build pass 32.
`tests/test_gfx_link.py` undoes the stage against the built ROM, re-paints with the
committed map/lines/shot, and requires the shipped image back, so a stale map or a copy
edit fails the check.

Still open in this atlas (`gfx.linkmsg`): 0x3C2FA4+0x50 and 0x3C4254+0x5AC. The thin
bracket at the box's right edge (x~190-206, y88-104) survives as JP decoration - it is
drawn by tiles outside the swept run.


## Archive title contrast: measured, repaint lever found (pass 34, 2026-11-24)

> Corrected by pass 35: the ink lever below is wrong (bank 0 is remapped on this screen) and
> the shipped rows were planar, not chunky - see §Archive title: the rows were planar.

`gfx.archive.records` (対局記録 -> RECORDS, 0x4FED74 + 0x4FEC74) ships legible but washed.
Pass 33 called that a colour-path wall; both of its supporting readings were probe artifacts.
Everything below is measured - `tools/regscan.py` at f9500, `tools/objmap.py` over
`--dump vramfull/oam/palette` dumps (`work/gfx/p33/f9500_{v,o,p}.bin`), and nibble histograms
of the JP and EN runs.

- The runs are the displayed art. Filling 0x4FED74 flat (index 5, `work/gfx/p33/mk.gba`)
  blanks the left two kanji; the right two (from 0x4FEC74) survive. They reach VRAM verbatim,
  row-major, at 0x10500 / 0x10400.
- **Layer attribution (regscan, one DISPCNT enable bit cleared for one frame):** BG0 off ->
  17,355 px changed, box (0,72)-(239,159): BG0 paints the plate, the lower 88 rows. OBJ off ->
  5,505 px, box (13,8)-(228,134): OBJ paints the labels. BG1/BG2/BG3 -> 0 px (disabled).
  DISPCNT reads 0x1140 through `io.u16[0]`: bit 8 BG0, bit 12 OBJ, plus bit 6 (unused on GBA,
  mGBA keeps it); the bus view adds bit 10 for BG2, which changes nothing. A frame-end snapshot
  is not the state that drew the frame - the enable-bit toggle is the measurement.
- The label objects are `obj#2 box(88,8) 32x16 <- 0x4FED74` and `obj#1 box(120,8) 32x16 <-
  0x4FEC74`, both `4bpp pal0 prio3`: OBJ palette **bank 0**, no blend, no 16bpp, no special
  bank. The colour path is plain. PAL RAM at f9500, OBJ bank 0 (0x200-0x21F), 5-5-5 RGB:
  0 transparent, 1 (139,139,139), 2 (197,197,197), 3 (255,255,255), 4 (139,41,57),
  5 (197,41,65), 6 (255,49,65), 7 (49,139,139), 8 (65,197,197), 9 (98,255,255),
  10 (139,41,57), 11 (255,49,65), 12 (65,106,164), 13 (0,180,238), 14 (98,98,98),
  15 (205,205,205). Dark entries exist: 4, 7, 10, 12, 14.
- Index use (nibble histogram, 256 bytes per run): JP uses {8,9,10,11,12,13,14,15} over index 0
  - the JP RECORDS title is a cyan/red/grey gradient, not one ink. The EN stage uses **only
  index 7** (49,139,139 dark teal) over index 0: 454 zeros and 58 sevens per run. That single
  mid-tone against the BG0 plate is the whole of the "washed" complaint.
- Why pass 33 said "no index paints dark": those probes set *every* tile of the run to one
  value, so the entire 32x16 box became that colour. They measured the plate, not ink contrast,
  and could not separate the two. Nothing about the colour path was ever unknown.
- Index 0 is transparent - the plate shows through it and forms the JP keyline (replacing it
  with 4 or 6 erodes the outline: `work/gfx/p33/hole_p4`, `hole_p6`). The runs are not 8bpp.
- Fix, no RE left: repaint the two runs in JP's index language - stroke ink 14 (98,98,98) or
  12 (65,106,164), keyline 15/3, background 0. Regenerate with `tools/gfx_labels.py` /
  `tools/gfx_labelpaint.py`, rebuild, and confirm with `tools/mgba_run.py --route
  tools/routes/crt_record.txt --frame 9500 --shot 9500`.
  palette/mid-frame reads mGBA will not give.

**Register access is live - the bad maths was mine, not the tool's**
(`tools/mgba_run.py --probe`, `tools/ppu_regs.py`, `tools/bgmap.py`): `core.memory.io.u16`
is indexed by BYTE offset and is the live register file. Calibrated by writing, not by
documentation: writing 0x0000 to offset 0 blacks the frame, 0x0080 forces the display off
(mGBA renders white), writing back what was read reproduces it, and `io[0x130]` (KEYINPUT)
tracks held keys. DISPCNT bits (GBATEK): 0-1 mode, 3 Hblank IRQ, 4 Vblank IRQ, 5 OBJ 1D
mapping, 7 force display off, **8-11 BG0-BG3 enable**, 12 OBJ, 13 text windows, 14 OBJ effects
(mosaic/blend, OBJ window), 15 BG3 effects (modes 5/6: BG2 16bpp). BGCNT (modes 0-4, which is
what this game runs): 0-1 priority, 2-3 char base (0x0000/0x4000/0x8000/0xC000), 4 mosaic,
5 256-colour, 8-9 map base, 12 mosaic, 13 blank, 14-15 screen size.
What was actually wrong in `tools/bgmap.py`: char base from bits 6-7, the 256-colour flag from
bit 7, BG2/BG3 16bpp from DISPCNT bits 10/11, and a 4-bit map-base mask - all fixed, plus the
mode-4/5 BG2 16bpp case. Its layer-enable decode (DISPCNT bits 8-11) was correct from the
start; a mid-session change to bits 0-3 was itself the bug and has been reverted.
`tools/ppu_regs.py` prints the same GBATEK maps.
`tools/regscan.py` (new) measures instead of decoding: write 0 to one display register for one
frame, or clear one DISPCNT enable bit (`DISPCNT!BG0` rows), and report the box of pixels that
change. That attributed the archive panel: BG0 paints the plate (y 72-159), OBJ paints the
labels, BG1/BG2/BG3 paint nothing.

## Archive title: the rows were planar, the ink was the ramp (pass 35, 2026-11-24)

Pass 34's lever (ink 14/12) does not darken the settled panel, and the shipped art was
worse than "washed": at `f13000` (`tools/routes/crt_record.txt`, the panel at rest) it
drew thin dashes. Restoring the JP bytes of the two runs in an otherwise shipped build
changed exactly bbox (90,8)-(151,24) and nothing else (`work/gfx/p34/restore.gba`), which
pinned the site and the extent: the title is 62x16, not 128 px.

- **Encoding**: the runs are chunky (`tools/atlas_codec.py`), so the pass-33 rows - written
  with the planar default - landed scattered. Repaint with `--fmt chunky`:
  `tools/gfx_unstage.py build/… --tsv patches/gfx_labels.tsv --out work/gfx/p35/labels_pre.gba`,
  then `tools/gfx_labels.py label … --off 0x4FED74 --w 32 --h 16 --fmt chunky --stripw 64
  --xoff 0 …` and the same at `--off 0x4FEC74 --xoff 32`; the two rows are then swapped into
  the stage (assert `old` matches, 3 columns per row).
- **Colour at f13000 is not the palette dump.** Fill 4-px column bands with indices 1..15 and
  measure the screen: on this screen OBJ bank 0 acts as a grey ramp - 8 -> lum 41,
  9 -> 74, 10 -> 107, 11 -> 132, 12 -> 148, 13 -> 177, 14 -> 214, 15 -> 255; indices 1-7 all
  land 184-255, index 0 shows the plate (215). JP's kanji are that ramp (histogram 8-15,
  194 of them 15). Ink = **8**; the pass-34 dump (teals/reds at 0x200-0x21F) is a different
  moment's table and misleads.
- **Probe trap**: pack probe art through `block_put`, not by hand. A hand-written row-major
  chunky write skips the 8x8 tile interleave and measures three nonsense lum buckets
  (226/190/159) instead of the ramp; `work/gfx/p35/probe.gba` vs `probe2.gba` are the two
  versions side by side.
- Result: `RECORDS`, font `3x6` at `--scale 2 --sy 2` (54x12 in the 62x16 slot), ink 8,
  background 0 - min lum 41 / 292 dark px in the title crop against JP's 41 / 356.
- `tools/bgmap.py` now prints each band row (cells, flips, palette, ROM block), which is how
  the BG hypothesis was ruled out: BG0 is enabled at f13000 but its cells over the title are
  the wall, and BG2's map is empty.

## Match-setup ring pad titles, pad entries and digit stones (pass 40, 2026-11-24): all tile art

Passes 37 and 39 recorded the ring's node titles and the pad entry words as "runtime text, not
tile art". Wrong: every word on the 対局設定 ring - node title, pad entry, digit stone - is an OBJ
tile canvas, and `DISPCNT` = 0x1140 at these frames (bit 12 OBJ only; no BG plane, no window), so
there is no engine-rendered text anywhere on this screen.

Two things hid it. (1) The pool: the pass-39 `objmap.py` run used `--rom-pool 0x3C0000:0x520000`
and matched **one 8x8 tile at a time**, so the hits scattered across the bank and read as noise.
(2) The DMA unit is a whole cell, not a tile: `tools/objmap.py --runs` prints per-OBJ contiguous
sources ("tile k at src+k*0x20"), and then every title and entry cell resolves to a single run.

Frames: `tools/routes/match_titles.txt` opens each pad then closes it, leaving the pad's title
fading in over the ring (`work/gfx/p41/jpt/`); the FX pad and the 初心者 page come from
`tools/routes/match_setuppad.txt` (`work/gfx/p41/jpt2/`). JP ROM as reference:

    python3 tools/mgba_run.py "rom/Hikaru no Go (Japan).gba" --route tools/routes/match_titles.txt \
        --shot F --probe F --dump vramfull:0:131072=.. --dump oam:0:16384=.. --dump palette:0:1024=..
    python3 tools/objmap.py work/gfx/p41/jpt/f012700_{vram,oam,palette}.bin \
        "rom/Hikaru no Go (Japan).gba" --rom-pool 0:0 --runs --box 75:58:160:36

**Titles**: OBJ pal bank 2, 4 bpp, and these canvases use the bank's **upper half** - nibbles 8-15
(8/9 outline black, 12 mid grey, 14/15 white body; 0 transparent). The value-cell family this repo
already paints uses nibbles 1-7, so a painter writing this bank has to shift its ink. One 32x16
canvas = two kanji.

| pad (JP frame) | title | cells left -> right | ROM canvas, 0x100 unless noted |
|---|---|---|---|
| 盤面選択 board (f012700) | 盤面選択 | (88,71), (120,71) | 0x4EB50C 盤面, 0x4EB40C 選択 |
| 手番選択 colour (f014560) | 手番選択 | (88,71), (120,71) | 0x4EB72C 手番, 0x4EB62C 選択 |
| 手合割設定 handicap (f016420) | 手合割設定 | (79,71), (111,71), (143,71) 16x8 | 0x4EB9D4 手合, 0x4EB8D4 割設, 0x4EB854 定 (half-height, see below) |
| コミ設定 komi (f018720) | コミ設定 | (88,71), (120,71) | 0x4EBE9C コミ, 0x4EBD9C 設定 |
| 自動設定選択 auto (f020980, wraps to a 2nd line) | 自動設定 / 選択 | (87,64), (119,64), (103,80) | 0x4EC4EC 自動, 0x4EC3EC 設定, 0x4EC2EC 選択 |
| 演出表示切替 FX (jpt2/f020600, wraps) | 演出表示 / 切替 | (87,64), (119,64), (103,80) | 0x4EC1C4 演出, 0x4EC0C4 表示, 0x4EBFC4 切替 |
| 対局設定 beginner page (jpt2/f022200) | 対局設定 | (88,71), (120,71) | 0x4F0964 対局, plus one of the two 設定 copies |

The handicap pad's title is 手合割設定, not 置き碁選択 as the older route headers guessed.

**Pad entries**: OBJ pal bank 1 (0 transparent, 7 = body, 1 = highlight) - the same bank the
shipped value plates use, so the existing `gfx_matchlabels` ink convention carries over.

| pad (JP frame) | entries: cell -> canvas |
|---|---|
| board (f012100) | 九 (112,53) 16x16 -> 0x4EC60C+0x80, 十三 (129,71) -> 0x4EC6F4, 十九 (147,89) -> 0x4EC8BC |
| colour (f014100) | 黒番 (112,53) -> 0x4ECA84, 白番 (129,71) -> 0x4ECC4C, ニギリ (147,89) -> 0x4ECE9C, 無 (179,89) 16x16 -> 0x4ECE1C+0x80 |

The prio3 cells that repeat per pad (0x4EC7F4 8x8, 0x4EC814 32x8, also at 0x4ECA3C /
0x4EC9BC / 0x4ECB84 / 0x4ECBA4 / 0x4ECD4C / 0x4ECD6C) are the lattice grid's circles, not words.

Sizes here were re-read with the fixed OBJ decode: attr0 shape bits and attr1 size bits select a
**pair** (GBATEK `sprites.md`), and the old code read them as separate height/width, which logged
every square cell too short - 九 and 無 are 16x16, not 16x8 (KomiMap's fix, pass 43).

**Digit stones** (handicap f015950, komi f018100): each stone is a **16x16** OBJ cell (0x80 canvas,
four 8x8 tiles) contiguous at 0x7F12C8 / 0x7F1360 / 0x7F13F8 / 0x7F1490 / 0x7F1528 / 0x7F15C0 /
0x7F1658 / 0x7F16F0 / 0x7F1820 - records striding 0x98 through a table that runs 0x7EF000-0x7F1900,
the family that also holds the already-painted GAME/START buttons at 0x7EF0A0. "16x8 half-stone" was
`objmap.py` mis-decoding shape 00 / size 01 as 16x8 (fixed in pass 43, see the value-canvas section
below). The digit faces are Latin in JP; the `無` stone is a kanji and the komi pad also has
`-3 / -6 / -7` stones (0x7F1100 / 0x7F1198 / 0x7F1788).

Word -> canvas identity is not inferred from position: decoding each run with the frame's own
palette (`tools/gfx_blocksheet.py ROM OFF LEN --pal FRAME_palette.bin --bank 2`, and `--bank 1`
for the entries) reads out 盤面 / 選択 / 手番 / 割設 / 手合 / コミ / 設定 / 自動 / 演出 / 表示 /
切替 / 対局 / 九 / 十三 / 十九 / 黒番 / 白番 verbatim - contact sheet `work/gfx/p41/canvas_words.png`,
on-screen strips `work/gfx/p41/title_crops.png`.

What the next (painting) slice has to know:
- Each word has several **independent copies**: 選択 at 0x4EB40C / 0x4EB62C / 0x4EC2EC, 設定 at
  0x4EBD9C / 0x4EC3EC, and the handicap title's trailing 定 as a 16x8 top half at 0x4EB854 /
  0x4EBAFC / 0x4EC42C / 0x4F08A4. Repaint every copy or the pads disagree. No tile of any of
  these canvases occurs anywhere else in 0x300000-0x800000 (exhaustive byte compare), so unlike
  `gfx.match.deadtwins` a repaint here cannot bleed into another screen.
- Answered in pass 43: the handicap title's trailing 定 is a plain **16x16** canvas `0x4EB854+0x80`
  (tiles 0x4EB854/74/94/B4 land contiguously in OBJ VRAM 0x11C80-0x11CE0), duplicate copy
  `0x4EBAFC+0x80`. There is no separate lower-half record - the "lower half unpinned" note was the
  same `objmap.py` 16x8 size bug. `gfx.match.hcaptitle`'s two `+0x40` ranges are half-canvases.
- Titles are 2 kanji per 32x16 canvas, bank 2 upper nibbles; entries are 2 kanji per 32x16 canvas
  (a one-glyph 九 / 無 cell is 16x16, not 16x8 - see pass 43), bank 1 lower nibbles. English used:
  BOARD SETUP, COLOUR
  SETUP, HANDICAP SETUP, KOMI SETUP, AUTO SETUP, FX; entries 9 / 13 / 19 and BLACK / WHITE /
  NIGIRI / none.

### Painted: ring pad titles and pad entries (pass 42, 2026-11-24)

21 rows in `tools/gfx_matchlabels.py` RECORDS (`patches/gfx_matchlabels.tsv` is now 43 rows with
the 4 OBJ position rows). Titles use bank-2 ink - body nibble 15, edge 8 - the same upper-half
pair the JP titles use, so the words sit on the grey plate like the originals; pad entries use
bank-1 body 7 / edge 1, exactly like the shipped value plates. `block()` picks the biggest whole
scale that fits each canvas: 十三 / 十九 get x2 (21 px of a 32 px cell), 九 and 無 stay raw 5x7
in their 16x8 cells, EFFECTS is the only word that needs 3 px.

| canvas | JP | English | live-DMA proof on the *built* ROM |
| --- | --- | --- | --- |
| 0x4EB50C / 0x4EB40C | 盤面 / 選択 | `BOARD` / blank | objmap `--runs` at f012900: (88,71) prio3 -> 0x4EB50C |
| 0x4EB72C / 0x4EB62C | 手番 / 選択 | `COLOR` / blank | f014800: (88,71) -> 0x4EB72C |
| 0x4EBE9C / 0x4EBD9C | コミ / 設定 | `KOMI` / blank | f018900: (88,71) -> 0x4EBE9C |
| 0x4EC1C4 / 0x4EC0C4 / 0x4EBFC4 | 演出 / 表示 / 切替 | `EFFECTS` / blank / blank | f020400: (87,64) -> 0x4EC1C4 |
| 0x4EC4EC / 0x4EC3EC / 0x4EC2EC | 自動 / 設定 / 選択 | `AUTO` `SETUP` / blank | en-auto2 f016900: (87,64) -> 0x4EC4EC, (119,64) -> 0x4EC3EC |
| 0x4F0964 / 0x4F0864 | 対局 / 設定 | `GAME` `SETUP` | f022200: (88,71) -> 0x4F0964, (120,71) -> 0x4EC3EC/0x4F0864 |
| 0x4EC60C / 0x4EC6F4 / 0x4EC8BC | 九 / 十三 / 十九 | `9` `13` `19` | en-pads2 f12100: (112,53) **16x16**, (129,71), (147,89) |
| 0x4ECA84 / 0x4ECC4C / 0x4ECE9C / 0x4ECE1C | 黒番 / 白番 / ニギリ / 無 | `BLACK` `WHITE` `NIGIRI` `NONE` | en-pads2 f13960: (112,53), (129,71), (147,89), (179,89) **16x16** |

Because every DMA in this game is verbatim (pass 40), resolving the *new* bytes in the frame is the
whole proof: `objmap.py FRAME_vram FRAME_oam FRAME_palette build/Hikaru\ no\ Go\ (English).gba
--rom-pool 0:0 --runs` lists the patched offsets as each OBJ's contiguous source. Read back out of
the ROM bytes too: `gfx_blocksheet.py BUILDROM OFF LEN --pal FRAME_palette.bin --bank {1,2}` ->
`work/gfx/p42/painted_cmp.png`, every word legible with no leftover kanji ink. On-screen pairs and
the no-regression check (ring value cells, handicap pad, link-cable menu) are
`work/gfx/p42/shots_cmp.png`, built off `sha1 5a5e6ae701e7745598163b2bf1ae8ca338ecc9b8`.

**Correction after that build (pass 43):** the two cells objmap had logged as 16x8 - 九 at 0x4EC60C
and 無 at 0x4ECE1C - are 16x16 canvases, so their rows only cleared the top half and the kanji's lower
strokes stayed on screen under the English. Both rows now span 0x80 (four tiles, ink box 0,0-15,15),
which also lets `9` blow up x2 like its `13` / `19` neighbours and `NONE` sit centred in its 16 px
cell. Proof without a build: `gfx_matchlabels.py JP --scratch` + `gfx_blocksheet.py SCRATCH 0x4EC60C
0x80 --cols 2 --bank 1 --pal FRAME_palette.bin` (and 0x4ECE1C with the f013960 palette) decodes the
stage's own bytes to `9` / `NONE` filling the cells - `work/gfx/p42/halfcanvas_cmp.png`. Engine-side,
`objmap --runs` at `work/gfx/p42/en-pads2/f12100` / `f13960` reports each cell as one contiguous
4-tile run at the painted offset (frames from `sha1 092cd69aacc85bc1074186aeb5b6ca52de255d8e`, which
also carries the rank-up stage; those two canvases there are byte-identical to the stage output).

Two notes for whoever picks up the rest:
- 0x4F08A4+0x40 (the "trailing 定 half" in the bullet above) is the middle of the 0x4F0864 canvas,
  so the beginner pair is covered. The handicap pad's 定 is pinned too (pass 43): one 16x16 canvas
  0x4EB854+0x80 (duplicate 0x4EBAFC+0x80) - the old +0x40 ranges were its halves.
- Still Japanese on this screen: the handicap pad's `gfx.match.hcaptitle` title cells, the beginner
  page's big `gfx.match.begheader` header (0x4F0464+0x1C0 / 0x4F0664+0x1A0, per-tile hits at
  f022200 - not one contiguous run) and that page's body words (目算 / ヒント / 警告 / ノーマル /
  地合表示 / 待った), which are unpinned OBJ cells of the same frame.

### Komi and handicap value canvases (pass 43, 2026-11-24): every offered value pinned

Pass 39's open question - which canvas belongs to which komi / handicap value - is closed, and so is
the "the h1..h8 ladder walks off the ring" blocker: the ring itself cycles a node's value with
`left`/`right`, so no pad walk is needed. Two cold routes on the **JP base ROM** commit every offered
value one press at a time and dump `vramfull`/`oam`/`palette` at a settled frame each:
`tools/routes/match_komimap.txt` (5 f013020, 4 f014280, 3 f015540, 6 f016800, 7 f018060, 無 f019320,
back to 5 f020580, -3 f021840, -6 f023100, -7 f024360; pad open f012600) and
`tools/routes/match_hcapmap.txt` (in cursor order 無 f013440, 9 f014700, 8 f015960, 5 f017220,
6 f018480, 7 f019740, 4 f021000, 3 f022260, 2 f023520; pad open f013020, title f024360).
Shots + per-frame dumps: `work/gfx/p43/{komi,hcap}/`. What the pads offer, measured on screen:
**komi** `無, -3, -6, -7, 3, 4, 5, 6, 7` (cursor starts on 5 = the committed 5.5), **handicap**
`無, 2, 3, 4, 5, 6, 7, 8, 9` (cursor starts on 無, its committed default). No 1-stone handicap, and the
komi pad tops out at 7 - pass 38/39's note said `3..8`.

Geometry, correcting pass 39/40:
- The value cell is **32x32** (`+0x200`, sixteen 8x8 tiles, tile k at `src+k*0x20`), not 32x16 with a
  32x8 digit box. Pass 39's candidates were *tile* addresses inside these records: 0x4E9B14 =
  0x4E9AF4+0x20 (tile 1 of 七), 0x4E9E14 = 0x4E9DF4+0x20 (六), 0x4EA014 = 0x4E9FF4+0x20 (三),
  0x4EA494 = 0x4EA474+0x20 (五).
- `tools/objmap.py` decoded OBJ shape 00 / size 01 as **16x8**; it is 16x16. Fixed. Every 16x8
  half-cell claim in this file (the 定 title, the digit stones, the pad-entry 九 / 無) came from that
  bug - those canvases are 16x16 (`+0x80`) and their JP ink runs to the bottom row.
- The komi "negative" values are not a minus sign: the ring writes **逆** ("reverse komi") before the
  digit, e.g. 逆三目半 at km3 (crop `work/gfx/p43/plates/km3_plate.png`); only the pad's *stones* carry a real
  minus (0x7F1100 / 0x7F1198 / 0x7F1788).

Proof per row: `tools/objmap.py FRAME_vramfull FRAME_oam FRAME_palette ROM --rom-pool
0x4E6000:0x4EB000 --runs` (stones: `--rom-pool 0x7F0000:0x7F2000`) resolves the OBJ cell to one
contiguous run, and `tools/gfx_blocksheet.py ROM OFF LEN --pal FRAME_palette.bin --bank 2` (`--bank 1`
for the stones) reads that run out as the digit it stands for - sheets
`work/gfx/p43/plates/{komiplates,hcapplates,stones}.png`. `tools/gfx_present.py`
(ROM canvas ranges x `*_vramfull.bin` dumps -> the VRAM address each canvas lands at, or `-`) closes
the timing side: each canvas is in VRAM at exactly the frames whose value it is (`0x4EA474` 五 also at
the pad-open and re-commit frames, `0x4E9A74` 逆 only at the three reverse frames, `0x4E9CF4` 目半 at
every numeric-komi frame and never at komi 無).
`tools/vramtilewatch.py` cannot make this check here: it converts its `--sig` chunky->planar and these
canvases are already planar in ROM, so it reports `0 tile hits` (run over the whole komi route).

| pad | value shown on screen | canvas (offset+len) | OBJ box x,y,w,h | tile size | pal bank | how proven (route / frame) |
| --- | --- | --- | --- | --- | --- | --- |
| komi ring | 三目半 | 0x4E9FF4+0x200 | 24,92,32,32 | 16 x 8x8 | OBJ pal2 (body 15, outline 13, halo 12, 0 clear) | match_komimap k3 f015540 |
| komi ring | 四目半 | 0x4EA274+0x200 | 24,92,32,32 | 16 x 8x8 | OBJ pal2 | k4 f014280 |
| komi ring | 五目半 (English already) | 0x4EA474+0x200 | 24,92,32,32 | 16 x 8x8 | OBJ pal2 | k5 f013020, k5b f020580 |
| komi ring | 六目半 | 0x4E9DF4+0x200 | 24,92,32,32 | 16 x 8x8 | OBJ pal2 | k6 f016800 |
| komi ring | 七目半 | 0x4E9AF4+0x200 | 24,92,32,32 | 16 x 8x8 | OBJ pal2 | k7 f018060 |
| komi ring | 逆 (reverse marker) | 0x4E9A74+0x80 | 8,106,16,16 | 4 x 8x8 | OBJ pal2 | km3 f021840, km6 f023100, km7 f024360 |
| komi ring | 目半 (English already) | 0x4E9CF4+0x100 | 56,108,16,32 | 8 x 8x8 | OBJ pal2 | every numeric-komi frame |
| komi ring | コミ (no-komi label) | 0x4EA894+0x100 | 24,91,16,32 | 8 x 8x8 | OBJ pal2 | knone f019320 |
| komi ring | 無 (no komi) | 0x4EA694+0x200 | 40,107,32,32 | 16 x 8x8 | OBJ pal2 | knone f019320 |
| komi pad stone | -7 | 0x7F1788+0x80 | 94,53,16,16 | 4 x 8x8 | OBJ pal1 | k5_open f012600 |
| komi pad stone | -6 | 0x7F1198+0x80 | 111,53,16,16 | 4 x 8x8 | OBJ pal1 | k5_open f012600 |
| komi pad stone | -3 | 0x7F1100+0x80 | 129,53,16,16 | 4 x 8x8 | OBJ pal1 | k5_open f012600 |
| komi pad stone | 3 | 0x7F1360+0x80 | 94,71,16,16 | 4 x 8x8 | OBJ pal1 | k5_open f012600 |
| komi pad stone | 4 | 0x7F13F8+0x80 | 111,71,16,16 | 4 x 8x8 | OBJ pal1 | k5_open f012600 |
| komi pad stone | 5 | 0x7F1490+0x80 | 129,71,16,16 | 4 x 8x8 | OBJ pal1 | k5_open f012600 |
| komi pad stone | 6 | 0x7F1528+0x80 | 94,89,16,16 | 4 x 8x8 | OBJ pal1 | k5_open f012600 |
| komi pad stone | 7 | 0x7F15C0+0x80 | 111,89,16,16 | 4 x 8x8 | OBJ pal1 | k5_open f012600 |
| komi pad stone | 無 | 0x7F1820+0x80 | 129,89,16,16 | 4 x 8x8 | OBJ pal1 | k5_open f012600 (same stone as handicap) |
| handicap ring | 二子置 | 0x4E8204+0x200 | 172,126,32,32 | 16 x 8x8 | OBJ pal2 | match_hcapmap h2 f023520 |
| handicap ring | 三子置 | 0x4E8404+0x200 | 172,126,32,32 | 16 x 8x8 | OBJ pal2 | h3 f022260 |
| handicap ring | 四子置 | 0x4E8604+0x200 | 172,126,32,32 | 16 x 8x8 | OBJ pal2 | h4 f021000 |
| handicap ring | 五子置 (English already) | 0x4E8804+0x200 | 172,126,32,32 | 16 x 8x8 | OBJ pal2 | h5 f017220 |
| handicap ring | 六子置 | 0x4E8A04+0x200 | 172,126,32,32 | 16 x 8x8 | OBJ pal2 | h6 f018480 |
| handicap ring | 七子置 | 0x4E8C04+0x200 | 172,126,32,32 | 16 x 8x8 | OBJ pal2 | h7 f019740 |
| handicap ring | 八子置 | 0x4E8E04+0x200 | 172,126,32,32 | 16 x 8x8 | OBJ pal2 | h8 f015960 (ring text read back off the shot) |
| handicap ring | 九子置 | 0x4E9004+0x200 | 172,126,32,32 | 16 x 8x8 | OBJ pal2 | h9 f014700 (ring text read back off the shot) |
| handicap ring | 無 (no handicap; English already) | 0x4E9234+0x200 | 204,126,32,32 | 16 x 8x8 | OBJ pal2 | hnone f013440, hcap_open f013020 |
| handicap ring | 子 (of N子置) | 0x4E8184+0x80 | 204,142,16,16 | 4 x 8x8 | OBJ pal2 | every numeric-handicap frame |
| handicap ring | 置 (of N子置) | 0x4E8104+0x80 (byte-identical copy 0x4E9534) | 220,142,16,16 | 4 x 8x8 | OBJ pal2 | every numeric-handicap frame |
| handicap pad stone | 2 | 0x7F12C8+0x80 | 94,53,16,16 | 4 x 8x8 | OBJ pal1 | hcap_open f013020 |
| handicap pad stone | 3 | 0x7F1360+0x80 | 111,53,16,16 | 4 x 8x8 | OBJ pal1 | hcap_open f013020 |
| handicap pad stone | 4 | 0x7F13F8+0x80 | 129,53,16,16 | 4 x 8x8 | OBJ pal1 | hcap_open f013020 |
| handicap pad stone | 5 | 0x7F1490+0x80 | 94,71,16,16 | 4 x 8x8 | OBJ pal1 | hcap_open f013020 |
| handicap pad stone | 6 | 0x7F1528+0x80 | 111,71,16,16 | 4 x 8x8 | OBJ pal1 | hcap_open f013020 |
| handicap pad stone | 7 | 0x7F15C0+0x80 | 129,71,16,16 | 4 x 8x8 | OBJ pal1 | hcap_open f013020 |
| handicap pad stone | 8 | 0x7F1658+0x80 | 94,89,16,16 | 4 x 8x8 | OBJ pal1 | hcap_open f013020 |
| handicap pad stone | 9 | 0x7F16F0+0x80 | 111,89,16,16 | 4 x 8x8 | OBJ pal1 | hcap_open f013020 |
| handicap pad stone | 無 | 0x7F1820+0x80 | 129,89,16,16 | 4 x 8x8 | OBJ pal1 | hcap_open f013020 |

Notes for the painting slice:
- The digits 3-9 stones are **shared by both pads** (0x7F1360..0x7F16F0); `2` (0x7F12C8) is handicap
  only, `-3/-6/-7` komi only, `無` (0x7F1820) shared. Faces are Latin except the `無` kanji.
  `[INFERENCE]` the record between -6 and 2, 0x7F1230+0x80, decodes as a black stone ringed in gold =
  the pad cursor stone; no OBJ in any frame I dumped points at it.
- `一` (0x4E8004, 32x16, head of the handicap family) decodes as a single stroke but no pad offers a
  1-stone handicap, so it is never DMA'd on this screen - pinned by stride + decode, not by a frame.
- Still kanji after pass 42, now pinned: the four komi digits 三/四/六/七, 逆, the no-komi pair
  コミ+無, the seven handicap digits 二/三/四/六/七/八/九, 子 and 置, and the `無` stone. Already
  English: 五 + 目半 (`gfx.link.komi55`, `gfx.link.komi`), 五 + 無 (`gfx.link.hcap5`, `gfx.link.none`).
- The komi ring reads one phrase across three cells - 逆 (8,106) + digit (24,92) + 目半 (56,108) - and
  the handicap ring across three more: digit (172,126) + 子 (204,142) + 置 (220,142). Paint them as
  phrases (e.g. `3.5`, `REV 3.5`, `H 9 stones`), not as independent words. 置 also exists as a
  **byte-identical** second canvas at 0x4E9534, used by the no-handicap label row and already inside
  `gfx.link.handicap`'s painted 0x4E9434+0x180 - the JP bytes at 0x4E8104 are a separate write, so the
  English art has to be dropped at both offsets.

**Painted (pass 45, 2026-11-24): every canvas in the table above carries English.**
`tools/gfx_matchlabels.py` grew 17 rows, so `patches/gfx_matchlabels.tsv` is 59 label rows + 1
position row (was 43). Read-backs run against `work/gfx/p45/scratch.gba`, built by pointing
`gfx_matchlabels.py` at the JP ROM with `--scratch work/gfx/p45/scratch.gba`; nothing under
`build/` was touched. Wording is rulings 12-18 of
`docs/decisions.md`; sizes are whatever `block()` picks (biggest whole-number scale that fits).
- komi digits 三 `0x4E9FF4` / 四 `0x4EA274` / 六 `0x4E9DF4` / 七 `0x4E9AF4`, each `+0x200`:
  `3.5` `4.5` `6.5` `7.5` inside the kanji's own ink box (31x26 of the 32x32 cell) - 5x7 caps at
  scale 2 gap 0 = 30x14. Same form as the already-painted 五 -> `5.5` (0x4EA474).
- komi sign 逆 `0x4E9A74+0x80` -> a minus `-` (ink 10x14 in the 11x16 box the kanji left), so the
  ring reads `-3.5` / `-6.5` / `-7.5` across sign + digit + the painted `KOMI` column.
- the no-komi pair: 無 `0x4EA694+0x200` -> `NONE` (5x7 scale 1 = 23x7; scale 2 would be 39 px in a
  32 px cell) and its 16x32 コミ sibling `0x4EA894+0x100` -> `KOMI` in the 3 px set (15x12), so the
  pair reads `KOMI NONE` the way the painted handicap label reads `HANDICAP NONE`.
- handicap digits 二..九 at `0x4E8204 + n*0x200`, eight `+0x200` rows: `2`..`9` at scale 3 = 15x21
  centred in the 32x32 cell. 五 `0x4E8804` already carried a baked Latin `5`; it is repainted in
  the same set so all eight match. 一 `0x4E8004` stayed Japanese - no pad offers a 1-stone handicap,
  so it is never DMA'd (pass 43); pass 48 painted it for family consistency (unverifiable on screen).
- handicap tail 置+子 `0x4E8104+0x100` -> `STONES` as ONE run (置 first = the right-hand cell at
  (220,142), then 子 at (204,142); 30x7 caps in the 32x16 band), so the ring reads `9 STONES`.
- the pads' no-stone tile `0x7F1820+0x80` -> `NONE` (3 px set, 15x12) with the whole 16x16 cleared:
  the kanji sat on a cyan disc that means "no stone", and half a disc would read as damage. The
  stone grids 0x7F1100-0x7F1820 stay out of scope (VRAM state, not ROM art).
- Every span is the *whole* contiguous run from `objmap.py --runs --rom-pool 0:0` (16x16 = 4 tiles =
  `0x80`, 32x32 = `0x200`), never a shorter sub-box: a half-run paints English over kanji strokes.
- Read back with the JP palette of a frame that paints the canvas:
  `tools/gfx_blocksheet.py work/gfx/p45/scratch.gba 0x4E9AF4 0x200 --pal work/gfx/p43/komi/k3_f15540_palette.bin --bank 2`
  (for the no-stone tile: `--bank 1` and `--pal work/gfx/p43/hcap/h2_f23520_palette.bin`). The
  tail run decodes scrambled in a plain 4-tiles-per-band sheet (it is stored right-to-left across
  two cells): the on-screen shot is the check for it.
- Screens: `tools/mgba_run.py work/gfx/p45/scratch.gba --route tools/routes/match_komimap.txt
  --frames 24360 --shot 24360`, likewise with `match_hcapmap.txt --frames 23520 --shot 23520`, and
  the same routes on the JP ROM for contrast; shots in `work/gfx/p45/{en,jp}/`, pairs
  `hcap_val_cmp*.png`, `komi_pad_cmp*.png`, `plate_cmp.png`.
- Shared art (`tools/gfx_present.py` over the pass-43 dumps, `tools/objfind.py --dupes` for copies):
  a komi digit canvas is DMA'd only at its own value's frames, and the negative frames reuse the
  positive digit - 三 at km3_f21840 alongside 逆 at 0x11000 - so one paint serves `3.5` and `-3.5`;
  逆 appears at f21840/f23100/f24360 only; the no-komi pair is also resident at every handicap
  frame (0x11000 / 0x11200), where it reads `NONE` + `KOMI` on the summary row; the tail run is
  resident at every handicap frame; the no-stone tile is in VRAM at every frame (0x14180) but only
  drawn under the cursor, where it now reads `NONE`. `0x4E8104+0x80` has exactly one byte-identical
  copy in the ROM - 0x4E9534, inside the already-painted `HANDICAP` run - so both copies are
  English; 子, the komi digits and the no-stone tile have no copies.
- The sweep's dead-twin range `0x4E7E9C+0x1368` claimed this family; `gfx.match.deadtwins` is now
  `0x4E7E9C+0x168`, because these canvases have no byte copy anywhere in the ROM and painting them
  demonstrably changes the ring, while 一 (0x4E8004) left the claim in pass 48 once a stage painted it.

### Painted (pass 48, 2026-11-24): the handicap pad title 手合割設定 -> `HANDICAP` / `SETUP`

Four rows added to `tools/gfx_matchlabels.py` - the 手合割設 run, both 定 copies, the 一 digit - so
`patches/gfx_matchlabels.tsv` is now 63 label rows + 1 position row (was 59 + 1), every older row
byte-identical. Wording and the blanked 定 are ruling 25 of `docs/decisions.md`.
- 手合割設 `0x4EB8D4+0x200`: one contiguous run over the two 32x16 cells (111,71) then (79,71) - the
  run is stored right-to-left, so the blocks are `(0, 111, 71, 4, 2)` + `(8, 79, 71, 4, 2)`. A 4x2-tile
  cell is 8 tiles, so the second block starts at tile **8**: writing `4` there (the 2x2-cell pattern)
  makes the two blocks share tile indices, `tile_xy` overwrites them silently, and the paint lands
  scrambled with JP ink left in one cell - screenshots, not the sheets, are what caught it
  (`work/gfx/p48/v_bad_blocks_f022260.png` is that state).
  English: `HANDICAP` (49x9 with its edge, canvas x 7-55) over `SETUP` (31x9, x 16-46), rows 0-7 and
  8-15 of the 64x16 canvas.
- 定 `0x4EB854+0x80` (tiles 0x4EB854/74/94/B4 -> OBJ VRAM 0x11C80-0x11CFF, cell (143,71)) blanked
  whole, plus its byte-identical twin `0x4EBAFC+0x80`: `tests/test_gfx_matchlabels.py` asserts the two
  JP spans are twins, and both rows are in the stage - painting one alone leaves a JP 定 on screen.
  The third twin `0x4F2E1C` is untouched: no dumped frame (p43 hcap h1..h9 + p48 ring/hcap dumps) DMA's
  a canvas at (143,71) from there, so nothing drawn there can show.
- 一 `0x4E8004+0x100` -> `1`, head of the digit family (`0x4E8204 + n*0x200`). Never DMA'd - no pad
  offers a 1-stone handicap - so this paint is pinned by stride + decode only and **cannot be checked
  on screen**; the slot is 0x100 because the next 0x100 (`0x4E8104`) is the painted 置+子 `STONES` run,
  so the digit takes the 32x16 glyph half at scale 2 instead of the 15x21/32x32 of its 二..九 siblings.
- Read back (scratch, nothing under `build/`): `python3 -X utf8 tools/gfx_matchlabels.py
  "rom/Hikaru no Go (Japan).gba" --scratch work/gfx/p48/scratch.gba`, then
  `tools/gfx_blocksheet.py work/gfx/p48/scratch.gba OFF LEN --pal work/gfx/p43/hcap/h2_f23520_palette.bin
  --bank 0` for `0x4EB8D4 0x200` (both words whole), `0x4EB854 0x100` (the 定 band all index 0, the
  title tiles after it intact) and `0x4E8004 0x200` (the `1`, with the `STONES` run beside it intact)
  -> `work/gfx/p48/sheet_{title,title_jp,dings,one,two}.png`. The p43 palette dumps are 1023 bytes, so
  `--pal/--bank` renders shifted hues on these canvases (a 4bpp sheet still proves shape and blanking);
  colour is read off the screenshot instead.
- On screen: `tools/mgba_run.py work/gfx/p48/scratch.gba --route tools/routes/match_hcapmap.txt
  --frames 23520 --shot 22260,23520 --dump vramfull=work/gfx/p48/sc_vramfull.bin` and the same route on
  the JP ROM; `sheet.py --compare --crop 70,62,90,32 --zoom 6` -> `work/gfx/p48/cmp_title_fix.png` reads
  `HANDICAP` / `SETUP` against JP 手合割設定 (frames f022260, f023520). Decoding the composited OBJ VRAM
  is the decisive check that the DMA carries the painted bytes: VRAM 0x11D00 == scratch 0x4EB8D4, all 16
  tiles 1:1 by ink count, and the 0x11C80 cell is all index 0.
- The title is also up when the pad is closed (it sits in the ring centre): `--route
  tools/routes/match_ring.txt --frames 16600 --dump vramfull` shows all 16 EN title tiles resident and
  no JP tile of 0x4EB8D4 or of any 定 copy anywhere in OBJ VRAM (frames f015880, f016600).
- Ink is the ring family pair (body nibble 15 / edge 8) that the test enforces for these rows. Measured
  against this frame: 15 -> (90,16,148) dark purple, 8 -> (222,255,247) light cyan, so the English
  letters are dark bodies on a light rim - what the shipped BOARD / COLOR / KOMI / EFFECTS titles
  already do, and the inverse of the JP kanji's light-body/dark-shadow bevel (flagged in ruling 25).

### Beginner setup page labels (pass 46, 2026-11-24): every drawn cell pinned

The 初心者設定 page (ring node `F(118,132)` = BEGINNER, `a`) was the last member of the ring family
with unpinned words: pass 42 listed its header and body labels as "unpinned OBJ cells of the same
frame" and passes 40/43 never covered them. New cold route on the **JP base ROM**,
`tools/routes/beg_page.txt`, lands on the page and holds it open (the page only stays up while the
cursor stays on the node, so the route stops there); the frame settles by f~13000. Frames +
`vramfull`/`oam`/`palette` dumps: `work/gfx/p46/jp/` (f011900, f012100, f012400, f012800, f013100,
f013400). Same OBJ-only screen family as the ring (pass 40): every word here is an OBJ canvas, so
there is nothing left on the page that is not pinnable, and the sweep below finds no canvas I could
not name.

Commands (all on the JP base ROM):

    tools/objmap.py work/gfx/p46/jp/f013400_vram.bin "rom/Hikaru no Go (Japan).gba" \
        --rom-pool 0:0 --runs              # 32 OBJs: 19 label runs + ring cells + cursor
    tools/objfind.py "rom/Hikaru no Go (Japan).gba" CANVASES work/gfx/p4*/ work/gfx/p4*/*/
    tools/objfind.py "rom/Hikaru no Go (Japan).gba" CANVASES --dupes
    tools/gfx_blocksheet.py "rom/Hikaru no Go (Japan).gba" OFF LEN \
        --pal work/gfx/p46/jp/f013400_palette.bin --bank 2      # sheets work/gfx/p46/{cells,words}*.png

`objmap --runs` names the source of each cell at one frame; `objfind.py` (new, pass 46) indexes the
canvases instead of the ROM pool, so the same question over *all* 92 frame dumps already in
`work/gfx/` runs in ~2 s and prints the screen box each canvas paints - that is the shared-users
question, and it is byte-exact (whole-OBJ tile sequence equals the canvas bytes), which is what kills
the 置 0x4E8104 / 0x4E9534 class of miss. `--dupes` prints every byte-identical copy of a canvas and
marks the ones an English stage already writes over.

| jp | canvas (ROM) | OBJ box (x,y + size) | tiles | text-index row |
| -- | -- | -- | -- | -- |
| 初 | `0x4F29EC+0x200` | (0,4) 32x32 | 16 | `gfx.match.begtitle` |
| 心者 | `0x4F28EC+0x100` | (32,4) 32x16 | 8 | `gfx.match.begtitle` |
| 設定 (header) | `0x4F27EC+0x100` | (64,4) 32x16 | 8 | `gfx.match.begtitle` |
| ON | `0x4F26EC+0x100` (+ twin `0x4EAFEC+0x100`) | (32,20) 32x16 | 8 | `gfx.match.begon` (kept-jp) |
| 目算 | `0x4F1E8C+0x100` | (4,42) 32x16 | 8 | `gfx.match.begmizan` |
| OFF (big) | `0x4F1F8C+0x400` | (0,58) 64x32 | 32 | `gfx.match.begoff` (kept-jp) |
| ヒント | `0x4F0C2C+0x400` | (2,94) 32x64 | 32 | `gfx.match.beghint` |
| 無 | `0x4F122C+0x100` | (27,99) 32x16 | 8 | `gfx.match.beghintnone` |
| 警告 | `0x4EF3A4+0x400` | (208,72) 32x64 | 32 | `gfx.match.begwarn` |
| OFF (small) | `0x4EF7A4+0x100` (+ `0x4EAEBC`, `0x4EB2EC`, `0x4F2BEC`, `0x7F0F68`) | (176,100), (70,4), (121,55) 32x16 | 8 | `gfx.match.begwarnoff` (kept-jp) |
| ノ | `0x4EDFD4+0x100` | (160,2) 16x32 | 8 | `gfx.match.begnormal` |
| ーマル | `0x4EDBD4+0x400` | (176,2) 64x32 | 32 | `gfx.match.begnormal` |
| 地合 | `0x4ED17C+0x100` | (160,24) 32x16 | 8 | `gfx.match.begterr` |
| 表示 | `0x4ED07C+0x100` | (192,24) 32x16 | 8 | `gfx.match.begterr` |
| 待 | `0x4EFD7C+0x200` | (142,126) 32x32 | 16 | `gfx.match.begundo` |
| った | `0x4EFC7C+0x100` | (174,142) 32x16 | 8 | `gfx.match.begundo` |
| 有 | `0x4EFBFC+0x80` (+ copy `0x7F18C8+0x80`) | (210,142) 16x16 | 4 | `gfx.match.begundoyes` |
| 対局 (green) | `0x4F0444+0x400` | (34,126) 64x32 | 32 | `gfx.match.begheader` |
| 設定 (green) | `0x4F0344+0x100` | (98,142) 32x16 | 8 | `gfx.match.begheader` |

All pal bank 2, 4bpp chunky, one contiguous DMA block per canvas (`shape/size` pair per GBATEK, as
pass 43: 16x16 cell = `0x80` = 4 tiles). Neighbouring labels share a block, so the paint slice can
write one span per group: header + ON `0x4F26EC+0x440`, 目算 + big OFF `0x4F1E8C+0x500`,
ーマル + ノ `0x4EDBD4+0x500`, 表示 + 地合 `0x4ED07C+0x200`, 警告 + small OFF `0x4EF3A4+0x500`,
った + 待 `0x4EFC7C+0x300`, green 設定 + green 対局 `0x4F0344+0x500`.

Findings worth keeping:

- `gfx.match.begheader` was recorded (pass 42) as two odd ranges, `0x4F0464+0x1C0` and
  `0x4F0664+0x1A0`, "not one contiguous run". They are per-tile hits **inside a single cell run**:
  the green breadcrumb is 設定 `0x4F0344+0x100` (32x16) and 対局 `0x4F0444+0x400` (64x32), i.e. one
  span `0x4F0344+0x500`. Ranges fixed in the text index.
- The breadcrumb is **not** the ring-centre title, and the centre word is not one 4-kanji canvas:
  the strip is the *selected pad* title, made of 32x16 (`0x100`) OBJ canvases - on the ring
  自動 `0x4EC4EC` + 設定 `0x4EC3EC` (byte-identical twin `0x4F0864`), on the beginner page
  対局 `0x4F0964` + 設定 (the `0x4F0864` copy). All four are painted by `gfx.match.padtitles`;
  pass 49 proved it on the verified build (see "Ring centre re-checked" below). The green copy at
  `0x4F0344+0x500` is separate art with the same words, English since pass 47
  (`gfx.match.begheader`). The two agree on wording: `GAME SETUP`.
- 10 of the 19 canvases are beginner-page-only: they show up in exactly the 12 beginner dumps
  (`p41/ap/f022200`, `p41/jpad/f019000`, `p41/jpsp/f019100`+`f019300`, `p41/jpt2/f022200`,
  `p42/en-titles/f022200`, `p46/jp/*`) and nowhere else. `p42/en-titles` is an **English-build**
  frame, so those canvases are proof that none of this art is painted yet.
- The small `OFF` is the page's only genuinely shared word: 5 byte-identical ROM copies
  (`0x4EF7A4`, `0x4EAEBC`, `0x4EB2EC`, `0x4F2BEC`, `0x7F0F68` - the last inside the padstone table at
  `0x7EF000`-`0x7F1900`) and three live boxes: (176,100) the 警告 row and (121,55) beginner-only,
  (70,4) the ring/pad OFF value on **78** frames across `p41/{ap,ding,ent,jfx,jp,jpad,jpsp,jpt,jpt2,
  jring,jt,kp,snap,tp,tp2}` *and* the `p42/en-*` built-ROM shots. Restyling OFF means restyling it on
  every match-setup screen.
- `ON` has a byte-identical twin at `0x4EAFEC`, and `有` has one at `0x7F18C8` inside the padstone
  table. Both twins sit flush against already-painted spans (`0x4EAFEC+0x100` ends where
  `gfx.link.setting`'s `0x4EB0EC+0x100` starts; `0x4EB2EC`, an OFF copy, starts where
  `gfx.link.setup`'s `0x4EB1EC+0x100` ends), so an English canvas there must stay inside its cell.
  objfind matches by bytes, so a frame that DMA'd the copy instead of the original is
  indistinguishable - paint both copies (the 置 rule), and `--dupes` keeps them honest.
- Nothing on the page is left unexplained: two OBJs on the settled frame paint nothing at all
  (obj#2 (208,34) 32x32 and obj#12 (59,99) 16x16 are all-blank tiles with no ROM match). The 無
  tiles reoccur at `0x4EFF7C` - a glyph fragment of the neighbouring 待/った block, decoded
  `work/gfx/p46/q_eff7c.png`, and no OBJ in any dumped frame points at a block there. The apparent
  `OFF` tile reuse at `0x4EAEDC`-`0x4EAF7C` is just sliding windows inside its own copy at
  `0x4EAEBC`, not extra art.
- Text index: 12 new rows `gfx.match.beg{title,on,mizan,off,hint,hintnone,warn,warnoff,normal,terr,
  undo,undoyes}` + the corrected `begheader`; `open` for the 10 kanji labels, `kept-jp` for the three
  Latin ON/OFF families (`tools/textindex.py --check` clean).

### Beginner setup page lettered (pass 47, 2026-11-24): the 10 open rows painted

`tools/gfx_begpage.py` -> `patches/gfx_begpage.tsv` (13 rows), modelled on `tools/gfx_matchlabels.py`:
the painter owns the wording, `--tsv` regenerates the stage from the unstaged JP ROM, `--scratch ROM`
applies it to a copy of the JP ROM for verification without touching `build/`, `--boxes` prints each
JP ink box. Stage added to `build.py`'s list and `tools/audit.py` `GFX_STAGES`; tests
`tests/test_gfx_begpage.py`. Wording and layout reasoning: `docs/decisions.md` 19-24.

Writes (all OBJ pal bank 2, whole canvas cleared, body index 7 + 1 px edge at index 1 - every canvas
here carries the full 0..7 ramp in its JP art, so no palette entry is invented):

| English | write | screen cell | set / scale (body px) |
|---|---|---|---|
| BEGINNER | `0x4F28EC+0x300` | 初 32x32 + 心者 32x16, band y4..19 | 5x7 scale 1 (47x7) |
| SETUP (header) | `0x4F27EC+0x100` | (64,4) 32x16 | 5x7 scale 1 (29x7) |
| COUNT | `0x4F1E8C+0x100` | (4,42) 32x16 | 5x7 scale 1 (29x7) |
| HINT | `0x4F0C2C+0x400` | (2,94) 32x64, rows 5..20 = y99..114 | 5x7 scale 1 (23x7) |
| NONE | `0x4F122C+0x100` | (27,99) 32x16 | 5x7 scale 1 (23x7) |
| WARNING | `0x4EF3A4+0x400` | (208,72) 32x64, rows 28..43 = y100..115 | 3 px set, height 2 (27x12) |
| NORMAL | `0x4EDBD4+0x500` | (160,2) 80x32 (ノ + ーマル) | 5x7 scale 2 (65x14) |
| TERRITORY | `0x4ED07C+0x200` | (160,24) 64x16 (地合 + 表示) | 5x7 scale 1 (53x7) |
| UNDO | `0x4EFC7C+0x300` | (142,126) 32x32 + (174,142) 32x16, band y142..157 | 5x7 scale 2 (43x14) |
| YES (+ twin) | `0x4EFBFC+0x80` + `0x7F18C8+0x80` | (210,142) 16x16 | 3 px set, height 2 (11x12) |
| GAME (green) | `0x4F0444+0x400` | (34,126) 64x32 | 5x7 scale 3 (63x21) |
| SETUP (green) | `0x4F0344+0x100` | (98,142) 32x16 | 5x7 scale 1 (29x7) |

Words run across the JP's own cell seams (BEGINNER over 初+心者, NORMAL over ノ+ーマル, UNDO over
待+った, TERRITORY over 地合+表示), and the two 32x64 stacked-kana columns (ヒント, 警告) now hold the
word horizontally in the row of their value cell, so the pairs read `HINT NONE` / `WARNING OFF`.
Left exactly as drawn: the JP's Latin `ON` (`0x4F26EC`, `0x4EAFEC`), the big `OFF`
(`0x4F1F8C+0x400`) and the five small `OFF` copies. The cyan ring-centre 対局設定
(`0x4EC3EC` / `0x4F0864` / `0x4F0964`) shows Japanese in these pass-47 shots **only because this
scratch carries one stage**; `gfx_matchlabels.tsv` paints it, and pass 49 showed it English in the
built image.

Twins: 有 `0x4EFBFC+0x80` is byte-identical to `0x7F18C8+0x80` inside the padstone table; both rows
carry the same bytes (`objfind.py --dupes` now brackets `0x7f18c8` with `gfx_begpage.tsv` and prints
`none` for all twelve other canvases - no copy was missed). No pass-46 twin was left JP.

Read-back from the scratch (sheets kept in `work/gfx/p47/`; `--cols` = tiles per row of that record,
otherwise `gfx_blocksheet` wraps the word across its 4-tile default):

    python3 tools/gfx_begpage.py "rom/Hikaru no Go (Japan).gba" --scratch work/gfx/p47/scratch.gba
    python3 tools/gfx_blocksheet.py work/gfx/p47/scratch.gba 0x4F28EC 0x300 --cols 8 \
        --pal work/gfx/p47/f013400_palette.bin --bank 2 --out work/gfx/p47/en_hdr.png
    # same per record: 0x4F27EC/0x100 --cols 4, 0x4F1E8C/0x100 --cols 4, 0x4F0C2C/0x400 --cols 4,
    # 0x4F122C/0x100 --cols 4, 0x4EF3A4/0x400 --cols 4, 0x4EDBD4/0x500 --cols 8, 0x4ED07C/0x200 --cols 8,
    # 0x4EFC7C/0x300 --cols 8, 0x4EFBFC/0x80 --cols 2 (and 0x7F18C8/0x80), 0x4F0444/0x400 --cols 8,
    # 0x4F0344/0x100 --cols 4  ->  en_sheet{A,B,C,D}.png montages

On screen (route `tools/routes/beg_page.txt`, settled by f~13000, page held to f13380):

    LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 tools/mgba_run.py work/gfx/p47/scratch.gba \
        --frames 13400 --route tools/routes/beg_page.txt --shot 13000,13400 --shot-out work/gfx/p47 \
        --dump vramfull=work/gfx/p47/f013400_vram.bin --dump oam=work/gfx/p47/f013400_oam.bin \
        --dump palette=work/gfx/p47/f013400_palette.bin
    python3 tools/objmap.py work/gfx/p47/f013400_vram.bin work/gfx/p47/f013400_oam.bin \
        work/gfx/p47/f013400_palette.bin work/gfx/p47/scratch.gba --rom-pool 0:0 --runs

At f013400 every OBJ on the page resolves to its painted run: obj#18/19/20 -> `0x4F27EC`/`0x4F28EC`
(BEGINNER/SETUP), obj#16 -> `0x4F1E8C`, obj#14/13 -> `0x4F0C2C`/`0x4F122C`, obj#6 -> `0x4EF3A4`,
obj#3/4 -> `0x4EDBD4` (+`0x4EDFD4` window), obj#0/1 -> `0x4ED07C`, obj#8/9 -> `0x4EFC7C`,
obj#7 -> `0x4EFBFC 0x7f18c8` (both copies listed), obj#10/11 -> `0x4F0344`/`0x4F0444`; the kept
`ON`/`OFF` OBJs still resolve to their JP runs, obj#22/23 to the padtitles canvas, and obj#2/#12 are
the all-blank OBJs pass 46 already flagged. JP-vs-EN pair: `work/gfx/p47/compare_f013400.png`
(`.agents/skills/translate-retro-game/scripts/sheet.py ... --compare ...`).

### Ring centre re-checked (pass 49, 2026-11-24): no missing 0x200 canvas, one dead JP leftover

The report was that the cyan ring-centre 対局設定 still rendered Japanese on the verified build
`a77cfa31`, even though `gfx.match.padtitles` claims `painted`. Both hypotheses were tested on the
**built** ROM and on a `gfx_matchlabels`-only scratch, each side by side with the JP ROM on the same
route: `tools/routes/match_ring.txt` sampled f12160/f14020/f15880/f17960/f20000/f21400
(dumps `work/gfx/p49/jp_ring/` JP, `en_ring/` built, `sc_ring_f021400_*` scratch) and
`tools/routes/beg_page.txt` f12000/f13400 (`jp_beg/`, `en_beg/`, `sc_beg_f013400_*`).

- **No `0x200` record is missing.** Every centre cell DMA-s a `0x100` canvas. `objmap.py --runs
  --rom-pool 0:0` resolves the ring centre (87,64) to `0x4EC4EC` (自動 -> `AUTO`) and (119,64) to
  `0x4EC3EC`/`0x4F0864` (設定 -> `SETUP`); the beginner-page centre (88,71) to `0x4F0964` (対局 ->
  `GAME`) and (120,71) to the same `SETUP` pair. Reading the three index ranges as one 4-kanji
  word was the mistake - the centre word changes with the selected pad.
- **No live twin is unpainted.** `objfind.py --dupes`: `0x4EC3EC` and `0x4F0864` are each other's
  byte-identical copy (both are shipped rows, so that pair is covered, not a miss); `0x4F0964` has
  no copy anywhere in the ROM (`rom.count(canvas) == 1`, pinned by
  `tests/test_gfx_matchlabels.py::test_ring_centre_cells_are_the_painted_canvas`). The other 設定
  in the ROM is the green breadcrumb `0x4F0344`, painted by pass 47.
- On screen (built image): `work/gfx/p49/en_ring/f021400.png`, centre crop
  `en_ring_centre_f021400.png` - `AUTO SETUP`, no kanji left in the cell, ring / cursor / stone /
  `BLACK` value intact; `en_beg/f013400.png` centre crop `en_beg_centre_f013400.png` - `GAME SETUP`.
  JP-vs-EN frame pairs: `compare_f021400.png` (`jp_ring/f021400.png` vs `en_ring/f021400.png`) and
  `compare_f013400.png` (`jp_beg/f013400.png` vs `en_beg/f013400.png`); JP-vs-EN centre pair
  `centre_pair.png`. The scratch paints the same cells (`sc_ring/scratch_gba_f021400.png`,
  `sc_ring_centre_crop.png`, `sc_beg/scratch_gba_f013400.png`, `sc_beg_centre.png`).
- Painter unchanged; `tools/gfx_matchlabels.py "rom/Hikaru no Go (Japan).gba"
  --scratch work/gfx/p49/scratch.gba` is byte-identical on repeat (sha1
  `a68579e14b1a9362f6aa86871db72775aa1e1398`). New `tools/gfx_stagescan.py` proves the stage stays
  in its lane: **503 stage rows across 12 stages, 0 range collisions**, and all 2965 changed runs /
  17053 bytes of the pass-49 scratch fall inside a declared row. Neighbouring art confirmed by
  block read-back from the scratch: `sc_readback_ring_z2.png` (padtitle band `0x4EB40C+0xA70`) and
  `sc_readback_beg4.png` + `readback_beg4_pair.png` (beginner-page bands, JP pair
  `jp_readback_beg4.png`). Note a containment check must run against the **merged** union of rows:
  the `0x4EB854+0x80` and `0x4EB8D4+0x200` records are adjacent in the ROM, so one changed run
  (`0x4EB8C8+0x12`) legitimately straddles their seam.
- **The 三択 at `0x4F10AC+0x100` is real art and dead.** Pass 46 pinned the offset without
  decoding it; `gfx_blocksheet.py 0x4F10AC 0x100 --cols 4` (tile grid aligned like the value
  neighbour `0x4F122C`) reads 三択 - `work/gfx/p49/jp_4f10ac_z8.png`. `objfind.py 0x4F10AC+0x100`
  finds no OBJ box painting it in the ~200 frame dumps under `work/gfx/` (passes 16-49), and
  `tools/routes/beg_hint.txt` (cursor held on the HINT node, D-pad, L/R, A, B, START, SELECT, L+R,
  snapshots f013660-f017540) never moves the value canvas off `0x4F122C` 無. Registered as
  `gfx.match.beghint3choice`, status **dead**; the centre word 選択 (`gfx.match.begchoice`) is
  confirmed dead again by the same sweep.

## Rules band (lesson header, `gfx.tutorial.rulesband`) - closed negative (2026-12-08, RulesBand)

The story-lesson panel (user shots `build/remaining_jap_1.ss0` / `_2.ss0`) carries a JP header
band ルール over the portrait thumb. Pixel-verified geometry from `_2.ss0`: left ル x189-199
y2-12, bar x202-213 y6-7, right ル x214-227 - an 11 px face, while the dialog font measures 8 px
(rows 129-136) and the name line 7 px. The free-play title タイキョク of the same panel is static
plate art (`0x3AA780-0x3AA84F`, 8bpp, pool geometry), so the lesson band is a different source.

Every encoding probe came back zero:
1. raw 4bpp tile match, 8/16 tiles at (192,0,48,16), all 24 palette assignments, both nibble
   orders (`tools/shot_tilefind.py`; the negative is also in `docs/status.md`).
2. LZ: none - the full-ROM LZ77/LZSS scan of the options-label pass (164k candidates, decoder
   validated, §Options labels) covers the ROM; nothing decompresses to band-shaped tiles.
3. 8bpp 16x16 verbatim: bar-run signature (two v*12 runs at stride 16) produced 18,107 run
   candidates; the full 16x16 mask split test (strict and AA-tolerant) left a best mismatch of
   27/256 at `0x45F74B` - a text-pool coincidence, not art.
4. 4bpp chunky 16x16 (bar-run 5-8 B): 29,170 candidates, zero hits.
5. pool-geometry stride-0x20 window scan (e0 0/0x200, T 50-80, tol 60, whole ROM): zero - the
   band is not a second copy of the free-play pool window.
6. text: no standalone ルール row; the 11 raw cp932 occurrences are all embedded in dialog
   sentences or the book TOC (`0x2D542F`, patched to `2.Rules`; remnant registered
   `text.book.tocleftover`, never observed drawn).

Reachability (precedent: `gfx.linkmsg.friend`): no key route reaches the board-lesson panel.
`tools/routes/hub_book.txt` and the pB book probes never open the hub book (hub shots f3000-f8990);
a 21,000-frame A-march from `user.sav` and `bh2.sav` (dense 1,000-frame shots, auto-scanned for
the band+dialog signature) never leaves the hub / post-classroom state. The lesson is a late-story
beat, same class as the tsumego negative (`docs/re/wb-overflow.md` §Route hunt); the user's PNGs
come from a manual playthrough.

Verdict: the band is supplied at runtime (scene-load composition) or through the undecoded HG
pixel containers (type-01/04/05 - the same gate that blocks the remaining graphics text; HG-04
records are verbatim and the band is not, so it is not an HG-04 record). A redraw needs either the
HG pixel codec decoded or a causal hook on the lesson scene; neither exists, so nothing ships.
Probes and sheets: `work/gfx/rb/` (notes.md, march shots).

### Sweep 2 (2026-12-08, BandSweep): transforms, packing, scaled atlas, mirrored copies - zero again

The four untraced branches of the close above, swept with `tools/maskvec.py` (new, ROM-wide:
palette-invariant mask of the shot box vs every ROM tile decoded 4/8bpp, hypotheses raw /
containment (glyph window inside tile) / nn-sample (tile resampled to the box, floor + round
maps), dihedral-8 target variants - rotating or mirroring the ROM tile against the box is the
same comparison as the rotated box against the tile - and `--start` for byte alignment because
sheets do not all sit at offset 0 mod 32: the dialog font's own sheet is at 0x37F004). The
box is the left ル, (189,2,11,11), ink threshold 130, from `build/remaining_jap_2.ss0`.
Why a new tool instead of `--flip/--rotate` on shot_tilefind: shot_tilefind is a byte-exact
search that first needs a four-class palette assignment, and the lesson panel's dithered plate
breaks that quantization (rb notes). maskvec is palette-invariant and strictly subsumes the
byte-level transform: an exact byte copy of a transformed tile decodes to a dihedral variant of
the same mask, so a mask-level sweep cannot miss what a byte-level one would catch.

| branch | sweep | candidates | best mismatch | verdict |
|---|---|---|---|---|
| 1 transforms | 4bpp 8x8 raw+cont+nn x dihedral x 32 alignments, tol 0 | 262,144 tiles x 32 | 19/121 px (0x0DF8AC) | zero |
| 1 transforms | 4bpp 16x16 cont x dihedral x 32 alignments, tol 0 | 65,536 tiles x 32 | 19/121 px (0x1C5796) | zero |
| 1/4 mirrored copies | 8bpp 16x16 cont x dihedral x 32 alignments, tol 0 | 32,768 tiles x 32 | 19/121 px (0x55A71D) | zero |
| 1/4 mirrored copies | 8bpp 8x8 nn x dihedral x 32 alignments, tol 0 | 131,072 tiles x 32 | 17/121 px (0x1818CD) | zero |
| 2 packing | vramfind verbatim mapping + shot_tilefind control on this panel's dialog font | 2,404 chunks | 0 (verbatim) | closed: chunky 4bpp low-nibble-left, no planar variant, no load transform |
| 3 scaled atlas | nn/cont rows above ARE the scale test (16->11, 8->11, both phases) | - | - | zero; and the two ル raster differently - one atlas tile drawn twice cannot |

Branch 2 (packing) needed no sweep: the vramfind mapping already showed every mapped 32-byte VRAM
chunk byte-identical to its ROM home (no planar re-packing anywhere), and shot_tilefind hits the
lesson panel's own dialog font with the tool's packing, so the packing assumption is verified on
this very panel. Branch 4 (mirrored ROM copies) is the transform sweep: a mirrored or rotated
copy anywhere in the ROM decodes to a dihedral variant of the design and would have hit.
Branch 3 (scaled font atlas): the containment and nn hypotheses are exactly "atlas tile scaled
to 11 px" (window / resample match with AA tolerance), at both sample phases; zero. Independently,
the left and right ル are different rasters of the same design - a single atlas tile drawn twice
under one affine rasterizes identically, so only subpixel-phase splitting could separate them and
the nn maps already cover both phases. The band is hand-set 11 px bitmap art, not engine font.

Nibble order note: the transform rows run at the order every examined sheet family verifies as
(low-nibble-left, vramfind 2404/2404); a hi-first packer has no witness in this ROM, and the
byte-level raw forms at both orders were already covered by the first close's shot_tilefind runs.

Sweep 2 verdict: the negative stands, now permanent against transforms, packing, scaling and
mirrored copies. What would still be needed to ever fix the band: the HG pixel codec decoded
(type-01/04/05 containers) or a causal hook on the unreachable lesson scene - unchanged from the
close above. Probes and sheets: `work/gfx/rb2/` (notes.md, sweep48.txt, sweep_rest.txt).

### Lesson route and the container lead (2026-12-09, LessonRoute): unreachable, but the band's
asset set is named

Route tour: `tools/routes/lesson_panel.txt` (save-resume preamble on `work/qa/tsg/w9p.sav`, A at
the desk monitor starts the classroom intro, 20-tap A-march completes it, then A at every hub
object). Negative with a cause: the story is **intro-locked** - the intro conversation is the
only story trigger, hub objects replay it, and a menu/options sweep plus a 40k-frame map walk
with dense band scans found no other entry (`work/gfx/lesson/lp_sheet.png`, `cr_sheet.png`).
The lesson panel is a late-story beat gated behind progress, same class as the rank banner and
the tsumego screens; the band-signature raw hits at f3000/f5000+ are confirmed false positives.

Independent re-verification of the tile negative with a positive control: `shot_tilefind.py`
makes the dialog font match in the same screenshot (cells 94+ -> `0x06A8AC`-`0x06ABxx`) while
the band boxes (185,0,48,16) and (176,0,48,16) return zero assignments, and `maskvec.py` at
4 and 8 bpp, all palette assignments, both nibble orders, dihedral-8, whole ROM, returns no hit
within tol (best mismatch 1). The 8 px font atlas is ruled out a second time; the band face is
11 px (first close, geometry).

The new lead: the book/lesson event scripting lives at `0x2D51A4-0x2D5800` - TOC
`1. 囲碁とは 2. 基本ルール 3. 基本戦法 4. テスジ` at `0x2D541E+`, entry `4-5. 鶴の巣` at
`0x2D551E`, lesson dialogues mentioning 鶴の巣 at `0x2ECD3E/0x2ECF43/0x2ECF68`. The event record
at `0x2D5150-0x2D5164` holds four graphics pointers into the HG container system:

| pointer target | type | note |
|---|---|---|
| `0x5364BC` | `48 47 06` | metrics-style records {01,0A},{02,0B},{03,0A}, widths 10-11 px = the band face |
| `0x4492CC` | `48 47 02` | undecoded shape, `cd cd` markers |
| `0x48CD94` | `48 47 05` | undecoded row-offset table (0x10..0x70 step 0x10) |
| `0x324890` | `48 47 03` | palette ramp, 32 colors; index 1 = (57,65,74) ~ the band ink (57,57,74) |

The ramp's ink-index match ties the band's palette to this event's asset set: the band is
composed at runtime from these containers, which is the concrete answer to "where the band comes
from" short of decoding the HG pixel codec. Three unblocks, cheapest first: (1) a savestate of
the lesson panel from a playtest (`tools/mgba_warp.py` then proves any staged art on-screen);
(2) the story-unlock flag poked through `mgba_run --poke` so a route can reach the panel;
(3) decoding HG type-02/05/06. Probes and sheets: `work/gfx/lesson/`.

### Container decode attempt (2026-12-09, BandCodec): negative - the band is not stored pixels

`tools/hgcontainer.py` parses all four containers the event record names (framing in its
docstring). Every hypothesis in the brief died on measured structure:

1. **type-02 is not glyph pixel data.** All 256 records of the `0x448CB4-0x44AD14` cluster
   satisfy `size == 16 + 8*A` exactly (133×A=1, 46×2, 45×3, 20×4, 4×5, 2×6, 1×7/8/9, 1×10):
   a 16-byte header (`48 47 02 CD`, u16 A,B,C,D,E, `CD CD`) plus A × 8-byte entries. The
   entries are small-integer geometry - a u32 pair whose second u16 `& 0x3FF` equals B in
   every record checked - with one byte-field decreasing arithmetically and the other
   increasing per entry. No 4bpp, 8bpp or RLE payload exists in any record. The target
   `0x4492CC` is A=1: a single entry `00 20 00 c0 80 e1 00 00` (u32 `C0002000,0000E180`).
   The `cd cd` bytes are a header terminator (2 bytes in type-02/05, 6 in type-06), not
   row/glyph boundaries.
2. **type-06 is metrics only.** Header `48 47 06 00 | u16 0 | u16 cnt | u16 f8 | CD×6`,
   records = cnt × 8 B `{u16 slot, u16 width, u32 z}`; the f8==2 sibling variant
   (`0x53647C`) puts (x,y) in z. Target `0x5364BC`: (0,0),(0,11),(1,10),(2,11),(3,10) -
   widths 10-11 as measured, and nothing else. The 185-container run `0x5355C4-0x538C64`
   is all type-06: a per-string metrics table, no pixels.
3. **type-05 is not a glyph canvas.** Target `0x48CD94`: 8 runs of `(k*0x1000, 0x1000)`;
   the 0x8000 payload is mostly zero with sparse 0xE8-0xFD bytes starting at +0x4BF in
   every run (nz 1274,1234,1265,1208,1241,1258,645,641). Rendered at 4bpp widths
   16-256 and 8bpp widths 32-256 (`hgcontainer.py render`) it is horizontal tick/stripe
   noise - consistent with a dithered *plate* texture, not 11 px glyph faces. No LZ:
   `gbagfx.lz77_blocks` is empty over `0x48CD94-0x495000`. The second type-05 container
   `0x494DE4` (6 runs × 0x80 = 16×16 4bpp tiles) renders as sparse random blobs
   (nz 13,22,39,75,22,6), also not glyphs.
4. **type-03 is the ramp**, hg03 grammar, 32 colors, 80 B. The band ink (57,65,74) is
   index 5 read as **BGR555** (`0x1D09`); index 1 is (16,16,16), so the earlier
   "index 1 = ink" note was a channel-order slip, not a second match.

Closest observed layout: the event record is an opcode-F0 draw command -
`00 00 00 F0` + the four bus pointers + self-pointer `0x2D5154` + `00 00 01 00` +
`00 00 00 20` - and a second reference table at `0x539F6C-0x539F9B` splits the same four
pointers over two scene-asset entries (each ending `01 00 01 00`), i.e. the engine's asset
loader consumes exactly this set. Set = metrics (06) + stroke/scanline geometry (02) +
plate texture (05) + palette (03): with the whole-ROM raw-pixel negative (maskvec, all
palettes/nibble orders/dihedral-8/scaling, best mismatch 1) and the whole-ROM LZ negative
both standing, the ルール band has no stored bitmap in any form - the engine rasterises it
at runtime from the geometry + metrics, so the only remaining levers are the savestate /
story-unlock routes (LessonRoute above) or a causal hook on the F0 loader itself.
Probes and sheets: `work/gfx/bc/`.

## Speaker-name accent: two palette layers, one measured per scene (pass 124, 2026-12-10)

The dialog box paints speaker names from TWO palette layers, not one:

1. **Frame** (the box border stripe): bank 0 of the scene, from the raw tables at
   `0x323D10` / `0x325D80`, entries 3 and 7 (violet `0x71AF`). Repainted yellow
   `0x7FE0` since pass 116 (`patches/gfx_dlgnames.tsv` rows 1-4).
2. **Name glyphs**: a second 16-word dialog bank the renderer copies from one of four
   identical raw tables - `0x067558`, `0x067578`, `0x067598`, `0x0FFD84`. Entry 9 =
   cyan `0x7FEC` name body, entry 8 = teal `0x6308` in-glyph stripe, entry 3 = white
   `0x7FFF` body text. Pass 124 repaints entry 9 -> `0x03FF` and entry 8 -> `0x0210`
   (all four copies); entry 3 stays white.

Attribution is by sentinel poke, not inference: at `tools/routes/match_setup.txt` f8100,
poking dialog-bank entry 9 turned "Ishikawa" lime, entry 3 turned "Welcome." magenta and
entry 8 striped magenta inside the name glyphs (probe pattern in pass 124's entry; the
live 16-word dialog bank reads back byte-identical to the `0x0FFD84` copy).

Per-scene map (measured 2026-12-10):

| scene | name body | name stripe | body text | after pass 124 |
|---|---|---|---|---|
| salon / send-off (routed, `match_setup` f8100) | entry 9 cyan | entry 8 teal | entry 3 white | name yellow after pass 124; reverted to JP cyan 2026-12-13, `tools/screencheck.py` `speaker_cyan` PASSES |
| tutorial classroom (story-locked, user shots `build/sai_blue.ss0`, `build/hikaru_white_3.ss0`) | loads the same `0x0FFD84` copy (state palette byte-identical - `tools/sspal.py` extracts it from the user's savestate) | same | same | embedded cyan name refs in body text turn yellow with the same rows; the SPEAKER name stayed white (entry 3, shared with body) until pass 126 - see the resolution below |

## Pass 126 resolution: the label span is a per-line token in the string, not a palette entry

The residual's "renderer per-span colour index" turned out to live in the conversation
string itself. The renderer parses a leading `Ⅲ<NameⅠ` token off each line into a label
span painted with the scene accent (dialog-bank entry 9, `0x03FF` after pass 124) - but
only while the token stays well-formed. The v0.3 EN pass deleted the spaces around the
`Ⅰ` and `"` punctuation on 115 wrapped classroom lines, fusing label token with body
quote; the parser then fell back to the body entry (3, white) for the name. Fix: re-insert
the space (`ⅢHikaruⅠ "` form, matching the 913 already-wrapped lines), relocate the
over-long strings to free space and repoint the line records - `text/script.tsv` rows
appended 2026-12-10 (pass 126), applied by `tools/text2.py insert` in `build.py`.

Proof chain (no cold route reaches the conversation; state-warp + A-march):

- State `build/hikaru_white_3.ss0` -> `work/qa/states/hw3_y.ss` (sspal extract + the
  pass-124 bank patch), route `tools/routes/classroom_speaker.txt` (A-march), frame 12600
  renders the "To beginners" line (one of the 115). Unpatched build: label white, 0 accent
  px in the name box `(6,108,40,15)`; patched: 205 accent px (cyan under the lesson-panel
  override bank at that frame; the same token renders yellow `0x03FF` in a raw-bank
  context - `hikaru_white.ss0` march f1200, fresh parse of a wrapped line).
- The user's capture-moment white (`--state`, no presses) persists on the patched ROM
  too: the state freezes the *parsed* span buffer, so only a fresh parse (any A-press
  march) picks up the token. State-warp semantics, not a fix failure.
- Gate: `tools/screencheck.py` predicate `classroom_speaker_colored` (state-derived,
  SKIPs without `work/qa/states/hw3_y.ss`): red on the unpatched build, green on the
  patched one. The old cold-route attempt (seeded save `work/qa/tsg/w9p.sav`,
  `lesson_panel.txt`) still reaches nothing - the state path is the only proof route.
