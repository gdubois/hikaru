# Status

## Resume here (2026-12-09, after pass 122: BandCodec negative, the band has no stored pixels; v0.7.7 published)
  - **Pass 122 (2026-12-09, this commit)**: BandCodec closed negative: the four HG containers
    the ルール band event record names hold no stored band pixels - type-02 is geometry
    (size == 16 + 8*A), type-06 is 10-11 px metrics, type-05 is a dithered plate texture, and
    type-03 is the ramp where the band ink (57,65,74) is index 5 read as BGR555 (the earlier
    "index 1 = ink" note was a channel-order slip). The engine rasterises the band at runtime;
    remaining levers unchanged: playtest savestate, story-unlock poke, or a causal hook on the
    F0 loader. `tools/hgcontainer.py` + `tests/test_hgcontainer.py` pin the measured grammar.
    v0.7.7 GitHub release published (bps + notes): built sha1 14a270ba matches the notes, the
    bps re-applied to the JP base reproduces it byte-for-byte, smoke boots. Entry:
    `docs/passes/pass-122-2026-12-09-bandcodec-the-four-hg-containers-hold-no-stored-band-pixels.md`.
  - **Pass 121 (2026-12-09, this commit)**: LessonRoute slice closed negative with a lead: the
    lesson panel is unreachable by key route (story intro-locked; hub objects replay the intro;
    `tools/routes/lesson_panel.txt` is the documented tour) and the ルール band glyphs are not in
    the ROM atlas (shot_tilefind with positive control + maskvec whole ROM, both zero). New lead:
    the event record at `0x2D5150-0x2D5164` points at HG containers `0x5364BC` (10-11 px
    metrics) / `0x4492CC` (type 02) / `0x48CD94` (type 05) / `0x324890` (palette, ink-index
    match) - the band is composed at runtime from them. Unblocks: playtest savestate, unlock-flag
    poke, or an HG 02/05/06 decoder. Promoted `tools/bandscan.py` + `tools/routes/lesson_panel.txt`.
    Entry:
    `docs/passes/pass-121-2026-12-09-the-lesson-band-is-unreachable-and-composed-from-undecoded-hg-containers.md`.
  - **Pass 120 (2026-12-09, this commit)**: the options "missing A tops" defect root-caused and
    fixed: pass 80's manual speck clear had nibble-cleared the apex rows of the two A cells
    inside `patches/gfx_labels.tsv` (rows 3942660 / 3942820 shipped legs-only and diagonal-
    garbage bytes; `rom == new_hex` proved the stage wrote them). Both rows' `new_hex` replaced
    with the correct A block from row 3942628. Cold-boot diff against the pre-fix shot: 73 px,
    bbox (80,56)-(127,63) - the two A cells only; pillalign options spread 0 ok; check.py
    361 passed. Closes the apex open bug carried since pass 117 (pass 119's "A apexes intact"
    reading was wrong - it measured the wrong cells). Entry:
    `docs/passes/pass-120-2026-12-09-the-a-apex-defect-was-pass-80-s-speck-clear-still-sitting-in-the-tsv.md`.
  - **Pass 119 (2026-12-09, this commit)**: the options "missing tops" defect measured to
    its last survivor - only the **D** top bar of ERASE DATA (frames 5300-6400 identical,
    A apexes/RENAME/END intact at 16x zoom). Word tiles have no verbatim ROM copy
    (palette-exact extraction + full find: zero), zeroing sweeps above/below the label range
    credit nothing for the holes, and a scratch re-typeset with pass-72's own parameters lands
    as fragments (643 ink px undrawn, shift -7,1) - rejected, shipped word stays. Causal:
    the 74 unmatched VRAM blocks are the runtime BG map (no ROM copy under any byte order);
    the defect is a map entry / tile selection - fix by phase-aligning the route, diffing
    entries, fixing the builder table. Entry:
    `docs/passes/pass-119-2026-12-09-the-erase-data-d-bar-is-container-art-and-a-re-typeset-lands-as-fragments.md`.
  - **Pass 118 (2026-12-09, this commit)**: check.py shards pytest with `-n auto` when xdist
  is installed; qa_shots.py runs the battery's 42 cold mGBA shots side by side (8 workers).
  Apex hunt closed as an open bug after four dead measurements: the boot-probe sweep
  (atlasmap, 9 s) shows zero JP↔build ink above y65, the marker scratch shows no marker rows
  at the cell grid, a fresh vramfull has the 21 staged word tiles with zero map/OAM refs in
  all 128 KB, and atlasgrid (untested) pins 40/93. Next probes in the entry. Entry:
  `docs/passes/pass-118-2026-12-09-the-options-word-layer-is-in-no-map-and-the-apex-cell-is-in-no-probe.md`.
- **Pass 117 (2026-12-09, this commit)**: options A-top root-caused to the atlas copy, then the
  fix itself died on measurement: a f5300 VRAM dump matches the **0x5EC** copy of every word tile
  verbatim and nothing at 0x3C2, and stamped-vs-unstamped shots are pixel-identical - the 0x3C2
  atlas is a decoy on the options screen, so the 38-byte fold into `patches/gfx_labels.tsv` was
  reverted and the build is byte-identical to v0.7.5. Durable gains: `tools/gfx_cellmap.py`,
  `tools/inkcheck.py`, and a `gfx_bandtext` coverage assert that fires when the tile map misses
  mask ink (it blocked the first live-map attempt cleanly). Traps recorded: marker decode inside
  a solid range proves range membership only; a bgmap verbatim match must be confirmed against a
  VRAM dump before writing to it. DATA's A-top stays open: the word tiles' only map entry in all
  of VRAM sits off-screen, so the word layer is not the BG2 map at those pixels - next probe in
  the entry. Check green, smoke ok. Entry:
  `docs/passes/pass-117-2026-12-09-the-apex-dash-is-a-jp-remnant-and-a-solid-marker-block-hides-which-record-a-cell-uses.md`.
- **Latent -> fixed (2026-12-09, sentinel pass)**: `tests/test_session.py::test_sentinel_maps_known_tile_windows_to_screen_boxes`
  failed under its LD_PRELOAD gate: the 112 px tight-box cap predated the pass-102 finding that
  the bar underline is DMA'd at runtime from the ROM record at `0x3C2044`
  (`docs/re/underline-blit.md`), and the test's windows (0x3C2080/0x3C20E0) sit inside it -
  painting one colours its static cell AND its underline row (measured box x56-208 = the
  documented span, plus a 7-row static strip). The cap is now the bar band plus the documented
  span; with the shim, `tests/test_session.py` is 3 passed. Remaining skips: ramwp tracer body
  (undefined symbol, needs a live debugger - shared README) and the skill's Lua fixtures
  (LUA51_DLL).
