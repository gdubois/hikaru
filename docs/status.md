# Status

## Resume here (2026-12-14, pass 149: name-render recon - half-width ASCII is free (no scale flag, per-glyph lead-byte select), full 8-char gated by creation-time cap + boot-load name normalization + pass-148 op-stream (decode open); investigation only, no build)
- **Pass 149 (2026-12-14) recon committed (no build)**: NameRenderRecon - the render side of the 8-char question, complementing pass 148 (input side). Printer `0x08028590` picks the glyph table per lead byte at `0x08028BC0`/`0x08028BFA`: SJIS -> 16px full-width `0x08068F7C`, ASCII -> 8px half-width `0x0806CF7C`. NO scale flag exists (confirms pass-100): width is per-glyph by lead byte (ASCII renders narrow automatically, zero display work - the mechanism behind pass 147's verified narrow name) plus per-row by `+0x1A` bit2 (forces kana half-width; live-proved by poking `0x14` into `0x020108AE`). Band cap `+0x12` is a creation-time glyph count (measured `0x08028A64`, stored `0x0802850A`), never updated - 8-char exceeds the 4-char cap. Boot-load normalizes non-SJIS name bytes to `8140` pads before creation (address not located, watchpoint-invisible). Geometry: 8 half-width = 64px fits the band (x90..x154, ~3px margin). Verdict: display side free; full 8-char gated by op-stream (pass 148) + creation cap + boot-load normalization - all three together. Per stop-clause, reported not forced. Entry: `docs/passes/pass-149-*.md`.
- **Pass 148 (2026-12-13) investigation committed (no build, no battery, no release)**: half-width 8-char route REOPENED. The pass-143/144 "writer livelock" freeze is FALSIFIED - the shimmed mGBA traps on any EXECUTED `0xBF00` (Thumb nop) halfword (pc routes 0x8->0x1A8, resumes at the nop, writer/handler tails never run); every bisect verdict with a nop edit is void and filler must never be `0xBF00`. Composer NUL-termination SOLVED by pinning (`0x0200B15C-0x0200B15F` unowned, stays 0 -> 8-byte half-width buffer NUL-terminated for free, no cap edit/code cave). Complete stride-1 edit set is byte-for-byte in `docs/passes/pass-148-*.md`. Landing attempt 2 (`scr_s1b.gba` = edit set + normal-cell gate `0x1AA4E` #3->#7): live typing proves geometry - buffer fills with single hi bytes to **5 chars**, slot 0..5 through edited gate + state-5 cap; writer/gate/slot-increment LIVE+correct. **Two op-stream blockers stop 6-8**: (1) presses >=6 die silently - state-2 consumes a non-zero queued type-2 op (`0x1AA0A`) while every physical query `bl 0x930C` reads 0 (op-queue producer latency, IWRAM bytecode interpreter; hold/gap widening no help); (2) poked-entry commit impossible - non-SJIS buffer bytes + slot >=1 make the scene op stream stop calling the keypad dispatch entirely (zero hits, tick frozen). Next probe (in the pass-148 doc): trace the interpreter op stream (IWRAM ~`0x03001000`, case `0x0801759A`) with/without pokes + at the dead-press frame to name (a) the branch skipping dispatch on non-SJIS content and (b) the type-2 producer latency; then 8-char type+confirm+shots land on the existing edit set. Scratch+probes in `work/gfx/p148/`. Entry: `docs/passes/pass-148-*.md`.
- **Pass 147 (2026-12-13) committed**: speaker-name revert-from-yellow + player-name verification (both 2026-12-13 user tasks). `gfx_dlgnames.tsv` drops pass 124's eight yellow name repaint rows - the in-glyph stripe `0863->1002` + body `ec7f->ff03` across the four dialog-bank copies (offsets 423272-423338, 1047956-1047958) - so the speaker name ships at JP cyan/teal again; the pass-116 dialog-frame rows (3292438-3300750) are kept (the revert is the name only). screencheck predicate `speaker_yellow`->`speaker_cyan` (`is_cyan`: R<120, G>150, B>150) + speaker tests flipped to cyan; graphics.md scene map + README QA line renamed. Player name verified white (255,255,255) + narrow on match/record/kifu - NameDisplay supersedes the "full-width" note, no code change. check 428/9; `speaker_cyan` gate PASS (282 px); build sha1 `0237f5ba` (supersedes v0.7.11's `191f5280`). Entry: `docs/passes/pass-147-*.md`.
- **Released 2026-12-13** as GitHub `v0.7.11` on tag `v0.7.11`: `dist/hikago_en_gfx_addendum_v0.7.11.bps` (267,769 bytes, self-verifying, result crc32 `AF91E58B`), body `dist/notes-v0.7.11.md`. Build sha1 `191f5280aa5d5bc40dfc76ae1112759e6b3158a8`; check 428 passed / 9 skipped; smoke (WSL) green; textreview 0 binding unwaived (3738 strings); battery 21 screens re-run green. Content since v0.7.10 = pass 146 dialogue sweep only - **no gfx stage changed**, so drawn text is identical to v0.7.10. **Base convention verified**: every addendum since v0.7.2 is cut against the **bare** JP dump (trailer source crc32 `5A6C7537`; v0.7.11 re-applied to bare JP reproduces the build byte-for-byte) and applied in one step - the v0.7.10 notes + old README's two-step "apply v0.3 first" instruction was wrong (a v0.3-patched ROM fails the source-CRC check); README install + release notes now say apply the file to the bare dump. Supersedes v0.7.10. Release URL: https://github.com/gdubois/hikaru/releases/tag/v0.7.11
- **Pass 146 (2026-12-13) committed**: text QA sweep - 424 dialogue rows in `script.tsv` normalised to the binding 14-rule set (Western name order, full-width punctuation, speaker/line-break hygiene); 3 gating fixes (stray:127 space-before-ellipsis dropped, 0x280270 fell->beat, 0x280319 komi lowercased + を restored); glossary Meijin row -> Kouyou Touya. textreview 0 binding unwaived (3738 strings); check 428 passed / 9 skipped; build sha1 `191f5280` (free 0x812f3a); smoke (WSL) final frame has content. Dialogue is font-rendered, so the drawn-text battery does not cover it. Entry: `docs/passes/pass-146-*.md`.
- **Released 2026-12-13** as GitHub `v0.7.10` on tag `v0.7.10`:
`dist/hikago_en_gfx_addendum_v0.7.10.bps` (267,446 bytes, cumulative from the JP base,
self-verifying, result crc32 `8A81C25E`), body `dist/notes-v0.7.10.md`. Build sha1
`7adc6b2acbe7f829575fc4c20c5dd18d4c86a938`; battery 21 screens and smoke green on it
(WSL: smoke needs the Mesen AppImage, native Windows cannot launch it - WinError 216);
check 428 passed / 9 skipped. Supersedes v0.7.9. Release URL:
https://github.com/gdubois/hikaru/releases/tag/v0.7.10
- **Passes 142-143 (2026-12-13) committed**: options plate repainted by painter `tools/gfx_options_p142.py` and folded into `gfx_labels.tsv` via `tools/gfx_supersede.py` (build sha1 identical before/after the fold), 8x crop sheet vision-clean; 8-char commit path mapped (`0x1AC08` handler -> writer `0x1AD68` -> state 5 cap `0x1AC80`), halfwidth stage parked as catalog row `nameentry.8char`. Entries: `docs/passes/pass-142-*.md`, `docs/passes/pass-143-*.md`.
- **NameDisplay slice done (2026-12-13, report untracked at `work/gfx/p142/display_report.md`)**: the name band's live-render trigger is dead upstream of the display slice in EN (blank for every content variant while JP renders live); the record row already renders ASCII narrow and clean, so no display-code change is needed there. Open: D1 composer fill-stride hygiene proven on a scratch copy but not landed; the 5-char cap itself still unpatched (GuardTrace probes stand; pass-143 bisect in `docs/re/name-entry.md`). The B-delete literal `0x1aa9c` is intact in the current build (`40810000` = JP): the "zeroed by a landed stage" claim applies to the parked pass-141 draft, not to any shipped stage (pass-143 build-byte check).
- **Released 2026-12-12** as GitHub `v0.7.9` on tag `v0.7.9`:
  `dist/hikago_en_gfx_addendum_v0.7.9.bps` (267,399 bytes, cumulative from the JP base,
  self-verifying, result crc32 `02A38D74`), body `dist/notes-v0.7.9.md`. Build sha1
  `a2897455db95f6fe1b2b0fb9bef6878ed2f89430`; battery 21 screens and smoke green on it;
  check 403 passed / 8 skipped. Supersedes v0.7.3. Release URL:
  https://github.com/gdubois/hikaru/releases/tag/v0.7.9
- **Testing directive (user, 2026-12-11, priority)**: every tool created or improved in this work must ship a pytest test catching a plausible user-visible bug - no tautologies, "does not raise", wiring echoes or length-grew checks - and be run GREEN before commit. Relayed to MapPin (agent://MapPin); the coordinator verifies MapPin's tools identically before committing them, and applies the same rule to any tool the fix itself adds.
- **8-char probes DONE, patches open (2026-12-12)**: `GuardTrace` finished - the 5-char stop is NOT the guard `0x215C4` and not the handler-internal caps (iter1+iter2 made those permissive for 8): the keypad state machine `0x1A988` is never called after the 5th char commits (cnt stuck at 1; ev field `0x0200D424` zeroed at f=6131 and no further event writes) - an upstream cap layer drops the name-entry object from the dispatch chain at count 5. No proven patch line; four concrete probes in the agent report (producer ev-field writer PC, caller-of-`0x1A988` scan, WRAM diff at f≈6131, then scratch3 proof). `DisplayWire` finished - every name-display surface already renders half-width names narrow and clean (kifu card, record, link plate, record-details, free play); the one real defect is a 4-glyph field clip on record/link-plate/record-details (capacity bound, needs a disasm-traced layout pass, not a printer poke); verdicts in `work/8char/work/gfx/p139/VERDICT.md`. Remaining: upstream guard patch + end-to-end 8-char proof on scratch, clip layout pass, JP default-name regression check. Half-width route only: 8 chars = 8 bytes = the existing `0x0200B154` buffer; full-width 8 stays blocked. Worktree `work/8char` (branch `feat/8char-name`, merge main first); head start `work/8char/NOTES.md`; transcripts `history://GuardTrace`, `history://DisplayWire`, `history://EightChar`, `history://NineChar`.
 - **Decision (2026-12-11, user)**: the options-plate byte-surgery route is too slow (six user
 reports across passes 125-132, each fix regressing another row window). Pivot to a three-step
 pipeline, per user: (1) render the wanted text to an image with the font atlas
 (`tools/gfx_labels.py` FONT + blit), (2) attribute every rendered pixel to its source 8x8 tile
 through a tile->screen map pinned ONCE from the live game at the options frame
 (`tools/sentinel.py` / an `mgba_warp.py` snapshot - the BG1 tilemap is runtime-written, so
 static inference is what produced the y48-vs-y53 confusion), (3) 4bpp-planar-encode each whole
 modified tile (`tools/shared/tools/gbagfx.py` encode) and emit stage TSV rows plus a preview PNG
 for the vision gate. Tiles shared with untouched art (grid lines, band slot 140) are preserved
 pixel-for-pixel inside the rewrite (see composition rule below). Hand byte-clears are banned on
 this route: every plate defect since pass 80 is a hand speck-clear stacked on painter output
 (passes 120/125/127 lineage).
 - **Per-tile composition rule (agreed 2026-12-11)**: the 4bpp codec round-trip is bit-exact
 (32 B <-> 64 px bijection), so decode -> overwrite -> encode keeps untouched pixels identical;
 there is no codec hazard. Per touched tile T: footprint = every screen cell the pinned map maps
 to T. Cells inside the word span: write the rendered bitmap mask (clears JP strays, stamps EN
 ink). Cells outside the span but in T's footprint: T's pixels as currently displayed there are
 the decoration contract - preserve those pixels inside the span instead of clearing to flat
 plate. Word-only footprint (the common case after pass 80's per-word repaints): simple rule,
 bitmap mask in span, nothing else touched. Tile index != screen cell: band slot 140 is a grid
 tile, the aliasing proof on this plate.
 - **ApexFix3 killed** (user direction) mid-analysis; its byte facts are in
 `docs/re/options-plate-findings.md` (incl. the 8x vision section, commit 507f8f4); its
 in-flight transcript stays readable at `history://ApexFix3`. Its partial tile->screen mapping is
 NOT a dependency: the new pipeline pins its own map in step 2; the queued shape gate reuses
 whichever map is pinned.
- **Open**: D1 (RENAME final E missing bottom bar, reads "RENAMI" -> tile 110 / off 3943428,
  fixable), D2 (ERASE-A apex -> tile 119 / 3943716, verify the gate box first; DATA-A2 apex ->
  tile 101 / 3943140, fixable; DATA-A1 apex -> tile 0 / 3939908 shared blank = CREATIVE FIX REQUIRED
  (directive 2026-12-11: pristine plate, no accepted-flat, no deferral, do not ask): re-point the
  cell to tile 101 so both A's share DATA-A2's painted glyph - the BG1 tilemap is runtime-built,
  not a verbatim ROM blob (pass 104 + p134 bgmap_build), so it needs the tilemap writer traced;
  queued as slice `TilemapTrace`, prerequisite shared with D3; R/A fuse -> bisect
  3942884 / 3942820 / 3943716), D3 (equal-length teal = CREATIVE FIX REQUIRED, was engine-blocked
  per underline-blit.md; widening the RENAME/END bars reaches the same runtime tilemap writer -
  queued with DATA-A1). The
  y48-vs-y53 reconcile is CLOSED (pass 135, FixPlate2): the gate + runtime tilemap agree; the 8x
  "DATA apexes intact" read was off-centre (x127/x145 vs the x131-132 / x149-150 centres).
  Release chain (battery + smoke + BPS, 0.7.9) waits on a vision-clean plate. Reconcile detail +
  defect->tile map: `work/gfx/p135/NOTES.md` (FixPlate2); paint/verify loop dispatched (PlatePaint, head-started from FixPlate3's diagnosis).
  Tool gaps (shape-level glyph gate, painter-vs-stage-bytes check, p30 helper promotion) remain
  queued in the findings doc.
 - **Build state**: 4d5a3dac (pass 132) is the last vision-checked build; no newer build exists. Pass 132 (bar words repaint) is done and committed. Pass 133 landed no build (investigation + checkpoint only).
- **Latent -> fixed (2026-12-09, sentinel pass)**: `tests/test_session.py::test_sentinel_maps_known_tile_windows_to_screen_boxes`
  failed under its LD_PRELOAD gate: the 112 px tight-box cap predated the pass-102 finding that
  the bar underline is DMA'd at runtime from the ROM record at `0x3C2044`
  (`docs/re/underline-blit.md`), and the test's windows (0x3C2080/0x3C20E0) sit inside it -
  painting one colours its static cell AND its underline row (measured box x56-208 = the
  documented span, plus a 7-row static strip). The cap is now the bar band plus the documented
  span; with the shim, `tests/test_session.py` is 3 passed. Remaining skips: ramwp tracer body
  (undefined symbol, needs a live debugger - shared README) and the skill's Lua fixtures
  (LUA51_DLL).
- **Known limit**: no on-screen shot of a named dialogue line yet - no key route reaches a
  dialogue scene and the archive warp stays in the room hub (pass 114/115). The tokens are
  engine-native (the resign dialog ships them today), so the user's playtest of the next
  test BPS is the on-screen proof.
- **Kifu engine: deferred (decision 2026-12-08)**. FreeRegion's survey (`485408980b`) names
  both hooks (font swap via row +0x1A bit2; origin shift/widen via the per-frame builder at
  0x005EE2) and a hook cave at `0x087F1F04` (652 B, 0 pointer words), but the printer call
  site is hook-dead and the engine would be a relocated program, not a patch: it stays out of
  this release cycle. Pass 113's repack started at RELOC_FLOOR 0x7FC78C, above the cave, so
  the cave is still free.
- **In flight (2026-12-11 overnight)**: `PlatePaint` runs the paint -> cold-boot -> vision ->
  TSV proof loop for the stage-TSV defects (D1 RENAME-E bottom bar, D2 DATA-A2 + ERASE-A apexes,
  fused R/A slash), head-started from FixPlate3's diagnosis (tile map pinned, 4bpp decode
  verified, 4-row apex shift established, D1 byte-designed; FixPlate3 ran budget-exhausted
  before the loop, zero rows landed, transcript `history://FixPlate3`). `TilemapTrace` traces
  the BG1 runtime tilemap writer -> DATA-A1 (tile 0) + D3 feasibility; so far it has confirmed
  the writer profile is identical base-vs-build (same code offsets; v0.3 doesn't shift the
  writer). Coordinator builds + gates + battery + vision at each commit point. Queued:
  read-only `SweepVision` sweeps all 21 battery screens for leftover Japanese, clipped/stray
  pixels, uneven underlines and border-crossing text before the release; tool landed
  `5ae3c09`: `tools/gfx_nibbles.py` + tests decode the 16x8 plane-major stage rows (the
  hand-decode trap that cost passes 119-127) into an index map. v0.7.8 stays gate-green and
  waits on the user's say-so; `python3 -X utf8 tools/release.py v0.7.9` runs the chain once
  the plate is vision-clean.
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
- **Free zone is FULL**: relocation frontier `0x7FFFF8`, 8 bytes to `0x800000`. Any future
 relocation needs a new free region first; the win card and every routed screen prove the
 shipped set.
- **Released 2026-12-08** as GitHub `v0.7-gfx-addendum` on the tag of the commit that records it:
  `dist/hikago_en_gfx_addendum_v0.7.bps` (79,430 bytes, cut on the v0.3 base `8EC93109`, self-
  verifying, result sha1 `fe9ff9fb…` = the build below), body `dist/notes-v0.7.md` (gitignored,
  attached as the release body). Supersedes v0.6. Coordinator battery (21 screens) and smoke ran
  green on this build; `tools/check.py` 331 passed / 6 skipped.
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

- Shared-module move (2026-12-10): `gfx_unstage`, `tsvverify`, `sspal`, `gfx_strippng` moved into
  `gba-re-tools` (`tools/shared`): logic tests moved or written in the package (206 passed there),
  this repo keeps ten-line shims (tsvverify's pins the base via `TSVVERIFY_BASE`, strippng's the
  painter default), `docs/re/seam.tsv` regenerated and `docs/re/tool-seam.md` + the package README
  index updated (45 tools). Repo check 385 passed / 8 skipped.

## In progress
- **Committed (pass 125, 2026-12-10)**: DataTopBar - the stray wedge inside the ERASE DATA D is
  gone (gfx_labels.tsv row 59 zeroed; `options_data_d` predicate red/green; build f38b99e4,
  battery options row 4733->4709, all other screens byte-identical). Residual partial-D stub ->
  pass 127. Entry: `docs/passes/pass-125-*.md`.
- **Committed (pass 132, 2026-12-11)**: bar words repainted to the ruled words - WORDS[2]
  "END", WORDS[5] "FIRST" violated decisions #10 (blue bar = PASS / END GAME / RESIGN /
  PAUSE / UNDO / BEGINNER SETTINGS); gfx_barwords.tsv rows 1+5 regenerated (rows 0,2,3,4
  byte-identical), glossary/compose/text-index labels corrected from tab names to panel
  words; build 4d5a3dac, 6x vision confirms both repaints; recon in docs/re/matchtabs-panel.md,
  entry docs/passes/pass-132-*.md.
- **In flight (pass 131, 2026-12-11)**: the options plate is still defective in the build - D1
  RENAME tail stroke, D2 ERASE DATA clipped A apexes + fused R/A, D3 unequal underlines; 6x
  evidence and the encoding fact in `docs/re/options-plate-findings.md`. Landed this pass:
  `gfx_nibbles` retargeted to 8x8 4bpp chunky, low nibble = left (`ab0fc463`, tests re-pinned to
  3943716), ruling 42 recorded (黒/白 markers keep JP for 0.7.9, engine fix queued), HINTNONE gap
  shipped (`db27b5e3`) and verified on a coordinator shot + 5x vision. `ApexFix3` dispatched
  with the 4bpp model and a painter-first procedure (painter-vs-bytes check, single-nibble
  mapping probe, y17-29 RENAME-A sweep, slash bisect); gates
  options_apex/options_data_d/options_rename_tick + 8x vision. Tool gaps queued in the findings
  doc: shape-level glyph gate, painter-vs-stage-bytes self-check, promote the p30 cmp/overlay
  helpers. 21-screen vision sweep done: the plate is the only open defect class, 14 screens
  clean; the freeplay "Akar/i" wrap does not reproduce. The match_tabs "runtime-composed"
  note is RETRACTED (MatchTabsSource, 2026-12-11, docs/re/matchtabs-panel.md): the EN word
  ships in patches/gfx_barwords.tsv row 5205708 (WORDS[5]); "FIRST" mistranslated the tab
  name 初手 over the 初心者設定変更 panel - ruled words per decisions #10, repaint landing
  as pass 132.
- **Committed (pass 126, 2026-12-10)**: ClassSpan - classroom speaker label is a per-line token in
  the dialog string, not a palette entry; +115 script rows re-split + relocated; predicate
  `classroom_speaker_colored` red/green; commit e34300d, build e69af5a7. Entry:
  `docs/passes/pass-126-*.md`.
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
- **Queued (ruling 42, 2026-12-11)**: result-card 黒/白 markers ship as JP kanji, documented
  limitation: hardcoded engine-placed 16x16 OBJ glyphs (obj#34/35 @ 0xbee84/0xe7f04), the art
  slot is shared with the score row and dialogue mentions, and no font fits "Black"/"White" in
  16 px (narrowest needs 20 px); the same card already reads "Black +Res" in English, so nothing
  is ambiguous without them. A Go-stone-icon repaint was offered and declined by the user
  (C_now_A_queued). The fix is an engine pass: trace the marker OAM write, widen the cell,
  paint the word; not started.
- **Queued post-0.7.9 (user 2026-12-11): small-glyph rendering + double the name-entry limit.**
  (a) Small glyphs: most text already draws small, but the player name renders full-width - look
  into rendering all text with small glyphs. (b) Double name entry 4 -> 8 chars: verdict in
  `docs/re/name-entry.md` §"Doubling the entry limit" - the half-width route (8 chars = 8 bytes =
  the existing `0x154-0x15B` buffer, no relocation; save = 9 bytes inside the proven >=12-byte
  field; the record printer already has a half-width stride-32 table) lands with the glyph patch;
  the full-width route stays blocked (16 bytes clobber the live scene object at `0x0200B160`; the
  4-cell entry composer cannot hold 88 px of full-width glyphs). After 0.7.9 per the user.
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
  stay in the wb queue - reword **landed, WbReword slice (pass 107)**; relocation proven in
  (pass 101). The in-match name row shows the same single token
  ("Akari") - a second field of the ruling-39 family the KifuName slice does not cover.
  (6) equal-length option underlines: **landed, OptionsClean slice (pass 106)** - the
  blit-table RE (pass 102) and the tilemap decode (pass 105) both closed negative for stage
  edits, so the design on the table is the free-space trampoline hook
  (`docs/re/underline-blit.md`); the same slice probes the grid-line edges for palette-stage
  reachability; per-row alignment ships in the meantime (OptionsArt);
  (7) stone-count notation rows (`1W cannot escape...`) and the `at B` diagram row: **landed,
  WbReword slice (pass 107)** through the proven relocation path; what remains stays
  documented with its reason (free-area overflow vs field geometry).
- (8) the kifu summary name row field: widen the band or shrink the row font so full western-order
  names fit - `Akari Fujisaki` is 14 chars against the measured ~12.6-char field (pass 98, ruling 39) -
  engine slice **closed negative**: pass 100 proved no ROM byte carries the clip or a scale flag
  (the width lives only in the wram row table, rebuilt per-frame), and the follow-up's code hook
  was **falsified and withdrawn** - a minimal trampoline on the printer path (0x285BE) blacks out
  the name-entry screen (mechanism unknown; suspect a runtime check or copy of the code window),
  so any engine attempt must solve that blocker first. Ruling 39 stands; the withdrawal addendum
  lives in the pass-100 entry and `docs/re/kifu-name.md`.
- Slice status: underline RE delivered pass 102 (hook-only); the hook build landed as
  `patches/gfx_options_underline_hook.tsv`, wired in build.py's GFX_STAGES (RENAME/END widened
  to the 152 px of ERASE DATA, procedural bar fill); shipped 2026-12-08 with the v0.7 cut.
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
- docs/passes/pass-123-2026-12-10-retro-gates-wired-komi-drift-fixed.md
- docs/passes/pass-124-2026-12-10-speaker-names-yellow-from-the-dialog-bank-the-classroom-white-is-a-residual.md
- docs/passes/pass-125-2026-12-10-the-erase-data-d-wedge-was-a-stray-mouth-tile-stamped-inside-the-d-cell.md
- docs/passes/pass-126-2026-12-10-classroom-speaker-white-is-a-label-token-in-the-string.md
- docs/passes/pass-127-2026-12-10-the-erase-data-d-right-stem-was-missing-a-stage-row-restored-it.md
- docs/passes/pass-128-2026-12-10-the-rename-tick-was-leftover-jp-glyph-ink.md
- docs/passes/pass-129-2026-12-10-the-rename-e-arm-restore-and-the-predicate-re-box.md
- docs/passes/gfx-begpage-none-gap-2026-12-11-hint-and-none-read-as-two-words.md
- docs/passes/pass-132-2026-12-11-barwords-ruled-words-repaint.md
- docs/passes/pass-133-2026-12-11-the-marker-cellmap-is-partial-and-internally-inconsistent.md
- docs/passes/pass-137-2026-12-11-tilemaptrace-investigation.md
- docs/passes/pass-139-2026-12-12-erase-data-bottoms-repointed-to-rename-slots.md
- docs/passes/pass-140-2026-12-12-erase-data-family-repaint-and-bottom-row-repoint.md
- docs/passes/pass-142-2026-12-13-options-plate-painter-folded-into-labels.md
- docs/passes/pass-143-2026-12-13-8-char-commit-path-map-and-freeze-bisect.md
- docs/passes/pass-144-2026-12-13-8char-freeze-bisect-spin-lives-in-writer-plus-bios.md
- docs/passes/pass-145-2026-12-13-options-plate-geometry-erase-data-to-y53-word-width-band-removed-erase-bar-trimmed.md
- docs/passes/pass-146-2026-12-13-qa-sweep-script-tsv-dialogue-compliance-and-glossary-meijin-note.md
- docs/passes/pass-147-2026-12-13-speaker-name-reverted-to-jp-cyan-player-name-verified-white-narrow.md
- docs/passes/pass-148-2026-12-13-8char-stride1-livelock-falsified-nop-encoding-is-the-trap.md
- docs/passes/pass-149-2026-12-14-name-render-recon-halfwidth-ascii-free-8char-blocked-by-creation-cap-bootload-and-opstream.md
