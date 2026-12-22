# Status

## Resume here (2026-12-22, pass-245: renderer name-colour cave vision-proved on 3 gate rows; draw-loop cave unreachable on all 36 routes (instrumented scan); vision gate clean 108 rows on build 0078b2eb; check.py 691 passed; entry docs/passes/pass-245-*.md)
- **Pass 245 (2026-12-22)**: instrumented scratch ROM
  (`tools/name_colour_probe.py`) proved the renderer cave (id 2) fires
  on repro_dialog/match_values/kifu_saved and draws the player name
  pale white like Akari's - gated as `name_panel_*` rows. Draw-loop
  cave (id 3) never fires on 36 routes (0x27FD6 needs a 0x87 marker
  no routed surface supplies; VBlank handler runs the loop, the site
  is the unreachable branch). Entry
  docs/passes/pass-245-*.md.
- **Pass 244 (2026-12-22)**: `tools/routes/story_school.txt` (seeded save,
  13 steps f9190..f16630) + `SAVS` in qa_tour / Session(sav=) / qa_shots /
  vision_tests; expelled clip vision-proved on the EN build; full
  vision re-shoot - only 14 rows re-opened, all judged pass. Follow-up:
  `name_colour_cave` expander cave zeroed the wrong stack slot
  (`[sp,#0x3c]` = caller 0x38, not the mode slot 0x34) - fixed to
  `[sp,#0x38]`; `tools/routes/name_colour.txt` vision-gated pass on the
  EN build (name glyph white like body text). Entry
  docs/passes/pass-244-*.md.
## Resume here (2026-12-21, pass-237: class-A header first-glyph-only fixed - shift path compacts dance cell pairs; vision-proven on real build 88a6ee2a, all 5 class-A gate rows pass; check.py 681 passed)
- **Pass 237 (2026-12-21)**: header rendered "Name A" for entered "AA"
  because the dance normalizer writes (glyph, attr) cell pairs and the
  shift path's raw byte shift terminated the producer on the first
  0x00 attr byte. `shift` now compacts cell pairs to stride-1 glyphs
  (r0/r1 push/pop-preserved) before shifting; gate fixed to `ldrb`.
  Vision: crt_record f8000/f9500, record_details f10400, name_type4
  f12109 ("Name AAAAAA"), townmap f25369 all full names; band f5450
  seed 'a' intact. Vision gate clean 77 pass / 8 known-open.
  Entry docs/passes/pass-237-*.md.
- **Vision harness wired in** (2026-12-21): `tests/test_vision_shoot.py`
  marked `vision` (excluded by pytest.ini addopts; `pytest -m vision`
  runs it), and `tools/release.py` runs `vision_tests.py --check`
  between smoke and bps make - no bypass flag. 85 rows shot and
  LLM-read on build 88a6ee2a.
## Resume here (2026-12-21, pass-235: rename-band invisible name fixed, vision-proven on real build f2507ba5; check.py 650 passed, smoke ok)
- **Pass 235 (2026-12-21)**: rename-band band path in
  `patches/record_hdr_name_hook.tsv` shifts the bare dance row, measures
  "Name "-prefixed, restores the 9 bare bytes from row-byte stash [14..22]
  (sp and r4-r10 both vision-proven to break the scene). Real-build vision:
  repro_rename f5410 bare 'a', f5600 name retained; crt_record f9600 +
  record_details f10600 clean. Entry docs/passes/pass-235-*.md.
## Resume here (2026-12-21, pass-234: class-A keyboard-flow header hook landed, vision-proven on crt_record + record_details; class A CLOSED)
- **Pass 234 (2026-12-21)**: `patches/record_hdr_name_hook.tsv`
  (`tools/build_record_hdr_hook.py`) prepends "Name " to the dance's bare name in
  row-0 BUF before the producer measures it (marker-ext cave gate 0x72602 -> cave
  0x72900, r2 = 0 for the horizontal plot). Cold-route vision proof on build
  38aadd24...: crt_record f9600 and record_details f10400 read "Name AA" clean;
  named-save record_panel f9600 unchanged ("Name AAAAAAAA", 1W, 3%). Class A
  closed on both gate surfaces. check.py 650 passed, 16 skipped. Entry
  docs/passes/pass-234-*.md.
- **Pass 233 (2026-12-20)**: `patches/record_hdr.tsv` (0x2CF1D0, 0x07->0x0d, compose cap
  15->27) landed and vision-proven on the named-save flow: record_panel reads
  "Name AAAAAAAA /Rank" in full. Battery re-read on build 6320851f...: crt_record
  f9500 + record_details f10400 still "Na /Rank" (keyboard flow). Traces prove the
  compose BUF is correct at fill ("Name\x00AA") and struct fields are identical
  between flows - the clip is the draw-loop end bound [sp,#0x28] (r0 at compose
  entry 0x080250E0, no direct BL callers). Next lever: register dump at 0x080250E0.
  check.py 650 passed; smoke ok; battery ran on the build sha1. Entry
  docs/passes/pass-233-*.md. Superseded by pass 234.