- **Pass 116 (2026-12-09, this commit)**: user ruling 2026-12-08 drops **all honorifics**
  (supersedes decisions 3's keep). Rules 2/7/18/19/20 reworded in the shared package
  (`tools/shared` @ `deee0a3`), decisions 3 flipped, glossary rows follow; `tools/drophon.py`
  sweeps column 4 only and took 28 rows from `text/script.tsv` (`Kaga-kun?` -> `Kaga?`), 0
  elsewhere. The yellow speaker accent (`gfx_dlgnames.tsv`, four palette words at
  `0x323D16/0x323D1E/0x325D86/0x325D8E`) had no catalogue row, so both textindex tests failed;
  row `gfx.dlgname.palette` added and `text-index.md` regenerated. Stale staged duplicate
  tests in `test_text2.py` unstaged (HEAD already holds them). Check 348/6, smoke ok, battery
  21 screens with the kana gate matching (DIFF set = the translated screens). Released **v0.7.5**. Entry:
  `docs/passes/pass-116-2026-12-09-honorifics-come-out-and-the-speaker-accent-gets-its-text-index-row.md`.
- **Pass 115 (2026-12-08, this commit)**: the cart grew to 16 MB. `text2.py extend` pads the
  image with NULs to `0x1000000` (idempotent); `insert --pool=0x800000` packs overflow copies
  there and repoints the row's pointers; `build.py` extends before the insert stages (the gfx
  write gate is numpy `flatnonzero`, not a 16 M-iteration loop). Insert's pointer guard is
  bounds-only: slot, relocation, region-gap and pool copies are all this row's own history;
  an out-of-ROM pointer is still rejected. On the pool: 913 speaker-name rows carry the
  engine's own colour tokens (Ⅲ `87 56` yellow open, Ⅰ `87 54` close - the base ROM ships 16
  token spans, so the dialog renderer consumes them by design), and `wbreword.py --pool`
  rewords 761 rows across 333/333 templates to White/Black (the 16 semantic skips - record-
  header W = wins, fullwidth diagram labels - stay skipped). Byte-verify 3522/3522 script
  rows; pool frontier 0x811975. Five `shift_jis` measurement sites moved to cp932 plus a
  pytest ban on `"shift_jis"` literals in `tools/` (the codec cannot encode the cp932
  extension characters the pools carry - pass 114's crash class). Check 348/6, smoke ok on
  the 16 MB cart, battery 21 rows: name_entry/name_warn SAME vs the pass-109 record, the
  text-screen deltas are the reword itself; crt_record and freeplay_panel pairs read clean.
  Build sha1 `c9130218…`. Entry:
  `docs/passes/pass-115-2026-12-08-the-cart-grew-to-16-mb-yellow-speaker-names-and-the-white-black-reword-both-landed-on-it.md`.
- **Known limit**: no on-screen shot of a named dialogue line yet - no key route reaches a
  dialogue scene and the archive warp stays in the room hub (pass 114/115). The tokens are
  engine-native (the resign dialog ships them today), so the user's playtest of the next
  test BPS is the on-screen proof.
- **Pass 113 (shipped, 2026-12-08, this commit)**: the free zone had 11 contiguous bytes
  left (351 dead 1-3 B gaps between the 413 rekeyed records), so the one 49 B overflow
  script string could not be placed; `text2.py repack` reassigns the rekeyed rows
  edge-to-edge from RELOC_FLOOR (`max_len = len(en)+1`, insert repoints the pointers, so
  only the TSV references the old offsets) and the string lands at 0x7FFD04. `audit.py`
  rule 3 now mirrors `insert()` over a simulated ROM and rule 4 reports gfx runs on
  reserved spans; `insert()` is idempotent over an already-built ROM. The options
  underlines ship as the two blue-row windows of `gfx_options_underline_hook.tsv`: the
  generated trampoline row (0x08003802) breaks boot (per-row smoke bisect) and band slot
  140 is a grid tile, so the teal fill never rendered; blue/violet bar is now uniform at
  the ERASE DATA length, teal under-word runs stay word-width like JP. Check 345 passed /
  6 skipped, audit 0, smoke ok, options shot f6000 clean.
  Entry: `docs/passes/pass-113-2026-12-08-the-free-zone-had-no-contiguous-block-left-repack-it-and-the-options-bars-go-uniform.md`.
- **Kifu engine: deferred (decision 2026-12-08)**. FreeRegion's survey (`485408980b`) names
  both hooks (font swap via row +0x1A bit2; origin shift/widen via the per-frame builder at
  0x005EE2) and a hook cave at `0x087F1F04` (652 B, 0 pointer words), but the printer call
  site is hook-dead and the engine would be a relocated program, not a patch: it stays out of
  this release cycle. Pass 113's repack started at RELOC_FLOOR 0x7FC78C, above the cave, so
  the cave is still free.
- **In flight**: none. Next gate = user playtest; the improvement backlog sits under Next.
- **Pass 109 (shipped, 2026-12-08, `48dfbbe`)**: the white ticks on the board grid were 10
  rows of `gfx_plategrid.tsv` (127->117) where pass 88's "stray ink becomes tile face" recipe
  painted face bytes over the line tiles; tick px traced to char block `0x2B80` / JP `0x5EB440`,
  palettes byte-identical JP-vs-EN so tile data, not palette. Rows deleted, not rewritten to a
  no-op (the stage-invariant test fails a no-op row); gate `tools/gfx_rowscan.py` exits non-zero
  while any row drops the line signature. Scratch proof: match_setup/komi/hcap each fix exactly
  167 tick px with 0 broken; the options grid takes the same tiles so its corrupted white
  segments return to JP's dark lines (grid diff vs JP 796->685 px); pass-108's gridlines stage
  untouched. Coordinator rebuild `e00fcbaf…`, battery 21 screens, smoke green.
- **Pass 110 (documented negative, 2026-12-08, `62c2629`)**: the W/B field cap is the packer's
  packing (`max_len` = string+NUL to the next non-NUL), not a runtime or record cap - a row's
  real capacity is its region, and the orphaned JP tail after the EN NUL is dead slack. Of the
  759 overflow rows: 539 widen in place (538 tsumego + 1 v0.3), 198 packed against the next row,
  22 pointer-targeted, 16 semantic skips. Nothing ships: the 538 tsumego rows render on screens
  no key route reaches and a reword ships only scratch-proven on-screen. Analysis
  `docs/re/wb-overflow.md`, classifier `tools/wbfield.py`.
- **Route hunt closed negative (2026-12-08)**: no key route reaches a tsumego screen (hub
  objects inert past the four bubbles/door; the town map has no 詰碁 location; every 詰碁
  string is late-story dialogue). The first-ever town-map route is promoted to
  `tools/routes/townmap.txt` (seeded win9 save required); the widen class stays unshipped for
  lack of a proof path - `docs/re/wb-overflow.md` §Route hunt negative.
- **Released 2026-12-08** as GitHub `v0.7.3` on tag `v0.7.3` (`8d8bb46`):
  `dist/hikago_en_gfx_addendum_v0.7.3.bps` (240,875 bytes, cumulative from the JP base,
  self-verifying, result crc32 `6023BDAA`), body `dist/notes-v0.7.3.md`. Build sha1
  `e00fcbaf…`; battery 21 screens and smoke green on it; check 336 passed / 6 skipped.
  Supersedes v0.7.2 (`dist/hikago_en_gfx_addendum_v0.7.2.bps`, build `0450f2bf…`);
  free zone FULL (relocation frontier `0x7FFFF8`) - any future relocation needs a new free
  region first.
- **Pass 107 (shipped, 2026-12-08)**: 353 W/B notation/tutorial rows relocated to White/Black
 (wb family 1,130 -> 777; zero regressions on the textreview baseline); the 777 remain are
 761 free-area overflow + 16 deliberate semantic skips (wins headers, fullwidth diagram labels),
 each documented in the pass entry. `text2.py` `insert()` rekey bug fixed and pinned
 (`test_text2_rekeys_relocated_row`). Coordinator rebuild `9f0a3131…`, battery 21 screens
 (kana gate matches, tutorial + match-setup pairs read clean) and smoke green; released as
 `v0.7.1` with `dist/hikago_en_wb_addendum_v0.7.1.bps`.
- **Free zone is FULL**: relocation frontier `0x7FFFF8`, 8 bytes to `0x800000`. Any future
 relocation needs a new free region first; the win card and every routed screen prove the
 shipped set.
- **Pass 106 (both options-screen slices closed negative, 2026-12-08)**: Slice A (equal-length underlines) - the trampoline's cave `0x087FC790` is **consumed by the v0.3 text** (posttext holds "Akari" strings there; the trailing free run now starts at `0x7FADD8`), on top of pass 102's falsified premise (DMA+PPU, no CPU blit) and pass 105's runtime-written BG1 tilemap - so the hook-only route is cave-blocked as well. Slice B (grid edges) - the grid **is** palette-driven (blk3 @ `0x0853EF1C`; a rainbow test-patch turns the whole grid rainbow) and that palette **is** stage-reachable (single copy, text-independent), refining pass 105's "grid unreachable"; but blk3 is a clean monotonic gradient (lum 106->175, no outlier entry), so the too-dark/too-light edges are not palette entries - they are tile-data strays in pass 88's domain (`gfx_plategrid.tsv`, re-verified 131 rows / 0 mismatches). No TSV, no rebuild; the build stays v0.7. Verdicts: `docs/re/underline-blit.md`, `docs/re/options-tilemap.md`. Entry: `docs/passes/pass-106-*.md`.
- **Released 2026-12-08** as GitHub `v0.7-gfx-addendum` on the tag of the commit that records it:
  `dist/hikago_en_gfx_addendum_v0.7.bps` (79,430 bytes, cut on the v0.3 base `8EC93109`, self-
  verifying, result sha1 `fe9ff9fb…` = the build below), body `dist/notes-v0.7.md` (gitignored,
  attached as the release body). Supersedes v0.6. Coordinator battery (21 screens) and smoke ran
  green on this build; `tools/check.py` 331 passed / 6 skipped.
- **Pass 105 (options tilemap decode closed, 2026-12-08)**: `tools/bgmap.py` fixed and pinned (`tests/test_bgmap.py`): VRAM clamped to 0x18000 (the 0x20000 read decoded host heap as a tilemap) and the map base is the 5-bit ScreenBase field `(BGCNT bits 8-12) * 0x800`. DISPCNT at the options frame is 0x1740 (BG0/1/2 + OBJ on; BG3 and the window off). The underline bar is **BG1** (charBase 0xC000, map 0xE800): 36 bar-range cells, idx 103-137, pal 5. BG1's tilemap is **not a verbatim ROM blob** - runtime-written, so no stage TSV can reach a bar; equal-length underlines stay hook-only (pass 102's trampoline `0x087FC790`), and the grid-line edges are left as-is (not on a stageable layer). No TSV, no rebuild. `docs/re/options-tilemap.md` carries the verdict. Entry: `docs/passes/pass-105-2026-12-08-the-options-underline-is-bg1-and-bg1-s-tilemap-is-runtime-written-so-equal-lengths-stay-hook-only.md`.
- **Pass 103 (tone review landed, 2026-12-07)**: every finding group in `docs/re/tone-review.md`
  applied - 85 rows (83 script + 2 untranslated), 62 relocated through the proven rel path,
  scratch pointer sweep 65/65, A8/A14 shots read clean. KifuName and UnderlineHook both closed
  negative with documented blockers (`docs/re/kifu-name.md`, `docs/re/underline-blit.md`); the
  options tilemap decode runs next. Coordinator rebuild + battery + smoke, then release v0.7.
- **Pass 99 (17-rule audit, measured)**: `tools/textreview.py` over the merged 3,620-string corpus
  (submodule pinned, no rule drift): 1,280 findings. Fixed: 21 true lowercase sentence starts after
  a terminated predecessor (the other 104 sentence flags are genuine JP split-sentence continuations,
  compliant) + one typo reworded in-slot (`that's 2 eyes too.` - the first fix overflowed the 19-byte
  slot, relocated, and broke the in-place/idempotent gates; reworded, gates green, none loosened).
  Judged compliant: punct 19 (JP source also lacks terminals - captions), stray 2 + case 3 (the
  GAME/OV/OVER staggered banner mirrors JP fullwidth spaces, drawn caps), variants 1 (`Komi` x2 are
  sentence-initial/notation, `komi` x17 mid-prose - correct English). Queued unchanged: wb 1,130
  (320 templates) - reword needs a tutorial route or one proven relocated render first (pass 91's
  relocation garbled). Build sha1 `4269b7e1…`, check 322 passed. Entry:
  `docs/passes/pass-99-2026-12-07-the-seventeen-rule-audit-classifies-every-finding-and-twenty-two-rows-get-capitalized.md`.
- **Pass 98 (kifu name row, measured)**: the row draws ONE NUL-terminated string through the record
  pointer at `0x67888` (repoint proof `work/gfx/p98/scratch_gba_f043500.png`); pass 96's "two
  fields" claim was wrong, corrected in place. Row font ~11 px/char hard-clips at the band edge
  x≈184 (name starts x≈45): ~12.6 chars, so `Akari Fujisaki` clips mid-word - full western-order
  names are engine-blocked for all four long names. Ruling 39: keep v0.3's single tokens; the
  widen-field/shrink-row-font engine slice is queued as improvement (8). No ROM change: build sha1
  unchanged, nothing re-cut.
- **History rewritten and pushed 2026-11-25** (`filter-repo`, then `git push --force-with-lease`, user
  approved; entry: `docs/passes/purge-2026-11-25-upstream-files-and-screenshots-out-of-git.md`): every
  SHA changed. Any other clone of this repo needs `git fetch && git reset --hard origin/main` (or a fresh
  clone) - it cannot merge. Pre-rewrite bundle: `work/pre-purge.bundle` (gitignored - move it somewhere
  durable if it matters). The user declined a GitHub support request, so old commits may still be
  reachable on GitHub by SHA (cached views, dangling objects). **Rebased again 2026-11-29** onto the user's
  GitHub `README.md` edit (`1961f10`), so every SHA in pass entries 74-84 shifted once more; clones need
  `git fetch && git reset --hard origin/main` again.
- HEAD: the commit that last rewrote this block - `git log -1 --format=%H` on `main`; treat this block as
  current only while `git status --porcelain` is empty.
- **History recovery 2026-12-07**: commits `ba63a78` ("x"), `df85e9e` and `d6a6a0b` were made from an
  emptied index - their trees hold only `.gitignore` and `rom/`, every project file deleted from
  history. `main` was reset (`--mixed`) to `760ee7c`, the last intact tree, and the true pass-91..97
  state re-committed in one commit. The junk commits were unpushed, so no force-push was needed;
  they remain in the reflog only. Clones see one extra SHA, never a rewrite.
- **Repo recovery 2026-12-07, second wave**: two more junk "x" commits (`dcd01c4`, `95d038a`, both
  unpushed, reflog-only) plus `core.worktree` pointed at a pytest tmp dir and a truncated
  `.gitignore`. Cause: the commit hook environment leaks `GIT_DIR`/`GIT_WORK_TREE`/`GIT_INDEX_FILE`
  into `check.py`; `test_clean`'s fixture git calls followed them onto THIS repo (fixture repo got
  no `.git` -> "not a git repo, skipped"; this repo got commit "x" from the fixture's `commit -qm x`).
  Recovered with `reset --mixed abd4167`, `git config --unset core.worktree`, `.gitignore` restored
  from HEAD. Root fix in shared: `test_clean` scrubs `GIT_*` from fixture child envs and asserts
  `git init` produced a repo (gba-re-tools `b556e30`, pushed); pass 99's TSV landed as `1087bf6`
  with the gate green under the leaked env.
