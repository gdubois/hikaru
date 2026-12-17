# tools/

Names are what they do - no pass numbers. Old RE writeups (`docs/re/*.md`,
`docs/status.md`) still cite the pre-rename names; the pre-rename list at the bottom maps them.

**57 `.py` files live in the shared package** (submodule `tools/shared`, extraction pass 2026-11-25): the
CLI tools plus the boot seam (`mgba_env`) and shared libraries (`gfx_canvas`, `plate_core`, `shotpair`,
...); `ls tools/shared/tools/*.py` is the authoritative list. They are called as
`tools/shared/tools/<name>.py`, their logic tests with them in `tools/shared/tools/tests/`. The bullets
below still name every tool by its short name; `tools/shared/README.md` lists what stayed and why.

Nouns these bullets lean on (stage TSV, cell, band, slot, charbase, plate, pin, falsified, ...) are defined
one line each in `docs/re/vocabulary.md`.

## Build / release
- `check_rom.py` - verify `rom.sha1` before anything else (called by `build.py`)
- `build.py` (repo root) - apply the pinned text patch + every graphics stage
- `bps.py` - make/apply/verify BPS patches
- `check.py` - run tests + lint (what `tools/hooks/pre-commit` runs)
- `smoke.py` - boot a ROM in Mesen and smoke it, with `DOTNET_ROOT` set to the vendored `tools/dotnet`
- `clean.py` - strip build junk from a ROM copy
- `skill.py` - prints the translate-retro-game skill path (`$SKILL`)

## Emulator harness (mGBA python bindings; the runners boot through the shared package's `ensure_env()` in `tools/shared/tools/mgba_env.py`, which preloads `tools/mgba-build/mgba-shim.so`)
- `mgba_run.py` - cold boot + key route + shots/dumps/probe; also the `Session` class other tools reuse. `--dump vramfull=` gives the whole 0x20000 VRAM image; `vram` is only 0x18000 and misses the BG screen maps.
  RAM probes: `--poke FRAME:ADDR:VAL` (u32 into EWRAM/IWRAM), `--findram FRAME:VAL`, `--ramdump FRAME:REGION=out.bin`; `--sav FILE` loads SRAM before and writes it after the run (unconditionally - never point it at a real save).
