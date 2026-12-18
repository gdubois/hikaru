## Pass 211 (2026-12-18) - kifu 黒/白 markers repainted as go-stone icons: decision 42 option (b) lands, stage-only, no code hook

Slice: result-card / kifu-list black-white move markers must read without JP glyphs.
Companion to the Class A record-header slice (pass-210-2026-12-18-class-a-*.md), same day,
different surface; no ROM code change, pure stage repaint.

## Repro (route + vision)

- Route `tools/routes/kifu_saved.txt` (win9_record body + the kifu-save press) on a clean
  scratch (HEAD stages, no in-flight hooks): the purple player band of the kifu preview
  (f35400) and of the saved-record summary (f43500) carries the JP 黒/白 16x16 glyphs at
  screen boxes (30,3) and (30,20). BEFORE shots: `work/gfx/p210/icons_base/`
  (f35400) and `work/gfx/p210/reg_kifu/` (f43500); pair sheet
  `work/gfx/p210/icons_pair_sheet.png` (first palette attempt) and `icons_pair2.png` (final).
- The result card itself (f32000) carries NO such markers - its White/Black rows are engine
  text (already English). The unsaved list (f33000) shows an empty band.

## Mechanism pinned (measurements, not assumptions)

- objmap on f35400 OAM/VRAM dumps (`work/gfx/p210/dump35400_*.bin`): obj#34 box(30,3)
  16x16 tile-window VRAM 0x13300-0x13360 <- ROM 0x0BEE84 (黒 run, 4 8x8 tiles), obj#35
  box(30,20) VRAM 0x12D00-0x12D60 <- ROM 0x0E7F04 (白 run). The per-frame rebuild
  re-uploads both runs verbatim (VRAM bytes == ROM bytes), so a ROM-side repaint shows
  every frame with no engine hook. Pass 167's correction stands: 0x0BEE84/0x0E7F04 are
  tile sources, not OAM addresses; hardware slots #34/#35 are per-frame reassigned.
- Sharing surface measured, not assumed: on f35400 the two runs feed ONLY obj#34/35 (full
  objmap grep over all objects). In-match panel f14000 (`dump14000_*`): its player icons
  consume neither run. Result card f32000: neither run. Unsaved list f33000: neither.
  The old objmap's claim that the black run also fed a left-column icon at (22,121) was a
  stale JP-state artifact - dead lead, do not re-probe.
- Tile layout verified by rendering the old art upright (TL,TR,BL,BR row-major, left pixel
  = low nibble): `work/gfx/p210/marks_decode.png` shows 黒 left, 白 right.

## Fix shape (decision 42 options, numbers)

- (a) widen cell + paint Black/White words: dead - pass-167 measured the narrowest word at
  20 px in a 16 px cell; widening into the dense atlas garbles (pass-167b stripe shot).
- (c) engine hook on the attr writer: dead - pass 167 left the true writer unpinned and
  167b's freeze root cause unresolved; per-frame slot reassignment makes slot-pinned hooks
  a dead end.
- (b) repaint both runs as language-free go-stone icons: WINS. A 14 px disc fits the 16 px
  cell with a 1 px margin; zero text; zero code (stage TSV only, the engine already
  re-uploads the runs). Measured single-consumer sharing surface means the repaint cannot
  leak to other screens.

## The palette trap (dead end, measured)

The marker OBJs do NOT paint from the palette bank objmap's field implies ("pal3"). A
solid-index probe ROM (`work/gfx/p210/probe_idx.gba`, quadrants filled with indices
1/2/3/7/15) read on screen: 1=(188,188,188), 2=(220,220,220), 3=(252,252,252),
14=(100,100,100), 15=(204,204,204), 7=teal - i.e. OBJ palette group 0 (entries 256-271
of the palette dump). The first paint used the wrong group and rendered both stones light
grey with a teal hilite (`icons_zoom.png`). Final indices: black stone body 14 + rim 2 +
hilite 3; white stone body 1 + rim 2 + hilite 3; 0 transparent.

## Proof (vision-read, decision 53)

- AFTER f35400/f43500 (`work/gfx/p210/icons_repro/`, `icons_reg_kifu/`): the band shows a
  dark grey black stone over a light grey white stone beside ★A / ★Akari; card body
  (Game 1, 9, 9 Hd., 14 moves, Black +Res., 1/24, SAVE/END) byte-identical in the shots.
  Pair sheets `icons_pair2.png`, `icons_reg_sheet0.png`, `icons_reg_sheet1.png`.
- Regression battery on the icons scratch: result card f32000 unchanged, unsaved list
  f33000 unchanged, saved summary f43500 intended-only, in-match panel f14000 unchanged
  (all before/after pairs vision-read).
- Proof scratch built in the clean worktree `work/gfx/p210/clean` (HEAD stages + this
  stage only, in-flight hooks excluded): `work/gfx/p210/scratch_icons.gba`.

## Ship

- `tools/gfx_marker_icons.py` (painter) + `tests/test_gfx_marker_icons.py` (rows match the
  painter; gbagfx-chunky round-trip decodes to upright stones; black darker than white).
- `patches/gfx_marker_icons.tsv` (2 rows: 0xBEE84+0x80, 0xE7F04+0x80), stage registered in
  `tools/stages.py` + `tests/test_stages.py` FROZEN_ORDER.
- `docs/text-index.tsv` row `gfx.kifu.markers` (status painted) + regenerated
  `docs/text-index.md` - the textindex gate demands catalogue coverage of every non-hook
  stage write.
- No cave span (no code hook), `docs/re/caves.tsv` untouched by this slice.
- Gates green: test_gfx_marker_icons, test_stages, test_cave_map, test_stage_shape,
  test_textindex. Pre-existing reds unrelated to this slice (proven by parking the TSV and
  rerunning check.py): test_caret_debug_cave + test_vision_gate fail under xdist only,
  test_mgba_state/test_gfx_beg_oam_hook die on the vendored mgba binding ImportError
  (undefined symbol EReaderScanLoadImageA).