- **Untracked inputs** (upstream's files and screenshots of the game, gitignored since the purge):
  `patches/hikago_v0.3_text.bps`, `patches/upstream/`, `docs/re/hikago/`, `docs/re/graphics/`,
  `docs/re/refs/`, `tools/plate_base.png`, `tools/fonts/`. sha1s and where to fetch them:
  `docs/re/upstream.md`. Never `git add -f` them; a working tree can be restored from
  `work/purge-files/`. Every gate that reads one skips when it is absent, so a bare clone still runs
  the whole check.
- Latest build `build/Hikaru no Go (English).gba` sha1 `fe9c0c907594dbd1c53387c9c75ad045ab86b5c4`
  (16 MB cart; passes 91-116: art, sentence case, tone review, proven relocation, yellow
  speaker names, White/Black reword, honorifics out). `tools/check.py` 348 passed / 6 skipped.
- **Released 2026-12-07** as GitHub `v0.6-gfx-addendum` on the tag of the commit that records it:
  `dist/hikago_en_gfx_addendum_v0.6.bps` (76,424 bytes, cut on the v0.3 base `8EC93109`, self-
  verifying, result sha1 `4269b7e1…` = the build above), body `dist/notes-v0.6.md` (gitignored,
  attached as the release body). Supersedes v0.5.
- **Released 2026-12-08** as GitHub `v0.7-gfx-addendum`; see the Resume block above for the cut
  details. The options-screen decode (pass 105) closed negative the same day: equal-length
  underlines and the grid-line edges are not stage-reachable (BG1 tilemap is runtime-written).
- **Text audit (pass 95, re-run pass 99): `tools/textreview.py` owns the rule families** (wb/
  variants/case/sentence/punct/stray/nameorder; corpus merged by offset, later stage wins). Shipped:
  zero surname-first names, zero `seperated`, 60 tsumo-explanation strings say White/Black, 21 more
  sentence starts capitalized (pass 99). Queued: wb 1,130 findings / 320 templates (tutorial prompts
  + notation + chips). Measured 2026-12-07 with `textreview.py --fit`: **3 of 1,130 rows** carry the
  field slack for the +4-byte reword - the pool is packed (`max_len` = string+1, gap 0 between
  neighbours), so the rest are relocation-only and pass 91's GARBLED relocation render is the gate,
  not the reword. Entry: `docs/passes/pass-95-...md`, `docs/passes/pass-99-...md`.
- **W/B -> White/Black (user ask), measured 2026-12-06**: result-card score lines
  (`text/script.tsv` 34/35, ptrs `0xd248/0xd24c`) are `White`/`Black`, verified on-screen at
  `win9_record` f32000. The dash run of the JP `白----` was dropped: `White ----` outgrows the
  8-byte field, `text2.py` relocates, and the relocated render GARBLED (`Wts`/`Bl-`, bisect
  builds `work/gfx/p91/wb/`, `wb2/`) - relocation through this pointer table is suspect; rows
  36/37 (`W %s`, `B %d`) stay W/B for the same reason, and the unmeasured in-match chip
  `B%s%d/W%s%d` plus the `" B "/" W "` turn strings stay too (no screen shows their slot).
  Do not "fix" these by widening without re-proving relocation renders.
- **Kifu screen CLOSED (pass 92, commits `783c310`+`e3c1dd8`)**: GAMES / SAVE / END painted
  (`patches/gfx_kifu.tsv`, wired last in GFX_STAGES); labels sit in the grey ramp, every tile has
  a ROM twin and both copies are patched; verified on the coordinator build at f33000
  (`work/gfx/p92v/kifu_5x.png`). Pass 94 re-centred SAVE/END on the faces (commit `c4d18bb`), closing
  the row-1-high cosmetic note. Pass 91's mechanism notes (OBJ-half guess wrong, gloss overlay, VRAM
  latch, gamma) live in `work/gfx/p91/` probes.
- **Link-menu BG kana CLOSED (pass 93, commit `ab5ccde`)**: measured already English at
  `multiplayer` f7970 (pass 32 dialog stage + ruling-36 AZ keypad); JP|EN diff confined to four
  bands, battery shot byte-identical. Nothing painted, nothing to prove.
- **Open, blocked on the user**: the freeplay softlock (not reproducible on the EN build; needs
  exact steps). Scene lettering stays Japanese by decision #8.
- The published shape is the **upstream-v0.3 addendum** (our tag `v0.4.3-gfx-addendum`), cut 2026-12-05
  on the pass-85 image:
  `dist/hikago_en_gfx_addendum.bps` 69,512 B (sha1 `e63ae33425d41f618ce73eb659efb69e95441da4`),
  base = `work/qa/addendum/v03.gba`
  (sha1 `6fa52f27afcdaa9b8427d20be0a0661ce8fec931`, crc32 `8EC93109`) -> result crc32 `F9E64252`,
  self-verified. **Released** as GitHub `v0.4.3-gfx-addendum` (user's say-so 2026-12-05; first cut
  as v0.5, retagged at their correction); the body is
  `dist/notes-v0.4.3.md`. No ROM image uploaded. Supersedes v0.4 / v0.4.1 / v0.4.2.
- **v0.4.4-gfx-addendum (2026-12-06)** recut on the pass-94 image, same v0.3 base:
  `dist/hikago_en_gfx_addendum_v0.4.4.bps` 72,470 B (sha1 `6d5ce99fd1b520cadbbdcd1c845fff022f6055e6`),
  result sha1 `bb328de7e1064979a01e7b73805e55906ab10aae`, crc32 `DD0A1674`, self-verified.
  **Released** as GitHub `v0.4.4-gfx-addendum`; the body is `dist/notes-v0.4.4.md`. No ROM image
  uploaded. Supersedes v0.4.3. Covers passes 86-94: rectangular underlines, dilation bold, plate
  strays + dark KOMI, OK chrome face, kifu repaint + recenter.
- **v0.5-gfx-addendum (2026-12-07)** recut on the passes 91-97 image, same v0.3 base:
  `dist/hikago_en_gfx_addendum_v0.5.bps` 76,312 B (sha1 `40b96fdbab8e00c4aca3806f4229e6a06edcbcfd`),
  result sha1 `23a1f495aa128f457d56e2b03d60d7c6f93c06f5`, crc32 `224F07F2`, self-verified and
  re-applied to the v0.3 base byte-identical. **Released** as GitHub `v0.5-gfx-addendum` (user's
  say-so 2026-12-07); the body is `dist/notes-v0.5.md`. No ROM image uploaded. Supersedes v0.4.4.
  Covers passes 91-97: DATA glyph / END bar / plate-face strays, name order first-name-first, 60
  W/B expansions, underline-at-physical-max ruling, text-audit tool.
- **Shared-package test pass (2026-12-06)**: every gba-re-tools index row that said "no test" is
  pinned now (`tools/shared` @ `83f1d8e`: 15 new test files + `gfxpatch.coalesce`, the pass-94
  stage-stacking bookkeeping, promoted from the scratch union script), and two real bugs were fixed
  and pinned there: `hg03_sheet` died on a zero-container sheet, `ramdiff --gran` hung when a change
  started mid-block. The parent `pytest -q` (and `tools/check.py`) collects the shared tests, so both
  repos gate them.
- **Pass 87 (2026-12-05) bounded two user complaints with measurements, shipped no new art**: the bold
  re-typeset of the options words CLIPS (bold footprint wider than the mapped atlas cell; overflow
  offsets collide across bands) and was reverted - build is back to `8842ffad…`; the OK label cannot
  move up inside the pass-75 record (it carries only tile rows y144-159 while the visible button box
  is y125-156) and sweep B (`work/gfx/p87/sweepB.log`) proves the button's upper tiles are not in the
  next record block either. The OK half stayed OPEN in `Next` with its measurements until pass 89
  (the face tiles were in the 8bpp chrome record, not the swept one); entry
  `docs/passes/pass-87-2026-12-05-the-bold-footprint-clips-at-the-cell-edge-and-the-ok-cell-has-no-upper-tiles.md`.
- **Pass 88 (2026-12-06) removed the options-plate strays and darkened the KOMI label**:
  `patches/gfx_plategrid.tsv` (tool `tools/gfx_plategrid.py`) rewrites stray ink byte 52 per tile
  to that tile's majority face byte (85 tiles of the shared sheet `0x5E90C0-0x5EC080`; the 8 px
  plate texture itself is the game's art and stays), and the KOMI label (`0x4E9CF4` menu,
  `0x4EA894` beside NONE) paints a dark body because the 3 px set cannot carry its dark edge -
  the edge fills the 1 px letter gaps - and white without the edge vanishes on the light plate;
  the JP kanji's own core ink is the dark ramp. Entry:
  `docs/passes/pass-88-2026-12-06-the-plate-strays-become-the-tile-face-and-the-komi-label-goes-dark-without-its-edge.md`.
- **Pass 89 (2026-12-06) centred the name-entry OK label**: the button face is 8bpp chrome
  (0x40 blocks, white 0xFF), not part of the HG-04 record pass 87 swept; `gfx_bandtext --bpp 8`
  stamps `OK` centred (ink x212-227 / y133-145 in the y125-156 face) via
  `patches/gfx_okcenter.tsv`, and the 8 CONFIRM tiles of `0x3E9044` blank (the overhanging old
  label is gone). Entry:
  `docs/passes/pass-89-2026-12-06-the-ok-button-face-is-8bpp-chrome-and-the-centred-label-lands.md`.