- `mgba_snap.py` - dump wram/iwram/vram/oam/palette + shot at many frames in one run
- `mgba_warp.py` - shoot frames from a savestate (not a proof: confirm edits with a cold route)
- the savestate bridge is in the submodule (pass 78 deleted this repo's `mgba_state.py`, `ss_disp.py`, `ss_obj.py`):
  - `tools/shared/tools/ss_warp.py` - boot the ROM, load a state (raw or a mGBA >= 0.11 GUI quick save, unwrapped through `ss_png2raw.state_of`), run frames; the runner the three below share
  - `tools/shared/tools/ss_save.py ROM --route --shot --out` - run a route and snapshot it
  - `tools/shared/tools/ss_obj.py ROM STATE [--frame] [--box] [--rom-pool]` - print this repo's `objmap.py --runs` for that frame: the ROM run behind each OBJ on a screen no key route reaches
  - `tools/shared/tools/ss_disp.py ROM STATE [--frame]` - DISPCNT / BG control+scroll / WIN registers from a warped state: which BG layer draws where, to decode map cells out of a `vramfull` dump
- `mgba_sav.py` - patch a raw SRAM save (`--set ADDR:VAL [-w 1|2|4] --out`) so a cold run starts from chosen stats; it knows this ROM's layout (`ABBACKUP` header, the `0x0104` checksum table, the block map) and recomputes the table after every write, so a patched block survives the loader. Gated by `tests/test_mgba_sav.py`
- `pcbreak.py` - run a route, then single-step until the CPU reaches `--pc`; dumps registers, recent caller PCs and a hexdump of every RAM-pointer register (mGBA's python API has no PC breakpoint)
- `mgba_sweep.py` - zero ROM windows, one cold boot each, print what changed on screen (bbox)
- `sentinel.py` - paint nibble sentinels into many ROM windows per boot; names the exact screen box each window paints
- `tilecells.py` - one window filled per boot: every 8x8 screen cell that tile feeds (sentinel drops cells whose colour is shared by several palette indices)
- `mesen_qa.py` - Mesen renderer/probe (VRAM/palette reads that mGBA's mid-frame PPU state can't give)
- `routes/*.txt` - key scripts that reach each screen; frame numbers in the comments
- `ramgrab.py` - RAM (wram/iwram) dumps plus shots at several frames of one cold run
- `routetl.py` - a route file as a frame timeline (`f<frame> <keys>`), with `--tail`

## Reading screen state while authoring a route
- `dotfind.py` - the yellow ring cursor on a setup screen: shot -> ball centres; anchor the cursor after every nav key, never assume it
- `boardcells.py` - match shot -> board grid, cyan cursor cell and stone cells (a speech bubble over the board makes it report a partial grid - read the crop)

## Finding where art lives
- `hunt.py` - bisect ROM windows by mutation to find what paints a screen box
- `atlasmap.py` - wrapper for the package's boot-probe tile map (mGBA seam since pass 73); defaults BUILD rom + `work/route_opt.txt`
- `atlasgrid.py` - exact 8x8 cell origin per atlas tile from an atlasmap TSV
- `sweep2tsv.py` - mgba_sweep log -> atlasmap TSV
- `vramfind.py` - do a screen's VRAM tile blocks exist verbatim in ROM?
- `vramtiles.py` - every OBJ-VRAM tile -> every ROM offset matching it
- `gfx_present.py` - ROM canvas ranges x frame VRAM dumps -> which canvases are live in which frame, and the VRAM address they land at. Stands in for `vramtilewatch.py --sig`, which chunky->planar-converts its signature and so misses art that is already planar in ROM.
- `bgrom.py` / `bgcells.py` / `bgmap.py` - screen -> VRAM -> ROM through the real BG map + PPU regs (GBATEK bit maps, cross-checked by `regscan.py` enable-bit toggles)
- `ppu_regs.py` - DISPCNT/BGCNT/scroll/mosaic snapshot at a route frame, GBATEK bit maps. End-of-frame values, and the `io.u16` and bus-address views can disagree by a bit, so a snapshot cannot attribute art - use `regscan.py`.
- `regscan.py` - kill one display register for one frame, or clear one DISPCNT enable bit (`DISPCNT!BG0` rows): the box of pixels that moves says which layer owns that art (f9500: BG0 = archive plate, OBJ = its labels, BG1-3 nothing).
- `objmap.py` - decode the OBJ layer of a dumped frame (boxes, VRAM windows, ROM offsets).
  `--runs` prints each OBJ's **contiguous** ROM source ("tile k at src+k*block") instead of
  per-tile hits - the DMA unit is a whole cell, so per-tile matching scatters the answer and
  whole-cell matching names it (see docs/re/graphics.md, ring pad titles). Use `--rom-pool 0:0`
  (whole ROM): the label banks live outside the usual 0x3C0000-0x520000 pool.
- `objfind.py` - ROM canvas ranges x many frame dumps -> which frames paint each canvas and where on
  screen (objmap answers one frame; objfind sweeps 92 dumps in ~2 s). `--dupes` in place of frame dirs
  prints every byte-identical copy of each canvas in the ROM, flagged when a stage already paints over
  it (the 置 0x4E8104 / 0x4E9534 class of miss).
- `vramtilewatch.py` - run a route and report the frames where a ROM block's tiles land in VRAM (default `--sig 0x4FFF04:0x800`, the rank-up banner); the way to find when a scene's art is even loaded. `--sav FILE` boots with patched SRAM (pair it with `mgba_sav.py`)
- `blockmap.py` / `blockcopy.py` - VRAM chunk -> ROM block; copy blocks in a scratch ROM
- `bmfind.py` - find an uncompressed bitmap of a screenshot box in ROM
- `tilefind.py` - byte-search tile patterns in ROM/LZ blocks
- `codecfind.py` / `vramcodec.py` - which tile codec a block uses / which ROM form reaches VRAM
- `hg03.py`, `hg03_sheet.py`, `hg03_dma.py`, `hg03_trace.py`, `hg04.py`, `hg04_sheet.py`, `blobs.py` - the `HG` container family: list, render, DMA-trace, palette banks
- `gbagfx.py` - LZ scan, tile info, byte search, BG/tile rendering (gba/snes/chunky/1bpp)
- `tiles_png.py` / `rgb555.py` - any byte range as a tile grid / 16bpp sheet
- `gfx_blocksheet.py` - ROM byte range as readable label-canvas rows (a band every 0x100 so a word
  never wraps); `--pal FRAME_palette.bin --bank N` colours 4 bpp banks with the frame's real
  palette, which is how a canvas run gets read out as a word
- `cellmap.py` - cell -> tile report for the room scene from a match/sweep table
- `ramdiff.py` / `ramhunt.py` / `ramtiles.py` - RAM dumps: composed-string buffers, byte search, ROM blocks in RAM
- `vram_trace.py` / `vram_watch.py` - who writes a VRAM window (single-step / logged)
- `layers.py` - one frozen frame re-rendered with each layer group disabled
- `poke.py` - one-frame runtime pokes (display register variants)
- `grid.py` - coordinate grid on a shot so label boxes can be read off
- `box.py` - JP/EN frame diff, ASCII pixel map of a box
- `band.py` - name-entry marquee cells at a frame, cropped strip
- `bannerfind.py` - which route loads the rank-up banner asset
- `glyphhunt.py` - connected-component boxes of drawn text in a screen region (px extent + tile range)

## Drawing English text
- `gfx_font.py` - the 5x7 (and 3x6) capital bitmaps every lettering tool uses
- `gfx_glyphs.py` - the painter family's glyph core (behind gfx_barwords/gfx_bubbles/gfx_matchlabels): font-table lookup, ink-index derivation, planar/chunky 4bpp codec + nibble order, cell/pitch arithmetic
- `atlas_codec.py` - the chunky 4bpp codec for message-box atlases (low nibble = left pixel), pinned against the emulator by tests/test_atlas_codec.py
- `gfx_atlas_text.py` - typeset a scripted message box: tile map + cap font, colour roles read off the shipped shot, everything else index 0 (transparent)
- `hgmap.py` - the link-dialog record table at 0x2CF250: list the 13 HG-01 map + HG-04 record pairs (`--list`) or render each dialog's text block (`--all [--crop]`)
- `gfx_link.py` - pass 32 copy: the link-cable dialog (`patches/gfx_link_cells.txt` + `patches/gfx_link_dialog.tsv`)
- `gfx_inklines.py` - drawn-text line metrics from a dialog shot (ink rows, x-extent, width, centre): blue mask for JP kana, `--en` for painted caps
- `applypoke.py` - apply "<off> <oldhex> <newhex>" scratch pokes to a ROM copy, asserting the old bytes match (never ship a poked ROM)
- `gfx_diff2tsv.py` - painted ROM -> gfx stage TSV (contiguous runs, old bytes from the ROM the stage applies to)
- `gfx_labels.py` - redraw tile-drawn menu labels (label codec, atlas cells, preview)
- `gfx_labelbands.py` - typeset one label over a tile-atlased region (atlas cells); refuses `--tile` origins outside `--box` (pass 72 guard)
- `gfx_labelpaint.py` - place lettering at pixel positions on BG-tile surfaces (`labelpaint_tiles.txt` = its sweep log)
- `gfx_matchlabels.py` - match-setup labels: OBJ cells, white body + JP-colour outline
- `gfx_begpage.py` - the 初心者設定 (beginner setup) page's OBJ canvases (`patches/gfx_begpage.tsv`); `--scratch ROM` paints a copy of the JP ROM without touching `build/`, `--boxes` prints each label's Japanese ink box
- `gfx_bubbles.py` - Sai's speech bubbles in the tutorial match
- `gfx_barwords.py` - the match top bar's word canvas
- `gfx_marquee.py` - the name-entry marquee band
- `gfx_tabs.py` - SELECT-bar tab caps; `gfx_tabsheet.py` renders the JP source blocks
- `gfx_rankup.py` - the rank-up banner (`patches/gfx_rankup.tsv`); `--dump PNG` reads a ROM's shipped banner bytes back as a grey ramp
- `gfx_rankdown.py` - the rank-DOWN bubble twin of the banner above (`patches/gfx_rankdown.tsv`); same `--dump PNG` read-back
- `gfx_panel.py` - the free-play in-match side panel's label rows (`patches/gfx_panel.tsv`); the pool is raw 8bpp (one byte per screen pixel), packed as one 4x8 strip per `0x20` entry in diagonal column-pair order, so there is no codec to reverse - `--dump ROM.png` renders every screen pixel the pool region feeds as a grey ramp (x0,y0 = the region's first byte), `--apply ROM` prints what is painted there now, `--scratch ROM` writes the English label rows into a copy; A/B it cold with `patchdiff.py --patch name=@patches/gfx_panel.tsv --shot FRAME` (patchdiff now takes a stage TSV, and its default shot frame is the longest press line, not the route total - pass `--shot`)
- `gfx_locsheet.py` - the 23 mode/location banner labels straight out of a ROM
- `gfx_strippng.py` - strip PNG for bubble/bar canvases (shared package
  `tools/shared/tools/gfx_strippng.py`; the shim here supplies the painter search path and default)
- `gfx_unstage.py` - rebuild a stage's "unstaged" base ROM (undo one patch) (shared package; shim here)
- `stages.py` - the gfx stage registry: which stage TSVs apply, in which order (rows of stage path + provenance + order constraint); the one reader interface for `build.py`, `gfx_stagescan.py` and the stage gates - no source-text parsing
  - `gfx_stagescan.py` - `overlaps`: no two stage TSV rows claim the same ROM bytes; `diff BASE SCRATCH`: every byte the scratch changes falls inside the merged union of declared spans. Gated by `tests/test_gfx_stagescan.py`
- `gfx_preview.py` - preview a repaint as an image before any byte moves: shared `gfx_canvas`
  as a CLI (`--text/--x/--y/--scale`, `--rule y,x0,x1`, `--line x0,y0,x1,y1`) printing stamped
  extent and ink and writing a PNG; geometry (width, centring, endpoints) is checked here, not
  discovered in a ROM shot after the build
- `gfxpatch.py` - apply `offset old_hex new_hex` TSV stages, with selftest
- `upstream_gfx.py` - diff our graphics stages against upstream's redrawn `docs/re/hikago/graphics/*.bmp`

## Probes and gates added in passes 80-119
- `inkcheck.py` - diff the shipped pixels against the rendered intent, per pixel
- `gfx_cellmap.py` - map screen cells to ROM tile offsets through one marker shot
- `tsvverify.py` - byte-exact check of a gfx stage TSV against the base JP and a patched ROM
  (shared package `tools/shared/tools/tsvverify.py`; the shim here pins this repo's base)
- `sspal.py` - read an mGBA `.ss0` savestate without an emulator: palette banks + the embedded
  shot (shared package `tools/shared/tools/sspal.py`; shim here)
- `shot_tilefind.py` - match a screenshot region's BG tiles against the raw ROM
- `maskvec.py` - ROM-wide palette-invariant mask sweep of a shot glyph box
- `gfx_tilecell.py` - causal probe: paint tile(s) with a constant in a scratch ROM, shoot, diff vs baseline
- `gfx_mapwriter.py` - pass 106: find the code that writes the options-screen BG1 tilemap cells
- `gfx_options_tilemap.py` - pass 104: locate the options-screen BG tilemap by fill-and-shoot
- `gfx_barprobe.py` - dump which tiles of the options-label record carry the JP underline
- `gfx_underline_probe.py` - is the options underline length patchable by painting the source tiles?
- `gfx_underline_blit.py` - find the options underline blit's call site (pass 102 follow-up)
- `gfx_underline_display.py` - is the options underline bar PPU/tilemap-driven or CPU-stored?
- `gfx_underline_hook.py` - build `patches/gfx_options_underline_hook.tsv`: equal-length options underlines
- `gfx_bandtext.py` - stamp a bold TTF label into the options-screen label bands, and align a bar
- `gfx_gridlines.py` - pass 108: de-stray the options-screen grid lines over the whole BG2 sheet
- `gfx_plategrid.py` - brighten the options plate grid strays out of the sheet
- `gfx_crossretouch.py` - retouch the plus/cross outline baked into the options BG2 plate sheet
- `gfx_rowscan.py` - report stage-TSV rows whose `new` column painted face over a line tile
- `gfx_unchain.py` - fold chained stage rows into one row per offset
- `gfx_freereg.py` - rank the unreferenced free regions of the 8 MB ROM (code-cave survey)

## What changes when you port this to another GBA game

The emulator harness (`mgba_run`, `mgba_snap`, `mgba_warp`, `mgba_sweep`, `sentinel`) and
every ROM-address probe are generic - pass the ROM, the route and the frame. What is
hikago's own: the lettering tools, the `HG` record codec, the fixed family/palette tables.
About 20 lines:

| what | where |
|---|---|
| header bits, tile formats, LZ scan | `gbagfx.py` |
| OBJ attr bits (cell sizes are sweep-measured, see docs/re/multiplayer.md) | `objmap.py` |
| the block container and its codec | `hg03.py`, `hg03_dma.py`, `hg04.py`, `hg03_trace.py` |
| font bitmaps | `gfx_font.py` `FACES` (5x7, 3x6) |
| which stages the build applies | `build.py` STAGES + `patches/gfx_*.tsv` |

Probe tools take the ROM, route, frame and range as arguments. The lettering tools bake in
this game's addresses on purpose (atlas runs, palette families, record ids), so a new game
means new `tools/routes/` files and new lettering tables - not new probe tools.

Measure both halves of that claim instead of trusting it: `tools/romkin.py A.gba B.gba`
reports how kin two dumps are (header, text/pointer/`HG` shape, 4 KiB block intersection -
game 2 vs game 1 shares **1 block of ~2000**, see `docs/re/hikaru2.md`), and
`tools/shared/tools/coupling.py` classifies this tree by what actually bakes game-1 facts (**87 of 128**
tools, **41** generic candidates, 84 files juggling `sys.path` - snapshot at the seam ruling; `--tsv`
writes the inventory, committed as `docs/re/seam.tsv`). That split is the
seam of the shared tool package - rulings 29-31 in `docs/decisions.md`, contract and both inventories in the
`tools/shared` submodule (`github.com/gdubois/gba-re-tools`).

## Text engine (already translated upstream; only for fixing text bugs)
- `text2.py`, `tbl.py`, `sjis.py`, `scriptmap.py`, `textindex.py`
- `textrecord.py` - one record grammar for the 5-column text TSVs (row parse/serialize,
  in-place-vs-repoint pointer math, ↓/ⅠⅡⅢ/@TOKEN@ control tokens); the five text tools adapt to it
- `textreview.py` - rule-family scan over the shipped corpus (wb/nameorder/variants/case/sentence/
  punct/stray/token; `--check` gates, `--patterns` dumps W/B templates); `--fit` measures per wb row
  whether a White/Black reword (+4 B/token) fits its `max_len` field and the gap to the next string,
  so the queue knows which rewords are in-place and which need a relocation proof
- `wbfield.py` - where the field-width cap for the overflow W/B rows comes from
- `wbreword.py` - reword the queued W/B stone-shorthand rows to White/Black, rekeying the pointers
- `tbl_validate.py` - decode and check every text pointer entry named by `text/script.tsv`
- `relocate_proof.py` - relocate one script.tsv row's string to free space and prove its pointers
- `drophon.py` - strip honorific suffixes from the English column of the text TSVs
- `retrans_gap.py` - sweep the upstream v0.3 xml for JP strings the shipped corpus never picked up (retranslation gap candidates)
- `retrans_merge.py` - fold retranslation batches into the shipped corpus TSVs
- `gapfold.py` - fold gap rows into a corpus TSV in the row shape text2.py insert honours (live pointer cells scanned from the built ROM; max_len 0 forces the repoint path)

## QA
- `qa_tour.py`, `qa_shots.py` - route tours + shots; a DIFF row also writes `<screen>_pair.png` (package `shotpair`); `smoke.py` does the boot gate
- `screencheck.py` - pixel predicates on routed screens (`--check options_apex,speaker_cyan`); the gate for stable-but-wrong art qa_shots' change-diff cannot see
- `splitstatus.py` - keep `docs/status.md` to the standing state: move the pass log into `docs/passes/` (one file per entry) and check the split is still complete
- `romdiff.py` - what a patch changed, by region
- `audit.py` - whole-build byte audit: every changed byte must be a declared write (record span, pointer slot, free area or gfx run), no text record overlaps another or the free area, no gfx run lands on a text record, all pointers and in-place records decode to their EN. Gated by `tests/test_audit.py`.
- `vision_gate.py` - pin battery screen shots to the bytes they were taken on and merge a per-screen LLM vision verdict; turns "vision-checked" into a checkable gate

Pre-rename names (used in older docs): `p6_gfx`->`gbagfx`, `p6_labels`->`gfx_labels`,
`p6_sheet`->`gfxpatch`, `p6_labels/gfx5x7`->`gfx_font`, `p12_labelpaint`->`gfx_labelpaint`,
`p13_tabpaint`->`gfx_tabs`, `p13_tabsheet`->`gfx_tabsheet`, `p6_sentinel`->`sentinel`,
`p6_zero_sweep`->Mesen sweep (gone; use `mgba_sweep`), `p6_probe`->`mesen_qa`,
`p6_vramfind`->`vramfind`, `p6_blobs`->`blobs`, `p6_bmfind`->`bmfind`, `p6_bgrom`->`bgrom`,
`p6_tiles_png`->`tiles_png`, `p6_atlasmap`->`atlasmap`, `p6_bgmap`->`atlasgrid`,
`p6_labelbands`->`gfx_labelbands`, `p9_codecfind`->`codecfind`, `p9_bannerfind`->`bannerfind`,
`p9_vramcodec`->`vramcodec`, `p8_rankup`->`gfx_rankup`, `p16_io`->`ppu_regs`,
`p16_snap`->`mgba_snap`, `p16_trace`->`vram_trace`, `p16_watch`->`vram_watch`,
`p16_hunt`->`ramhunt`, `p16_ramdiff`->`ramdiff`, `p16_ramtiles`->`ramtiles`,
`p16_16bpp`->`rgb555`, `p16_8bppsheet`->`hg04_sheet`, `p16_hg04`->`hg04`,
`p16_blockmap`->`blockmap`, `p16_blockcopy`->`blockcopy`, `p16_bgcells`->`bgcells`,
`p16_cellmap`->`cellmap`, `p16_objmap`->(broken; see `objmap`), `p16_vramtiles`->`vramtiles`,
`p19_bgmap`->`bgmap`, `p19_objmap`->`objmap`, `p19_layers`->(gone; see `layers`),
`p24_box`->`box`, `p24_hunt`->`hunt`, `p24_layers`->`layers`, `p24_poke`->`poke`,
`p24_snap`->`mgba_snap`, `p20_band`->`band`, `p25_grid`->`grid`, `p25_state`->`mgba_warp`,
`p25_locsheet`->`gfx_locsheet`, `p13_oam`/`p12_tiles`->`objmap`/`labelpaint_tiles.txt`.
Routes: `p16_crt`->`crt_record`, `p16_det`->`record_details_click`, `p25_arc_btn`->`record_details_keys`,
`p16_games`->`record_games`, `p16_games2`->`record_games_click`, `p16_hub`->`room_hub`,
`p16_walk`->`room_walk`, `p25_keys`->`room_keys`; `p25_st_arc`, `main2`, `main3`, `menu2` deleted.

Free-play side-panel probes (pass 52 - mapping only, nothing painted; the facts and the dispute are in the
pass-52 note in `docs/status.md`, more scratch notes in `work/gfx/p52/notes.md`):
`vrambox.py` (per-32-byte VRAM window: does zeroing it move a panel pixel, and which ROM offsets hold
those exact bytes), `panel_win.py` (coarse window sweep, changed-pixel bbox), `panel_cells.py` (tile/map
windows behind the label column), `panel_map.py` (label-cell tile indices + ROM run grep),
`panel_img.py` (ASCII render of the baked canvas from a ROM pool), `panel_bg.py` / `panel_layers.py` /
`panel_win.py` (BG layer sweeps). All take a raw state, so they are **lookers, not proof of a ROM
source** - see the warp gotcha in `docs/skill-gotchas.md`.

The pass-52 dispute was closed cold, not with those: `routes/freeplay_side.txt` (the panel is up
without any key, shot f14000) plus `mgba_sweep.py` zero-window sweeps and `patchdiff.py` (named ROM
patches of any length, cold-booted, prints the changed-pixel bbox and with `--mask` the shape that
identifies which layer a window feeds). Result: `docs/re/freeplay-panel.md`.

Memory probes (pass 53-54): `ramwp.py` is the mGBA watchpoint harness - `--from FRAME --range
BASE:LEN:STEP --type read|write|rw`, plus `--poke FRAME:ADDR:VAL[:W]`, `--poke-each
FROM:ADDR:VAL[:W]` and `--dump FRAME:ADDR:LEN`; every hit prints PC/LR, all GPRs (masked to 24
bits, so `007C2C` means IWRAM `0x03007C2C`) and the disassembled instruction. `rambp.py` is the
breakpoint variant (also `--ramdump FRAME:sram=out.bin`), `ramwatch.py` the per-frame value log.
They mapped the SRAM player record at `0x0280` and proved the rank-up banner object is never
spawned - `docs/re/graphics.md` §Rank-up banner.

Pass 55 adds `vramromscan.py` - index every 32-byte tile of a VRAM dump, walk the whole ROM and
report raw vs chunky->planar matches: the positive control that showed `vramtilewatch.py --sig`
misses art the game stores ready for VRAM, so pass 41/54's 0-hits for the rank-up bubbles were the
detector, not absence (they do render, just never in a reachable flow -
`docs/re/graphics.md` §Rank-up banner, pass 55). `blsites.py` - every `bl` to an address with the
instructions before it, for enumerating call sites. `vramtilewatch.py` now takes
`--poke-each FROM:ADDR:VAL[:W]` (IWRAM/EWRAM, applied every frame from FROM on).

Pass 198 promotes `ewram_step.py` - steps the CPU from a frame boundary until
an EWRAM ring window (tile ring 0x0200E2xx / record ring 0x02005F98+) changes
and prints pc/lr/GPRs plus the signed record index of r4 against `--recbase`;
the settle-writer pin that work/gfx/p193/ewram_step.py started
(`docs/passes/pass-193-settled-collapse-fix-probe.md`). Pure helpers
`changed_windows`/`rec_index` carry tests/test_ewram_step.py.