- **Label fix landed 2026-12-20 (pass 229), NOT released**: record-header name-field label "N" ->
  "Name " (text/script.tsv 0x68418), build sha1 `9a2a942210e13cc8ee4412bc52dd6192d787bd4f`. The
  class-A name-field clip is now fixed by pass 234, so v0.7.13 is release-ready pending the
  user's say-so - no tag, no gh release yet. The release.py gate chain ran green locally
  (check 648 passed / 22 skipped, smoke ok, bps self-verifying, re-apply matches), producing
  only gitignored dist/ artifacts. Entry docs/passes/pass-229-*.md.
- **State-warp shot fix (2026-12-19, coordinator)**: `mgba_run --state S --shot N` replayed
  BOOT (Session never received the state; run()'s reset wiped it). Fixed `Session(a.rom, [],
  a.state)`; regression test_state_shot_matches_cold_frame green under WSL. ANY `--state
  --shot` observation older than this fix is boot-era; `--route` observations stand.
- **Trace state package**: `work/accel/rec8_panel.ss0` (named save rec8, panel-stable f7600,
  route `work/accel/rec7400.txt`); warp-to-shot ~1.2 s vs ~40 s route replay. States freeze
  RAM not ROM - regenerate after ROM edits. Named-save class-A evidence shot in same dir.
- **Video clip protocol (user directive 2026-12-19)**: `tools/vision_clip.py` stitches a
  `_fN.png` sequence to mp4 (test green: count/order/pixels). `read`'s video ingest is
  BROKEN in this harness build (ffprobe on PATH, fresh name, still rejected - measured):
  temporal reads fall back to contact-sheet grids / dense stills; clips stay in `work/qa/`.
  Baseline grids crt_record + record_details read clean (wipes clean, class A static).
- **Ledger folded (pass 220)**: bar mid-word wrap CLOSED as by-design (decision 10); class C
  closed end to end 2026-12-19; title 進藤 seal stays logo/seal art (decision 56, limit (f)).
  Class A record header (crt_record + record_details) = the documented known-limit gate FAIL
  (pass-227 disposition), levers blocked passes 221-227.
- **Chain**: the pass-219..229 chain is committed and pushed. Gate 23/25: class A x2 known-limit
  (pass-227); the pass-229 label fix is a legibility improvement on the same surface, clip unchanged.
- **Gate wave CLOSED (2026-12-18)**: U6/U7/U8 closed on the pass-215 conjunctive caret gate;
  the old object0-only gate halved nine unledgered screens' object0 bands (pre-gate ROM
  rebuild, 12-screen bbox diff, 8x sheets clean, manifest re-recorded, 25 verdicts merged,
  `vision_gate.py check` 25/25). Detail: docs/passes/pass-213-*.md. User rule stands: a fix
  closes only when the repro route re-reads clean at 8x on the emulator.
- **Class A next window (pass-224 entry Resume state)**: disasm fill body 0x080254E0-0x08025520
  for the source-pointer computation, then WATCH that buffer from step ~310000 (candidates
  lr 0x08004BBF / 0x08028BA3 / stager pc 0x0802509C); lever 2 = measure-call provenance at
  0x08028a64 with the packed-extent constraint (extents 0-12/15-20/26-44). Dead: fill-tail
  0x08025510, entry hw +0x12/+0x16, append-drop between compose and fill.
- **Caret bug U5 FIXED (pass 206; gate narrowed pass 215)**: 16 px caret pitch re-rendered to
  8 px EN pitch at site 0x08005814 -> cave 0x0809FF00 (conjunctive gate r5 == object0 AND
  newX & 15 == 10); tools/build_caret_hook.py asserts 2-byte halfwords; 28 B in caves.tsv;
  U5 closed in open-bugs.md; design verified empirically by pass 208.
- **Landed wave 2026-12-17 (passes 195-207)**: route rework (66 routes stand), compliance
  re-verified, door-box crush fixed at the record-writer gate (205), nigiri family (52),
  architecture C1-C5 landed, banner colour+ink ruling (195/198), bulk compliance sweep (207);
  one entry each in docs/passes/.
- **WSL gate quirks (standing)**: vendored mgba bindings are linux-only (emulator gates run
  under WSL); win32 python3 is a Store alias. Known shim-only reds: test_gfx_beg_oam_hook x5,
  test_screencheck apex, test_nameentry byte0, test_mgba_state import err; xdist-only flakes
  pass solo (pass-211 parking test). Decision 53 "VRAM is not a test" lives in AGENTS.md;
  per-screen vision gate = tools/vision_gate.py + tests/test_vision_gate.py.
- **Next**: teacher-classroom crush stays OPEN-for-fix with no slices pinned (pass-177);
  push accumulated commits when the user says so.
- **Cave gate - LANDED (2026-12-17)**: shared `cavemap` (gap scan, per-stage-write attribution,
  overlap/reserved/chain-order validation) + repo gate tests/test_cave_map.py validates
  docs/re/caves.tsv against every *_hook stage in apply order. Register the span in caves.tsv
  before shipping a hook; `chain=a>b` declares shared-region apply order.
- **Boot codemod - LANDED (C1, 6785f47)**: tools/_boot.py single reach + root conftest.py; 151
  files' preambles collapsed to `import _boot`; gate tests/test_boot_convention.py; ruling 31 amended.
- **Testing directive (user, 2026-12-11, priority)**: every tool created or improved in this work must ship a pytest test catching a plausible user-visible bug - no tautologies, "does not raise", wiring echoes or length-grew checks - and be run GREEN before commit. Relayed to MapPin (agent://MapPin); the coordinator verifies MapPin's tools identically before committing them, and applies the same rule to any tool the fix itself adds.
- **Release history**: v0.4.3 -> v0.7.12, GitHub tags + `dist/notes-*.md` bodies; every addendum since
  v0.7.2 is cut against the BARE JP dump in one step (v0.7.12 re-applied to bare JP reproduces the build
  byte-for-byte; the v0.3-base two-step contract died with v0.7.10). `bps.py make`'s base argument IS the
  release contract; sanity-check the byte count.
- **Known limits**: (a) an OLD save whose name was entered in kana renders grid-aligned latin letters -
  the name display shares the keypad row table; new names are latin-only, RENAME fixes an old save, no fix
  planned; (b) no link dialog has ever been seen through a real link session (all 12 records forced by
  repointing; needs a link harness this repo lacks - `docs/re/link-records-64.md`); (c) the kifu summary
  name row shows given names only until the engine slice lands (Next item 8); (d) named dialogue
  lines ARE gated now (match_intro f17800 speaker+body, dlg_speaker f18400 two-line transition via
  tools/routes/repro_dialog.txt) - the old "no key route reaches a dialogue scene" claim died with
  the repro-dialog route; the residue is that mid-story lines are not individually routed, they
  share the same printer, so the gate reads stand in for a full playtest; (e) an 8-char name clips mid-glyph at the
  in-match panel name row (64 px run vs ~45 px field; printer-wide 8 px pitch, stone icon pins the
  start) and the record Name/Rank row shows 2 glyphs (cap computed per-frame by the shared builder
  blob, the +0x12 force masked every frame) - both document-not-fix, pass 165; part 1 re-measured
  and re-accepted by the user 2026-12-18 (decision 54, pass 209); part 2 is the open class A
  header bug (gate FAIL crt_record + record_details), fix in flight; (f) the brushed-gold vertical
  進藤 name seal on the title/intro card stays in Japanese per the user ruling 2026-12-19
  (decision 56) - seal/logo class, not a repaint target.
- **Standing state elsewhere**: game 2 = `../hikaru2/docs/status.md` (ruling 31: `tools/shared` submodule
  in use, seam inventory in this repo); the dialogue-line proof is the user's playtest.
- **Traps**: `docs/skill-gotchas.md` owns the paid-for list (tile_xy range collisions, palette:0:1024,
  mGBA >= 0.11 quick saves are PNGs, record tail sweeps, bus-address greps, luminance ink masks, red-palette
  roles(), dispatch confirmation, savestate shots, history-sweep).
- **Free zone**: stage-1 chain frontier `0x7FFD52` (headroom to `0x800000`); the pool stage
  chains past `0x800000` in the 16 MB extension (pass 110: the 8 MB free zone was FULL at
  `0x7FFFF8`). Future relocations need headroom in both regions.
- HEAD: the commit that last rewrote this block - `git log -1 --format=%H` on `main`; treat this block as
  current only while `git status --porcelain` is empty.
- **Open, blocked on the user**: the freeplay softlock (not reproducible on the EN build; needs
  exact steps). Scene lettering stays Japanese by decision #8.
- Gate: `python3 -X utf8 tools/check.py` (tests + lints, ~30 s), run by `tools/hooks/pre-commit` - a fresh
  clone needs `git config core.hooksPath tools/hooks` once or the gate is dead. The emulator tests skip
  themselves off the gitignored `rom/`; the patch-shaped gates always run.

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
- **Landed (pass 194, 2026-12-17)**: the pass-190 nop of the erase-slot store at 0x0801AD74 is
  removed from patches/nameentry_ascii_hook.tsv (JP `strb r1,[r2]` stays; the EN pool 0x2000
  writes 0x00 into the deleted slot so validator 0x0801ADA4's early-empty break warns on an
  erased name - pass 190's nop left 0x20 there and the warn banner never showed). Proven scratch
  f8400 pair; test_namewidth_cave_dropped re-locked to 5170 + test_erased_name_zeroes_slot_byte0.
  Build sha1 superseded by the pass-195 banner stage. Entry:
  docs/passes/pass-194-wide-stride-family-pin.md.
- **Pinned (pass 193, 2026-12-17)**: the settle-time record writer 0x08072628 (halfword stores
  0x0807265C/60/68/6A) clobbers the typed ring records' coord/attr fields with mirror/attr words;
  the ring feeds the VRAM map at settle (native 0x18000+ block rewritten wholesale, span
  0x18D50-0x1954C). D1 A/B-proven under a diagnostic NOP (f5400 clean; dual NOP boots black);
  D2 line-1 head slots depend on writer data; D3 trigger route work/gfx/p176diag/r4.txt (the
  routed repro_door.txt is inert). Shippable direction = coord-preserving re-stamp; the per-path
  matrix and the restamp's death are in the Resume (pass-196). Entry:
  docs/passes/pass-193-settled-collapse-fix-probe.md.
- **Probed (pass 191/192, 2026-12-17)**: settled-collapse seam falsified, fifth writer pinned.
  D1 erase-confirm / D2 match-intro / D3 door-exit stayed OPEN at the time. Pass 191 falsified the
  data layer (WRAM zero-diff) and the re-layout writer 0x08027E74-0x08027EF8; pass 192 falsified
  the drawer/blitter seam (0x08026700-0x08026970 / 0x08027324): the stepper (extended to the
  native 0x20000 mGBA VRAM image via mgba._pylib ffi - core.memory.vram is 0x18000-only and was
  map-blind) shows every settle-frame VRAM write comes from four low-ROM tile loops
  (0x08005140/0x08002E90/0x080037A0/0x08004280) plus the fifth writer 0x08072628 (caller
  0x080727BC, chain 0x0800717F -> 0x080093DB -> 0x08005E1D -> 0x08072765; records to EWRAM
  0x02006000+8k, hardware-copied to the VRAM map at 0x1E000). Tile mosaics corroborate the pitch
  bug (glyph ink top-half-only in 8x16 atlas tiles; r3=0x40 vs r4/r5=0x20 at 0x37E8). All shots
  vision-read; verdicts + shot tables in docs/passes/pass-192-erase-dialog-probe.md; D1/D2/D3
  ledger lines in the 2026-12-17 block of docs/passes/open-bugs.md. Probe scripts in
  work/gfx/p191/. Superseded by pass-193 (writer pinned, see Resume).
- **Landed (pass 190, 2026-12-17)**: patches/nameentry_ascii_hook.tsv (last GFX stage) drops
  namewidth_hook; stride-1 half-width ASCII cells + stride-1 writer fix D1/D2/D6/D7; proof =
  vision-read scratch shots on tools/routes/repro_pass190_fix.txt + RAM buffers 41 41 41; catalog
  row nameentry.8char painted; namewidth artifact moved to work/namewidth_hook.tsv. D3 documented,
  D4/D8 engine quirks JP-parity-proven, D5 mode-table fault ledgered. Entry:
  docs/passes/pass-190-nameentry-rename-plate-defects.md.
- **Landed (pass 169, 2026-12-15; ruling 47 closed the cap)**: 168s-B/A/E landed. Cap: input gates (0x0801AA4E/0x0801AC82
  #3->#7, 0x0801AC8C #4->#8) + dispatch-blob const-5 churn (0x082CEB9C head). Exit is clean at
  slot 4-7, corrupt ONLY at slot==8; corrupter = post-switch handoff-packet reader (bound <8),
  no minimal NOP patch isolates it (work/gfx/p168sA/). Stall patch 0x1ACDC `09d9`->`0ae0` =
  documented no-exit fallback; cap<=7 not shippable (early exit). Pitch-10 PROVEN via runtime
  pokes (8 glyphs in the 80 px plate, 1 px AA kiss; OAM x lever 0x02005FD8 <- 0x03006EE8); the
  0x08006208 stms hook is RULED OUT (12-variant boot bisect: only the exact 6-byte {stm,ldm,bx}
  head survives) - 168s-C3 LANDED: bl 0x08072628 at 0x08005E18 + 72-byte all-16-bit cave + pool
  0x02005FD8 (80 diff bytes, builder work/gfx/p168sC3/build_cave.py) - 8 glyphs @10.0px ink
  84..159 in plate 81..159 zero spill; 4-char band pixel-identical to gd (guard-transparent).
  168s-F3 (FreezeBisect): consumer-probe question closed by ruling 47 (user 2026-12-15): cap<=7,
  stall row dropped, more consumer RE declined. 168s-D (coordinator) integrated as pass 169: cap-7
  landed on the shipped build (live-input matrix 4/6/7 commits at 10 px pitch; battery + smoke
  green). 168r facts stand: writer 0x2B58 re-writes rec[0x18] every frame from the
  picker's length (0x08000D10-D38; committed count 0x0200B144+0xF NOT read); widen dead.
  COMPLETE this week: MarkerWord (167/167b - pass-167 entry: trace + collide verdict, ruling-42
  limitation stands), Live8Stack (166 - pass-166 entry: CLOSED UNWIRED, input lands / display clips
  at the 5-cell band plate / 7th commit reboots on the stack, committed baseline clean), RowFields
  (165 - pass-165 entry), Name8Live (164 - pass-164 entry: live typing still capped), OpContentFix
  (162 - committed), Name8End (163 - pass-163 entry), SceneLoopPin (153), NormalizerHunt (154),
  SeedClipHunt (155), LivelockHunt (156), ReorderProbe (157), CaveProof (160 - staged hook
  committed); 154's open lead (the save-acceptance predicate) stays queued.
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
- **Closed (2026-12-17, passes 204/205)**: the pass-197 settled-collapse slice. D1 falsified at
  pass 204 (hook boots clean; suppression hook demoted to work/gfx/p204/ DO-NOT-WIRE); D3 door-box
  crush fixed at the record-writer gate 0x08072638 blo->b, one byte (pass 205, wired at the
  registry tail + caves.tsv chain; cold-reproducible via the r4 keys promoted to repro_door);
  D1/D2 cold clean after the fix; band = artifact. Nothing re-queued on this surface.
- **Resolved (pass-194, WideStrideU4)**: the U4 wide-stride premise is falsified - the name row
  has its own art/advance and shares no stride register with the banner; the name_warn divergence
  was the OK gate (erase-store nop), fixed and landed (pass-194, demoted to In progress). The
  banner drawer's two cosmetics are closed: colour landed (pass 195, Resume), pitch premise
  falsified by column scan (pass 195) - nothing left queued on that surface.
- **Architecture review 2026-12-17 (improve-codebase-architecture; report in D:/Temp/, uncommitted)
  - disposition**: C1 boot-module collapse LANDED (6785f47). Remaining candidates, sequenced to
  avoid racing the fix wave: C4 deep glyph renderer behind the ~18 painters (Strong) next;
  C5 finish the text-record migration (tsvread landed 556c725, adopted by 6 tools; text2/audit/
  textreview still split columns) - independent of the gfx wave, startable any time; C2
  emulator-session seam (route/sweep/warp + per-step capture behind Session) and C3 stage registry
  (GFX_STAGES tuple -> data registry read by build/stagescan/shape gate) after the wave - both
  touch territory the current probes depend on. User disposition 2026-12-17: C4, C5, C2 and C3
  all NOW (the probe-race sequencing risk on C2/C3 accepted by the user); C4 + C5 dispatched
  first, C2 + C3 queued behind them under the 2-subagent cap.
- **Resolved (2026-12-17, decision 52)**: open-bugs U5 - nigiri is a recognised Go term
  (Sensei's Library "Nigiri", Go-term keyword; user ruling); the family unifies on the
  nominalised "do the nigiri" form across all 11 verb rows, glossary row + rule 6
  nominalisation sentence added. No routed scene proves the surface on-screen
  (known limits (d)); the build + check gates carry the width.
- **Queued (ruling 42, 2026-12-11)**: result-card 黒/白 markers ship as JP kanji, documented
  limitation: hardcoded engine-placed 16x16 OBJ glyphs (obj#34/35 @ 0xbee84/0xe7f04), the art
  slot is shared with the score row and dialogue mentions, and no font fits "Black"/"White" in
  16 px (narrowest needs 20 px); the same card already reads "Black +Res" in English, so nothing
  is ambiguous without them. A Go-stone-icon repaint was offered and declined by the user
  (C_now_A_queued). The engine pass ran and closed COLLIDE (pass 167/167b): no shippable stage -
  per-frame OBJ upload wipes runtime paints and the widen overruns the dense atlas; the limitation
  stands as documented, not re-queued.
- **Queued post-0.7.9 (user 2026-12-11): small-glyph rendering + double the name-entry limit.**
  (a) Small glyphs: **closed 2026-12-13 (pass 147)** - the full-width player-name observation was
  superseded by the NameDisplay report: the record printer's half-width stride-32 table already
  renders ASCII names at the 8px pitch; verified white + narrow on the match panel, record row and
  kifu card, shipped in v0.7.11. (b) Double name entry 4 -> 8 chars: verdict in
  `docs/re/name-entry.md` §"Doubling the entry limit" - the half-width route (8 chars = 8 bytes =
  the existing `0x154-0x15B` buffer, no relocation; save = 9 bytes inside the proven >=12-byte
  field; the record printer already has a half-width stride-32 table) landed as pass 169's cap-7
  (ruling 47, user 2026-12-15: cap<=7 - slot 8 corrupts, documented limitation); the full-width
  route stays blocked (16 bytes clobber the live scene object at `0x0200B160`; the 4-cell entry
  composer cannot hold 88 px of full-width glyphs). Closed 2026-12-15.
- **Queued 2026-12-16 (user bug 3 display half): widen the entry-time name band.** Cap-7 entry is
  landed and proven, but while typing the purple name band shows 5 cells of plate art and chars 6-7
  render past it as empty-bracket markers on grey (`work/qa/p176/bed_sheet.png`); the 8-char display
  stack (passes 166-167) is measured but unwired. Widening the band = plate-art redraw slice (new
  tile rows + tilemap cells for the 80 px band), not a code hook; facts in `docs/re/name-entry.md`
  §"Cap-7 entry landed + the entry-time display wall". In-match panel / record-row clipping stay
  document-not-fix (pass 165).
- **Potential improvements (user ack 2026-12-06, not started unless noted)**: (1) route the
  unverified screens: credits and the save-present kifu list have battery rows since pass 96
  (`credits` f46500, `kifu_saved` f33000/43500) - **vision-verified 2026-12-14**: EN sides clean,
  no leftover drawn JP (the floating bookmark icon + dash is shared JP art, present on both ROMs;
  the given-names-only name header is the documented ruling-39 limitation; "9 Hd. None" mirrors
  the JP 九子置…なし handicap/komi field pair, icon-separated), shots
  `work/qa/shots/{credits,kifu_saved}_pair.png` + `work/qa/p158/`; the ending marquee is **measured inert** -
  `tools/routes/p100_marquee.txt` tries b/start/select/a/double-a/held-b/start-again with ten
  byte-identical shots, on top of pass 96's three variants: `docs/re/ending-marquee.md` records
  it as dormant art with no known tile range, so no battery row and no text-index row until some
  flow reaches it; (2) end-to-end long custom name through the 5-cell Name/Rank row - closed
  pass 165 as document-not-fix;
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
- **Documented limitation (ruling 39; engine route closed negative passes 100/104): the kifu
  summary's name row shows given names only**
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
- **RESOLVED (passes 120/127/139/140): options DATA / ERASE DATA word defects** - the missing
  A apex was pass-80's hand speck-clear still sitting in gfx_labels.tsv (pass 120); the row
  finished as the pass-139 bottom repoint + pass-140 seven-row family repaint, options
  vision-clean, shipped since v0.7.9. The four dead routes in the pass-118 entry stand as
  measured; the planned probes (DMA trace, BG fetch windows) never became needed.
- **CLOSED per user (2026-12-16): freeplay-setup softlock (report 2026-11-28)** - never
  reproduced on the English build (pass 74: `tools/routes/p74_all.txt` changes EVERY value -
  handicap, komi, board, FX, each committed - live game at f30000, SELECT opens, Cancel works,
  `work/qa/p75soft/strip.png`); no fix ever went in, user considers it fixed. If it ever
  reappears, the pass-74 tour is the control run.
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

- docs/passes/pass-233-2026-12-20-record-header-width-byte-0x07-0x0d-landed-named-save-flow-vision-proven-keyboard-flow-na-clip-isolated-to-the-caller-s-draw-bound-still-open.md
- docs/passes/pass-234-2026-12-21-class-a-keyboard-flow-header-hook-landed-vision-proven-crt-record-record-details-named-save-flow-untouched.md
- docs/passes/pass-235-2026-12-21-rename-band-invisible-name-fixed-band-path-shifts-measures-restores-via-row-bytes-14-22.md
- docs/passes/pass-236-2026-12-21-name-erase-warn-banner-fixed-blank-literal-0x0000-options-apex-box-corrected-84-not-80.md
- docs/passes/pass-237-2026-12-21-record-header-first-glyph-only-cell-pair-compaction.md
- docs/passes/pass-239-2026-12-21-caret-cave-thumb-2-ldr-w-removed-intro-looped-forever-pure-thumb-1-via-r3.md
- docs/passes/pass-240-2026-12-21-beginner-setup-pop-up-labels-still-japanese-font-decoded-string-table-not-located-no-patch-landed.md
- docs/passes/pass-241-2026-12-22-beginner-pop-up-labels-english-landed-vision-proven.md
- docs/passes/pass-242-2026-12-22-automated-llm-vision-pass-over-all-89-routes.md
- docs/passes/pass-243-2026-12-22-sai-intro-clip-reworded-story-classroom-vision-gated-cyan-name-answered.md
- docs/passes/pass-244-2026-12-22-story-school-dialog-vision-gated-vision-manifest-104-104-clean-on-the-current-build.md
- docs/passes/pass-245-2026-12-22-renderer-cave-vision-proved-draw-loop-cave-unreachable-on-36-routes.md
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
- docs/passes/pass-150-2026-12-14-op-stream-trace-divert-dispatcher-falsified-name-input-loop-never-invoked-on-dead-press-type-2-producer-dissolved-scene-loop-pin-in-flight.md
- docs/passes/pass-151-2026-12-14-docs-grill-stale-facts-fixed-vocabulary-home-supersede-markers-resume-trimmed-and-gated.md
- docs/passes/pass-152-2026-12-14-8-char-name-cap-is-the-seed-glyph-count-forced-cap-hook-falsified-unsafe-normalizer-unlocated.md
- docs/passes/pass-154-2026-12-14-boot-load-name-flattener-is-a-save-acceptance-gated-filler-flush-not-a-normalizer.md
- docs/passes/pass-153-2026-12-14-8char-slot5-livelock-falsified-invoke-gate-name-update-never-reinvoked.md
- docs/passes/pass-155-2026-12-14-rename-seed-clip-is-the-creation-time-filler-measure-cap-4-stored-at-f5419-before-the-saved-name-push-setter-never-re-measures.md
- docs/passes/pass-156-2026-12-14-8char-slot5-livelock-pinned-to-op-dispatcher-churn-inherent-to-the-5th-commit-reproduces-on-base-jp.md
- docs/passes/pass-157-2026-12-14-the-reorder-hook-has-no-code-region-cave-the-name-entry-code-is-packed-tight.md
- docs/passes/pass-158-2026-12-14-op-re-dispatch-loop-skips-the-cursor-advance-for-op-types-0x2c-and-above-pinning-the-5-char-name-scene-churn.md
- docs/passes/pass-159-2026-12-14-the-reorder-has-no-confirmed-safe-host-ff-caves-are-build-artifacts-close-caves-need-a-runtime-proof-in-place-is-blocked-by-the-shared-pad-base-literal-pool-a-fits-but-is-not-binding.md
- docs/passes/pass-161-2026-12-14-the-cursor-writer-is-the-name-scene-confirm-stage-flip-and-the-churn-is-a-content-level-closed-cycle-with-no-reachable-match-record.md
- docs/passes/pass-160-2026-12-14-cr-2-cave-confirmed-safe-no-real-references-runtime-proof-green-8-glyph-rename-band-identical-new-game-band-hook-fires-both-routes-byte-plan-drafted.md
- docs/passes/pass-162-2026-12-14-the-f8-stage-compare-keys-on-the-cell-index-low16-halfword-so-the-slot-5-churn-fix-is-an-authored-cell-2-stage-5-gate-plus-a-redirect-edge.md
- docs/passes/pass-163-2026-12-14-the-8-char-name-overflows-the-in-match-panel-name-row-and-the-record-name-rank-row-caps-at-two-glyphs-both-display-side-full-name-present-in-dff8.md
- docs/passes/pass-164-2026-12-14-the-combined-live-8-proof-the-162-fix-defers-the-pin-to-slot-6-the-band-clips-at-4-from-the-creation-time-measure-confirm-starves-the-live-8-stack-is-not-complete.md
- docs/passes/pass-165-2026-12-15-the-two-stressed-row-fields-close-as-document-not-fix-the-in-match-panel-row-cannot-fit-64px-in-its-layout-at-any-start-x-and-the-record-rows-cap-is-computed-per-frame-by-the-shared-builder-blob.md
- docs/passes/pass-166-2026-12-15-live-8-coordinator-build-proof-input-side-lands-display-side-clips-at-five-cells-the-seventh-commit-reboots-stack-unwired.md
- docs/passes/pass-167-2026-12-15-the-marker-hook-site-is-the-list-erase-loop-the-attr-writer-is-elsewhere-trace-landed-re-aim-queued.md
- docs/passes/pass-168-2026-12-15-band-plate-widen-go-geometrically-but-the-template-plan-is-falsified-the-display-band-is-row2-and-the-cell-count-source-is-the-next-pin.md
- docs/passes/pass-169-2026-12-15-cap-7-name-entry-landed-live-input-matrix-on-the-shipped-build-and-the-fold-merged-into-the-pass-160-row.md
- docs/passes/pass-170-2026-12-15-compliance-wave-24-groups-swept-15-rows-unified-the-rest-whitelisted.md
- docs/passes/pass-171-2026-12-15-b09-b11-fold-lands-the-gap-rows-decision-50-rules-slots-vs-drift-the-token-stray-fix.md
- docs/passes/pass-172-2026-12-15-the-normal-cell-tile-index-collision-and-the-crlf-stage-trap.md
- docs/passes/pass-173-2026-12-15-big-off-canvas-kept-as-jp-row-drop.md
- docs/passes/pass-174-2026-12-15-beginner-page-oam-slot-12-15-x-pin-code-hook.md
- docs/passes/pass-175-2026-12-15-warning-stack-closed-stale-live-reidentification.md
- docs/passes/pass-176-2026-12-16-name-token-bytes-restored-and-the-audit-sim-must-mirror-insert-idempotence.md
- docs/passes/pass-177-2026-12-16-bug-1-dialog-splitter-pins-and-falsification.md
- docs/passes/pass-178-2026-12-16-the-display-wall-was-already-closed-by-the-shipped-pitch-10-cave-and-the-widen-slice-is-falsified-by-measurement.md
- docs/passes/pass-179-2026-12-16-setup-slot-garble-source-map-and-oam-gate-chain.md
- docs/passes/pass-180-2026-12-16-record-speaker-garble-source-map-and-fp-speaker-gate-fix.md
- docs/passes/pass-181-2026-12-16-record-header-label-wrap-source-map-stager-advance-horizontal-reslot-deferred.md
- docs/passes/pass-184-2026-12-16-name-width-hook-cave-runs-but-the-live-pair-word-defeats-the-lead-gate.md
- docs/passes/pass-185-2026-12-16-the-name-band-wall-was-the-dead-beg-gate-skip-sink-not-the-plate-art.md
- docs/passes/pass-186-2026-12-16-the-free-zone-is-shared-every-stage-must-reserve-the-siblings-rekeyed-spans.md
- docs/passes/pass-187-2026-12-17-word-edge-forced-breaks-proven-on-screen-door-box-and-match-intro.md
- docs/passes/pass-188-2026-12-17-name-width-hook-lands-r0-lead-r1-pair-word-the-wide-stride-family-is-a-different-class.md
- docs/passes/repro-189-nameentry-rename-plates.md
- docs/passes/repro-189-erase-dialog.md
- docs/passes/pass-190-nameentry-rename-plate-defects.md
- docs/passes/pass-191-erase-dialog.md
- docs/passes/pass-192-erase-dialog-probe.md
- docs/passes/pass-193-settled-collapse-fix-probe.md
- docs/passes/pass-194-wide-stride-family-pin.md
- docs/passes/pass-195-banner-drawer-pitch-colour.md
- docs/passes/pass-196-settled-collapse-restamp.md
- docs/passes/pass-197-settled-collapse-classgate.md
- docs/passes/pass-198-banner-ink-landing.md
- docs/passes/pass-199-2026-12-17-nigiri-family-unified-on-the-recognised-term-decision-52.md
- docs/passes/pass-200-2026-12-17-c4-gfx-glyphs-deep-renderer-lands.md
- docs/passes/pass-201-2026-12-17-c5-textrecord-grammar-lands.md
- docs/passes/pass-202-2026-12-17-c3-stage-registry-lands.md
- docs/passes/pass-203-2026-12-17-c2-session-seam-lands.md
- docs/passes/pass-204-2026-12-17-settle-hook-pin.md
- docs/passes/pass-205-2026-12-17-door-box-crush-record-writer-gate-exoneration.md
- docs/passes/pass-206-2026-12-17-nameentry-caret-advances-16px-vs-8px-glyphs-reproduced-writer-unpinned.md
- docs/passes/pass-207-2026-12-17-bulk-compliance-sweep-given-name-dialogue-fixes-and-wb976-waiver-revoked.md
- docs/passes/pass-208-2026-12-18-caret-gate-probe-closed-shipped-object0-gate-verified-empirically.md
- docs/passes/pass-209-2026-12-18-the-in-match-name-row-cannot-fit-an-8-char-latin-name-no-pitch-is-both-legible-and-fitting-document-not-fix-re-confirmed.md
- docs/passes/pass-210-2026-12-18-class-a-record-header-hook-lr-safe-b-w-site-gate-in-tsv-scene-gate-proven-off-scene-ewram-ring-probe-empty-fix-unproven.md
- docs/passes/pass-211-2026-12-18-kifu-markers-repainted-as-go-stone-icons-decision-42-option-b-lands-stage-only-no-code-hook.md
- docs/passes/pass-212-2026-12-18-record-panel-cold-route-on-both-roms-committed-en-build-poisoned-by-the-uncommitted-record-hdr-hook-stage.md
- docs/passes/pass-213-2026-12-18-the-warn-stack-becomes-one-line-and-the-territory-garble-was-a-stale-shot.md
- docs/passes/pass-214-2026-12-18-door-line-and-intro-name-join-garble.md
- docs/passes/pass-215-2026-12-18-beginner-territory-label-runtime-scramble.md
- docs/passes/pass-216-2026-12-18-class-a-record-header-row-entry-frame-only-proven-reattempt-pokes-inert-hook-not-landed.md
- docs/passes/pass-217-2026-12-18-route-weakness-games-page-down-tap.md
- docs/passes/pass-218-2026-12-18-replay-button-word-repainted-as-replay.md
- docs/passes/pass-219-2026-12-19-gate-re-run-on-pass-218-chain-22-of-25-pass-class-a-and-undo-blob-fail.md
- docs/passes/pass-220-2026-12-19-beginner-undo-state-cell-repainted-on-in-5x7-decision-24-superseded-for-this-cell.md
- docs/passes/pass-221-2026-12-19-class-a-header-deferral-falsified-trace-proves-fill-side-cap.md
- docs/passes/pass-222-2026-12-19-class-a-header-fill-cap-lever-reopen-stable-cap-field-falsified-not-landed.md
- docs/passes/pass-223-2026-12-19-class-a-header-ruling-three-symptoms-two-upstream-stores-fill-tail-lever-dead.md
- docs/passes/pass-224-2026-12-19-class-a-header-lever-1-append-drop-falsified-between-compose-and-fill-scene-side-resume-logged.md
- docs/passes/pass-225-2026-12-19-replay-button-target-already-repainted-by-pass-218-fresh-scratch-reproved.md
- docs/passes/pass-226-2026-12-19-name-undo-reverted-to-baseline-class-a-remains-open-lever-2-not-started.md
- docs/passes/pass-227-2026-12-19-class-a-header-root-cause-confirmed-both-levers-blocked-known-limit.md
- docs/passes/pass-228-2026-12-19-class-a-re-deep-dive-nameentry-hook-force-block-decoded-generic-row-force-trampoline-not-a-composer-scene-name-drop-remains-unpinned.md
- docs/passes/state-warp-shot-fix-and-video-clip-protocol-2026-12-19.md
- docs/passes/pass-229-2026-12-20-record-header-label-n-name-shipped-class-a-name-clip-unchanged-known-limit.md
- docs/passes/pass-232-2026-12-20-class-a-header-restore-lever-and-descriptor-lever-falsified-by-vision-producer-reach-is-indirect-class-a-stays-open-known-limit.md