- **Pass 90 (2026-12-06) shipped the options words bold**: `gfx_bandtext --thicken` dilates the
  shipped thin ink 1 px right in place (no font: re-typeset geometry drifts into the atlas gaps and
  its `--clear` erases stems the mask misses - pass 87's revert, explained); 53 cells folded into
  `patches/gfx_labels.tsv` so the one-row-per-offset contract holds and no new stage exists; ink diff
  on the shot: 0 lost, +142/+166/+69 px added for RENAME/ERASE DATA/END. Entry:
  `docs/passes/pass-90-2026-12-06-the-bold-arrives-as-in-place-dilation-because-re-typeset-geometry-drifts-into-the-gaps.md`.
- **Pass 91 (2026-12-06) fixed the DATA glyph, the END bar offset and 105 plate face strays**:
  20 chained rows in `patches/gfx_labels.tsv` (label record 0x3C2044) and 33+72 in
  `patches/gfx_plategrid.tsv` (plate sheet 0x5E90C0-0x5EC080, pass-88 recipe); proof
  `work/gfx/p91/s3.gba` + `shots_a/s3_gba_f005300.png`. The grey L/tick right of END sit in
  0x5E8000-0x5E90C0, which is NOT an 8bpp plate sheet - any index rewrite there corrupts the
  frame (evidence `shots_a/final_gba_f005300.png`) - and the equal-underline half of the report
  stayed open here; pass 97 closes it: the underline is five rows in two tile rows and every bar
  is already at its physical max. Entry:
  `docs/passes/pass-91-2026-12-06-the-data-glyph-the-end-bar-offset-and-the-plate-face-strays-and-the-sheet-that-is-not-plate.md`.
- **Pass 97 (2026-12-07) closes the equal-underline ask as impossible-by-record**: the options
  underline is five pixel rows (teal x3, blue, purple) fed by two tile rows; the lower-row cells
  (`work/gfx/p91/am91.tsv` tiles 114-121 / 1-4) cover exactly the shipped bar spans, so no bar can
  grow without breaking the two-tone bar. Physical maxima RENAME 64 px / END 32 px / ERASE DATA
  152 px - all already shipped (the "144 px" ERASE figure was stale; pixels show x56-207 today).
  User ruling 2026-12-07: keep each bar at its physical max. Zero byte changes. New tool
  `tools/gfx_tilecell.py` (paint a tile constant in a scratch ROM; the shot-diff bbox is its cell).
  Entry: `docs/passes/pass-97-2026-12-07-the-underline-is-five-rows-in-two-tile-rows-and-the-record-has-no-cells-beyond-the-bar.md`.
- **Addendum base trap (paid 2026-11-29):** cutting that file against the bare JP dump instead of
  `work/qa/addendum/v03.gba` gives a 219,553 B full-shape patch at the same name - self-verified,
  plausible, wrong contract (the README tells players to apply upstream's v0.3 text first). The
  `bps.py make` base argument IS the release contract; sanity-check the byte count (~69 KB).
- Gate: `python3 -X utf8 tools/check.py` (tests + lints, ~30 s), run by `tools/hooks/pre-commit` - a fresh
  clone needs `git config core.hooksPath tools/hooks` once or the gate is dead. The emulator tests skip
  themselves off the gitignored `rom/`; the patch-shaped gates always run.
- Tool layer: `tools/shared` is pinned at `bc90bc3` (gba-re-tools; pass 79's bump added `survview` and the
  savestate bridge (pass 78) - `ss_warp`, `ss_save`, `ss_disp`, `ss_obj` + their pins - and the pass-74 rule
  16/17 copy-rule wording; the newest bump adds `pillalign`, the rule-16 pill/menu geometry checker). The 11 mGBA runners boot through that
  package's `ensure_env()` and take its `--poke` grammar; since pass 73 `atlasmap` is a package
  boot-probe behind the same seam (`probeboot`), and `gfxpatch merge`, `zerowindow` and `shotpair` are
  package tools; pass 78 deleted this repo's `mgba_state.py`, `ss_disp.py`, `ss_obj.py` in favour of
  the package CLIs. The seam inventory and the stay verdicts are this
  repo's `docs/re/seam.tsv` + `docs/re/tool-seam.md` (re-measured 2026-11-29:
  107 tools / 20 generic-classed / 87 game-bound, 35 tests / 15 asserting shipped addresses, 89 of 142 files juggling
  `sys.path`). Entry: `docs/passes/pass-79-2026-11-29-the-kana-survivors-are-re-read-tile-by-tile-and-the-montage-tool-moves-into-the-package.md`.
- Text index (96 targets): 76 `painted`, 7 `shipped`, 5 `kept-jp`, 4 `nothing`, 2 `dead`,
  2 `out-of-scope`, **0 `open`**. Pass 88 added `gfx.plate.gridstray` and re-described
  `gfx.link.komi` (dark body, no edge). Every record of the `0x2CF250` link-dialog table is
  lettered (pass 64 painted the last, `gfx.linkmsg.friend`); the two `dead` rows are tile runs
  the engine never draws (`match.deadtwins`, `match.beghint3choice`), not dialogs.
- Battery (`tools/qa_shots.py`, 21 screens, full run on `e00fcbaf` after pass 109): SAME `boot`
  `archive` `title` `modes` `hub` - the same kept-JP/route-less set as the pass-88 record;
  `name_entry` 11308 and `name_warn` 10802 px; `options` 4187, `komi_values` 10307,
  `hcap_values` 10312, `match_setup` 11203 (the deltas over the pass-88 record are the pass-108
  gridline cleaning and the pass-109 tick removal on exactly those screens); kana gate matches on
  all 21 shots. The header names each image's sha1.
- **Rule 16 geometry is measured, not eyeballed**: the box table is `docs/qa/pillboxes.tsv`
  (`tools/shared/tools/pillalign.py`). Pass 80 measured the Options panel - three labels were sitting on
  three different indents (x61 / x81 / x61) with JP-era ink left under ERASE DATA - retypeset them on one
  indent and took the letter specks off the rule lines; the check is green at the default `--tol 2`. Rows for
  the 9x9 rules pill (`gfx_matchlabels`), the in-match SELECT bar (`gfx_tabs`/`gfx_barwords`), the records
  label (`gfx_panel`), the name-entry buttons (`gfx_plate`/`gfx_platedrop`) and the link-setup menu
  (`gfx_linksetup`/`gfx_linkstartable`/`gfx_begpage`) still need their boxes read off their route shots;
  the routes are named in the table's comments.
- Nothing is open in the shipped build; the remaining slices:
  1. **No link dialog has ever been seen through a real link session.** All 12 shipped records were forced by
     repointing the box-script entry operand at `0x2CF59C`. A two-instance cable session would confirm the
     records the game actually selects; it needs a link harness this repo does not have (GBA link lives in
     mGBA's Qt frontend, not the headless `libmgba` driven here - `docs/re/link-records-64.md`).
  2. **Game 2 (`AKEJ`, 16 MB) is its own repo at `../hikaru2`** (seeded 2026-11-25). Kinship:
     `docs/re/hikaru2.md` + `tools/romkin.py` - the dumps share **1 of ~2000 4 KiB blocks** (no offset,
     atlas run, route or stage transfers) while the *formats* do (`HG` containers, uncompressed SJIS,
     4-byte pointer tables), and 31 of 78 glossary terms reappear. There is **no upstream text
     patch** - that project did its own extraction/insertion (7,296 EN rows shipped) and is deep in
     the program (gfx through its pass 74, battery green, awaiting the playtest); standing state:
     `../hikaru2/docs/status.md`. Ruling 31 (2026-11-25) **supersedes 30's
     timing**: the shared package is extracted **now** - `tools/shared` is a submodule of
     `github.com/gdubois/gba-re-tools`, now **in use**: `tools/shared/tools/` holds 26 game-agnostic tools
     (`tools/shared/tools/<name>.py ROM ...`) plus their logic tests, `tools/shared/tools/coupling.py` re-measures
     the seam (**104 tools here, 17 generic, 86 of 136 files juggle `sys.path`**) and the inventory + stay verdicts
     live in this repo: `docs/re/seam.tsv` + `docs/re/tool-seam.md`. Entries:
     `docs/passes/shared-tool-extraction-landed-2026-11-25.md`, `docs/passes/pass-65-2026-11-26-the-boot-seam-adopted-and-the-seam-inventory-comes-home.md`.
     Port-back already here: the palette region-dump off-by-one that shifted the pass-48 sheet's hues is fixed in
     `tools/mgba_run.py` (`u8[0:region.size]`, proven 1024 bytes at f700 of `boot.txt`); `mgba_run.py` is
     offset-class and stays repo-side, so both repos keep their own copy of that fix.
  3. **User softlock report (2026-11-28) - open, awaiting exact steps.** Not reproducible on the
     English build: `tools/routes/p74_all.txt` (change every freeplay-setup value, commit each,
     start) reaches a live 9x9 and stays live at f30000 with the SELECT menu working
     (pass-74 entry, `work/qa/p75soft/strip.png`). Needs the user's exact value/mode sequence.
- Standing rules: at most 2 subagents; a live subagent never builds and never runs `qa_shots.py`
  (scratch ROMs only, `--scratch work/gfx/pNN/scratch.gba`), the coordinator owns `build/` + battery +
  smoke + BPS; after every `commit()` check `git show --stat HEAD` against the expected path list, because
  generated/regenerated files (`docs/text-index.md`, `.tsv`, stage TSVs) land under "Unrecorded" and are
  easy to leave out.
- Traps that already cost hours: `docs/skill-gotchas.md` (block tile ranges collide silently in
  `tile_xy`; `--dump palette:0:1024`, not 1023; mGBA >= 0.11 quick saves are PNGs). Four more from pass 63:
  a *record's* 0-px tail sweep only proves that record is not selected by the running script - sibling
  dialogs need the entry operand repointed; a `grep` for a bus-address pointer is not proof a table row is
  unreachable (the engine picks records by row index); a luminance ink mask counts the link plate's gloss as
  kana (use `tools/shared/tools/gfx_inklines.py`); and a red-palette record cannot give `roles()` its ink/outline pair -
  shoot a blue-palette looker frame instead.
- History-sweep gotchas paid for during the purge: `git rev-list --all` also walks fetched
  remote-tracking refs, so verify a rewrite against `refs/heads/main` only; `filter-repo` silently
  removes the `origin` remote; and `xargs -P` over `git ls-tree` interleaves output into garbage
  paths - dump serially.
- Dispatch hazard, learned the hard way: `task` returned two job ids whose agents never registered - no
  transcript, no result, ~40 minutes lost. Confirm every dispatch with `read proc://` before relying on it.
- Savestate hazard: a state's shot is the VRAM of the build it was saved on. `tools/shared/tools/ss_obj.py ROM STATE`
  matches the state's OAM tile bytes against the ROM you pass it, so its *run list* is ROM-grounded but
  its *shot* is frozen; confirm every paint with a cold route run.
- Ruling 36 is FULLY SHIPPED (passes 70+71+75+76): `patches/nameentry_az.tsv` (data-only, 4 words) boots
  the name-entry keypad on the A-Z grid with latin typing and makes kana unreachable;
  `patches/gfx_platedrop.tsv` blanks the three dead-cell label tiles - 21 windows on the HG-04 payload
  grid `0x3E9054 + 0x20k` (`0x3E90F4-0x3E9234`, `0x3E9394-0x3E94F4`) - and letters the confirm cell
  `決定 -> OK` (8 tiles, house 5x7 at 2x), replacing the pass-12 `gfx_namebuttons.tsv`. Pass 76 deleted
  pass 71's chrome blanking: the plate dividers are 8bpp chrome (record `0x3DA054`, blocks
  `0x3DA064 + 0x40k`) shared with the kept confirm cell, and the off-grid 0x20 windows are what left the
  light streak plus stray dashes in the shipped row. Panel outlines are engine furniture. Side effect to
  know: the player-name display shares the keypad row table, so an OLD save whose name was entered in
  kana renders grid-aligned latin letters (`ああ` -> `ＡＡ`); new names are latin-only, and RENAME fixes an
  old save. No fix planned.

## Done
- Step 0 (repo setup): template, tools (skill.py, tbl/bps/romdiff), pre-commit hook (`core.hooksPath tools/hooks`), `rom.sha1` pinned (4 dumps), build.py + tests/test_text_patch.py identity test (base JP + `patches/hikago_v0.3_text.bps` == English v0.3 sha1), mesen (MesenQA AppImage + vendored dotnet 10.0.15), gba_bios, smoke boots the original ROM (KONAMI splash, frame 540).
- Recon head start: existing patch is open source — its release material lived in `docs/re/hikago/`
  (hikago.xml = all strings + pointer addresses; graphics/*.bmp = redrawn labels; menu.act). Since the
  2026-11-25 history purge that tree is an untracked local input (`docs/re/upstream.md`).
- Phase 1 recon: SJIS (shift_jis) + 4-byte GBA pointers confirmed; pointer table `text/jp_ptrs2.txt`; free space 14 KB from 0x7FC748 to ROM end (the last used record is 0x7FC730+24); graphics-text survey in `docs/re/graphics.md`; leftover JP list in `docs/re/untranslated.md`.
- Phase 3 identity build: `build.py` = base JP + v0.3 bps, sha1-gated by tests/test_text_patch.py.
- Phase 4 second-set text: `tools/text2.py` (extract/insert/selftest, 5-col TSV `text/untranslated.tsv`, 103 rows incl. repoint-to-free-space when en overflows a record, pointers verified before repatch). All HUD/gallery/menu/tsumego strings translated; score templates keep full-width digit bytes in place (`Black ２４ pts`). Only remaining JP runs are 3 known false-positive mid-record junk runs (ペ機/ヂ喫/麹高メ, `+1` pointers). `build.py` now applies the text2 stage; smoke boot ok (final frame has content); round-trip + overflow tests in tests/test_text2.py.

- Phase 6 name-entry mode buttons (pass 12): 平仮名/片仮名/英数字/決定 repainted as
  HIRA/GANA, KATA/KANA, A-Z/0-9, OK. Tile map from a tile-aligned 0x20 fill sweep
  (`tools/p12_tiles.txt`), painter `tools/p12_labelpaint.py`, shipped as
  `patches/gfx_namebuttons.tsv` (472 bytes, applied by build.py with the drift assert).
  Built ROM frame is byte-identical to the approved render; patch effect confined to
  (114,144)-(235,156); smoke ok. Geometry ceiling and the shared-tile trap recorded in
  `docs/re/graphics.md` §Name-entry mode buttons.

- Phase 6 in-match tab labels (pass 13): the six 16x16 SELECT-bar tabs (パス 終局 投了
  中断 待った 初手) repainted PASS / END GAME / GIVE UP / PAUSE / UNDO / SET UP.
  Art is four chunky 4bpp tiles per label at `0x4F5980 + 0x80*k` (order TL,TR,BL,BR,
  low nibble = left pixel — byte probes `tools/p13_where.py`), painted by
  `tools/p13_tabpaint.py` (keeps plate + shading, clears only Japanese-inked pixels)
  with the new 3 px caps `gfx5x7.FONT3` at pitch 4, shipped as
  `patches/gfx_tabs.tsv` (639 bytes, 81 runs, drift assert in build.py). Verified on the
  frame-13800 shot: pixel map matches the intended canvas in all six cells; smoke ok.
- Phase 6 in-match SELECT-bar words (pass 17): the six baked 0x380 B OBJ strips from
  0x4F5D4C repaint to PASS / END / RESIGN / PAUSE / UNDO / FIRST in 5x7 capitals, centred
  on the 112x16 canvas (`tools/gfx_barwords.py` -> `patches/gfx_barwords.tsv`, applied by
  `build.py`, guarded by `tests/test_gfx_barwords.py`). Verified live: freeplay f13850
  reads PASS, match_tabs f18000 reads RESIGN (work/gfx/p17/bar_en.png, bar_en2.png).
- Phase 6 Sai's bubble sentences (pass 21): the seven baked 4bpp sentence strips - `HG\\x05`
  records reached from the action-menu node table at 0x2CDB30, payloads 0x4F7284 0x4F7BB4
  0x4F828C 0x4F8BB4 0x4F9C5C 0x4FB084 0x4FC12C - repaint to 5x7 capitals centred in the JP
  ink box, in place (`tools/gfx_bubbles.py` -> `patches/gfx_bubbles.tsv`, build.py stage,
  `tests/test_gfx_bubbles.py`; rows are drift-asserted and length-checked). Verified live on
  the built ROM: PASS THIS TURN / TAKE BACK / CHANGE THE BEGINNER SETTINGS / CONFIRM WITH
  YOUR OPPONENT / PAUSING THE GAME / I RESIGN read centred at f15400/17800/19700/20400/25500
  (work/gfx/p21/centred*.png); the unreachable "THIS MENU CANNOT BE USED RIGHT NOW." strip
  (0x4FC12C) verified by render (`tools/gfx_strippng.py`). Smoke ok. `docs/re/compose.md` (b)
  corrected - the pass-16 ten-offset list was wrong (low byte of the word-3 pointer read as
  part of the address). Re-paint a shipped stage with `tools/gfx_unstage.py`.
- Phase 6 match-setup + link-cable screens mapped (pass 22, RouteMP): `tools/routes/match_setup.txt`
  (free play -> salon -> opponent card f9400 -> send-off; stable f10600-f12000) and
  `tools/routes/multiplayer.txt` (通信設定 link menu, no partner needed; stable from f7150)
  both reach their screen cold. `docs/re/multiplayer.md` has per-label tables for 18 match-setup
  labels (0x4E6634 九路盤, 0x4E729C 黒番, 0x4EA9BC ON, 0x4E9CF4 目半, 0x4EA474 五, 0x4E9234 無,
  0x4EAABC 演出, 0x4EB0EC/0x4EB1EC/0x4EB2EC 自動/設定/OFF, 0x4E97DC+0x4E96DC+0x4E95DC 初心者設定,
  0x4E9434/0x4E94B4/0x4E9534 置き石, 0x7EF0A0/0x7EF1A0 対局開始) and the link menu (0x4F30BC/0x4F31BC/
  0x4F32D4, one right-to-left run 0x4F36FC 自宅へ戻る, Rank letters 0x06A3FC/0x06A7BC/0x06AAFC/0x06AA3C
  inside the shared plate sheet, star 0x50138C) - all live bases verified by per-tile sweep from cold.
  Traps recorded: byte-identical dead twins (0x4E8104 0x4E857C 0x4E8C84 0x4E9B6C 0x4EAEB8 0x4EF7A4
  0x4F27EC 0x4F428C 0x501974 0x727D60 0x7F0DC8 0x44D9D4) paint 0 px; `p16_objmap` under-reports
  non-square OBJ cells. Helpers: `tools/p19_layers.py`, `p19_objmap.py`, `p19_bgmap.py`.
- Phase 6 name-entry marquee (pass 23, MarqueePaint-2): the scrolling instruction band is seven
  32x16 OBJ cells (OAM entries 1-7, shared y=26, pitch 32, tile names 32+8k) reading one 224x16
  canvas stored RIGHT-TO-LEFT (chunk 6 leftmost, chunk 0 rightmost); chunk k copies verbatim into
  OBJ VRAM `0x10400+0x100*k`, i.e. the payload of the `HG\\x05` record at **0x4FD52C** - NOT the
  pass-16 lead (`0x4FD9A0-0x4FDCA0` is this same payload's chunks 4-6, 4bpp). Repaint in place:
  `tools/gfx_marquee.py` -> `patches/gfx_marquee.tsv` (12 rows of 0x100 at `0x4FD5AC+0x100k`;
  chunks 7-8 are blank in JP and EN so no row), `tests/test_gfx_marquee.py`, `docs/re/marquee.md`.
  Both messages repainted: 「名前を入力し、決定ボタンを押してください」 -> `ENTER A NAME AND PRESS THE
  OK BUTTON` (ink idx 1, the cyan we see) and 「名前が入力されていません」 -> `NO NAME HAS BEEN ENTERED`
  (ink idx 15, chunks 9-13 never reached VRAM in any run, so this half is unproven on screen).
  Verified on the built ROM, cold `tools/routes/name_entry.txt`: f5300/f5450/f5800/f6200 read
  English scrolling with the frame and the BG dither (`0x3A3E24`) and tint ramp (`0x37EFC0`)
  untouched; isolating the stage (`tools/gfx_unstage.py` -> `work/gfx/p20/no_marquee.gba`) puts
  every diff pixel in the band rows y26-40 and nowhere else. Smoke ok.

- Phase 6 match-setup / link-menu labels (passes 24-26): the 18 tile labels from the
  pass-22 tables repainted by `tools/gfx_matchlabels.py` -> `patches/gfx_matchlabels.tsv`,
  each auto-fit to the largest whole scale (3, 2, 1) inside its own cell and painted with
  body colour index 7 plus a 1 px edge at index 1, the ramp the JP kanji actually use
  (`work/gfx/p25/cur3/3x.png` vs `cur2/3x.png`, route `match_setup.txt` f11200).
  `9X9`, `FX`, `5.5`, `START` come out at 2x; `KOMI` stretches the 3 px set 2x taller.
  Label **position** is patchable too: the placement records carry on-screen x,y as two
  u16s, so `POSITIONS` rows move them - 路盤 at 0x2C984C (207,0 -> 170,0) puts `BOARD`
  under `9X9` next to its dot. Guarded by `tests/test_gfx_matchlabels.py`.
- Pass 25 (main-menu row + archive panel chrome): closed, already English in our build -
  v0.3 ships that art (`docs/re/graphics.md` §Main-menu row and archive panel chrome).
- Pass 26 follow-up (2026-11-23): `tools/p13_oam.py` decoded the OAM wrong (shape from
  attr0 bits 12-13, size from attr1 13-14, attr0 bit15 as an off flag). Fixed to the GBA
  layout - shape attr0 14-15, size attr1 14-15, shape 11b = not drawn, no disable bit,
  256-colour OBJs skipped, `--1d` for 1D mapping. Re-decoded in-match freeplay OAM:
  the right-edge HUD row (six 16x16 at y26) is RAM-built system font - no ROM blob, so
  the flagged lone `i` is a text/font-table issue, not a tile search; the vertical 対局
  plate is BG (no OBJ covers it); the right-column name/stat rows do match ROM
  0x6D094-0x715FC. Notes: `docs/re/graphics.md` §OAM decode fixed.

- Pass 35 (archive title `gfx.archive.records` fixed, 2026-11-24): the RECORDS title now
  reads crisp near-black on the settled panel (`crt_record.txt` f13000). Two shipped bugs:
  the pass-33 rows were written with the **planar** default while these runs are **chunky**
  (`atlas_codec`), so the letters rendered as dashes; and the ink index was chosen from a
  f9500 palette dump that this screen remaps. Probe on the settled panel: OBJ bank 0 acts as
  a grey ramp, 8 -> lum 41 … 15 -> 255. Repainted chunky, `3x6` at `--scale 2 --sy 2`
  (54x12 in the 62x16 slot), `--fg 8 --bg 0`; rows swapped into
  `patches/gfx_labels.tsv` (assert `old` matches the unstaged build), regenerated from
  `tools/gfx_unstage.py` output as usual. Restoring JP's two runs pinned the site to bbox
  (90,8)-(151,24). Title crop JP vs EN: min 41 / 356 dark px against 41 / 292. Notes:
  `docs/re/graphics.md` §Archive title: the rows were planar; probe art in `work/gfx/p35/`.
- Pass 69 (bulk compliance pass closed, 2026-11-27): shipped v0.3 copy to Western name order. 9 JP-order
  strings in the v0.3 corpus; 5 were already overridden (two of those rows re-shipped JP order - rows 160/3335
  fixed), 4 new in-place fixes through the third text stage `text/compliance.tsv` (`0x2706c0`, `0x2738f0`,
  `0x275020`, `0x275f86`). The `Tsitsui` speaker tag ships in the ROM at `0x315e2d` (glossary said xml-only -
  wrong; corrected). Case audit: 0 ALL-CAPS v0.3 sentences, class consistency holds. `tools/text2.py` +
  `tools/audit.py` moved to cp932 (the `0x8740/41` control pairs break strict shift_jis). Standing gate:
  `tools/compliance.py` + `tests/test_compliance.py`, 0 violations.

## In progress
- **Closed (pass 121, 2026-12-09)**: LessonRoute - lesson panel unreachable by key route (story
 intro-locked; `tools/routes/lesson_panel.txt` documents the tour), ルール band glyphs not in the
 ROM atlas; the band's runtime container lead (`0x2D5150-0x2D5164` -> 0x5364BC/0x4492CC/
 0x48CD94/0x324890) and the three unblocks are in `docs/re/graphics.md` §Rules band.
- **Shipped (2026-12-08)**: OptionsClean - equal-length underlines via the free-space trampoline
  hook (pass 106, design `docs/re/underline-blit.md`) plus a grid-line edge palette probe;
  WbReword - W/B notation/tutorial reword through the proven relocation path (pass 107, 353 rows).
  Closed this wave: TilemapDecode + TilemapClose (pass 105: bar = BG1, tilemap runtime-written,
  no stage reaches it; bgmap clamp + map base fixed), KifuName (printer-path hook falsified
  on-screen, ruling 39 stands), UnderlineHook (no CPU blit to intercept), ToneReview + TextFix
  (pass 103), and the v0.7 cut - verified and published same day.
- **Closed (pass 84, 2026-11-29)**: the rule-16 audit is finished - every redrawn surface is either a green
  row in `docs/qa/pillboxes.tsv` or a documented exception, and the last offender (the link dialogs' READY
  caption, 3 px left) is fixed and measures 7/8.
- **Rule-16 audit, passes 80-81: six surfaces green** (`pillalign.py` exit 0 on JP and EN in identical
  rects): options panel (pass 80, one column indent, JP-era ink cleared), `ms_*` ring digits (the one real
  offender - the 9/13/19 values hugged the shared cell boundary, `6f13f05`), `bw_word` SELECT bar,
  `pn_top`/`pn_bot` side panel, six SELECT-bar tab cells (OAM-derived rects, ink index 7 = FFFFFF
  pixel-proven), `pd_OK` name-entry confirm cell, `pl_GAME` plate strip. No surface needed art or engine
  work. New proven route: the name-entry pad is reached by `tools/routes/name_entry.txt` f6380 - the
  `name_decide`/`name_softkeys` routes never open the pad.
- Coordinator pins: **done at the 2026-11-29 release rebuild** - the kana counts needed no re-pin
  (`tools/qa_kana.tsv` 19 shots, counts match on the current build; there is no
  `tools/qa_baseline.tsv` in this repo, the 2504 px figure was a JP|EN diff count, not a gate), and
  `dist/hikago_en_gfx_addendum.bps` is re-cut over passes 80-81.
- Scene lettering (tatami-room hanging scroll, club-room 将棋部 banner and blackboard,
  located in `docs/re/chrome.md`) is background signage/prop art: KEPT Japanese per
  decisions.md #8, flag to the user if they want it redrawn.
- Done (pass 23 follow-up): the marquee's second message - `NO NAME HAS BEEN ENTERED` - is reached
  by `tools/routes/name_warn.txt` (name entry starts with two kana: press B three times to empty
  the field, walk to OK, press A), resident in the slot from f7700, whole sentence legible at
  f8400; its ink index went 15 -> 9, JP's body yellow rather than JP's outline orange. Two cold
  runs of the route diff 0 px. `docs/re/marquee.md` §Message B.
- Closed (pass 93, 2026-12-06): the link menu's BG-layer slice this bullet queued was already
  English in the build. The cyan dialog block was painted by pass 32 (`patches/gfx_link_dialog.tsv`,
  wired in `build.py`'s `GFX_STAGES`) and its sibling records lettered in passes 61/64; the
  name-plate kana no longer draws as kana - ruling 36's AZ keypad side effect renders the default
  placeholder `A A` (the glyph bank `0x093304+0x80` itself stays out-of-scope per pass 59).
  Measured at f7970 of `tools/routes/multiplayer.txt`: the JP|EN diff is four label bands and
  nothing else, kana ink 0 (`tools/qa_kana.tsv`); the battery shot is byte-identical to the
  cold-run shot. Entry
  `docs/passes/pass-93-2026-12-06-the-link-menu-s-queued-bg-layer-slice-was-already-closed-measured-nothing-painted.md`.
- Out of scope, verified: the 23 location/mode labels (`hikago.xml <graphics>`,
  0x7e8948-0x7ee988) already render English in our build - the v0.3 BPS carries that art.
  Done: the archive screen (pass 6, `p6_labels.py`), the options screen labels
  RENAME / ERASE DATA / END (pass 8), and the name-entry mode buttons (pass 12). The options result kills the "art is staged into RAM
  at boot / HG type-03 codec" theory for menu chrome: those labels were plain BG tiles from
  a compressed atlas run, found by a **cold-boot bus-read sweep**. Same recipe for the rest —
  `docs/re/graphics.md` §Options labels.
- Resolved, not a text bug (pass 25, `HudLabel`): that label is the **name record** ROM
  `0x679F8` (JP `藤崎あかり` -> EN `Akari`, `text/script.tsv` row 53, pointer `0x67888`) — the
  `hikago.xml` candidates `GA` @0x27e574 / `GAME` @0x27e58c are rejected. The 5 name glyphs are
  8x8 OBJs at x193/201/209/217/225, y71, **OBJ priority 3**, behind BG1 (priority 0, opaque to
  x226): only the 5th cell shows and only ~6 px of it. Byte probes on `0x679F8` (`Akarz`,
  ` Akar`, `Z`) prove the visible glyph is always the string's 5th character and that a shorter
  string lands entirely under the art, so **no English word of any length can read in that slot** —
  JP shows one glyph (`り`) for the same reason, nothing regressed. Proof: `work/qa/hud/label_cmp.png`
  and `label_cmp_mesen.png` (JP | EN at f13400), `tools/p24_layers.py`, `p24_poke.py`,
  `p24_hunt.py`; write-up `docs/re/text.md` §In-match right-panel top label. Making the name
  readable means a code patch (OBJ priority/position), out of text scope and a JP-visible change.

## Next
- **Potential improvements (user ack 2026-12-06, not started unless noted)**: (1) route the
  unverified screens: credits and the save-present kifu list have battery rows since pass 96
  (`credits` f46500, `kifu_saved` f33000/43500); the ending marquee is **measured inert** -
  `tools/routes/p100_marquee.txt` tries b/start/select/a/double-a/held-b/start-again with ten
  byte-identical shots, on top of pass 96's three variants: `docs/re/ending-marquee.md` records
  it as dormant art with no known tile range, so no battery row and no text-index row until some
  flow reaches it; (2) end-to-end long custom name through the 5-cell Name/Rank row (pass 92 in
  flight);
  (3) adopt the shared `gfx_canvas` preview in the repaint loop - landed as `tools/gfx_preview.py`
  this session; (4) tone review of shipped dialog against `glossary.md` and TRANSLATION-RULES -
  **done, pass 103** (25 finding groups, 85 rows);
  W/B chip and turn strings: **measured 2026-12-07, closed no-action** - `match_start` shots at
  f15000/30000/45000 (`work/qa/chips/`) show the in-match panel as drawn stone chips plus
  name/PRISONERS/MOVES rows and no W/B glyph anywhere, so the chip rows (script.tsv 10/11, 36/37,
  stay in the wb queue - reword **in flight as the WbReword slice (pass 107)** now that
  relocation is proven (pass 101). The in-match name row shows the same single token
  ("Akari") - a second field of the ruling-39 family the KifuName slice does not cover.
  (6) equal-length option underlines: **in flight as the OptionsClean slice (pass 106)** - the
  blit-table RE (pass 102) and the tilemap decode (pass 105) both closed negative for stage
  edits, so the design on the table is the free-space trampoline hook
  (`docs/re/underline-blit.md`); the same slice probes the grid-line edges for palette-stage
  reachability; per-row alignment ships in the meantime (OptionsArt);
  (7) stone-count notation rows (`1W cannot escape...`) and the `at B` diagram row: **in flight
  as the WbReword slice (pass 107)** through the proven relocation path; what remains stays
  documented with its reason (free-area overflow vs field geometry).
- (8) the kifu summary name row field: widen the band or shrink the row font so full western-order
  names fit - `Akari Fujisaki` is 14 chars against the measured ~12.6-char field (pass 98, ruling 39) -
  engine slice **closed negative**: pass 100 proved no ROM byte carries the clip or a scale flag
  (the width lives only in the wram row table, rebuilt per-frame), and the follow-up's code hook
  was **falsified and withdrawn** - a minimal trampoline on the printer path (0x285BE) blacks out
  the name-entry screen (mechanism unknown; suspect a runtime check or copy of the code window),
  so any engine attempt must solve that blocker first. Ruling 39 stands; the withdrawal addendum
  lives in the pass-100 entry and `docs/re/kifu-name.md`.
- Slice status: underline RE delivered pass 102 (hook-only); the hook build (widen RENAME/END to
  the 152 px of ERASE DATA, procedural bar fill) is dispatched as a follow-up to UnderlineRE3.
  Its stage rows ship in a new `patches/gfx_underline_hook.tsv` (the coverage gate exempts
  `*_hook.tsv` stages); the coordinator adds the build.py stage line at commit time.
- **Open defect (pass 96, still open in v0.5): the kifu summary's name row shows given names only**
  (EN "Akari" where JP reads the full name). Mechanism corrected 2026-12-07 (pass 98): the row draws
  ONE NUL-terminated string - the EN copy in place at the JP slot `0x679f8` - through the record
  pointer at `0x67888` (repoint proof: a relocated string moves the drawn name,
  `work/gfx/p98/scratch_gba_f043500.png`); there is no second surname field. The row font is ~11 px/char
  and hard-clips at the band edge x≈184 with the name starting x≈45: a ~12.6-char field, so
  `Akari Fujisaki` clips mid-word and no full western-order name fits any of the four long names.
  Ruling 39: keep v0.3's single-token names (they mirror how the source calls the cast); widening the
  field or shrinking the row font is the engine slice, queued as improvement (8). (JP's black row is
  the placeholder あ, EN "A" - faithful, not a bug.) Proof:
  `work/gfx/p97/Hikaru_no_Go__{English,Japan}__gba_f043500.png`, same `kifu_saved` route.
- **RESOLVED (pass 84): the pass-82 "odd-x raster" bug was inverted - `tools/gfx_atlas_text.py` IS the stage
  contract at any line x.** The tool and `tests/test_gfx_linkmsg.py`'s painter are the same functions; they
  agree byte for byte at `--line 68,63` as well. What differed was the *input ROM*: `roles()` reads the ink
  and outline palette indices out of the ROM it is handed, so running the tool over the already-lettered
  build (the usage printed in the tool's own header) resolves different colours than the test, which undoes
  every stage row first. Feed it the image the stage starts from: `tools/gfx_stage_revert.py` (new tool),
  paint, then `tools/gfx_diff2tsv.py --base` that same image. The 3 px READY centring shipped on that recipe
  (80 rows / 1,210 B, was 77 rows) and measures `pl_LINKSTARTABLE` 7/8 in `docs/qa/pillboxes.tsv`.
  `tests/test_gfx_linkmsg.py::test_the_rows_are_the_tools_output_on_the_reverted_image` now runs the tool that
  way for every link record and demands the shipped tiles, so a hand-moved row fails.
- **RESOLVED (pass 90): bold/legible options words** - the bold ships as in-place dilation of the
  shipped thin masks (`gfx_bandtext.py --bold`), not a re-typeset stamp: the bold footprint is wider
  than the mapped atlas cell, so re-typeset geometry drifts into the gaps and clips (pass 87's
  attempt, reverted); dilation keeps every glyph's geometry and fills the ink.
- **RESOLVED (pass 89): name-entry OK not centred / overhangs the cell border** - the button face
  is not in the HG-04 record at all: it is 8bpp chrome in 0x40 blocks (`0x3E26E4`-`0x3E2F64`,
  `0x3DF024`-`0x3DF824`), so `gfx_bandtext --bpp 8` stamps `OK` centred on the face (ink
  x212-227 / y133-145) and the 8 CONFIRM tiles of `0x3E9044` blank, removing the overhang.
  `patches/gfx_okcenter.tsv`; entry
  `docs/passes/pass-89-2026-12-06-the-ok-button-face-is-8bpp-chrome-and-the-centred-label-lands.md`.
- **RESOLVED (pass 88): dark grid lines on the options background** - the strays and the
  too-dark lines are one ink byte (52) inside the shared plate sheet `0x5E90C0-0x5EC080`;
  `patches/gfx_plategrid.tsv` rewrites them per tile to that tile's majority face byte, keeping
  each tile's gradient step. The 8 px plate texture is the game's art and stays.
- **OPEN BUG (user report 2026-12-08, still open at v0.7.6): options DATA / ERASE DATA - the
  top row of the A is missing.** inkcheck proves the missing ink objectively; four fix routes
  died on measurement (pass 118 entry: no cell map in circulation contains the apex cell, the
  boot-probe sweep sees no JP↔build ink above y65, the marker scratch shows no marker rows at
  the cell grid, and a fresh vramfull holds the staged word tiles with zero map/OAM refs).
  Next probes: boot DMA trace of the word tiles, per-frame BG fetch windows, finish atlasgrid.
- **OPEN BUG (user report 2026-11-28): softlock when changing a setting in the freeplay
  setup. NOT reproduced on the English build** (pass 74): `tools/routes/p74_all.txt` changes EVERY
  value (handicap, komi, board, FX, each committed), starts the match - live game at f30000,
  SELECT opens, Cancel works (`work/qa/p75soft/strip.png`). Awaiting the user's exact steps
  (which value, which mode) before any engine/text hunt continues.
- Ruling 36 (name keypad): DONE - engine slice pass 70, dead plates dropped pass 71, confirm cell
  lettered `OK` pass 75, plates blanked flat on the record grid pass 76.
- **Name-plate cap watch (game 2 pass 84, 2026-11-29)**: game 2's name plates draw NOTHING past 10
  characters (plate-spec table `0x086C2F00`, index `2*(cells-1)+plate`). Game 1's Name/Rank row is
  left-anchored and *clips* at 5 cells instead (pass 36 byte probes) and no spec table is located here,
  so that cap is not proven to apply. Nothing shipped is affected: the long forms `Akira Touya` /
  `Akari Fujisaki` / `Hikaru Shindou` (11/14/14 B, `text/untranslated.tsv:18-20`, literals
  `0x144B1C/0x144B0C/0x144B08`) have no `text/script.tsv` row, so no stage writes them, and
  `crt_record` f13000 draws the code-generated `A A` (`work/qa/g1name/`). If those queue rows ever
  ship, use rules-1 rung 2 (`Akira`/`Akari`/`Hikaru`); the kifu list that would show them needs the
  save-present route variant pass 50 says is missing. Cross-game detail:
  `../hikaru2/docs/re/kinship-with-game1.md` 2026-11-29 section.
- Bulk compliance pass (decisions.md 32/33/34): DONE in pass 69 - the 9 v0.3 JP-order strings are fixed,
  `tools/compliance.py` keeps the gate (name order + Avoid spellings over the v0.3 corpus and our stages).
- Archive title (`gfx.archive.records`) is fixed and shipped (pass 35) - if a future pass
  repaints it, regenerate chunky from `tools/gfx_unstage.py` output and probe the *settled*
  panel for the ink ramp, not a mid-frame palette dump.
- Phase 6 chrome, per screen: cold route to the screen (`tools/routes/`), `atlasmap.py`
  over candidate ROM runs -> `atlasgrid.py` for the cell map -> `gfx_labelbands.py` to repaint
  (or `gfx_labels.py` for OBJ/atlas-block cases). No open rows left: the in-match top-right 対局
  plate the pass-15 note left open is painted (`gfx.hud.tsumoji`) and reads `GAME` in the current
  battery shot `work/qa/shots/freeplay_en.png` (crop `work/qa/p64/plate_en.png`).
- Where the art is complete 8x8 BG tiles, skip the atlas pass: sweep with
  `mgba_sweep.py --step 0x20 --set 0xFF`, map cells from the diff bboxes and repaint with
  `gfx_labelpaint.py`, whose `FACES` table places any word at any pixel position the
  sweep map covers (`docs/re/graphics.md` §Name-entry mode buttons).
- Done (pass 24): match-setup and link-cable tile labels - 18 rows, `tools/gfx_matchlabels.py` ->
  `patches/gfx_matchlabels.tsv`, last entry in build.py's gfx stage tuple. Match setup reads
  AUTO SETUP OFF / FX ON / 9X9 BOARD / GAME / START / BLACK / 5.5 KOMI / BEGINNER SETUP /
  HANDICAP NONE; the link menu reads LINK SETUP / CONNECT / RETURN HOME. 演出 -> `FX` (11 px in
  the 3 px family `gfx_font.FONT3`
  (15 px in a 16 px cell), 初心+心者+設定 -> one contiguous run `BEGINNER` (0x4E96DC +0x300) plus
  `SETUP`. House rule pinned in the test: no hyphen in any painted line, EN pixels inside an
  explicit EN box. Verified on the built ROM (sha1 1ef4915e) at f11200 / f7970 against the JP base
  and against the same build with the stage unstaged: 9147 px and 2702 px changed, nothing outside
  the label cells, `AUTO` measured at x7-29 so not clipped (the earlier `UTO` was a crop artifact).
  Regenerate the rows ONLY from the unstaged image (`tools/gfx_unstage.py`) - running the painter on
  the built ROM bakes English into `old_hex`.
- Done (pass 26): the pass-24 match/link labels are **enlarged and re-coloured** to the
  JP weight, and one label was **moved on screen by patching its OBJ record**. Painter
  changes (`tools/gfx_matchlabels.py`): the JP ink box (rec[4]) is now only the eraser -
  the English may use the whole cell (rec[8], default = full canvas) - and it picks the
  largest whole-number scale that fits (1 px letter spacing first), centres in the cell,
  paints the body at palette index 7 (kanji body: white on the menu bank, yellow on the
  two centre buttons) with a 1 px edge at index 1 (darkest ramp entry), and stretches the
  3 px `FONT3` set 2x taller so `KOMI` fills its 16x32 cell instead of sitting 6 px high.
  Same ramp, same look as the OFF/ON art the ROM already draws in Latin.
  `POSITIONS` (same tool, rows 19+ of the TSV) patches the u16 x,y pair inside a
  used-OBJ placement record: the 路盤 cell moved (207,0) -> (170,0) so `BOARD` sits under
  `9X9` beside its board-size dot (148,36) instead of 45 px away in the corner. Verified
  cold (`tools/routes/match_setup.txt` f11200, `work/gfx/p25/cur3/`): 9X9/FX/5.5/START at
  2x, BLACK/SETUP/HANDICAP/AUTO/RETURN HOME at 1x, nothing else on screen changed.
  Limit: OBJ text can only be painted inside the run's own canvas (its tile count); a
  word that needs more room than the cell has must reuse a bigger run or a code patch.
- Done (pass 26): name-entry mode buttons - `HIRA`/`KANA`, `KATA`/`KANA` (was HIRA/GANA:
  the second line must read as a word, not the tail of one), `OK` now centred vertically
  in its face. `gfx_labelpaint.py` regenerated `patches/gfx_namebuttons.tsv` (101 runs,
  460 B); cold `name_entry.txt` f6300, crop `work/gfx/p25/name_en2/btn.png`.
- Unproven by design: the other value states. Arrows on the setup screen change no cell (frame diffs
  f12400-16120, `work/gfx/p23/cyc*/`) and the first A press starts the match, so 十三/十九 board
  sizes, komi other than 五目半, handicap counts under 無 and 白番 have never been seen on screen -
  they may not be reachable from this screen at all. Pass-24 leads are in `docs/re/multiplayer.md`:
  label records listed in a pointer table at 0x2C7F90-0x2C8178; board size stacked as 九 / blank 4x4
  / 三 / 十 (0x4E6A74, 0x4E6C74, 0x4E6E74, 0x4E7074) so 十三/十九 need the never-swept cell cleared
  first; komi number cell = 32 px digit family at 0x4E9A74-0x4EA674 on a non-uniform stride; the
  records at 0x4E7E9C-0x4E9204 are the dead-twin family.
- Closed, nothing to paint (pass 25): the main-menu row and the archive panel chrome are already
  English. `start`/`option` are Latin letters in the JP base itself; the seven mode + sixteen
  location banner labels (`hikago.xml` 0x7E8948-0x7EEDE8) ship English from the v0.3 BPS
  (`tools/gfx_locsheet.py` JP|EN sheet) and a sentinel probe shows the room hub draws none of
  them; the hub's own labels are bubble text and its monitor-desktop "labels" are 3-4 px
  pseudo-text. The archive panel is reachable cold (`tools/routes/archive.txt`, stable f8400)
  and its JP->EN diff is 5417 px confined to the RECORDS title, the three text stat rows and the
  DETAILS/GAMES/END buttons. Its deeper gallery tabs (Rank/Gallery/Events/Chibi) are gated
  behind an empty record list - `tools/routes/record_details_keys.txt` parks the glove on 個別データ
  (drawn dimmed) and A is inert - and their names are text rows, not tile art.
  `docs/re/graphics.md` §Main-menu row and archive panel chrome has the evidence and the dead ends.
- Warp nav works for mGBA `.ss0` states after all: `tools/mgba_warp.py ROM STATE --route R
  --shot F [--save S.ss0]` warps then drives keys (looker only - the state freezes RAM, not the
  ROM; confirm edits cold). The Nov-21 `*.mstate` files are MSS v1 and still reject.
- Phase 8 QA (pass 18, done for what is routable): `jp_left.py --sjis --gba-ptrs` on the
  build = 0 reachable JP runs; `tools/qa_shots.py` (now shooting `qa_tour.SCREENS`' stable
  frames) and the visual-QA read of those pairs - see pass-18 section. `textcover.py` is
  N/A: this harness has no TEXT-address hook, the drawn-text gate is `qa_shots.py`.
  Next gate = user playtest.
- Phase 9 release: bps (patch + README zip only).

## Pass log
One file per entry, listed below; `grep -rn "pass 49" docs/passes/` finds one by number. A new entry is a new file (heading slugged, lowercase) plus its line here - `python3 tools/splitstatus.py --check` fails on a file that is missing from the list or missing from disk.

- docs/passes/recent-committed-0d4c0110.md
- docs/passes/recent-retro-fixes-pass-16.md
- docs/passes/open-bugs.md
- docs/passes/2026-11-21-pass-4-main-session-atlas-crack-attempt-not-cracked.md
- docs/passes/2026-11-21-pass-5-main-session-static-re-of-0x3c1e00-confirmed-dead-worker-re-dispatched.md
- docs/passes/2026-11-21-pass-6-main-session-archive-screen-cracked-and-shipped.md
- docs/passes/2026-11-21-pass-7-main-session-chrome-label-hunt-method-wall-documented.md
- docs/passes/2026-11-22-pass-8-main-session-options-screen-labels-redrawn-rename-erase-data-end.md
- docs/passes/2026-11-22-pass-9-main-session-name-entry-screen-blocked-documented.md
- docs/passes/2026-11-22-pass-10-main-session-deterministic-screen-rom-mapping-codec-delegated.md
- docs/passes/2026-11-22-pass-11-main-session-hg03codec-label-atlas-cracked-banner-codec-cracked.md
- docs/passes/pass-10-2026-11-22-session-3-name-entry-label-wall-correction-and-method.md
- docs/passes/pass-12-2026-11-22-v0-3-census-scene-label-closure-mgba-flow.md
- docs/passes/pass-13-2026-11-22-in-match-action-bar-located-to-the-tile-family.md
- docs/passes/pass-14-2026-11-22-tab-labels-fixed-block-to-obj-copy-is-skewed-4-bytes.md
- docs/passes/pass-15-2026-11-22-select-bar-word-and-column-re-not-yet-painted.md
- docs/passes/pass-16-2026-11-23-sentinel-mapper-real-save-states-chrome-compose-re.md
- docs/passes/pass-17-2026-11-23-select-bar-words-painted-savestate-gitignore.md
- docs/passes/pass-18-2026-11-23-qa-battery-fixed-to-shoot-real-screens-visual-qa-over-it.md
- docs/passes/pass-27-2026-11-23-one-machine-readable-text-index.md
- docs/passes/pass-29-2026-11-23-tool-names-cleaned-plate-hunt-narrowed.md
- docs/passes/pass-30-2026-11-23-plate-label-shipped-shared-tools-pinned-by-tests.md
- docs/passes/pass-31-32-2026-11-24-link-cable-dialog-message-cracked-and-shipped.md
- docs/passes/pass-33-2026-11-24-archive-title-contrast-re-tools-calibrated-the-wall-is-withdrawn.md
- docs/passes/pass-34-2026-11-24-archive-title-contrast-the-colour-path-is-measured-the-wall-was-a-probe-artifact.md
- docs/passes/pass-36-2026-11-24-gallery-name-rank-row-two-live-bugs-and-the-field-is-5-cells.md
- docs/passes/pass-37-2026-11-24-whole-build-byte-audit-duplicate-text-rows-full-visual-re-audit.md
- docs/passes/pass-38-2026-11-24-the-ranked-match-path-is-mapped-cold-rank-up-banner-still-unseen.md
- docs/passes/pass-39-2026-11-24-the-color-cell-reads-white-komi-handicap-values-and-the-ring-titles-stay-open.md
- docs/passes/pass-40-2026-11-24-ring-titles-sourced-the-pad-words-are-tile-art-not-runtime-text.md
- docs/passes/pass-41-2026-11-24-the-rank-up-banner-wall-is-an-unidentified-sram-rank-field.md
- docs/passes/pass-42-2026-11-24-ring-pad-titles-and-pad-entries-painted.md
- docs/passes/pass-43-2026-11-24-komi-handicap-value-canvases-mapped.md
- docs/passes/pass-44-2026-11-24-rank-up-banner-lettered-in-game-proof-still-blocked.md
- docs/passes/pass-45-2026-11-24-komi-handicap-value-canvases-lettered.md
- docs/passes/pass-46-2026-11-24-beginner-page-labels-mapped.md
- docs/passes/pass-47-2026-11-24-beginner-setup-page-lettered.md
- docs/passes/pass-48-2026-11-24-handicap-pad-title-lettered.md
- docs/passes/passes-45-48-built-and-verified-coordinator-2026-11-24.md
- docs/passes/playtest-build-handed-to-the-user-2026-11-24.md
- docs/passes/savestate-bridge-two-new-surfaces-mapped-coordinator-2026-11-24.md
- docs/passes/passes-49-51-built-and-verified-coordinator-2026-11-24.md
- docs/passes/pass-53-rank-hunt-2026-11-25-the-sram-layout-and-pass-50-reversed.md
- docs/passes/pass-54-rank-hunt-2026-11-25-the-sram-field-map-and-the-banner-s-spawn-site.md
- docs/passes/pass-55-rank-hunt-2026-11-25-the-banner-renders-the-map-was-backwards-and-rank-down-is-still-jp.md
- docs/passes/pass-57-side-panel-2026-11-25-a-cold-route-and-the-kana-s-real-source.md
- docs/passes/pass-56-rank-down-bubble-2026-11-25-lettered-on-screen-behind-the-poke.md
- docs/passes/pass-58-free-play-side-panel-2026-11-25-the-pool-packing-decoded-both-boxes-lettered.md
- docs/passes/pass-59-link-atlas-classification-2026-11-25-the-last-two-open-rows-resolve.md
- docs/passes/passes-56-58-integrated-coordinator-2026-11-25.md
- docs/passes/pass-60-link-atlas-tail-2026-11-25-the-band-closes-at-0x3c5a34-two-more-dialog-records-surface.md
- docs/passes/shot-audit-2026-11-25-the-catalogue-is-complete-against-every-screen-we-can-route.md
- docs/passes/pass-61-integrated-coordinator-2026-11-25.md
- docs/passes/pass-62-the-link-dialog-record-table-2026-11-25-agent-linkrecords-static-only.md
- docs/passes/pass-63b-the-setup-and-interrupted-data-link-dialogs-2026-11-25-agent-linksaved-landed-by-the-coordinator.md
- docs/passes/pass-63a-the-connection-status-and-link-error-dialogs-2026-11-25-agent-linkpair-landed-by-the-coordinator.md
- docs/passes/retro-pass-2026-11-25-the-harness-not-the-art.md
- docs/passes/purge-2026-11-25-upstream-files-and-screenshots-out-of-git.md
- docs/passes/pass-64-2026-11-25-the-last-link-dialog-record-friend-registration-painted-and-landed.md
- docs/passes/shared-tool-package-seeded-submodule-and-port-backs-2026-11-25.md
- docs/passes/shared-tool-extraction-landed-2026-11-25.md
- docs/passes/pass-65-2026-11-26-the-boot-seam-adopted-and-the-seam-inventory-comes-home.md
- docs/passes/pass-66-2026-11-27-the-final-14-rule-copy-set-binds-the-shipped-v0-3-strings.md
- docs/passes/pass-67-2026-11-27-the-on-off-value-canvases-letter-at-their-siblings-size.md
- docs/passes/pass-68-2026-11-27-name-entry-the-mode-machine-is-mapped-no-data-only-boot-on-a-z-exists.md
- docs/passes/pass-69-2026-11-27-bulk-compliance-western-name-order-for-shipped-v0-3-strings.md
- docs/passes/pass-70-2026-11-27-ruling-36-shipped-the-name-entry-keypad-boots-on-a-z-data-only.md
- docs/passes/pass-71-2026-11-27-the-dead-mode-plates-dropped-the-release-becomes-a-v0-3-addendum.md
- docs/passes/pass-72-2026-11-28-options-band-recentered-the-underlines-returned-to-the-jp-bytes.md
- docs/passes/pass-73-2026-11-28-the-art-pass-boot-probes-move-into-the-package-atlasmap-runs-through-the-mgba-seam.md
- docs/passes/pass-74-2026-11-28-the-records-panel-label-ships-in-slot-as-tsum-the-pointer-table-was-a-literal-pool.md
- docs/passes/pass-75-2026-11-28-the-confirm-cell-letters-ok-and-the-sweep-grid-is-corrected.md
- docs/passes/pass-76-2026-11-28-the-dead-plates-blank-flat-the-chrome-drop-is-deleted.md
- docs/passes/pass-77-2026-11-29-the-kana-ink-gate-is-pinned-counts-not-zero.md
- docs/passes/pass-78-2026-11-29-the-savestate-bridge-moves-into-the-package.md
- docs/passes/pass-79-2026-11-29-the-kana-survivors-are-re-read-tile-by-tile-and-the-montage-tool-moves-into-the-package.md
- docs/passes/pass-80-2026-11-29-options-labels-sit-on-one-indent-the-pillalign-table-lands.md
- docs/passes/pass-81-2026-11-29-the-rule-16-pill-audit-measures-every-redrawn-menu-plate.md
- docs/passes/pass-82-2026-11-29-the-link-dialog-captions-join-the-pill-table-and-the-ready-line-sits-three-pixels-left.md
- docs/passes/pass-83-2026-11-29-the-release-chain-re-cuts-the-addendum-on-its-real-base.md
- docs/passes/pass-84-2026-11-29-the-odd-x-raster-was-never-broken-the-painter-needs-the-reverted-image.md
- docs/passes/pass-85-2026-12-05-the-dead-kana-cells-can-never-hold-the-cursor-and-the-mgba-freeze-hazard.md
- docs/passes/pass-86-2026-12-05-the-three-options-underlines-are-rectangularised-and-the-zero-ink-diff-proved-the-record.md
- docs/passes/pass-87-2026-12-05-the-bold-footprint-clips-at-the-cell-edge-and-the-ok-cell-has-no-upper-tiles.md
- docs/passes/pass-88-2026-12-06-the-plate-strays-become-the-tile-face-and-the-komi-label-goes-dark-without-its-edge.md
- docs/passes/pass-89-2026-12-06-the-ok-button-face-is-8bpp-chrome-and-the-centred-label-lands.md
- docs/passes/pass-90-2026-12-06-the-bold-arrives-as-in-place-dilation-because-re-typeset-geometry-drifts-into-the-gaps.md
- docs/passes/pass-91-2026-12-06-the-data-glyph-the-end-bar-offset-and-the-plate-face-strays-and-the-sheet-that-is-not-plate.md
- docs/passes/pass-92-2026-12-06-the-kifu-labels-paint-in-a-grey-ramp-and-every-tile-has-a-twin.md
- docs/passes/pass-93-2026-12-06-the-link-menu-s-queued-bg-layer-slice-was-already-closed-measured-nothing-painted.md
- docs/passes/pass-94-2026-12-06-the-kifu-words-drop-to-the-face-centre-and-the-row-2-gap-pins-the-end-rect.md
- docs/passes/pass-95-2026-12-06-the-text-audit-becomes-a-tool-and-the-whites-arrive-without-a-repoint.md
- docs/passes/pass-96-2026-12-06-three-coverage-blind-spots-the-end-button-never-opens-and-the-name-row-never-clips.md
- docs/passes/pass-97-2026-12-07-the-underline-is-five-rows-in-two-tile-rows-and-the-record-has-no-cells-beyond-the-bar.md
- docs/passes/pass-98-2026-12-07-the-name-row-is-one-string-through-a-record-pointer-and-the-band-edge-clips-at-twelve-chars.md
- docs/passes/pass-99-2026-12-07-the-seventeen-rule-audit-classifies-every-finding-and-twenty-two-rows-get-capitalized.md
- docs/passes/pass-100-2026-12-07-the-name-clip-is-the-runtime-row-geometry-and-no-rom-byte-carries-a-scale-flag.md
- docs/passes/pass-101-2026-12-07-the-pointer-encoding-is-proven-for-every-row-and-bulk-relocation-is-safe-at-4-byte-aligned-destinations.md
- docs/passes/pass-102-2026-12-07-the-underline-span-is-runtime-bounded-so-equal-lengths-need-a-hook-not-a-patch.md
- docs/passes/pass-103-2026-12-07-the-tone-review-lands-and-the-opponent-select-keeps-its-honorifics.md
- docs/passes/pass-105-2026-12-08-the-options-underline-is-bg1-and-bg1-s-tilemap-is-runtime-written-so-equal-lengths-stay-hook-only.md
- docs/passes/pass-106-2026-12-08-the-underline-hook-s-cave-is-consumed-by-text-and-the-grid-palette-is-a-clean-gradient-so-both-slices-close-negative.md
- docs/passes/pass-107-2026-12-08-353-w-b-rows-relocated-to-white-black-and-the-free-zone-is-now-full.md
- docs/passes/pass-108-2026-12-08-the-grid-strays-interpolate-onto-their-line-ramp-and-the-face-stripes-become-the-tile-face.md
- docs/passes/pass-109-2026-12-08-the-white-ticks-are-ten-plategrid-rows-that-painted-face-over-the-line-tiles.md
- docs/passes/pass-110-2026-12-08-the-w-b-field-cap-is-the-packer-s-packing-539-rows-can-widen-in-place-but-no-tsumego-route-ships-nothing.md
- docs/passes/pass-111-2026-12-08-person-demonstratives-and-the-name-token-are-not-the-same-question.md
- docs/passes/pass-112-2026-12-08-the-options-strays-are-a-cross-outline-in-the-bg2-plate-and-69-tiles-retouch-it-out.md
- docs/passes/pass-113-2026-12-08-the-free-zone-had-no-contiguous-block-left-repack-it-and-the-options-bars-go-uniform.md
- docs/passes/pass-114-2026-12-08-yellow-speaker-names-fit-in-two-percent-and-the-resign-dialog-family-was-broken.md
- docs/passes/pass-115-2026-12-08-the-cart-grew-to-16-mb-yellow-speaker-names-and-the-white-black-reword-both-landed-on-it.md
- docs/passes/pass-116-2026-12-09-honorifics-come-out-and-the-speaker-accent-gets-its-text-index-row.md
- docs/passes/pass-117-2026-12-09-the-apex-dash-is-a-jp-remnant-and-a-solid-marker-block-hides-which-record-a-cell-uses.md
- docs/passes/pass-118-2026-12-09-the-options-word-layer-is-in-no-map-and-the-apex-cell-is-in-no-probe.md
- docs/passes/pass-119-2026-12-09-the-erase-data-d-bar-is-container-art-and-a-re-typeset-lands-as-fragments.md
- docs/passes/pass-120-2026-12-09-the-a-apex-defect-was-pass-80-s-speck-clear-still-sitting-in-the-tsv.md
- docs/passes/pass-121-2026-12-09-the-lesson-band-is-unreachable-and-composed-from-undecoded-hg-containers.md
- docs/passes/pass-122-2026-12-09-bandcodec-the-four-hg-containers-hold-no-stored-band-pixels.md
