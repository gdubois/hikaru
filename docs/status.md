# Status

## Resume here (2026-11-25, after pass 63)
- HEAD: the commit that last rewrote this block - `git log -1 --format=%H` on `main`; treat this block as
  current only while `git status --porcelain` is empty and `origin/main` matches local `main`.
- Verified playtest image `build/Hikaru no Go (English).gba` sha1 `4aa36ef79c1104a704cca16092e09680c5e12d9c`
  (`emu.py --smoke` clean; battery re-run in the next bullet), patch `dist/hikago_en_gfx_4aa36ef7.bps`
  218296 B, self-verified (base crc32 `5A6C7537` -> result crc32 `1F26D5EE`). Free ROM space `0x7fc78b`
  (unchanged since pass 56). Not published, per the standing rule.
- `tools/check.py`: 120 passed, 1 skipped.
- Text index (93 targets): 72 `painted`, 6 `shipped`, 5 `kept-jp`, 4 `nothing`, 3 `dead`, 3 `out-of-scope`,
  **0 `open`**. Every record of the `0x2CF250` link-dialog table is lettered except `gfx.linkmsg.friend`
  (`dead` by judgement, not proof - see its row notes).
- Battery (`tools/qa_shots.py`, 19 screens): SAME `boot` `archive` `title` `modes` `hub`; DIFF
  `name_entry` 2436, `name_warn` 2173, `options` 2457, `crt_record` 5392, `record_games` 5392,
  `record_details` 5392, `match_setup` 10230, `multiplayer` 10090, `freeplay` 2027, `match_tabs` 4013,
  `komi_values` 9338, `hcap_values` 9350, `beginner_page` 9962, `freeplay_panel` 710 - identical to the
  pass-61 run, which is right: the nine pass-63 records are never DMA'd on a single-player route.
- Nothing in the index is open, so the next slices are verification-shaped, not painting:
  1. **No link dialog has ever been seen through a real link session.** All 11 shipped records were forced by
     repointing the box-script entry operand at `0x2CF59C`. A two-instance cable session (or a scripted link)
     would confirm the records the game actually selects, and would measure the last unconfirmed box shape
     (a 2-line dialog, `y=14..49`).
  2. `gfx.linkmsg.friend` (`0x3C5A34`) is `dead` by judgement - a link session with a friend registered, or
     a watchpoint on the entry table, would settle it.
  3. Release: `tools/bps.py` output is ready (`dist/hikago_en_gfx_4aa36ef7.bps`); publishing needs the user.
- Standing rules: at most 2 subagents; a live subagent never builds and never runs `qa_shots.py`
  (scratch ROMs only, `--scratch work/gfx/pNN/scratch.gba`), the coordinator owns `build/` + battery +
  smoke + BPS; after every `commit()` check `git show --stat HEAD` against the expected path list, because
  generated/regenerated files (`docs/text-index.md`, `.tsv`, stage TSVs, anything a script `cp`s) land
  under "Unrecorded" and are easy to leave out.
- Traps that already cost hours: `docs/skill-gotchas.md` (block tile ranges collide silently in
  `tile_xy`; `--dump palette:0:1024`, not 1023; mGBA >= 0.11 quick saves are PNGs). Four more from pass 63:
  a *record's* 0-px tail sweep only proves that record is not selected by the running script - sibling
  dialogs need the entry operand repointed; a `grep` for a bus-address pointer is not proof a table row is
  unreachable (the engine picks records by row index); a luminance ink mask counts the link plate's gloss as
  kana (use `tools/gfx_inklines.py`); and a red-palette record cannot give `roles()` its ink/outline pair -
  shoot a blue-palette looker frame instead.
- Dispatch hazard, learned the hard way: `task` returned two job ids whose agents never registered - no
  transcript, no result, ~40 minutes lost. Confirm every dispatch with `read proc://` before relying on it.
- Savestate hazard: a state's shot is the VRAM of the build it was saved on. `tools/ss_obj.py ROM STATE`
  matches the state's OAM tile bytes against the ROM you pass it, so its *run list* is ROM-grounded but
  its *shot* is frozen; confirm every paint with a cold route run.

## Done
- Step 0 (repo setup): template, tools (skill.py, tbl/bps/romdiff), pre-commit hook (`core.hooksPath tools/hooks`), `rom.sha1` pinned (4 dumps), build.py + tests/test_text_patch.py identity test (base JP + `patches/hikago_v0.3_text.bps` == English v0.3 sha1), mesen (MesenQA AppImage + vendored dotnet 10.0.15), gba_bios, smoke boots the original ROM (KONAMI splash, frame 540).
- Recon head start: existing patch is open source — vendored to `docs/re/hikago/` (hikago.xml = all strings + pointer addresses; graphics/*.bmp = redrawn labels; menu.act).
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

## In progress
- Scene lettering (tatami-room hanging scroll, club-room 将棋部 banner and blackboard,
  located in `docs/re/chrome.md`) is background signage/prop art: KEPT Japanese per
  decisions.md #8, flag to the user if they want it redrawn.
- Done (pass 23 follow-up): the marquee's second message - `NO NAME HAS BEEN ENTERED` - is reached
  by `tools/routes/name_warn.txt` (name entry starts with two kana: press B three times to empty
  the field, walk to OK, press A), resident in the slot from f7700, whole sentence legible at
  f8400; its ink index went 15 -> 9, JP's body yellow rather than JP's outline orange. Two cold
  runs of the route diff 0 px. `docs/re/marquee.md` §Message B.
- Not tile art, needs BG-layer work (queued, not dispatched): the link menu's cyan dialog block and
  its name-plate kana - no OBJ covers those boxes, slots #10-#25 there are all-zero, sweeping the
  0x93300-0x93420 atlas changes 0 px; the text is on BG0/1/2 (DISPCNT 0x1740 / 0x1140). MatchLabels
  (pass 23) paints only the tile labels of those two screens.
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
- Archive title (`gfx.archive.records`) is fixed and shipped (pass 35) - if a future pass
  repaints it, regenerate chunky from `tools/gfx_unstage.py` output and probe the *settled*
  panel for the ink ramp, not a mid-frame palette dump.
- Phase 6 chrome, per screen: cold route to the screen (`tools/routes/`), `atlasmap.py`
  over candidate ROM runs -> `atlasgrid.py` for the cell map -> `gfx_labelbands.py` to repaint
  (or `gfx_labels.py` for OBJ/atlas-block cases). Remaining: the in-match top-right
  対局 plate (x196-235, y4-31, still JP in the build - pass 15 never found its art).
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

## Recent (committed 0d4c0110)
- Rows 104-107: save-corruption/integrity/uninitialized messages + ゲーム開始
  (in place, ptrs 0x2D5038/58/A4, 0x2D4FA4). jp_left limit-9000 had missed them;
  full scans in work/re/jp_ptrs_*_full.txt. Tutorial JP leftovers = dead tails
  (upstream XML covers 0x2D52A0+/0x2D59C8+; 0x2D08 block unreferenced) — see
  docs/re/untranslated.md. tools/tilefind.py + tools/routes/* committed.

## Recent (retro fixes, pass 16)
- `tools/qa_shots.py`: shots every routed screen on base JP vs the build and prints
  SAME/DIFF - the only gate for drawn Japanese (`jp_left` sees text tables only). It found
  the name-entry prompt above.
- `tests/test_gfx_namebuttons.py`: shape test + every byte must stay inside the button-art
  tiles mapped by `tools/p12_tiles.txt` (the other two shipped tables already had this).
- `mgba_run.py --shot` now names files `<rom>_fNNNNNN.png` (four shots used to overwrite one
  another); `mgba_sweep.py` gained `--out` for the base frame. Fixed the dependent path in
  `tools/p13_where.py`.
- `docs/re/graphics.md`: corrected the `HG\x05` record format (4-byte tag, plate pixels
  mistaken for header fields) and recorded that `0x4EE000-0x4F5900` is unloaded at f13800.
- Phase 5 verified visually: Yes/No popup, dialogs, HUD fit; gallery tabs gated
  by story progress (rank/gallery names check in Phase 8 tour with real save).

## Open bugs
(none)

2026-11-21: review map live: text/script.tsv (3519 JP=>EN rows) — edit `en` column, rebuild; see docs/re/text.md §Script review. Generator tools/scriptmap.py; staleness gated by tests/test_scriptmap.py.

## 2026-11-21 (pass 4, main session) — atlas crack attempt, NOT cracked
- Re-ran true-options probe (opt3 dump, f5300, DISPCNT=0040/BG2CNT=0083) + WRAM staging dump
  at f5300 (work/qa/wram_probe/ram.bin). VRAM 0xC000 (descriptor base, 4480 B) renders as
  gradients/streaks in 4bpp — NOT legible glyphs; VRAM 0xE000 = u16 pattern, NOT a tilemap;
  WRAM has no glyph bitmaps. Descriptor decode: "HG" | 4 | 70 | 4 | 0xc000 | 0x1180.
- Best remaining lever: static RE of blitter code at 0x3C1E00 (Ghidra/ARM). Full details in
  docs/re/graphics.md §Atlas crack attempt.
- Phase 6 graphics remains blocked on the glyph source — re-dispatch a worker with the
  graphics.md findings, or do static RE of 0x3C1E00 first.

## 2026-11-21 (pass 5, main session) — static RE of 0x3C1E00 CONFIRMED DEAD, worker re-dispatched
- Corrected static search (full-absolute 0x08XXXXXX patterns + region scan with proper
  ROM base): ZERO instructions decode in 0x083C1E00-0x083C2000, zero absolute-address
  refs anywhere in the ROM (LE u32 byte search + Ghidra instruction-text search).
  Region is pure data (color table + HG descriptor + 4480B atlas). Mesen cannot hook CPU
  VRAM writes or DMA writes; BizHawk not available. The 0x3C1E00 atlas is UNREACHABLE
  via in-repo tools.
- Phase 6 worker (agent Phase6Graphics-2) re-dispatched with graphics.md + status notes:
  finish OBJ-drawn chrome labels on options/archive/multiplayer/setup screens. The
  atlas block is excluded from scope (unresolvable with these tools).

## 2026-11-21 (pass 6, main session) — ARCHIVE SCREEN CRACKED AND SHIPPED
- Encoding solved: these labels are plain **4bpp chunky OBJ tile blocks** (8x8 tiles,
  4 B/row, low nibble = left pixel) loaded verbatim into OBJ VRAM at screen entry. The
  earlier dead ends (glyph atlas at 0x3C1E44, HG descriptor, "software blitter") describe
  the plate/gradient art, not the labels; the renders looked like noise because the block
  tiles are row-major over the tile grid while the drawn image is row-major over pixels.
- Shipped rows (`patches/gfx_labels.tsv`, 6 blocks x 256 B, in-place): 対局記録 -> RECORDS,
  個別データ -> DETAILS, 棋譜 -> GAMES, 終了 -> END.
- Tooling: `tools/p6_labels.py` (label + preview PNG + TSV row + --apply),
  build.py gfx-label stage (asserts the old bytes still match, fails loudly on drift),
  `tests/test_gfx_labels.py` (codec round-trip + tile-order regression + table shape).
- Verified: `tools/check.py` 8 passed; build sha1 `739bd194b70b45c19f305c4d2aca12981df1c120`;
  `emu.py --smoke` ok; `work/qa/p6_build1/f001550.png` shows all four labels in English.
- Glossary filled in (rulings + the four chrome terms).
- Polish open: the RECORDS title strip is white (ink index 7) on a light plate, lower
  contrast than the JP dithered original; only cosmetic, no two-tone outline implemented.

## 2026-11-21 (pass 7, main session) — chrome-label hunt: method + wall documented
- New locator `tools/p6_zero_sweep.py` (zero a ROM window, re-run a screen, diff boxes,
  print count + bbox). Proven sensitive: 0x4FF600 -> 620 px, 0x4FF800 -> 491 px on the
  shipped archive buttons.
- Control that reframes everything: with `--state-in ui_options.mstate`, zeroing ROM
  0x0-0x4000 changes nothing on screen -> code/art are staged into RAM at boot and the
  savestate restores them. Every earlier negative result for the options/setup/multiplayer
  labels came from state-based runs and proves nothing. Next hunt must cold-boot.
- Setup screen sweep hits only 0x4E1D40/80, 0x4E1F40/80 = the yellow cursor ball
  (bbox 113,18-124,29) — no text source in 0x4E0000-0x520000 for that screen either.
- Mapped the `HG` container families (02 OBJ maps / 05 tile-index maps over a raw 4bpp
  chunky pool / 03 label-sized *compressed* bitmaps at 0x3225C0-0x325xxx) and the 5-word
  descriptor tables that pair a screen's chrome items (0x2CE310, 0x539920, code refs
  0x68588-0x689C0). Type-03 payloads are not raw pixels: need a codec before redraw.
- Exact-mask screenshot-vs-VRAM matching: written, tested, deleted — false negatives, the
  plate's own brightness breaks exact masks. Zero-sweep is the working locator.
- No ROM/text changes this pass; build and patch unchanged (`739bd194…`).

## 2026-11-22 (pass 8, main session) — options screen labels redrawn: RENAME / ERASE DATA / END
- The pass-6/7 "menu chrome is OBJ sprites" wall was wrong for the **options** screen: the
  labels are BG tiles from the compressed atlas run **0x3C2044-0x3C2F84**. Cold-boot
  bus-read sweep (`tools/mgba_sweep.py`, `tools/lua/dev/hgread.lua`, mGBA 0.10.5) mapped
  atlas block → screen cell: `tools/p6_atlasmap.py` + `tools/p6_bgmap.py` (rows are
  contiguous +0x20 runs, x descending by 8). 119 cells over the three label bands.
- New painter `tools/p6_labelbands.py`: TTF (DotGothic16 16px) → 4bpp chunky tiles, clears
  JP ink indices, keeps the underline (`8` blue, `9` dark, `10` green — index 10 IS the
  green cap; clearing it makes the bar look eaten). Recipe + ink-index table in
  `docs/re/graphics.md` §Options labels.
- Terminology follows the v0.3 text patch: 名前変更→RENAME, バックアップ初期化→ERASE DATA
  (dialog at 0x2d3520 says "Save data will be completely erased"), 終了→END (same as the
  archive screen).
- Fixed `line_mask`: canvas width ignored per-char tracking, clipping the last glyph
  ("ERASE DAT" + speck). One shared fix, all label passes re-typeset.
- `patches/gfx_labels.tsv` +97 merged rows (103 total; duplicates merged first-old/
  last-new so the build's drift assert still holds). `tools/check.py` gate kept;
  `test_gfx_labels` row count relaxed to `>= 6`.
- Verified: `build == painted` byte-for-byte; JP-vs-English screenshot diff on
  `tools/routes/options.txt` @ f5300 confined to the three label bands (2457 px),
  underlines identical. New build sha1 `e540868bd87b01746d7d370eb1b8baa702e5483a`.
- Committed this pass's tooling: `tools/p6_{atlasmap,bgmap,labelbands,tiles_png,bmfind}.py`,
  mGBA harness (`tools/mgba_run.py`, `mgba_sweep.py`, `mgba-shim.c`), `tools/lua/dev/*`,
  `tools/routes/options.txt`, `tools/fonts/DotGothic16-Regular.ttf` (licence row added to
  `docs/fonts.md`).
- Next: same route for the remaining chrome — archive tab row/buttons, multiplayer menu,
  match-setup labels, in-match tab bars, Sai bubbles (each needs its own atlas run found
  cold; the archive buttons already work via `p6_labels.py`).

## 2026-11-22 (pass 9, main session) — name-entry screen: blocked, documented
- Added route `tools/routes/name_entry.txt` (title -> name-entry keyboard screen, shot at
  f6300) and ran the zeroing sweep over `0x3C0000-0x3E0000` and `0x4DC000-0x4F0000`
  (`work/qa/am_name{,2}.tsv`).
- Result: this screen's chrome is NOT paintable in place — its kana glyphs are shared
  between the instruction line and the keyboard grid (de-duplicated atlas: 28 of 350
  zero-boxes pin to one cell, the rest are unions), and the art region is inside a
  compressed HG container (no LZ77 header covers it; chunky render is noise; per-block
  entropy 9.97 bits). Details and the two entry routes in `docs/re/graphics.md`
  §Name-entry screen.
- The keyboard itself already has an alphanumeric tab (英数字) and 決定, so entering
  English names is not blocked by the engine — only the labels are unreadable.
- Tooling fixes committed: `tools/p6_probe.py` pins its own route (env `P6_ROUTE` instead
  of inheriting, unique scratch-ROM path so parallel runs cannot corrupt each other,
  `--frames` so `--shot` exists past the route end), `tools/p6_bgmap.py` skips the
  ambiguous `-` rows, `tools/mgba_run.py` ignores `#` comments in route files.
- No ROM or patch changes this pass; build unchanged (`e540868bd87b01746d7d370eb1b8baa702e5483a`).
- Next: crack the HG type-03 container codec (align a VRAM dump against the container) —
  it gates the name-entry chrome and the archive/story label bitmaps at `0x3225C0-0x325xxx`.

## 2026-11-22 (pass 10, main session) — deterministic screen -> ROM mapping; codec delegated
- New tools: `tools/p6_vramfind.py` (which VRAM tile blocks exist verbatim in ROM),
  `tools/p6_bgrom.py` (BG-map cell -> VRAM -> ROM offsets), `tools/p6_blobs.py` (which
  `HG\3\0` label containers a screen decompressed), `tools/p6_montage.py` (4-8 route
  shots in one read). Routes: `modes.txt`, `hub_{a,desk,book,left}.txt`.
- Pass 9 corrected: the zero-box unions were noise. VRAM-block matching settles it —
  2175 of 2300 non-blank blocks on the name-entry screen are raw in ROM, and *every*
  Japanese label cell is in the 125 that are not. Their art exists only inside the HG
  type-03 containers, so the container codec is the single gate for the remaining
  graphics text (details in `docs/re/graphics.md` §Name-entry screen, §Screen -> ROM
  mapping recipe).
- Type-03 cracked by subagent `Hg03Codec` — and it is **not** the label art: each container
  is `16 + 2h` bytes of u16 RGB555 (**`h` = colour count**, a multiple of 16) DMA-copied
  verbatim into PAL RAM. 272 well-formed headers (my 187 came from filtering `h` as if it
  were a height; the earlier 273 double-counted a magic run inside a payload).
  `tools/hg03.py verify` matches 10 whole payloads against a palette dump; `encode` rewrites
  one at equal size and survives a round trip. Loader = chunked DMA pump at
  `0x0800540C-0x080054C0`; asset tables `0x2D14E0-0x2D1520` / `0x2D30AC-0x2D30F8` hold
  (type-01 index map, type-04, type-03 ramp, null) records.
- The hub's mode bubbles (Story / Free play / Exit) are first-set **text** and already
  English — confirmed by the user's playtest of `dist/hikago_english_incomplete.bps`.
  My "bubbles are graphics" note was a bad inference from an SJIS-only byte scan: first-set
  kanji are `0x8xxx` game tokens, only the second set is plain Shift-JIS.
- Name-entry labels are graphics for sure by a different test: 入力 / 平仮名 / 片仮名 /
  英数字 / 名前を入力 occur zero times in the ROM in any form, so they cannot be strings.
- Text scope re-audited and still complete: label offsets `0x68418`, `0x6850c`, `0x68514`,
  `0x2cf4a4`, `0x2d4f05`+ all have rows in `text/script.tsv` / `text/untranslated.tsv`,
  and the hub mode bubbles are covered by `text/script.tsv` (`0x6730c -> Story`).
- Colours are not pixels: forcing all 15 non-backdrop colours of the four ramps loaded at
  f6300 to saturated red/green/blue changed **0** pixels of `f006300.png`. The label pixel
  data is still unaccounted for (`p6_vramfind` rules out ordinary planar tiles anywhere in
  the ROM, so the layout differs: chunky 8bpp + BIOS `SWI 0x0E`/DMA C2K, row-major strips,
  or RLE — the type-04 all-`FF`/all-`11` payloads are solid fills). `Hg03Codec` re-tasked
  onto that; new tools `tools/hg03.py`, `tools/hg03_trace.py`, write-up
  `work/qa/codec/FINDINGS.md`.
- Build unchanged (`e540868bd87b01746d7d370eb1b8baa702e5483a`); `check.py` 17 passed
  1 skipped; `emu.py --smoke` ok on the shipped build.
- Handed the user a playtest build: `build/Hikaru no Go (English).gba` and
  `dist/hikago_english_incomplete.bps` (self-verified via `tools/bps.py make`; note
  `tools/release.py` named in AGENTS.md does not exist — the bps step is `bps.py make`).
- Next: decode the pixel container, then letter English label strips and prove it by
  re-running `p6_vramfind.py` on a fresh VRAM dump — the new blocks must appear.

## 2026-11-22 (pass 11, main session + Hg03Codec) — label atlas cracked, banner codec cracked
- **The pass-9/pass-10 blocker was an addressing artifact.** With correct hardware
  addressing (DISPCNT `0x1740` bit 6 -> **BG2 is 8bpp**, char block `0x4000`, 64-byte
  tiles, map `0xF000`) the name-entry labels are **verbatim 64-byte ROM copies**: 254/378
  BG2 tiles raw in ROM, label text rows (map rows 5-7, 10-12) in contiguous runs
  `0x351874`-`0x3E6234`. The 40 non-verbatim tiles (VRAM `0xE800`-`0xF4FF`) are a 60-of-64
  DMA stride (40 jobs at f4568 copy 60 bytes from `0x33FF14` into 64-byte slots), verified
  40/40 against the f6340 dump; 7 tiles at `0xE000`-`0xE1FF` are RAM memset padding
  (loop at `0x08007468`), no compression anywhere. Cell map `work/qa/codec/labelmap.tsv`,
  render `work/qa/codec/labeltiles.png`, write-up `work/qa/codec/FINDINGS.md`. Pass-10's
  "label pixels unaccounted for" (§Colours are not pixels above) is superseded.
  Caveat: offsets are `rom.find` first-hit; confirm by diffing a repaint.
- **Rank-up banner** (hikago.xml `rankup1`/`rankup2`) = `0x4FFF04` (64x64) + `0x4FFB04`
  (32x64) stored as **chunky 4bpp** 8x8 tiles (tile order row-major), not the GBA-planar
  default: 69/69 non-blank tiles verbatim under chunky vs 2-5 under every planar variant
  (`tools/p9_codecfind.py`, proof table in `docs/re/graphics.md`). The XML records no codec
  and the game converts chunky->planar on load, which is why planar renders looked like
  garbage and why I wrongly distrusted the offsets for two passes.
- New tools: `tools/p8_rankup.py` (locate/preview/`--apply` repaint of the banner:
  outline kept, interior ink erased, lettering centred on the bubble *body* not the tail,
  sparks over the three SFX marks), `tools/p9_codecfind.py` (byte-exact codec
  identification), `tools/hg03_dma.py` (Hg03Codec), `tools/upstream_gfx.py`, routes
  `archive.txt`, `freeplay.txt`.
- Repaint renders correct at preview level (`work/qa/rankup_en7.png`: `RANK / UP!` plus
  three sparks). **Not yet applied to the gfx manifest, not built, not smoke-tested.**
- Remote moved: `origin` -> private `https://github.com/gdubois/hikaru` (created this
  session), template kept as remote `template`.
- Banner repaint **applied and verified in the build** (`patches/gfx_labels.tsv` rows
  `0x4FFF04` 2048 B + `0x4FFB04` 1024 B, equal-size so no drift assert). Proof chain:
  diff old vs new build = 219 runs / 543 B, every byte inside `0x4FFB04`-`0x500704`;
  re-reading the built block through `p8_rankup` renders `RANK / UP!` + three sparks
  (`work/qa/rk_built.png`); `emu.py --smoke` ok on the new build
  (`sha1 9f456f16c2529baf919bb35fe988fd6a7e6a6d2c`).
- Uniqueness proof that this block *is* the loaded asset: all 64 distinctive
  (>=3 colours) tiles occur at aligned (`mod 32 == 0`) offsets only inside
  `0x4FFB04`-`0x500704`; the 7 other matches are misaligned shifted reads. No absolute
  or relative pointer to either offset exists in the ROM, so upstream derived them -
  the tile-identity + alignment test is what pins them.
- Not verified: in-game appearance of the rank-up banner. No route or warp reaches it
  (it needs a grading-game rank-up), and `tools/debug/warp.lua` named in AGENTS.md does
  not exist. Filed as issue #1; AGENTS.md corrected to name the real route tool.
- Repo plumbing fixed: the clone was **shallow** (pushes to a new remote failed with
  `index-pack failed`) and `docs/re/hikago` was a **phantom gitlink** (mode 160000, no
  `.git`, no `.gitmodules`) so `hikago.xml` and the 31 upstream RE files were untracked
  and missing from every push. Unshallowed from `template`, vendored the RE files as
  normal content, pushed `main` to private `github.com/gdubois/hikaru`.

## Pass 10 (2026-11-22, session 3): name-entry label wall — correction and method
- **Correction to pass 9:** "Hg03 cracked the name-entry label atlas" was overstated.
  `work/qa/codec/labelmap.tsv` maps BG2 map cells (rows 5-7, 10-12) to ROM offsets, but
  rendering those pairs (8bpp, or 4bpp at 16 px cells, any palette base from
  `pal6300.bin`) gives structured strokes in wrong colours, and the hardware-correct BG2
  render (`work/qa/codec/bgview.py`: DISPCNT 0x1740 bit 6, BG2 8bpp chars@0x4000,
  map@0xF000, 378 tiles) is garbled at f6300 while the composed shot at f6300 is clean.
  The cell pairing is therefore not a usable paint target. This matches Hg03's own
  §"What this does NOT unlock" (mutating the f6300 ramps changed 0 screenshot px).
- Rank-up banner re-proved unreachable: `tools/p9_bannerfind.py` writes two scratch ROMs
  whose banner blocks are re-encoded planar and 8bpp (same offsets) and runs 24 routes x
  6000 frames with `--find` on the first banner tile. **Zero load events for both
  signatures** -> the negative no longer depends on a codec guess. Still needs issue #1.
- New tools: `tools/p9_vramcodec.py VRAM ROM OFF:LEN...` (which byte-form of a ROM block
  reaches VRAM; label tiles match **verbatim**, no conversion) and
  `tools/p9_mutate.py --rom --route --frame --loud OFF:LEN...` (mutation attribution:
  fill a range, diff the shot, print the changed pixel box — ties ROM ranges to visible
  boxes with no codec assumption). 0x400-granularity pass over the label region on the
  built ROM, f6300:
  `3E4900 box x2-238 y40-114 | 3E4D00 x0-238 y48-119 | 3E5100 x0-238 y56-127 |
   3E5500 x0-238 y64-103 | 3E5900 x0-238 y72-103 | 3E5D00 x0-238 y80-95 |
   3E6100 x112-206 y88-95 | 3E6500 no change | 351874 (blank tile) no change`.
  The window never settles (f6300->f12000 keeps changing 1.4-2.4k px/frame: the kana
  wheel/cursor animate), so attribution must always compare base vs mutation at the same
  frame. Per-tile pass over `0x3E4900-0x3E6280` in progress -> `work/qa/mutate/tiles.txt`.
- Name-entry screen in the **shipping build is fully Japanese**: cyan instruction
  sentence, the four mode buttons (平仮名/片仮名/英数字/決定) and the name box are tile
  art, not v0.3 text (`docs/re/hikago/hikago.xml` contains none of those strings).
  `patches/gfx_labels.tsv` has **no** rows in `0x3E4900-0x3E6300`.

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

## Pass 13 (2026-11-22): in-match action bar located to the tile family
- New route `tools/routes/freeplay.txt` (title -> A@900 -> A@3000 -> Down@5000 -> A@6000)
  reaches the **in-match free-play screen**; EWRAM `0x02007D50` = 11 there. Shot at
  `work/gfx/p13shot/f013800.png`. Frame 13800: `DISPCNT 0x1F40` (OBJ on, 2D mapping),
  BG0 map@VRAM 0x0000 (160x160), BG1 @0x1800, BG2 @0x3800 (0x1FD/0x200 cells blank),
  BG3 map@0x10000 32x32.
- **The six tab buttons are tile art, chunky 4bpp, 2x2 tiles (16x16 px) per character,
  pitch 0x80, ROM `0x4F5980-0x4F5C60`** (verified two ways: `+0x20` fill sweep
  `work/gfx/bar_sweep.txt` and per-tile ROM matching of the live OBJ/VRAM tiles in
  `tools/p13_objs.py`). Indices used: 0-7 plus 15 -> chunky, not planar (planar decode
  of the same bytes uses all 16 and is noise).
  | kanji | screen box | tiles |
  |---|---|---|
  | パス | (34,26)-(49,42) | 0x4F5C00 0x4F5C20 0x4F5C40 0x4F5C60 |
  | 終局 | (63,26)-(79,42) | 0x4F5B80 0x4F5BA0 0x4F5BC0 0x4F5BE0 |
  | 投了 | (93,26)-(109,42) | 0x4F5B00 0x4F5B20 0x4F5B40 0x4F5B60 |
  | 中断 | (133,26)-(147,42) | 0x4F5A80 0x4F5AA0 0x4F5AC0 0x4F5AE0 |
  | 待った | (162,26)-(178,42) | 0x4F5A00 0x4F5A20 0x4F5A40 0x4F5A60 |
  | 初手 | (192,26)-(208,42) | 0x4F5980 0x4F59A0 0x4F59C0 0x4F59E0 |
  Plate furniture: 0x4F5940 (fills the whole band, bbox (33,26)-(208,42), 1269 px) and
  0x4F5C80 (1973 px, bbox down to y=77). Shared right/bottom tiles (0x4F59E0, 0x4F5A60,
  0x4F5AE0, 0x4F5B60) have wide bboxes -> they carry plate shading too, repaint with care.
- The sword over the bar is **OBJ entry 13: 32x32 at (40,2), OBJ tile 0x280, palette bank
  12**; its 16 tiles are gathered from scattered ROM (0x4E19CC-, 0x7EF0A0-, 0x4E1044-).
  OBJ entries 14-19 are 8x8 at y=26, x = 33/63/93/132/162/192, OBJ tiles 0x10..0x24
  (stride 4) -> the same `0x4F59xx` family. OAM parse: y=attr0&0xFF, x=attr1&0xFF,
  tile=attr1>>8, size=attr1>>14 (my first pass used the wrong nibbles and found nothing).
- **Type-02 record fields corrected**: word order is `OBJ tile index, tile count,
  source selector, flag` — e.g. `0x449A94: idx 0x10 cnt 0x50` and
  `0x4499D4: idx 0x280 cnt 0x10` match the live OAM tile indices exactly. The records
  table `0x449900-0x44A600` is still **not** this screen's paint (fine `+0x40` sweep:
  zero changed pixels in the bar rows).
- `0x5E9EC0-0x5EC180` verbatim copy is **tilemap data, not glyphs**: only
  `0x5E9EC0-0x5EA0BF` is 4bpp tile art (plate furniture); from `0x5EA0C0` the copied VRAM
  span is the BG screen map (u16 entries). The four `work/gfx/mpool_*.png` sheets contain
  no glyph ink at all (0/480 tiles). Dead end closed.
- Zero-window sweeps: `0x448CB4-0x45C000` @0x800 = no change on this screen; only
  `0x3E4800-0x3F7800` and `0x5E4000-0x5ECC00` (map data) react. So the bar's ROM source
  is outside the type-02/04/05 record region: it is read directly at `0x4F5xxx`.
- Right-edge vertical strip at (224,16)-(232,64) = 0x385440 + 0x180-pitch triplets
  (0x385580/5A0/5C0, ... 0x385D00/D20/D40) — not text (paper strip).
- Vertical 対局 label at top-right (184,4) is still Japanese; pass 4 put it at
  BG1 ROM `0x4F0934` (unverified this session).
- Blue action-bar word (128,62)-(134,69): tiles 0x4F5DC0, 0x4F5DE0 (partial ink).
- New tools (promoted): `tools/p13_objs.py` (OBJ montage from dumped VRAM/OAM/PAL with
  2D OBJ addressing + per-tile ROM source match), `tools/glyphhunt.py` (bright-pixel
  component boxes + tile grid for a screen region).

## Pass 14 (2026-11-22): tab labels fixed — block-to-OBJ copy is skewed 4 bytes
- User report: SET UP rendered as "SFT UP" and the second line clipped.
- Cause: pass 13 wrote tile bytes at `base + 0x20*k`. The game copies
  `ROM[base-4, base+0x7C)` into the four OBJ tiles, so every row displayed one row too low and
  each tile's last row landed in a VRAM tile no OBJ displays. Settled by 64 single-pixel probes
  (`tools/mgba_sweep.py --step 4 --set 0x0F`, one changed pixel pair per window); map and
  evidence in `docs/re/graphics.md` §In-match SELECT-bar tab labels.
- `tools/p13_tabpaint.py` rewritten: paints the whole 0x80 block as one 16x16 canvas
  (index 0 transparent, caps solid ink 7). No per-cell ink/bg guessing — that guess had made
  the 初手 cell draw its letters in index 0 (transparent). `patches/gfx_tabs.tsv` regenerated
  from the unpainted build: 609 bytes / 87 runs (was 639/81).
- `tools/p13_oam.py` OAM decode fixed: attr0 = y/size, attr1 = x/double, attr2 = tile/prio/pal.
  It read x and tile out of the same word, which is why it kept missing OBJ entries.
- `tests/test_gfx_tabs.py`: run-range invariant now `base-4 <= off`, `off+len <= base+0x7C`.
- Verified: f13800 freeplay shot shows SET UP / UN DO / PA USE / GIVE UP / END GAME / PASS;
  JP-vs-English frame diff confined to the six cells; `tools/check.py` 19 passed 1 skipped.

## Pass 15 (2026-11-22): SELECT-bar word and 対局 column — RE, not yet painted
- New tool `tools/p14_layermap.py`: cold-boot with one BG left enabled, match each 8 px
  shot cell of a band against every 4bpp tile in VRAM (any of 16 palettes, any flip,
  <=10 bad px through the live palette) and grep the ROM for that tile's raw bytes.
  `--band x,y,w,h --keep <bg>`; replaces the throwaway scripts in `tmp/`.
- The blue-bar word (パス, box x104-135 y62-77) and Sai's bubble are assembled at runtime
  from a **kana glyph atlas** and drawn as OBJ: four 8x8 tiles per 16x16 glyph at unrelated
  ROM offsets (`work/gfx/bar_probe.txt`, table in `docs/re/graphics.md`), with the same
  glyph art reused by the bubble (パ's TL tile appears at VRAM `0x10488` *and* `0x106A8`).
  No -4 skew here, unlike the tab blocks. So there is nothing to repaint per word and no
  per-word block to sweep for — the English fix is finding those runtime strings
  (`パスします`/`1回` = zero SJIS hits) plus the glyph index, which also fixes the bubble.
  Nearest structural lead: `HG\x05\0` record boundaries bracket the atlas
  (`0x4F593C` -> `0x4F5C7C` = strip plate + six tab blocks).
- Top-right 対局 column (x196-235, y4-31): unfound. Nothing in `0x4EE000-0x4F5900` or
  `0x4F6100-0x4F7B00` maps there, `p13_oam --box` finds no OBJ, `p14_layermap` only
  map-region coincidences. `0x4E1980-0x4E1AA0` (`work/gfx/taiku2.txt`) is the **sword
  cursor** on a rotated/scaled BG0 (5 px advance per 8 px tile), not the label.
- Verified current build: freeplay frame 13800 JP-vs-English diff is confined to the six
  tab cells; smoke ok.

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

## Pass 17 (2026-11-23): SELECT-bar words painted, savestate gitignore
- `tools/p16_paint.py` promoted to `tools/gfx_barwords.py`: paints all six bar words,
  centred, and emits `patches/gfx_barwords.tsv` (6 rows x 896 B in-place swaps).
  `build.py` now applies that stage last of the four gfx stages; drift asserts pass.
- Words chosen from v0.3 prose + the tab glossary: PASS END RESIGN PAUSE UNDO FIRST
  (glossary row + decision note).
- `tests/test_gfx_barwords.py` guards offsets, equal lengths and that each new block is
  exactly what the painter produces for its word.
- `.gitignore` covers `save_states/` and `*.ss0`: the pre-commit hook refuses savestate
  binaries, so the three states stay regenerable artifacts (`tools/mgba_state.py`).

## Pass 18 (2026-11-23): QA battery fixed to shoot real screens; visual QA over it
- `tools/qa_shots.py` was shooting the *total frame count* of each route plan, which lands
  on the wrong screen: `main` f6335 and `name_entry` f6375 are both the name-entry screen,
  and `modes`/`archive`/`hub` were all the desk room - so its `SAME` verdicts proved
  nothing. It now iterates `qa_tour.SCREENS` (`from qa_tour import tour`) and shoots each
  screen's last documented frame; CLI args filter by screen name. `qa_tour.SCREENS["hub"]`
  frames 4500/6000 -> 8300/10000 (4500/6000 is still name entry; `hub_desk.txt`'s last A is
  at f8060).
- Battery on base JP vs build (`work/qa/shots/<screen>_{jp,en}.png`):
  title SAME (logo kept JP) / modes SAME (desk) / hub SAME (desk, glove on phone) /
  name_entry DIFF 821 / options DIFF 2457 / freeplay DIFF 1221 / match_tabs DIFF 2231 /
  archive SAME. Archive `SAME` is a **route gap, not a lost patch**: `archive.txt` never
  opens the CRT panel (f7380/f7450/f8300/f9500 all show the desktop, JP-vs-EN 0 px), while
  the shipped label blocks do differ in the built ROM (0x4FEC74 52/64 B, 0x4FED74 41,
  0x4FF6B4 30, 0x4FF7B4 29, 0x4FF8CC 51, 0x4FF9E4 50 changed bytes vs base JP).
- Text gate: `jp_left.py --sjis --gba-ptrs` on the build = **0 reachable JP runs**.
  `textcover.py` (release-ships-unseen-text gate) is N/A here: no TEXT-address hook exists
  in this harness, and the drawn-text equivalent is `qa_shots.py` + the shot read.
- Visual QA over the eight pairs (crops `work/qa/shots/qa18/`, `qa20/`):
  - options: RENAME (61,17)-(127,29), ERASE DATA (81,53)-(203,65), END (60,89)-(86,101) all
    legible, no clipping; the cyan underline crosses the capitals' bottom row, ink on top.
    Glossary gap found and filled: 名前変更→RENAME, バックアップ初期化→ERASE DATA rows.
  - name_entry: HIRA/GANA, KATA/KANA, A-Z/0-9, OK correct and glossary-exact; the kana keypad
    is Japanese by design (HIRAGANA mode) - accepted. Open bug stays the prompt marquee.
  - freeplay: tabs read PASS / END GAME / GIVE UP / PA·USE / UN·DO / SET UP, bar word PASS at
    (93,62)-(146,77). Side effect found: the six 0x380 word blocks are **also** a wall placard
    prop in the room - JP パス became EN PASS at (32,32)-(54,44), clipped by the screen edge
    exactly as the JP art was. Accepted (English prop text is not a regression).
  - accepted JP: title logo, brush name splashes, room props (manga cover (77,100)-(120,140)),
    the vertical 対局 marquee (213,0)-(223,160). Known open: Sai bubble 「1回 パスします」
    (bubble strips, in progress).
  - flagged, not graphics: the right-edge in-match HUD renders in the system 8x8 font and the
    JP 「り」 slot now shows a lone `i` above `0 / 7 OFF / 0 / OFF` - clipped by Sai's sprite
    and the panel edge in JP too, but the EN label may be truncated; wants a route check.
  - resolved (pass 26 follow-up): that HUD row is six 16x16 OBJ cells at y26 (x33-192,
    pal 8) drawn from the game's system font, decompressed into VRAM - its tiles match no
    ROM blob, so the lone `i` is a text/table question, not missing tile art.
- `python3 -X utf8 tools/check.py`: 36 passed, 1 skipped.

## Pass 27 (2026-11-23): one machine-readable text index

- `docs/text-index.tsv` (50 rows, header = 12 columns) is now the single catalogue of
  every text target in the patch: engine strings (3 rows), painted tile/OBJ art, dead
  duplicates, kept-JP props, and open leads. Columns:
  `id screen kind encoding jp en palette box stage ranges status notes`.
  `stage` = the patch file that writes it (`patches/gfx_*.tsv`, `text/*.tsv`, the v0.3 BPS)
  or a `file:` pointer to the write-up; `ranges` = ROM ranges (`0xSTART+0xLEN`, comma list)
  or `*` = that stage's whole write-set. Statuses: painted / shipped / open / dead /
  kept-jp / out-of-scope / nothing.
- `tools/textindex.py`: `--check` cross-checks the catalogue against every
  `patches/*.tsv` stage - column counts, unique ids, statuses legal, referenced paths
  exist, no two rows claim overlapping ROM ranges, **every byte any stage writes is
  inside exactly one row's declared range**, and no `open`/`dead`/`kept-jp`/
  `out-of-scope`/`nothing` row has a stage writing inside it. `--md` regenerates
  `docs/text-index.md` (grouped by status), `--dump ID` prints one row.
- Probes write findings into the index instead of only into prose:
  `tools/textindex.py --found ID --status S --ranges 0x..+0x.. --box B --palette P --stage S --notes N`
  updates (or appends) the row, rewrites the whole TSV so column counts cannot drift, then
  re-runs the cross-check and **rolls the write back** if the catalogue would disagree with
  the shipped stages. `--todo` lists the open targets with their ranges and next-step notes.
- `tests/test_textindex.py` gates the cross-check, the md being current, and the writer
  (a row update keeps the file valid; an impossible range is refused and rolled back), so
  the pre-commit hook refuses an index that has drifted from the shipped stages.
- What the checker found on first run (all real): the `0x4FFB04`/`0x4FFF04` rank-up
  banner rows were missing from any list; the 目半->KOMI record (`0x4E9CF4+0x100`) sits
  inside the komi digit family still marked open (`0x4E9A74+0xA00`) - split; the tab
  stage writes 2 bytes at `0x4F597D`, 3 bytes before the declared block (the pass-14
  skew); the marquee message B payload starts `0x4FDCAC` but only `0x4FDEAC+0x500`
  changes; the link-dialog atlas declared at `0x3C2D00+0x1B00` overlaps the *painted*
  options labels at `0x3C2064-0x3C2FA4`, i.e. one shared chrome/label atlas
  `0x3C2044-0x3C4800`, so the open range is now `0x3C2FA4+0x185C` with the overlap noted.
- `tools/p6_gfx.py` (OBJ tilemap render): read the flip bits at bit 10/11 (4bpp) or
  12/13 (8bpp) and honour the per-tile 4bpp OBJ palette bank (attr bits 12-14) when a
  palette dump is given; tile index is 12-bit for 8bpp. The old code ignored the bank,
  which is why the pass-26 OBJ probes rendered the wrong ink colour.
- `python3 -X utf8 tools/check.py`: 39 passed, 1 skipped.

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

## Pass 30 (2026-11-23): plate label shipped, shared tools pinned by tests
- In-match top-right plate: the 対局 word is 16 OBJ blocks of 4bpp art (strip x176-239,
  y0-15 at that layer, 1024 plate bytes, 842 of them on screen). Located by a
  colour-tag sweep, not by window zeroing: `tools/gfx_platemap.py` re-runs
  `tools/mgba_sweep.py --step 0x20` over the block range with each candidate byte set
  painted a far-apart colour, then tags every screen pixel with the byte that produced it
  -> `tools/plate_map.tsv` (byte, byte-index, x, y). Painter `tools/gfx_plate.py` reads that
  map and writes English into those exact bytes; shipped as `patches/gfx_plate.tsv`
  (build.py stage), index rows updated in `docs/text-index.tsv`.
- Shipped repaint: 対局 -> GAME, 5x7 capitals 1x at (196,3) (23 px wide, 72 ink px).
  Bigger does not fit: the JP word is 16 px wide in a 36 px box, and 2x (43 px) runs past
  the panel/bevel; the letters keep JP's white-on-light look (index 5 ink, JP's own value).
  Four ink pixels (211,4) (212,4) (212,7) (217,3) stay panel-coloured - their plate bytes
  rendered a colour shared with another block, so the sweep could not separate them. Pinned
  as `KNOWN_UNPAINTED` in `tests/test_gfx_plate.py`: fixing it (finer tag set) or making it
  worse fails the test instead of shipping quietly.
- `tools/gfx_unstage.py`: turns a shipped stage back off against a ROM that does not carry
  that stage, regenerating the `old` column from the pre-stage ROM (the plate rows' `old`
  bytes come from the JP dump, since earlier stages already moved them). Exact, idempotent,
  leaves every other stage's bytes alone (`tests/test_gfx_unstage.py`).
- `tools/gfxpatch.py`: dead `selftest` branch removed, `main()` guard so the module is
  importable, arg-count handling restored. `build.py` applies the plate stage.
- `tools/gbagfx.py`: `lz77_decode` now stops at the header's declared length. Real blocks in
  this ROM have a back-reference run that crosses the end (block at 0x165B95 declares 1396
  bytes and the last run overruns it), so the walker used to hand back more bytes than the
  block - wrong window sizes in every probe that walks LZ. Verified: all 1396 blocks in the
  JP ROM now decode to exactly their header length, and the built ROM is byte-identical
  (sha1 2aec3a69... unchanged).
- Removed gbagfx's `objwin`/`objmap` subcommands and `oam_objs` (unused by any other tool,
  and their attr shifts disagreed with `tools/objmap.py` - bank/bpp/size). One OBJ decode
  path is enough, and `docs/re/multiplayer.md` already records that its size bits are
  unreliable for non-square entries: sizes come from sweeps, not attr bits.
- New tests pin the shared plumbing every graphics stage depends on:
  `tests/test_gbagfx.py` (tile bit order for gba/chunky/gba8 + round trips; LZ77 back-refs
  clamped at the declared length; every LZ block in the ROM decodes to its header length),
  `tests/test_gfx_font.py` (glyph tables in shape, no two characters collapse, the hand-drawn
  small caps actually used), `tests/test_gfxpatch.py` (row parsing, old/new length rule,
  every `patches/gfx_*.tsv` is in build.py's list, every shipped row matches the built ROM
  on one side or the other), `tests/test_gfx_platemap.py` (committed map is a clean
  byte->pixel map, colour tags far enough apart to separate), `tests/test_gfx_plate.py`
  extended (word ink lands on mapped bytes, stage stays inside the strip).
- `python3 -X utf8 tools/check.py`: 62 passed, 1 skipped. Build unchanged;
  `emu.py --smoke` on the rebuilt ROM: ok.

## Pass 31-32 (2026-11-24): link-cable dialog message cracked and shipped
- The link-menu dialog's system message (three kana lines at (32,40)-(208,104), route
  `multiplayer.txt` f7970) is one HG type-04 `bpp=4` record: 74 64-byte blocks at
  **0x3C2FC4**, payload 0x3C2FD4, DMA'd verbatim to VRAM. Its first 32-byte tile is the
  container header (filling it moves 27185 px), so the first real tile is 0x3C2FF4;
  `tools/hg04.py` now accepts `bpp=4` records (`bpp=8` was assumed before), and
  `tools/hg04_png.py` renders them with the measured codec instead of planar noise.
- **Codec measured** (`tools/atlas_codec.py` + `tests/test_atlas_codec.py`): chunky 4bpp,
  low nibble = left pixel, row order = byte order, index 0 transparent. Probes: a 0x0F
  window lights even columns only (765 vs 462 lum), `enc(row0=15)` lights only y=0 of its
  cell, and zeroing a text tile reproduces the dialog frame there to within 40/255.
- **Cell map generated** (`tools/tilecells.py` -> `patches/gfx_link_cells.txt`): fill one
  window per cold boot with opaque index 15 and list the 8x8 cells it moved - 151 refs, 2
  tiles feeding 2 cells. `sentinel.py` cannot map this box: several palette indices render
  its greys, so sentinel credit is ambiguous and the map has holes.
- Shipped copy (`tools/gfx_link.py`, `patches/gfx_link_dialog.tsv`, build pass 32): three
  5x7 caps lines at y56/72/88, centred in the 176 px box. Ink = the whitest JP index at the
  cell, outline = the bluest, everything else index 0. Every variant that paints a plate
  colour leaves blotches, because the JP kana are anti-aliased (`work/gfx/p31/painted*.png`
  chain). Verified on-screen at f7970: `work/gfx/p31/ship2.png`.
- `tools/gfx_diff2tsv.py`: painted ROM -> gfx stage TSV. The documented pipeline
  (`gfx_unstage` -> `gfx_link` -> `gfx_diff2tsv`, see docs/re/graphics.md) reproduces the
  committed stage byte for byte; painting against the built ROM instead gives
  English-on-English rows (298 rows/741 B) and fails the drift assert.
- Tests added: `test_atlas_codec.py` (round trip, cell-row addressing, screen probe),
  `test_gfx_link.py` (row/tile alignment inside the record, the map is generated exactly by
  `tilecells.mapcells`, invariants over the swept run, the copy stays in the box and leaves
  the atlas outside the map alone, and undo-stage + repaint reproduces the shipped ROM).
- `check.py`: 72 passed, 1 skipped; `emu.py --smoke` on the built ROM: ok.
- Next: `gfx.linkname.plate` (kana name plate - codec unresolved, see
  docs/re/multiplayer.md §Repaintability), the rank-up banner (unrouted, issue #1), and
  the unreached `gfx.match.sizes` / `gfx.match.komi` labels.

## Pass 33 (2026-11-24): archive title contrast — RE tools calibrated, the wall is withdrawn
- `gfx.archive.records` (対局記録 -> RECORDS at 0x4FED74 + 0x4FEC74) ships legible but washed:
  light ink on a light plate. Eleven probe ROMs (`work/gfx/p33/`) tried to darken it; none
  gave dark ink (evidence in `docs/re/graphics.md` §Archive title contrast: OPEN):
  - the runs *are* the displayed art (flat fill blanks the left two kanji; the tiles appear
    verbatim in the f9500 OBJ VRAM at 0x10500/0x10400);
  - filling every tile with each of the 16 indices paints the plate colour in all 16 shots;
  - index 0 is the JP white keyline — transparent over a light backdrop, not black.
- **Two pass-33 readings withdrawn.** "No BG layer draws this screen (the map area is all
  tile 0)" was an artifact: `core.memory.vram` is 0x18000 bytes, so the documented
  `--dump vram:0:98304` never contained the BG screen maps; with `bgmap.py` fixed (its char-base
  and colour-depth bits were wrong too: CBB = BGCNT bits 2-3, 256-colour = bit 5), the BG0/BG1/
  BG3 maps at f9500 hold 53/32/59 distinct tiles while every layer-enable bit reads clear. And
  "the OBJ colour path is the only lever" went with the blank-map claim. Live model to test first:
  the JP kanji are *holes* — a light OBJ plate with the dark BG showing through transparent
  texels — so the repaint has to cut holes, not lay ink.
- **Register access is live; the bad bit maths was mine.** `core.memory.io.u16` is a live
  byte-indexed register file: writing 0x0000 at offset 0 blacks the frame, 0x0080 forces the
  display off (mGBA renders white), writing back what was read reproduces it, `io[0x130]` =
  KEYINPUT. Calibrated DISPCNT bits: 0-3 BG0-3 enable, 4 BG2 16bpp, 5 OBJ 1D, 6 BG3 16bpp,
  7 force-blank, 8-10 WIN0/WIN1/OBJWIN, 11 OBJ. Fixed `bgmap.py` (three DISPCNT bits; BGCNT
  map base `& 3` not `& 0xF`) and `ppu_regs.py` (dead `alt` column, BG2-16bpp bit);
  `mgba_run.py` gained `--dump vramfull` (the whole 0x20000, BG maps included).
- New `tools/regscan.py`: write 0 to one display register at a frame, print the box of pixels
  that moves — measures which register owns which art. Still needed: snapshots can't attribute
  art on this screen (DISPCNT reads 0x1140 through `io.u16[0]` but 0x1540 through
  `memory.u16[0x04000000]`, neither with an enable bit set while BG and OBJ data are live).
- `check.py`: 72 passed, 1 skipped (no new test: the register facts are pinned in
  `tools/ppu_regs.py`'s docstring; `regscan.py`'s own run is its check).
- Next: `regscan.py` at f9500 (`--route tools/routes/crt_record.txt --frame 9500`) to name the
  layer that paints the plate; then `objmap.py` over a `vramfull` + `oam` dump to read the
  label objects' attribute words (16bpp bit 10, bank bits 12-14); then the hole-model repaint.
  Unchanged otherwise: `gfx.linkname.plate` (codec unresolved), the rank-up banner
  (unrouted, issue #1), unreached `gfx.match.sizes` / `gfx.match.komi` labels.


## Pass 34 (2026-11-24): archive title contrast - the colour path is measured, the wall was a probe artifact
- `tools/regscan.py` now also clears **one DISPCNT enable bit** per probe (`DISPCNT!BG0`,
  `DISPCNT!OBJ` rows) instead of only zeroing whole registers. At f9500 on the JP base: killing
  BG0 changes 17,355 px in box (0,72)-(239,159) - BG0 is the plate; killing OBJ changes 5,505 px
  in (13,8)-(228,134) - OBJ is the labels; BG1/BG2/BG3 change nothing (0 px). DISPCNT reads
  0x1140 via `io.u16[0]` and 0x1540 via the bus view: bit 8 BG0, bit 12 OBJ, bit 10 BG2 (bus view
  only, paints nothing), plus bit 6, unused on GBA. Pass 33's DISPCNT list above is wrong;
  GBATEK is right (8-11 BG0-3 enable, 12 OBJ, 13 text windows, 14 OBJ effects, 15 BG3 effects /
  modes 5-6 BG2 16bpp), and `bgmap.py` + `ppu_regs.py` now print those maps - the mid-session
  change of bgmap's enable decode to bits 0-3 was itself the bug and is reverted (its
  `mode & 7` is now `& 3`).
- `tools/objmap.py` over `--dump vramfull` + `oam` + `palette` at f9500: the two labels are
  `obj#2 box(88,8) 32x16 <- 0x4FED74` and `obj#1 box(120,8) 32x16 <- 0x4FEC74`, both
  `4bpp pal0 prio3` - plain **OBJ palette bank 0**, no blend, no 16bpp, no special bank. Bank 0
  (5-5-5 RGB, from the f9500 palette dump): 0 transparent, 1 (139,139,139), 2 (197,197,197),
  3 (255,255,255), 4 and 10 (139,41,57), 5 (197,41,65), 6 and 11 (255,49,65), 7 (49,139,139),
  8 (65,197,197), 9 (98,255,255), 12 (65,106,164), 13 (0,180,238), 14 (98,98,98), 15 (205,205,205).
- Nibble histograms of both runs, JP vs build: JP uses {8,9,10,11,12,13,14,15} over index 0 - the
  JP RECORDS title is a cyan/red/grey gradient, not one ink. The EN stage uses **index 7 only**
  (49,139,139, luminance 112) over transparent 0, on a backdrop of mean luminance 191 (sampled
  from the f9500 shot). One mid-tone with no keyline: that is the entire "washed" bug.
- Pass 33's "filling every tile with each of the 16 indices paints the plate colour (16/16)"
  proves nothing: filling every tile paints the whole 32x16 object box in that value, so it
  measured the plate, not ink contrast. The "JP art is holes in an OBJ plate" model is dead -
  index 0 is transparent over a light panel and dark bank entries (4/10, 12, 14) do exist.
- Fix queued, no unknowns: repaint the two runs in JP's index language (ink 10 or 12, keyline
  15 or 3, background 0) from the unstaged image (`tools/gfx_unstage.py` -> `tools/gfx_labels.py`),
  rebuild, confirm with `mgba_run.py --route tools/routes/crt_record.txt --frame 9500
  --shot 9500`. Comparison dumps: `work/gfx/p33/{f9500,en9500}_{v,o,p}.bin`; renders
  `work/gfx/p33/{jp,en}_obj_objs2x.png`.

## Pass 36 (2026-11-24): gallery Name/Rank row - two live bugs, and the field is 5 cells
- The pass-33 leftover (`Name … Rank` reading as garbage on the CRT record screen) is text, not a
  gfx stage: 0x68418 `Name `, 0x68420 rank label, names 0x67CD8/0x67CE4 repointed to the free area.
- Root cause 1 (content): `text/script.tsv` row 0x7fc730 (岸本薫) held EN `KishimotoAkari Fujisaki` -
  23B written into the 24B record, eating its terminator and the bytes after it. Upstream
  `hikago.xml` uses `Kishimoto`; row is now `Kishimoto` (= what v0.3 already shipped there).
- Root cause 2 (tool): the two text2 insert stages shared a fixed free-area floor, and
  `FREE = 0x7FC739` sat **inside** the 0x7FC730 record (it ends 0x7FC748). Stage B's in-place write
  landed on stage A's overflow strings, so their pointers decoded mid-string (`Akari Fujisaki` ->
  `kari Fujisaki`). `free_at(rom)` now returns one byte past the trailing NUL run, never below
  `FREE = 0x7FC748` (the ROM is NUL from there to the end); the stages chain 0x7FC748 -> 0x7FC78b,
  the second adding nothing now that `/Rank` fits in place. Regression test
  `tests/test_text2.py::test_text2_stages_chain` (synthetic ROM, two stages, both pointers decode).
- Rank label width: the field is **5 cells** - JP `/ ランク` = `/` + blank + 3 kana. Direct byte
  probes (`work/gfx/p35/probe_*.gba`): `/ RankX` and `  Rank` both truncate after cell 5, `/Rank`
  draws whole. So no space after the slash (user ruling - the star icons sit to the right); row keeps
  max_len 6 with EN `/Rank`, leaving the record exactly as v0.3 shipped it (the JP leftover
  `83 4E` at 0x68426 is never reached because the string terminates first).
- Verified: all 5 repointed pointers and every in-place record decode to their EN (0 mismatches);
  `crt_record` f13000 renders `Name ああ /Rank` inside the JP footprint (x125-172 vs JP x125-178),
  star block at JP pixels; build sha1 `503e05e6…`; `tools/check.py` 73 passed 1 skipped.
- Pass-34/35's queued archive-title fix is now confirmed in-game: `record_details` f10400 renders
  `RECORDS` in dark chunky ink over the light panel (`work/gfx/p35/chg_record_details.png`), with
  `Name ああ /Rank`, `Total`, `Tmg.`, `Comp.` and the three buttons all English. No open question
  left there. (The `ああ` in the Name slot is the game's own default player name - no SJIS run
  `82A0 82A0` anywhere in the ROM, so it is generated by code, not a text record.)

## Pass 37 (2026-11-24): whole-build byte audit, duplicate text rows, full visual re-audit

- New `tools/audit.py` (+ `tests/test_audit.py`, so it gates commits): rebuilds the v0.3-only
  image, reads every declared write from `text/untranslated.tsv`, `text/script.tsv` and the
  nine `patches/gfx_*.tsv` stages, diffs base -> build (4518 ranges) and reports writes outside
  every declared window, records that overlap each other or the free area, gfx runs landing on
  a text record, and any record or repointed pointer that does not decode to its EN.
  3616 text rows + 447 gfx runs: 0 findings. Build is byte-deterministic (two runs identical).
- Audit finding, fixed: 10 text records were declared in **both** `text/untranslated.tsv` and
  `text/script.tsv` (`No`/`Yes`/`Don't`/`Pause` HUD pairs at 0x67AE8-0x68E60, 0x2D4E0B,
  0x2D4E10) - same EN, so the later stage silently owned them, and two rows carried the same
  pointer twice (`0x144ad8 0x144ad8`). Deleted from `text/untranslated.tsv` (107 -> 97 lines),
  deduped the pointer lists in `text/script.tsv`; byte-neutral, all ten still decode from
  `script.tsv`. `audit.py` now fails on a double-declared record, so the duplication cannot
  come back silently.
- Leftover-text scan (`jp_left.py --sjis --orig --gba-ptrs` on the build): one
  pointer-referenced JP run left - the known mid-record junk `0x440004 麹高メ`. 17 further JP
  runs sit in the HUD bank 0x66FBE-0x68DE2 (`通信エラーが発生しました`, `思考中です`, `いいえ`,
  `ウインク`, `数えます`, `どちらかを選んでください`, ...): no absolute 0x08 pointer anywhere in
  the ROM and no entry in `text/jp_ptrs2.txt` references them, so they are dead duplicate
  copies of strings already translated. shortcut: pointer-scan proof only, no zero-window
  sweep; upgrade to a `tools/mgba_sweep.py` pass over those ranges if a screen ever shows one.
- Visual QA, all 15 battery screens (`tools/qa_shots.py` = `qa_tour.SCREENS`), JP vs EN pairs:
  every painted label reads English -
  options (RENAME/ERASE DATA/END), archive (RECORDS + DETAILS/GAMES/END + `Name ああ /Rank /
  Total/Tmg./Comp.` board), name entry (marquee + HIRA KANA/KATA KANA/A-Z 0-9/OK), match setup
  (AUTO SETUP OFF, FX, 9 / 13 / 19 BOARD, BLACK, 5.5 KOMI, BEGINNER SETUP, HANDICAP, NONE), multiplayer
  dialog, freeplay/match_tabs bars, bubbles and the top-right GAME plate. No ghosting found.
  - Title-screen brush kanji 進藤: already kept-Japanese by decisions.md #8, but the catalogue
    had no row for it - added `gfx.title.brushkanji` (`kept-jp`). Not a paint miss.
  - Name-entry kana keypad: added `gfx.name.keypad` (`out-of-scope` - the grid is the kana input
    method, the A-Z 0-9 key is already English). Same reasoning as #8; veto if it should be
    romanized.
  - Ranked-match intro opponent splash (brush kanji 塔矢 / アキラ + face, `archive.txt` f3000,
    then a `GO!` circle at f4000): kept-JP by #8, but uncatalogued - added
    `gfx.splash.opponent` (`kept-jp`).
  - Polish only, not fixed: `AUTO SETUP`, `BEGINNER SETUP` and `HANDICAP` sit flush with the
    match-setup panel border (possible 1 px cap); freeplay tab cells stack `PA/USE` and `UN/DO`
    because the cell is 16x16.
  - Tool gap found: `qa_tour.SCREENS` had no `boot` or `archive` entry, so the battery only ever
    covered 13 of the routed screens. Both added (`boot` f150 KONAMI / f500 Konami Computer
    Entertainment Japan - all Latin; `archive` f8300 room chrome), both pairs SAME and read: no
    Japanese drawn art. `work/qa/battery.log` itself is a stale gitignored artifact - re-run the
    battery after every route or stage change and read the whole set of rows.
- Board-size selector fixed (this pass, shipped): the value cells composite **shared** digit
  tiles - units `0x4E6A74` (九: 9x9 + 19x19) and `0x4E6E74` (三: 13x13); tens `0x4E7074` (十:
  13 + 19), blank `0x4E6C74` (9x9); units OBJ at (175,2) <- VRAM 0x10400, tens OBJ at (143,2) <-
  VRAM **0x10600**. `十九` owns no cell, so an `NxN` label is impossible and the 19x19 plate read
  `19X9` after pass 24. `tools/gfx_matchlabels.py` now paints bare digits - 九 -> `9`,
  三 -> `3`, 十 -> `1` (3 rows: `5139060`, `5140084`, `5140596`), matching JP 九/十三/十九.
  Verified cold on the shipped build (`tools/routes/match_setup.txt` f11200/f14080/f15340,
  `work/qa/shots/p38/sizes_z4.png`): `9 / BOARD`, `13 / BOARD`, `19 / BOARD`, dot and chrome
  unchanged. Sizes ARE selectable - d-pad RIGHT to the 盤面選択 dot, A, DOWN, A - pass 23's
  "arrows change no cell" was measured with the cursor still on the top dot (corrected in
  `docs/re/multiplayer.md`). Earlier sections that write the plate as `9X9` describe pass-24 art
  and are superseded. Build sha1 `fb650364…`.
  Not re-checked: the link-menu path that reuses the 九 block (same windows/records, so it should
  render identically), and the komi/handicap value cells, still Japanese.
- Glossary audit: `glossary.md`'s **Characters** and **Places** tables were still the empty
  template placeholders, so "names match the glossary exactly" had nothing to check against.
  Filled both from the shipped text - 16 characters (Sai, Akari, Hikaru, Akira, Shindou, Touya,
  Meijin, Kaga, Tsutsui, Mitani, Kaneko, Kishimoto, Heihachi, Ishikawa, Inoue) and 2 places
  (Kutsuwa, Kaio junior high), JP forms read back out of the text TSVs, not guessed. A fuzzy
  sweep of all 1369 unique EN words in `text/*.tsv` against the glossary found no misspelled
  name - only ordinary English morphology (`plays`/`point`/`opponent`). Trap recorded: the
  upstream `docs/re/hikago/hikago.xml` has one speaker tag spelled `Tsitsui`; the ROM text only
  ever says Tsutsui (58 occurrences), so the typo must not be copied into new labels.
- Catalogue rows added for the two gaps the visual pass surfaced: `gfx.title.brushkanji`
  (`kept-jp`, decisions.md #8) and `gfx.name.keypad` (`out-of-scope`, kana input method);
  `docs/text-index.md` regenerated with `tools/textindex.py --md`.
- `AGENTS.md`: `work/qa/battery.log` marked as a stale gitignored artifact - the log had 13 rows
  while 16 routes exist (boot and archive shots were never logged), so a pass that trusts the log
  silently skips two screens.

## Pass 38 (2026-11-24): the ranked-match path is mapped cold; rank-up banner still unseen

- New route `tools/routes/match_start.txt` reaches a **live ranked 9x9 game** (vs 藤崎あかり,
  komi 3.5, Black to play) on every cold run: title -> name entry -> room hub -> go salon ->
  対局設定 ring (page 2, our English labels) -> komi submenu -> back to the top node -> `A`.
  The ring is a node graph, cursor anchored with `tools/dotfind.py` after every key:
  `B`(118,24)=GAME START, `C`(156,44)=BOARD, `D`(172,80)=COLOR, `E`(154,114)=HANDICAP,
  `F`(118,132)=BEGINNER SETUP, `G`(82,114)=KOMI, `A`(64,80)=AUTO SETUP, `H`(84,44)=FX;
  edges `B-down->F`, `F-left->G`, `G-up->A-up->H-up->B`, `B-right->C-right->D-down->E`.
  `A` on a node opens its submenu: KOMI = numeric pad (`無 / -3 / 3..8`, cursor starts on 5),
  HANDICAP = digit pad, plus 盤面選択, 手番選択 and 演出表示切替.
- Why every earlier pass concluded "the d-pad does nothing in a match": the opponent intro
  (portrait + speech lines) **eats d-pad keys**. `A` dismisses one line per press; the board is
  live only after the last line (verified f20900, hand cursor holding a ghost stone on tengen).
  Board geometry: intersections `x = 15+16c`, `y = 15+16r` (9x9), measured with
  `tools/boardcells.py`. `SELECT` opens the in-match action bar (tabs パス/終/投/中/待/初);
  any d-pad key closes it, `START` confirms the highlighted tab.
- `gfx.rankup.left` / `gfx.rankup.right` (0x4FFF04 / 0x4FFB04): **still not seen on screen** -
  not a paint defect, the scene was never reached. The wall is now one step: finish a won game.
  Recipe recorded for the next attempt (in progress): park on `E`, handicap >= 5; park on `G`,
  komi `無` (0) -> Black is ahead 5-0 with no moves played; `B` + `A`, clear the intro, then
  `SELECT` and walk to `終` with the **shoulders** (L/R untested) and confirm with `START`,
  confirm the 終局 prompt. Open question: whether the banner fires on a single rank step.
- New probe tools (documented in `tools/README.md`): `dotfind.py` (ring cursor centres - the
  only safe way to anchor route nav), `boardcells.py` (board grid / cursor / stones from a match
  shot), `ramgrab.py` (RAM + shots at several frames of one cold run), `vramtilewatch.py` (which
  frames a ROM block's tiles land in VRAM; default `--sig 0x4FFF04:0x800`), `routetl.py` (route
  file as a frame timeline). shortcut: `routetl.py --tail` with no count raises IndexError;
  pass it a number.
- Shots: `work/gfx/p39/{winb,keys2,keys3,winc}/*.png`; routes under `work/gfx/p39/routes/`.

## Pass 39 (2026-11-24): the COLOR cell reads WHITE; komi/handicap values and the ring titles stay open

- Shipped repaint: setup-values **COLOR** cell `白番` -> **WHITE**, the mirror of the pass-2x
  `黒番`/BLACK cell. Painter record `("白番", 0x4E769C, 0x400, [(0,192,62,4,8)], (2,2,30,62))`
  in `tools/gfx_matchlabels.py`; the cell reloads from canvas 0x4E769C, sibling of the 黒番
  canvas 0x4E729C (chain listed on `tools/routes/match_values.txt` at `color_conf` f25880,
  0x4E769C..0x4E7A7C). New route `tools/routes/match_color.txt`: `match_start` prefix, then
  `right right` onto D(172,80)=手番選択, `A` opens the pad (黒番/白番/ニギリ), `down` steps to
  白番, `A` commits; the top plate cell (192,62) reloads. OAM/VRAM/palette dumped at f13460
  (`work/gfx/p40/color/plate_f013460_*`). The 4x plate crop reads **WHITE** in the family's
  outlined style, ring cursor at left; the size sheet (f11200/f14080/f15340) still reads
  9 / 13 / 19 over BOARD, so the stage change did not disturb the shared 九 block.
- Gate on build `c73ad1ca…`: `check.py` 75 passed / 1 skipped (22 label rows + the colour row);
  battery 15 rows - SAME boot/archive/title/modes/hub, DIFF name_entry 2436, name_warn 2173,
  options 2457, crt_record/record_games/record_details 5392, match_setup 9878, multiplayer
  10090, freeplay 1951, match_tabs 3937. multiplayer (link menu, reuses the 九 block) is
  unchanged, which closes pass 37's "not re-checked" caveat.
- **Komi values other than 5.5 and handicaps beyond 無 are deliberately left unpainted.** The
  blocks are recorded - 0x4E9B14/0x4E9B34, 0x4E9E14/0x4E9E34, 0x4EA014/0x4EA034/0x4EA054,
  0x4EA494 - but the canvas is 32x16 while the digit cell is 32x8 and the canvas->value mapping
  was never pinned; negatives light a 16x8 minus at (8,106). Painting an unmapped block ships a
  wrong komi. Ladder route `tools/routes/match_commits.txt`. shortcut: the earlier h1..h8
  handicap ladder walked off the ring; the valid leg is `D-down->E`.
- Ring/pad **titles** are neither v0.3 text nor the painted family (probe, mine): `盤面選択`,
  `手番選択`, `コミ設定`, `置き碁`-as-title and `演出表示切替` do **not** occur as contiguous
  SJIS anywhere in the JP ROM, so they are not ordinary text records. The pad entry words are
  SJIS but the copies v0.3 patched are dialogue ones: `黒番` 357 hits (0x06850C -> "B"), `白番`
  9 (0x068514 -> "W"), `ニギリ` 5 (0x279C84 patched, 0x2D9B85 left JP), `置き碁` 4 (3 patched).
  `docs/re/hikago/menu.act` is a 768-byte tile bitmap, not a string table. `objmap.py` on the
  f13460 pad dump finds no ROM match in 0x3C0000-0x520000 for the pad cell tiles (two tiles hit
  0x3F3388 / 0x4DCA68 / 0x4DCFA8). So the ring titles + pad entries sit in an unmapped table or
  art - the next RE slice, not a gfx stage we can paint today.

## Pass 40 (2026-11-24): ring titles sourced - the pad words are tile art, not runtime text

- Pass 39's open question is resolved and half of it was wrong: the ring's node titles and the pad
  entry words **are OBJ tile canvases**, not engine-rendered text. `DISPCNT` = 0x1140 at these
  frames (bit 12 OBJ only, no BG plane, no window) - nothing on the 対局設定 screen is text.
- What made them findable: `tools/objmap.py --runs` (per-OBJ **contiguous** ROM source) with
  `--rom-pool 0:0`. The pass-39 probe matched one 8x8 tile at a time inside 0x3C0000-0x520000, which
  scatters the hits; the DMA unit is a whole cell and the banks sit above 0x4EB000.
- Titles (OBJ pal bank 2, upper nibbles 8-15; one 32x16 canvas = two kanji): 盤面選択 =
  0x4EB50C + 0x4EB40C, 手番選択 = 0x4EB72C + 0x4EB62C, 手合割設定 = 0x4EB9D4 + 0x4EB8D4 +
  0x4EB854 (half-height tail cell), コミ設定 = 0x4EBE9C + 0x4EBD9C, 自動設定選択 = 0x4EC4EC +
  0x4EC3EC + 0x4EC2EC (wraps to two lines), 演出表示切替 = 0x4EC1C4 + 0x4EC0C4 + 0x4EBFC4 (two
  lines), 初心者 page 対局 = 0x4F0964. The handicap pad's title is 手合割設定, not 置き碁選択.
- Pad entries (OBJ pal bank 1, the bank the shipped value plates already use): board pad 九
  0x4EC60C, 十三 0x4EC6F4, 十九 0x4EC8BC; colour pad 黒番 0x4ECA84, 白番 0x4ECC4C, ニギリ 0x4ECE9C,
  無 0x4ECE1C. Confirmed still Japanese on the shipped build (shots `work/gfx/p41/ent/`): the patch
  only covers the ring's value plates.
- Handicap/komi **digit stones**: 16x8 half-stones contiguous at 0x7F12C8 / 0x7F1360 / 0x7F13F8 /
  0x7F1490 / 0x7F1528 / 0x7F15C0 / 0x7F1658 / 0x7F16F0 / 0x7F1820, records striding 0x98 through a
  table at 0x7EF000-0x7F1900 - the family that also holds the painted GAME/START buttons. The
  numerals are Latin in JP, so this is a `kept-jp` row, not work.
- Index rows: `gfx.match.padtitles`, `gfx.match.padentries` (`open`), `gfx.match.padstones`
  (`kept-jp`); `docs/text-index.md` regenerated. Write-up: docs/re/graphics.md, "Match-setup ring
  pad titles, pad entries and digit stones".
- Paintable with the existing stage machinery: yes. Entries are bank 1 nibbles 1-7 - exactly the
  ink convention `tools/gfx_matchlabels.py` uses - and the titles are the same canvases with ink
  shifted to nibbles 8-15. Two rules: every word has independent copies (選択 x3, 設定 x2, the 定
  half x4) that all have to be repainted, and none of these canvases' tiles occur anywhere else in
  0x300000-0x800000, so there is no `gfx.match.deadtwins` trap.
- Next slice (gfx stage): lay the English words out across each pad's cells (2 kanji per 32x16
  cell, so "HANDICAP SETUP" spans the title's three cells rather than replacing one), and pin the
  DMA source of the handicap title's trailing 定 lower half before painting that pad.
- Tools: `objmap.py --runs`, `gfx_blocksheet.py --pal/--bank` (reads a canvas run out as a word with
  the frame's palette). Routes `tools/routes/{match_ring,match_setuppad,match_titles}.txt`; shots
  `work/gfx/p41/{jpt,jpt2,ent}/`, `canvas_words.png`, `title_crops.png`.

## Pass 41 (2026-11-24): the rank-up banner wall is an unidentified SRAM rank field

- `gfx.rankup.left` (0x4FFF04) / `gfx.rankup.right` (0x4FFB04) are **still unverified on screen** -
  not a paint defect, the event never fires. Detector that works: `tools/vramtilewatch.py --sig
  0x4FFF04:0x800 --tiles 4` over the new win route `tools/routes/rankup.txt` (9 handicap + row-1
  wall -> the beginner AI resigns; kifu card proved `14 moves / B +Res`): 60410 frames, **0 hits**
  for both blocks. `mgba_run.py --find` is blind here (chunky ROM -> planar VRAM conversion).
- The banner is a rank-up *event*: fresh save = Rank 1 star / `0W 0L 0D`; the scripted resignation
  wins change only SRAM checksum `0x0105` and flag `0x0288`; a counted draw prints `SCORE:760` and
  the only EWRAM u16 tracking it (`0x0200003E`) is display scratch - poking 30000 into it at
  f300/f15000/f24200 never moves the printed number. `760` is nowhere in the 32 KB SRAM save.
- Still unmapped: the win/rank counter field, and the chain that banks a result (post-game kifu card
  -> `終了`: DOWN,DOWN from the kifu NEXT arrow reaches `棋譜保存`/`終了` at f31600/f32500, but `A`
  there did not close the panel, so no second match and no accumulated wins).
- New probe flags in `tools/mgba_run.py` (reusable, documented): `--poke FRAME:ADDR:VAL`,
  `--findram FRAME:VAL`, `--ramdump FRAME:REGION=out.bin`, `--sav FILE` (SRAM in/out across cold
  runs; it writes SRAM back unconditionally at run end - never point it at a real save).
  shortcut: the rank field is still unknown, so the pokes could not force the banner; upgrade path is
  the decompression call site for `0x4FFF04` (see `docs/re/graphics.md` §Rank-up banner).
- Shots: `work/gfx/p40/{w1,p1,p2,p3,ram1,det,rec1,g9,g10}/`.

## Pass 42 (2026-11-24): ring pad titles and pad entries painted

- Every pad word sourced in pass 40 is now English, painted with the existing stage machinery
  (`tools/gfx_matchlabels.py` +21 rows -> `patches/gfx_matchlabels.tsv`, 43 rows). Titles: 盤面 ->
  `BOARD`, 手番 -> `COLOR`, コミ -> `KOMI`, 演出/表示/切替 -> `EFFECTS` (+ two blanked siblings),
  自動/設定 -> `AUTO SETUP`, 対局/設定 -> `GAME SETUP`; the unused 選択 / 設定 sibling cells are
  painted blank because JP ink there would read as garbage next to an English word. Pad entries:
  九/十三/十九 -> `9`/`13`/`19` (same digits as the shipped value plates), 黒番/白番/ニギリ/無 ->
  `BLACK`/`WHITE`/`NIGIRI`/`NONE`. Titles draw in bank-2 nibbles 15/8, entries in bank-1 7/1.
- Proof, all on the built ROM (`sha1 5a5e6ae701e7745598163b2bf1ae8ca338ecc9b8`): `objmap.py
  --runs --rom-pool 0:0` resolves the *new* bytes as each OBJ's contiguous DMA source
  (`work/gfx/p42/{en-pads,en-titles,en-auto,en-auto2,en-hcap}/` - frames f012100 f013960 f012900
  f014800 f018900 f020400 f022200 f016900), `gfx_blocksheet.py --pal --bank` reads every canvas out
  of the ROM bytes as its English word (`work/gfx/p42/painted_cmp.png`), and the screenshot sheet
  (`work/gfx/p42/shots_cmp.png`) shows the ring, each pad, the beginner page and the link-cable
  menu: no regression on the shipped value cells, the handicap pad and the digit stones are untouched.
- Tests pin the new rows: bank-2 ink pair per title row, blank siblings carry no ink, the seven
  entry rows resolve to the pad cells the fill probes proved live, JP ink outside each paint box
  is either untouched or blanked, no two rows overlap. `docs/text-index.tsv`: `gfx.match.padentries`
  and `gfx.match.padtitles` -> `painted`; two open rows added for what is left on this screen -
  `gfx.match.hcaptitle` (handicap pad 手合割設定, 4 canvases; pass 43 pinned the 定 as one 16x16
  canvas 0x4EB854+0x80 with duplicate 0x4EBAFC+0x80) and `gfx.match.begheader` (beginner page big
  対局設定 header, 0x4F0464+0x1C0 / 0x4F0664+0x1A0 - per-tile hits, not one contiguous run).
- Next slice on this screen: the 初心者 pad (big header + 目算 / ヒント / 警告 / ノーマル /
  地合表示 / 待った body cells, all OBJ cells of the same frame - pin them at
  `work/gfx/p42/en-titles/f022200`), then the handicap pad title. Same recipe as this pass:
  fill-probe the live copy, one row per canvas, bank-2 ink.
- Correction after that build (pass 43's probing found it): objmap's OBJ size decode was wrong - attr0
  shape bits and attr1 size bits pick a **pair** - so 九 (0x4EC60C) and 無 (0x4ECE1C) were logged 16x8
  while they are 16x16 cells; those two rows cleared only their top halves and the kanji's lower
  strokes stayed on screen under the English. Both rows now span 0x80 (four tiles, ink box 0,0-15,15),
  which also lets `9` blow up x2 like its `13` / `19` neighbours and `NONE` sit centred in its 16 px
  cell. Read-back with no build involved: `gfx_matchlabels.py rom/… --scratch` writes a JP image with
  only this stage applied, and `gfx_blocksheet.py SCRATCH 0x4EC60C 0x80 --cols 2 --bank 1 --pal
  FRAME_palette.bin` (same for 0x4ECE1C, frame palettes f012100 / f013960) decodes the stage bytes as
  `9` and `NONE` filling their cells - `work/gfx/p42/halfcanvas_cmp.png`; the scratch image's bytes at
  both offsets are exactly the TSV `new` columns. Engine-side, `objmap --runs` reports each whole cell
  as one contiguous 4-tile DMA source at the painted offset (`work/gfx/p42/en-pads2/f12100` /
  `f13960`) - that dump came off `sha1 092cd69aacc85bc1074186aeb5b6ca52de255d8e`, which also carries
  RankupPaint's rank-up rows, so treat the scratch decode as the paint proof; the canvas bytes in that
  build are byte-identical to the stage output.

## Pass 43 (2026-11-24): komi/handicap value canvases mapped

- Every value the two numeric pads offer now has a pinned canvas, proven cold on the JP base ROM
  (`rom/Hikaru no Go (Japan).gba`, never the build). New routes `tools/routes/match_komimap.txt`
  (komi 5,4,3,6,7,無,-3,-6,-7 + the pad-open frame) and `tools/routes/match_hcapmap.txt` (handicap
  無,9,8,5,6,7,4,3,2 in cursor order + pad-open + title frame). Pass 39's blocker died here: the ring
  *node* cycles its own value under left/right, so no pad-ladder walk is needed. Per frame
  `tools/mgba_run.py --dump vramfull oam palette`, then `tools/objmap.py --runs` for the contiguous DMA
  source and `tools/gfx_blocksheet.py --pal FRAME_palette.bin --bank {2,1}` to read each canvas out as
  the digit it stands for (`work/gfx/p43/plates/{komiplates,hcapplates,stones}.png`),
  plus `tools/gfx_present.py` (new: ROM canvas x frame VRAM dump -> present/absent and the VRAM address
  it lands at; `tools/README.md` line added). Shots/dumps `work/gfx/p43/{komi,hcap,plates}/`;
  the table (canvas+len, OBJ box, tile size, palette bank, route + frame per row) is
  `docs/re/graphics.md` "Komi and handicap value canvases (pass 43)".
- Offered sets measured on screen: komi `無 -3 -6 -7 3 4 5 6 7` (cursor starts on 5), handicap
  `無 2 3 4 5 6 7 8 9` (the handicap cursor starts on 無, its committed default); no 1-stone handicap,
  no komi 8/9 (pass 38/39's note said komi `3..8` - the pad tops out at 7). The value cell is
  **32x32** (`+0x200`, OBJ (24,92) for komi, (172,126) for handicap) - pass 39's "32x16 canvases /
  32x8 digit cell" and its eight candidate offsets were tile addresses inside these records
  (0x4E9B14 = 0x4E9AF4+0x20 = tile 1 of 七). Komi negatives are not a minus sign: the ring writes
  逆 + digit + 目半 ("reverse komi"); only the pad stones carry a real minus.
- `tools/objmap.py` bug fixed: OBJ shape 00 / size 01 decoded as 16x8, it is **16x16**. That bug is the
  whole of pass 40's "the 手合割設定 title's lower half has no DMA source": the trailing 定 is one
  16x16 canvas `0x4EB854+0x80` (tiles 0x4EB854/74/94/B4 land in OBJ VRAM 0x11C80-0x11CE0, live at
  f016420 and at my `hcap_title` f024360), duplicate copy `0x4EBAFC+0x80`. Same bug produced the
  "16x8 half-stone" stones and the 16x8 pad-entry cells; the 九 (0x4EC60C) and colour-pad 無 (0x4ECE1C)
  rows painted in pass 42 write only `+0x40` of 16x16 canvases whose JP ink reaches the bottom row -
  reported to the owner of that stage, not fixed by me.
- `docs/text-index.tsv` (+ regenerated `docs/text-index.md`): new open rows `gfx.match.komirev` (逆),
  `gfx.match.hcapvalues` (the 7 unpainted handicap digits), `gfx.match.hcapwords` (子 / 置, 置 also
  live at 0x4E9534), `gfx.match.padstone.none` (the 無 stone, kanji, shared by both pads);
  `gfx.match.komi` re-ranged to its six digit/コミ/無 canvases with the proof in the notes;
  `gfx.match.padstones` re-ranged to the real 0x80 records (kept-jp for the Latin digit faces);
  `gfx.match.hcaptitle` ranges fixed to the full canvases.
- Still to do for the paint slice: a wording call on 逆 (REV?) and on the no-komi pair コミ+無, and the
  phrases must be lettered across cells - komi = 逆 (8,106) + digit (24,92) + 目半 (56,108), handicap =
  digit (172,126) + 子 (204,142) + 置 (220,142) - so `3.5` / `REV 3.5` / `9 stones` read as one unit.
  `一` (0x4E8004) is pinned by stride + decode only (never DMA'd: no 1-stone handicap on this pad), and
  `vramtilewatch.py --sig` cannot watch these cells at all - it converts its signature chunky->planar
  and they are already planar in ROM (0 hits over the whole komi route), so the presence matrix stands
  in for the timing check.

## Pass 44 (2026-11-24): rank-up banner lettered (in-game proof still blocked)

- The 「ランクが上がりました」 bubble - `0x4FFF04` (64x64, hikago.xml `rankup1`) + `0x4FFB04`
  (32x64, `rankup2`), **chunky 4bpp** row-major 8x8 - is English now: `YOUR RANK` / `WENT UP`,
  5x7 caps at pitch 6 in index 1 = the kana's own stroke index. The banner palette has never been
  seen on screen, so the paint is index-preserving (body 15, outline/tail 5-14, stroke 1-4,
  0 transparent), the same route as the in-match bubbles. New stage `patches/gfx_rankup.tsv`
  (2 rows: `0x4FFF04+0x800`, 395 of 2048 bytes changed; `0x4FFB04+0x400`, 84 of 1024), wired into
  `build.py` and `tools/audit.py` GFX_STAGES.
- `tools/gfx_rankup.py` (the renamed pass-8 tool, `p8_rankup.py`, rewritten: its plan was never staged):
  read both objects as one 96x64 strip; the outline+tail is the only component touching the canvas
  edge, keep it; the other 11 components (618 px of kana stroke + antialias halo, all inside rows
  7-32) clear
  to body; letter 5x7 caps centred in the JP line bands, asserting every landed pixel was body.
  `--dump PNG` renders any ROM's shipped banner bytes as a grey ramp (the read-back tool).
- Wording: the full sentence fits, so no abbreviation (decisions.md #11). JP kana rows 7-32, x 9-81,
  centre x=45; body interior x 2-88 at the two bands; 53 px / 41 px land at x 21-69 (rows 9-15) and
  x 27-63 (rows 23-29).
- Superseded: two `patches/gfx_labels.tsv` rows at these offsets carried pass 8's repaint through a
  sheared canvas (543 differing bytes, unreadable `RANK UP!`) - deleted, `tests/test_gfx_labels.py`
  still green. Pass-41's "three small pop-SFX bubbles at rows 43-56" is not in the art: rows 43-53
  are the bubble tail inside the outline component.
- Byte-level proof (the scene is unreachable, so bytes are the proof) - `tests/test_gfx_rankup.py`:
  `old` columns equal the JP ROM bytes at both offsets (no text stage touches them);
  `block_put(block_get(..., "chunky"))` reproduces both JP blocks byte-for-byte (69/69 tiles), which
  is the chunky-encode gate; the painter reproduces the shipped `new` columns; and only kana pixels
  change - outline/tail/body/transparency keep their JP bytes, and the only index 1-4 pixels in the
  English canvas are the 224 drawn letter pixels. Read-back off the built ROM
  (`sha1 70c658b3e009463124d72363b2be5414bd6a0ef7`): `gfx_rankup.py <built> --dump` ->
  `work/gfx/p44/en_strip.png` reads `YOUR RANK / WENT UP` over an intact bubble, no kana.
- QA on that build: `tools/check.py` green (75 passed, 5 skipped, incl. the new stage test and
  `textindex --check`); `tools/qa_shots.py` battery 15 rows identical to pass 42 - match_setup 9878,
  multiplayer 10090, match_tabs 3937, records 5392 (all three), options 2457, name_entry 2436,
  name_warn 2173, freeplay 1951, boot/archive/title/modes/hub SAME: no bleed from the new stage;
  mesen boot smoke ok (`work/qa/smoke`).
- Still blocked: in-game proof. The banner needs a rank/points *transition* and that field is still
  unidentified (pass 41's wall stands); the next attack is the pass-41 plan - find the `SWI 0x0E`
  chunky->planar DMA that feeds `0x4FFF04`, read its branch, force it with `mgba_run.py --poke`.
- Docs: `docs/re/graphics.md` §Rank-up banner gains **Painted (pass 44)** (offsets, byte counts,
  wording, fit numbers, chunky + ink-only proofs, read-back command) and the pass-41 spark claim is
  corrected; `docs/text-index.tsv` rows `gfx.rankup.{left,right}` now point at
  `patches/gfx_rankup.tsv` / `painted` with the codec and jp/en columns fixed (was `rankup1` as an
  "encoding"), `docs/text-index.md` regenerated; `docs/decisions.md` #11; `tools/README.md` line
  updated.

## Pass 45 (2026-11-24): komi/handicap value canvases lettered

- Painted - 17 new rows in `tools/gfx_matchlabels.py` -> `patches/gfx_matchlabels.tsv` (43 -> 59 label
  rows): the kanji komi digits 三/四/六/七 (`0x4E9FF4` / `0x4EA274` / `0x4E9DF4` / `0x4E9AF4`, each
  `+0x200`) as `3.5` `4.5` `6.5` `7.5`; 逆 `0x4E9A74+0x80` as a minus, so the komi ring reads `-3.5` /
  `-6.5` / `-7.5`; the no-komi pair 無 `0x4EA694+0x200` + コミ `0x4EA894+0x100` as `NONE` + `KOMI`; the
  eight handicap digits at `0x4E8204 + n*0x200` as `2`..`9`; the tail 置+子 `0x4E8104+0x100` as ONE
  `STONES` run, so the ring reads `9 STONES`; the pads' no-stone tile `0x7F1820+0x80` as `NONE` with the
  cyan disc cleared. 一 `0x4E8004` is left Japanese - no pad offers a 1-stone handicap, never DMA'd.
- Wording: `docs/decisions.md` rulings 12-18 (fit numbers there); `glossary.md` - 五目半 and 無 rows
  extended, 逆 and 子 (handicap tail) added.
- Method: spans are the *whole* contiguous run from `objmap.py --runs --rom-pool 0:0` (the pass-42
  sizing trap), every canvas read back off the scratch `work/gfx/p45/scratch.gba` with
  `tools/gfx_blocksheet.py` + the JP palette of a frame that paints it, then checked on screen with
  `tools/mgba_run.py --shot` over `match_komimap.txt` / `match_hcapmap.txt`; JP vs EN pairs
  `work/gfx/p45/{en,jp}/`, `hcap_val_cmp*.png`, `komi_pad_cmp*.png`, `plate_cmp.png`. No kanji ink is
  left under any painted cell, and `objmap.py --runs` on the scratch resolves each ring cell to the
  painted run.
- Shared art: `tools/gfx_present.py` over the pass-43 dumps - the negative komi frames reuse the
  positive digit canvas (三 at km3_f21840 next to 逆 at 0x11000), so one paint serves `3.5` and `-3.5`;
  the no-komi pair is resident on the summary row of every handicap frame too, where `NONE` + `KOMI`
  still reads; the tail run is resident at every handicap frame; the no-stone tile sits in VRAM at every
  frame (0x14180) but is only drawn under the cursor. `tools/objfind.py --dupes`: 置's one byte-identical
  twin is `0x4E9534`, already inside the painted `HANDICAP` run, so no JP 置 survives anywhere; 子, the
  komi digits and the no-stone tile have no copies.
- Index: `gfx.match.{komi,komirev,hcapvalues,hcapwords,padstone.none}` -> `painted` with the stage
  column set, `hcapvalues` gains `0x4E8804+0x200` (JP art there was already a baked Latin `5`, repainted
  in the same set as its neighbours), `hcapwords` ranges set to the live `0x4E8104+0x100`, and
  `gfx.match.deadtwins` trimmed `0x4E7E9C+0x1368` -> `0x4E7E9C+0x268` - the sweep's blanket range claimed
  the ring's live value family (ruling 18). `tools/textindex.py --check` clean, `docs/text-index.md`
  regenerated; `docs/re/graphics.md` §value canvases gains **Painted (pass 45)**.
- Test: `tests/test_gfx_matchlabels.py` count 43 -> 60 and its no-hyphen rule now only bans a hyphen at
  the end of a word, so a lone minus value sign passes; every row's `old` bytes byte-verify against the
  JP ROM; `python3 -X utf8 tools/check.py` green (81 passed, 1 skipped).
- Build-free by design: no `build.py`, nothing written under `build/`, no `qa_shots.py` - the painted
  image lives at `work/gfx/p45/scratch.gba`.

## Pass 46 (2026-11-24): beginner-page labels mapped

- Mapping only (no stage, no painter, no build - the paint slice's input). New cold route on the **JP
  base ROM**, `tools/routes/beg_page.txt`: ring cursor to `F(118,132)` = BEGINNER, `a`, hold the page
  open; settled by f~13000. Frame dumps `work/gfx/p46/jp/` (f011900..f013400 + `topoff_{jp,jt}.png`).
- 19 label canvases pinned, table in `docs/re/graphics.md` §Beginner setup page labels: header 初心者
  設定 (`0x4F29EC` 初 32x32 + `0x4F28EC` 心者 + `0x4F27EC` 設定), 目算 `0x4F1E8C`, ヒント `0x4F0C2C`
  + 無 `0x4F122C`, 警告 `0x4EF3A4`, ノ `0x4EDFD4` + ーマル `0x4EDBD4`, 地合 `0x4ED17C` + 表示
  `0x4ED07C`, 待 `0x4EFD7C` + った `0x4EFC7C`, 有 `0x4EFBFC`, and the green 対局設定 breadcrumb
  `0x4F0344+0x500` (設定 `0x4F0344+0x100` + 対局 `0x4F0444+0x400`). `gfx.match.begheader`'s old
  ranges `0x4F0464+0x1C0` / `0x4F0664+0x1A0` were per-tile hits *inside* that one run - corrected.
- Already Latin, status `kept-jp`, nothing to letter: ON `0x4F26EC`, big OFF `0x4F1F8C+0x400`, small
  OFF `0x4EF7A4` (they still ship as JP bytes, which is fine - the p42 shot only looks Japanese for
  the kanji rows).
- Shared art the paint slice has to write everywhere: small OFF has **5 byte-identical copies**
  (`0x4EF7A4`, `0x4EAEBC`, `0x4EB2EC`, `0x4F2BEC`, `0x7F0F68`) live in 3 screen boxes - 警告 row
  (176,100), 目算 row (70,4) and the AUTO SETUP ring value (121,55); ON has a twin at `0x4EAFEC`,
  next to the already-painted AUTO SETUP canvas `0x4EB0EC`; 有 has a copy at `0x7F18C8` inside the
  padstone table. Nothing here overlaps a stage write, so no painted canvas is being stepped on.
- Not beginner art: the cyan ring-centre 対局設定 (`0x4EC3EC` / `0x4F0864` / `0x4F0964`) is a separate
  canvas and already painted by `gfx.match.padtitles`; two OBJs on the settled frame paint nothing
  (obj#2 (208,34) 32x32, obj#12 (59,99) 16x16 - blank tiles, no ROM match), so nothing is unpinned.
- Tools: `tools/objfind.py` - canvas ranges x many frame dumps -> which frames paint each canvas and
  where (objmap answers one frame; objfind did 92 dumps in ~2 s), `--dupes` prints every byte-identical
  copy of a canvas and which stage already covers it. `tools/README.md` line added.
- Docs: `docs/re/graphics.md` §Beginner setup page labels (pass 46); `docs/text-index.tsv` 12 new
  `gfx.match.beg*` rows + fixed `begheader`, `--check` clean, `docs/text-index.md` regenerated; decode
  sheets kept in `work/gfx/p46/`.
- Gap left on purpose: pass 45 (ink colour -> OBJ palette index) is the other worker's section.
- Next: the paint slice letters the 10 `open` beginner rows (header, 目算, ヒント, 無, 警告, ノーマル,
  地合表示, 待った, 有, green breadcrumb); wording is its call, and it must honour the twins above.


## Pass 47 (2026-11-24): beginner setup page lettered
- Tool/stage: `tools/gfx_begpage.py` -> `patches/gfx_begpage.tsv` (13 rows), self-contained like
  `gfx_matchlabels.py`: `RECORDS` table of canvas + word + set/scale, `block_get`/`block_put` ink
  transfer, `--tsv` regenerates the stage from the JP ROM, `--scratch ROM` paints a copy of the JP ROM
  (never touches `build/`), `--boxes` prints each JP ink box. Wired into `build.py`'s stage list and
  `tools/audit.py` `GFX_STAGES`; `tools/README.md` line added.
- Words (decisions.md 19-24): header `BEGINNER` across 初+心者 + `SETUP` in its cell (glossary's own
  初心者設定 ruling, no abbreviation); `COUNT` (目算, v0.3 prose "counting"); `HINT` + `NONE`;
  `WARNING` in the 3 px set (41 px at 5x7 does not fit 32); `NORMAL` scale 2 across ノ+ーマル;
  `TERRITORY` across 地合+表示 (v0.3's `Evaluated` is the record header, not this switch);
  `UNDO` scale 2 across 待+った (glossary); green breadcrumb `GAME` + `SETUP` (index row 63's
  "GAME SETUP" note, matches the shipped `gfx.namebuttons` breadcrumb); `YES`/`NONE` for 有/無. The
  JP's Latin `ON`/`OFF` canvases (six of them) are left exactly as drawn - they are already English.
- The two 32x64 stacked-kana columns (ヒント, 警告) are lettered **horizontally in the row of their
  value cell**, so the pairs read `HINT NONE` / `WARNING OFF`; stacking the caps fits vertically but
  splits label from value. Whole-cell clears only (pass 42's half-cell bug), body index 7 + 1 px edge
  at index 1, no palette entry invented.
- Twins: 有 written at `0x4EFBFC+0x80` **and** its byte-identical copy `0x7F18C8+0x80` in the padstone
  table; `tools/objfind.py --dupes` on the scratch now brackets that copy as painted by
  `gfx_begpage.tsv` and prints `none` for the other twelve canvases. No gfx stage range overlaps
  another (503 ranges checked, 0 collisions), including the twin.
- Verification, build-free: `python3 -X utf8 tools/gfx_begpage.py "rom/Hikaru no Go (Japan).gba"
  --scratch work/gfx/p47/scratch.gba` -> sha1 `cf01c784dd0161dceb1b1dc88e1abab331116d5c` (regenerated
  byte-identical). Canvas read-back out of the scratch with `tools/gfx_blocksheet.py OFF LEN --cols N
  --pal work/gfx/p47/f013400_palette.bin --bank 2` -> `work/gfx/p47/en_sheet{A,B,C,D}.png`: every word
  right, every cell whole, neighbouring art (metal panel, ring, cursor, padstones) intact.
  On screen: `tools/mgba_run.py work/gfx/p47/scratch.gba --route tools/routes/beg_page.txt
  --frames 13400 --shot 13000,13400` - page settled by f13000, held through f13400 (route input stops
  at f13380, so the page never left). `tools/objmap.py ... --rom-pool 0:0 --runs` at f013400 resolves
  every OBJ on the page to a painted run (obj#18-20 header, 16 COUNT, 14/13 HINT/NONE, 6 WARNING,
  3/4 NORMAL, 0/1 TERRITORY, 8/9 UNDO, 7 YES at both offsets, 10/11 green SETUP/GAME), and
  `work/gfx/p47/compare_f013400.png` is the JP-vs-EN pair. Frames proved: **f013000 and f013400**.
  Probe route kept: `tools/routes/beg_values.txt` (opens the page then hunts the value-cycling keys,
  which is how the HINT page's 三択 field `0x4F10AC` was pinned for the mapping pass).
- Index: the 10 `gfx.match.beg*` rows + both `begheader` ranges are `painted`;
  `tools/textindex.py --check` clean, `docs/text-index.md` regenerated. Tests
  `tests/test_gfx_begpage.py` (row shape/order, `old` == JP ROM, painter reproduces the shipped
  `new`, ink-only nibbles {0,1,7} in every painted cell).
- Not run: `build.py`, `tools/qa_shots.py`, `tools/audit.py` (they need the settled build; my stage is
  in both lists). Still Japanese on the page: the cyan ring-centre 対局設定 canvas
  (`0x4EC3EC`/`0x4F0864`/`0x4F0964`, `gfx.match.padtitles`) - not this page's own label.

## Pass 48 (2026-11-24): handicap pad title lettered
- Tool/stage: three label rows added to `tools/gfx_matchlabels.py` -> `patches/gfx_matchlabels.tsv`
  (63 label rows + 1 position row, was 59 + 1); every pre-existing row is byte-identical, and the test
  now re-verifies all 63 `old` spans against the JP ROM.
- Wording is ruling 25: `HANDICAP` over `SETUP` in the contiguous 64x16 run `0x4EB8D4+0x200`
  (47 px and 29 px of the 64 px canvas; two 7 px lines with a 2 px gap = exactly the 16 rows), and the
  two byte-identical 16x16 定 copies `0x4EB854+0x80` / `0x4EBAFC+0x80` blanked whole. `HANDICAP
  SETTING` on one line is 94 px > 64, and stacked `SETTING` would fit but breaks 設定 -> `SETUP`
  (glossary line 62), which `AUTO SETUP` / `GAME SETUP` / `BEGINNER SETUP` already follow. The third
  定 twin `0x4F2E1C` is never DMA'd at (143,71) in any dumped frame, so it stays Japanese.
- `一` `0x4E8004+0x100` -> `1`: head of the digit family (`0x4E8204 + n*0x200`), pinned by stride +
  decode only. There is no 1-stone handicap, so the canvas is never DMA'd and the paint is
  **unverifiable on screen** - said in the row comment and in the new index row `gfx.match.hcapone`.
- Bug found on the way: the title record's second block has to start at tile **8** (a 4x2-tile cell is
  8 tiles). With `4` the two blocks share tile indices, `tile_xy` overwrites them silently, and the
  paint lands scrambled with JP ink left in the (79,71) cell - coarse pixel-extent checks passed on
  that state; the screenshot and the OBJ VRAM tile decode did not. The rule is now in the record comment.
- Verification, build-free: `gfx_matchlabels.py "rom/Hikaru no Go (Japan).gba" --scratch
  work/gfx/p48/scratch.gba`; `gfx_blocksheet` read-backs in `work/gfx/p48/` (定 band all index 0 with
  the title tiles after it intact, the `1` with the `STONES` run beside it intact) - the p43 palette
  dumps are 1023 bytes, so `--pal/--bank` renders shifted hues on these canvases and only proves shape,
  gotcha line in `docs/skill-gotchas.md`. On screen: `match_hcapmap.txt --frames 23520
  --shot 22260,23520 --dump vramfull` -> VRAM 0x11D00 == scratch 0x4EB8D4 with all 16 tiles 1:1 and the
  0x11C80 cell all index 0; `work/gfx/p48/cmp_title_fix.png` is the JP-vs-EN pair against
  `work/gfx/p43/hcap/h2_f23520.png`. Ring route `match_ring.txt` f015880/f016600: all 16 English title
  tiles resident, and no tile of the JP 手合割 art or of any 定 copy anywhere in OBJ VRAM.
- Index: `gfx.match.hcaptitle` flipped to `painted` (ranges `0x4EB854+0x80`, `0x4EB8D4+0x200`,
  `0x4EBAFC+0x80`), new `gfx.match.hcapone` painted, `gfx.match.deadtwins` no longer claims 0x4E8004;
  `tools/textindex.py --check` clean, `docs/text-index.md` regenerated.
  `tests/test_gfx_matchlabels.py`: row count 64, every `old` byte-verified vs the JP ROM, ring-row list
  extended to the title and both 定 copies, and the 定 twins asserted equal in the JP ROM.
- Ink observation (not changed): these rows use the family pair body 15 / edge 8; measured on this
  frame that is a dark purple (90,16,148) body on a light cyan (222,255,247) rim - what the shipped
  BOARD / COLOR / KOMI / EFFECTS titles already look like, and the inverse of the JP kanji bevel.
  Flagged in ruling 25 for a separate global call.
- Not run: `build.py`, `build/`, `tools/qa_shots.py`, `tools/audit.py`, git.

## Passes 45-48 built and verified (coordinator, 2026-11-24)
- Build `a77cfa31bbd8ad22affbae1e54b8196c53f99298` (free now 0x7fc78b), `emu.py --smoke` ok.
- The battery was blind to two of these passes: `qa_tour.SCREENS` gained `komi_values`
  (`match_komimap` f18060), `hcap_values` (`match_hcapmap` f23520) and `beginner_page`
  (`beg_page` f13400) - the ring's value cells are off-screen at every older frame and no
  route reached the beginner page at all. Now 18 screens: `komi_values` DIFF 8986 px,
  `hcap_values` 7961 -> 8998 px (the +1037 is pass 48's title), `beginner_page` DIFF 8458 px,
  and the built-ROM shot reads `BEGINNER SETUP` / `COUNT` / `NORMAL` / `TERRITORY` /
  `HINT NONE` / `OFF WARNING` / green `GAME SETUP` / `UNDO` / `YES`.
- **Open bug, from that same shot**: `gfx.match.padtitles` is marked `painted` and its ranges
  already contain `0x4EC3EC+0x100`, `0x4F0864+0x100`, `0x4F0964+0x100` (the ring-centre
  `対局設定`), yet the centre word still draws JP on the built ROM. Either the live copy is a
  twin outside that list or the canvas is wider than `0x100` (4 kanji, not 2). The row is an
  over-claim until that is proven; being fixed as its own slice.

## Playtest build handed to the user (2026-11-24)
- `build/Hikaru no Go (English).gba` sha1 `a77cfa31bbd8ad22affbae1e54b8196c53f99298`, rebuilt from HEAD `0177299316`
  byte-identical to the ROM the 18-screen battery and `emu.py --smoke` were run against.
- `dist/hikago_english_incomplete.bps` (gitignored) 196684 bytes, sha1 `72a5b45be78ab694ad4032a07f4e4727439f4b67`:
  `tools/bps.py make` self-verifies, and applying it to the base JP dump gives back the same sha1 as `build/`
  (base crc32 `5A6C7537`, result crc32 `3E3D184A`). Base must be `rom/Hikaru no Go (Japan).gba`
  sha1 `a96299f55026b959ed806bff0fb4a440d33e65af` - not the Rev 1 dump.


## Savestate bridge + two new surfaces mapped (coordinator, 2026-11-24)
- User ruling (decisions.md 26): **keep** the ring ink family (body 15 / edge 8 - purple body, cyan
  rim) and re-letter every drawn word in the same cap family and size, **including the six already
  Latin `ON`/`OFF` canvases** pass 47 left as drawn ("the look is jarring, redraw them like the rest").
- The user dropped two mGBA quick saves in `save_states/` (gitignored): `freeplay_setup.ss0` (the
  free-play match pad) and `freeplay_side.ss0` (a live free-play game, side panel visible). They are
  **PNGs** in mGBA >= 0.11, so the repo's bindings rejected them. Bridge: `tools/ss_png2raw.py`
  (+ `tests/test_ss_png2raw.py`, 4 tests) and `tools/ss_obj.py` - warp a GUI state and print
  `objmap.py --runs` for that frame. Gotcha line in `docs/skill-gotchas.md`.
- New surface, the **in-match side panel** (free-play): the kana are 8x8 OBJs, OBJ palette 3, tiles
  `0x2C0`-`0x2D3` at boxes (193,71)…(225,148), sourced from ROM `0x6E8DC`-`0x717DC`. Duplicates:
  `0x6E8DC` twice, `0x6EB9C` four times, `0x6ECBC`+`0x70BFC`+`0x717DC`, `0x6EAFC`+`0x70A3C`+`0x715FC`,
  `0x6EFFC`+`0x6D094`; **six tiles report no contiguous ROM run** (deduped/composited), so this art has
  to be lettered tile-by-tile, not as one `0x80` block. On screen: `アタマハ` and `モワス` per player,
  a big `OFF`, and the second name plate holding JP `あ` (engine text via the v0.3 tables, not art).
  Dumps + shot: `work/qa/p52/`. This one is real: all 14 source runs read **byte-identical between the JP
  base and the verified build** (unpainted), unlike the FX canvas above.
- The free-play ring's left glyph (`F` + a star, screen (7,56)-(40,84)) is **not** an open surface: its
  run `0x4EAABC` is the canvas index row `gfx.link.fx` (演出 -> FX) already paints. The crop that read
  identical on JP and the build came from the user's *savestate*, and a state carries the VRAM of the
  build it was saved on. Warping that same state onto the verified build (`tools/ss_obj.py
  "build/…" save_states/freeplay_setup.ss0 --frame 300`) renders `FX ON` in the cap family
  (`work/qa/p53/setup_cmp.png`), and `0x7F0DC8` is not a byte-identical twin (first bytes differ).
  Same failure mode as pass 49's PadCentre claim: **a state shot is a looker, never proof.** Dumps:
  `work/qa/p53/`.
- Queued, in order: pass 51 `OnOffStyle` (re-letter the six ON/OFF canvases; `tools/gfx_begpage.py` and
  `tools/gfx_matchlabels.py` - **dispatched**, after PadCentre landed), pass 52 `SidePanel` (the
  tile-by-tile kana above, new stage + new battery screen; the battery's `freeplay` frames hide the kana
  behind the Sai tutorial chibi, so it needs a route that clears the tutorial), then the link-plate
  atlas (`gfx.linkmsg`, `gfx.linkname.plate`).

## Passes 49-51 built and verified (coordinator, 2026-11-24)
- Build `build/Hikaru no Go (English).gba` sha1 `e7824c6cf9465f5719777cb44fea5193be32349c` (free now
  `0x7fc78b`), `emu.py --smoke` ok (final frame has content), `tools/bps.py make` ->
  `dist/hikago_english_incomplete.bps` 199249 B sha1 `3db6656bbcc411a9f32b92270763fc5e70f4b460`,
  self-verified round-trip (base crc32 `5A6C7537` -> result crc32 `DBCA8C6D`).
- `tools/qa_shots.py` battery, 18 rows: SAME `boot` `archive` `title` `modes` `hub`; DIFF `name_entry` 2436,
  `name_warn` 2173, `options` 2457, `crt_record`/`record_games`/`record_details` 5392, `match_setup` 10230,
  `multiplayer` 10090, `freeplay` 1951, `match_tabs` 3937, `komi_values` 9338, `hcap_values` 9350,
  `beginner_page` 9962. Against the pass-48 baseline the only movers are `komi_values` (+352),
  `hcap_values` (+352) and `beginner_page` (+1504) - exactly pass 51's `ON`/`OFF` value cells, which live on
  those three screens too; every other row is byte-for-byte unchanged.
- Built-ROM beginner page read by eye (f013400, `work/qa/p51build/crop.png`): `ON` over `COUNT`, the big
  `OFF`, `OFF` over `WARNING`, green `GAME SETUP` centre, `TERRITORY` / `NONE` / `HELP` - one cap family,
  no JP-drawn Latin left in those cells. Cosmetic only, pre-existing, not caused by pass 51: the `HINT`
  label and its `NONE` value sit flush against each other (`HINTNONE`) - cell pitch, logged in case the
  user wants a spacing pass.
- The 5 SAME rows read as one montage (`work/qa/shots/same_five.png`): the Konami splash, the 進藤
  brush-kanji title splash (ruling 8, `gfx.title.brushkanji` = KEPT) and the tatami/club room scenes -
  no interactive Japanese art hiding in them.
- `tools/textindex.py --check` clean at 78 rows. The 18-warning state `RankupHunt-2` reported (and its
  rolled-back `--found` writes) was `OnOffStyle` regenerating `patches/gfx_begpage.tsv` mid-flight with the
  index not yet flipped - a dispatch race, not a repo break. Tell later workers to re-check before treating
  a dirty `--check` as a blocker.
- Commits: `0f43e1dcc6` passes 49-51, `55dfac1e80` pass 50 rank-up hunt, `917eb12c54` `mgba_sav` tests.

## Pass 53 rank hunt (2026-11-25): the SRAM layout, and pass 50 reversed
- Worker `RankSeed` (1h26m): banner **not** reached, both levers failed, but the first failure now has a
  mechanism. The save is `ABBACKUP` + a checksum table `0x0104`-`0x01FF` (one byte per `0x80` block, entry
  `k` = `sum(block k) & 0xFF`, blocks at `0x0200 + 0x80k`) + the blocks: `0x0200` settings, `0x0280` player
  stats, `0x1080` record list, `0x1600` kifu, `0x6880`/`0x6900` profile, `0x6C00`/`0x6C80` last match.
  **`0x00121` is table entry `k=29`, not rank points** - it tracks banked *records* (77 after one win, 78
  after an unfinished second match), which is why hand-patching it "reverted". Pass 50's validator story
  was patching a table byte.
- `tools/mgba_sav.py` recomputes the table after every `--set`, so a patched block survives the loader -
  checked against pass 53's real 32 KiB dumps: 0 stale entries, so the sum rule is right. Clamp to the
  buffer length added (`tests/test_mgba_sav.py` now covers both).
- New tools: `tools/pcbreak.py` (route, then single-step to a PC; registers, caller PCs, RAM-pointer
  hexdumps), `tools/ss_disp.py` (DISPCNT / BG / WIN registers from a warped state), `tools/routes/idle.txt`,
  `tools/routes/rankup3.txt` (save-present boot into a live match - its header records that the AI never
  resigns there, so wins do not stack: win9's move block is tuned to a fresh-profile opponent).
- On-screen measurements: 個別データ on the player's own profile is the **rank oracle** (`Rank ★`,
  `Total 1W 0L 0D`, `work/gfx/p53/recp_sheet.png`); the score card prints both players' stars, so a fresh
  profile has 0 and **one win = one star**. The 0->1 promotion never loads `0x4FFF04`: 0 signature hits in
  43050 frames, and the detector chunky->planar-converts, so it would have seen the art. No absolute
  immediate points into `0x084FE000`-`0x08501000`; neighbouring canvases are fetched through a pointer
  table at `0x4C07B4` / `0x4C0804` / `0x4C0824`. Full write-up: `docs/re/graphics.md` §Rank-up banner.

## Pass 54 rank hunt (2026-11-25): the SRAM field map, and the banner's spawn site

Worker `RankGate`, measurement only, scratch ROM `work/gfx/p54/scratch.gba`, route
`tools/routes/win9_record.txt` (win by resignation at f=30753). New probes: `tools/ramwp.py`
(watchpoints, `--poke`/`--poke-each`/`--dump`, prints PC/LR/GPRs + disassembly), `tools/rambp.py`
(breakpoints, `--ramdump`), `tools/ramwatch.py` (per-frame value log), `tools/rankprobe.py`,
`tools/routes/rank_probe.txt`. Full write-up: `docs/re/graphics.md` §Rank-up banner, subsection
"Pass 54: the field map, and where the banner actually lives".

- Save directory under `ABBACKUP`: SRAM `0x000C`+ = 4-byte entries `[in-use, table, first-block,
  block-count]`; table 0 = block 4 (`0x0200`, settings), table 1 = block 5 (`0x0280`, 0x27 blocks,
  records), table 2 = block `0x2C` (`0x1600`). ROM `0x04F8(table,index,size,dest)` resolves
  `0x0E000000 + (block<<7) + index` through the validating reader `0x05F090`.
- **Player record = SRAM `0x0280`, 0x2c bytes**, fetched by `bl 0x19234(0xff, buf)`: `+0x0c` u16 wins
  (proved 0->1 at the win), `+0x0e` losses, `+0x10` draws, `+0x01` u8 -> result-script var5 (RAM
  `0x0200D1DA`), `+0x04..07` stamp `28 48 FB 32`. **There is no points field** - stars are a function of
  W/L only, so pass 50's "rank points at `0x0121`" is a checksum-table byte and no promo `.sav` can seed a
  rank.
- W/L/D decided by `bl 0x19C64` (margin vs a 3-entry threshold table, entry by handicap `9->0`, `13->1`,
  else 2), applied by `0x19C04` to both player structs (IWRAM `0x03007C34`/`0x03007C44`); SRAM rewritten by
  the byte loop `0x28DDA`-`0x28DE6` (caller `0x28EFD`). Result-scene script vars are halfwords at struct
  `+0x208` (`0x0200D1D0`…), written by `0x22CC8`; post-win var2=7, var4=1, var5=record`+0x01`, var9=9,
  var10=1.
- Claimed (and corrected by pass 55, below): that `0x321E00`+ is the result-card scene's object table with
  0x14-byte records `(objDef, art-END, blob, …)` and that record `0x321E14` names the banner art
  (`0x08500704` = `0x4FFF04+0x800`), with objects spawned by `bl 0x283A8(0x60, idx)` and the result script
  issuing idx `0,1,3,4` only. The art field is a **START** pointer, not an END; `0x321E14` is the
  rank-**DOWN** bubble; and the spawn op is script opcode `20 <record-addr>` + `22 <y<<16|x>`, so the
  `movs r1,#4` -> `#2` lever was a dead end. Worth keeping: the table exists, its records name art blocks,
  and no save field in the win9 flow gates the rank-change art.
- Negatives: 0 read-watchpoint hits on `0x084FFB04:0xC00:0x200` (f=30000-32400); pinning SRAM `0x0281`=1
  every frame (var5 confirmed 1 at f=31560) loads nothing; `0x0200B060` (`+4` = 2 vs the handler's `==3`,
  `+0xc` = 1 -> table `0x067874` = opponents, not a ladder) is untouched at match end.
- Gotcha: watchpoint ranges are 24-bit, so IWRAM `0x03007C2C` must be watched as `007C2C`, not `7C2C`
  (recorded in `docs/skill-gotchas.md`).

## Pass 55 rank hunt (2026-11-25): the banner renders, the map was backwards, and rank-DOWN is still JP

Worker `BannerPoke` (27 min), scratch ROMs under `work/gfx/p55/` only - `build/` untouched (sha1 still
`e7824c6c…`). New tools: `tools/vramromscan.py` (index every 32-byte tile in a VRAM dump, then walk the
whole ROM: raw hits = DMA'd verbatim, converted hits = chunky->planar), `tools/blsites.py` (every `bl` to an
address plus the instructions before it), `tools/vramtilewatch.py --poke-each FROM:ADDR:VAL[:W]`. Write-up:
`docs/re/graphics.md` §Rank-up banner, "Pass 55: it does render - and here is the gate".

- **Detector artifact, not absence**: this art reaches VRAM verbatim (949 raw whole-ROM tile matches at
  f=31900 of `win9_record`, 0 converted), so `vramtilewatch.py --sig` - which searched a handful of
  signature tiles for a chunky->planar convert - could never have seen it. That retracts the "0 hits in
  43050 frames" reading from passes 41/53/54.
- Object records at `0x321E00` (art field = **START** pointer): `0x321E00` -> `0x4FFAE4`-`0x500704` =
  `ランクが上がりました` rank-**UP** bubble - the block `patches/gfx_rankup.tsv` repaints; `0x321E14` ->
  `0x500704`-`0x501324` = `ランクが下がりました` rank-**DOWN** bubble, **still JP in the shipped build**;
  `0x321E50`/`0x321E64` -> `0x501EF4`-`0x5029E4` = the post-game score card, the only one the win route
  loads. Only pointers in the ROM: `0x084FFAE4`@`0x321E04`, `0x08500704`@`0x321E18`.
- Scratch pokes (never shipped): `scratch2.gba` `0x32212C: 08322154 -> 083221E4` renders rank-DOWN;
  `scratch3.gba`/`scratch3_jp.gba` `0x32212C: 08322154 -> 083221CC` renders rank-**UP in English: "YOUR RANK
  / WENT UP"**, legible and in-bounds -> **the shipped repaint is correct, ship as-is**. Failed pokes:
  `0x3221B8: 02 -> 00` (no effect, the bubble state `0x083221A0` is never entered), `0xE514: 29 5e -> 02 20`
  (worse: `var3==2` hits the first FC switch and parks the script).
- **The gate**: `bl 0xE440` (4 sites) writes `mode -> [0x02008780+8]`, `val -> [0x02008780+0xa]`; the
  post-game caller `0xA466` sets mode 7/8/9 from the sign of `[0x0200002A]` and `val` from `[0x02000023]`
  (1 = up, 2 = down, else 0). Win9 writes `mode=7, val=0` at f=31438 and `[0x02000023]` has **no writer in
  43050 frames**. The other caller `0xA250`-`0xA260` passes `val = SRAM player-record byte +0x01` (SRAM
  `0x0281`) with `mode=6` -> script `0x08321220`: that is the only **save-fed** door to this art, and the
  next lever for a look without a code poke (seed `0x0281=2` with `tools/mgba_sav.py`, load with `--sav`).
- Not checked: who writes `[0x02000023]`; the mode-6/`0x08321220` path; the codec question from pass 44
  (the blocks match VRAM raw yet read under a chunky decode - presence was measured, not codec).

## Pass 57 side panel (2026-11-25): a cold route, and the kana's real source

Worker `SideRoute` (30 min), all measurements on cold boots - no stage, nothing painted. New tools:
`tools/routes/freeplay_side.txt`, `tools/patchdiff.py` (named ROM patches + cold boot + changed-pixel
bbox/`--mask`). Report: `docs/re/freeplay-panel.md`. Logs: `work/gfx/p52/{layer_test,claimb,sweep_labelcells,
cold_obj,sent_val1,sent_val2}.log`. Index: `gfx.freeplay.panel`, ranges `0x3AA780+0x1C80`, status `open`.

- The panel needs **no key**: it is a permanent part of the in-match board screen (hub -> go salon -> 9x9 vs
  藤崎あかり, then idle; f14000). Cold boots reproduce to 0 px, which is what makes the sweep results
  trustworthy. JP-vs-EN at f14000 differs in 268 px frame-wide, 124 inside the panel - only `GAME` (shipped)
  and the engine name row (`Akari`). Label rows byte-identical: **still Japanese**.
- **Causal source (zero-window + `patchdiff` masks):** canvas pool **`0x3AA780`-`0x3AC3FF`**, `0x200` per 8
  screen rows; label bands `0x3AB000`/`0x3AB200` -> 1008 px at (176,80)-(240,100) and
  `0x3AB400`/`0x3AB600` -> 978 px at (176,96)-(240,116), each dropping plate *and* ink. Claim A
  (`0x63D5F0:0x3C0`) moves 0 px - its tile numbers were OBJ slot indices. Claim B's pool base is right in
  spirit, its copies wrong: `0x3A5BA4:0x200` -> 14694 px at (8,8)-(152,152) = the board, `0x3A73B4:0x200` -> 0,
  `0x3AC5A0`-`0x3ACE80` -> 0.
- The 8x8 4bpp pal-3 OBJ font feeds only values: `0x6E8DC+0x20` -> 32 px at (227,87)-(232,139) drawing a
  literal `0`, `0x6EB9C+0x20` -> 56 px (4 cells), `0x6F2DC+0x20` -> 72 px (3 uses), `0x6F3FC+0x20` -> 19 px
  (one name glyph); the duplicate copies `0x6ECBC`/`0x70BFC`/`0x717DC` -> 0 px. Zeroing the entire kana font
  region `0x6D000`-`0x71800` touches only engine-text cells - the labels are not font-drawn.
- Not decoded: the pool packing (each `0x20` = 32 px in one 8-px column, x advancing ~4 px per entry). Whether
  モクスウ is a toggle or a counter (its value reads `OFF`; watchpoint trail `0x07000236`/`0x03000450`) only
  matters if the value wording changes.

## Pass 56 rank-down bubble (2026-11-25): lettered, on screen behind the poke

Worker `BannerDown` (19 min), scratch ROM only - no `build.py`, no battery. Stage `patches/gfx_rankdown.tsv`
(header + 2 rows) wired at `build.py:47`; tool `tools/gfx_rankdown.py`; test `tests/test_gfx_rankdown.py`;
index row `gfx.rankdown.bubble` = painted `0x500704:0xC20`.

- The record's art pointer `0x500704` is an **`HG` container header** (magic `48 47`, `0x20` bytes), not tile 0
  - the same shape as the up-block, whose pointer `0x084FFAE4` is also its header (which is why
  `patches/gfx_rankup.tsv` starts at `0x4FFB04`). The 96 canvas tiles follow in cap-then-left order: cap
  `0x500724+0x400` (32x64), left part `0x500B24+0x800` (64x64). Header and the 62 non-kana tiles untouched.
- Decode confirmed by reading the kana cleanly: chunky 4bpp, row-major 8x8, low nibble = left pixel. Canvas
  96x64, ink bands at rows 12-23 and 26-38 - five rows lower than the up-bubble, tail hanging on the other side.
  Body index 15, outline+tail gradient 5-14, kana ink 1-4.
- Paint: `YOUR RANK` rows 14-20, `WENT DOWN` rows 29-35, x 21-69 centred on x=45, ink in the kana's own stroke
  index (index-preserving). 485 bytes changed across 34 of 96 tiles; the EN canvas holds exactly 265 index 1-4
  pixels, all drawn letters (per-tile assert, "exactly 34 tiles changed"). `gfx_stagescan.py diff` = 157 runs /
  485 B inside the declared rows; `overlaps` 773 rows, 0 collisions.
- On screen: `work/gfx/p56/en/scratch_gba_f031900.png` vs JP control `work/gfx/p56/jp/scratch_jp_gba_f031900.png`,
  pair `work/gfx/p56/bubble_pair.png`; poke `0x32212C: 08322154 -> 083221E4` lives in `work/gfx/p56/poke.tsv`
  and ships nowhere. First look at this palette: cream body, purple outline, near-black ink - index 1 is right.
- Unintegrated: no build, battery, smoke or BPS covers these bytes yet, and no shipped route reaches the gate,
  so the real-build look still depends on the mode-6/SRAM door (queue (b)).

## Pass 58 free-play side panel (2026-11-25): the pool packing decoded, both boxes lettered

Worker `PanelPaint` (~50 min), scratch ROM only. Tool `tools/gfx_panel.py` (packing +
painter), stage `patches/gfx_panel.tsv` (265 rows), test `tests/test_gfx_panel.py` (7 tests —
written by the coordinator: the test file `PanelPaint` reported never landed, and its
`check.py` run was green only because the stage was not in the build yet), report
`docs/re/freeplay-panel.md`. Index `gfx.freeplay.panel` = painted, ranges `*`.

- The surface is an **8bpp linear canvas pool**, not tiles and not a font: `0x3AAE00+0x1600`,
  one byte per screen pixel, colour indices `0x38`-`0x5f` (`0x3f` white label ink, `0x40`-`0x5f`
  the plate's grey-lavender ramp dark→light, `0x38`-`0x3b` avatar/edge art). Packing:
  `0x3AAE00 + 0x200*m + 0x20*k + 4*r + s` (band y = 72+8m; the k/r staircase is spelled out in
  the tool's docstring), so each `0x20` entry paints one 4x8 strip whose 4-px groups step x by
  +4 every second group. Proven twice: the mask of every `0x20` fill window in
  `0x3AB000`-`0x3AC400` matches the map, and the decoded canvas reproduces the f14000 screenshot
  pixel-for-pixel (280 of 5604 differ, every one under an OBJ name/value cell).
- Paint: clear the kana ink to the per-column median of the surrounding plate ramp, redraw the
  capitals in the kana's own index `0x3f`. `モクスウ -> MOVES` in the 5x7 house family pitch 6
  (29 px); `アゲハマ -> PRISONERS` in `FONT4` 4x6 pitch 5 (44 px). **Ruling 28** (`decisions.md`):
  the font shrinks before the word does — ruling 9 bans abbreviations, and 5x7 at 9 caps is 54 px
  in a 50 px plate. `FONT4` is not a new typeface: it is the repo's own condensed set in
  `tools/gfx_font.py`, already used by `tools/gfx_labels.py`.
- 265 rows over `0x3AAEA2`-`0x3AC0F7`, both player boxes; the plate edge x234 is asserted both in
  the painter and in the test. The value cells' OBJ art (y87-102 / y132-139) is clear of both rows.

## Pass 59 link-atlas classification (2026-11-25): the last two open rows resolve

Read-only worker `AtlasRE` — analysis only; every number it cites was already committed. Rows:
`gfx.linkname.plate` -> `out-of-scope` `0x093304+0x80`; `gfx.linkmsg` -> `dead`
`0x3C2FC4+0x30,0x3C4254+0x160`; new row `gfx.linkmsg.atlas` -> `open`
`0x3C2FA4+0x20,0x3C43B4+0x44C`. Doc: `docs/re/multiplayer.md` §Atlas RE.

- The `0x3C2000`-`0x3C4B00` band is a chain of HG type-04 records and the arithmetic closes: the
  dialog record's header is `0x3C2FC4` (N=74, bpp=4) so its payload is `0x3C2FD4`-`0x3C4254`,
  which is exactly where the shipped stage (`0x3C2FF4+0x1260`) ends. Its first payload tile
  (`0x3C2FD4+0x20`) is the plate fill — 27185 px over all 480 cells — and carries no kana, which
  is why it sits outside the stage. `0x3C4254`-`0x3C4414` is fourteen windows at 0 px each.
- The catalog is a glyph set, not a canvas: 42 of the dialog's tiles are byte-identical to the
  options-screen label glyphs and 28 to another label set, which is why a row-major render reads
  as noise. The codec was solved all along (`tools/atlas_codec.py`, `tests/test_atlas_codec.py`).
- Two row statements were wrong and are corrected in place: the dialog atlas is **BG char VRAM
  `0x08000`-`0x09300`**, not "VRAM 0x80EC as OBJ indices 1031+" (OBJ 1D mapping cannot address
  `0x80EC`, and the dialog text is absent from the OBJ render); and the plate row's "sweep
  `0x93300-0x93420` changes 0 px" was the dialog's sentence mis-copied onto it — the committed
  sweep moves 112/128/128 px exactly inside the name box.
- The plate's kana is **engine text**: one 16x16 glyph (`0x093304+0x80` == OBJ VRAM
  `0x12000`-`0x1207F` verbatim) drawn at two x positions, with OBJ slot `0x12080` having no ROM
  source at all. The name is player data (no row in `text/script.tsv`, cf.
  `gfx.hud.namelabel`), so painting the bank would corrupt names everywhere.

## Passes 56+58 integrated (coordinator, 2026-11-25)

- `build.py`'s stage list is now a `GFX_STAGES` tuple and `tools/audit.py` reads that tuple out of
  `build.py` instead of keeping its own copy: the copy was already blind to both new stages, which
  is why the byte audit reported 421 undeclared writes the moment the stages were built. One line
  in `build.py` now covers build and audit.
- Build: `build/Hikaru no Go (English).gba` sha1 `2922bc1380de…2bf7ac7c`, free area `0x7fc78b`.
  `tools/audit.py`: 3616 text rows, 777 gfx runs, 7714 changed ranges, **findings 0**.
  `tools/check.py`: 114 passed, 1 skipped.
- Battery (`tools/qa_shots.py`, now 19 screens — `freeplay_panel` added, route
  `tools/routes/freeplay_side.txt` f41000, because none of the 18 existing screens shows the
  panel): SAME for boot, archive, title, modes, hub; DIFF name_entry 2436 px, name_warn 2173,
  options 2457, crt_record 5392, record_games 5392, record_details 5392, match_setup 10230,
  multiplayer 10090, freeplay 2027, match_tabs 4013, komi_values 9338, hcap_values 9350,
  beginner_page 9962, freeplay_panel 710.
- Shipped-build proof of the panel lettering: `work/gfx/p58/shipped_pair.png` — JP
  `藤嶋あかり / アゲハマ` against EN `Akari / PRISONERS`.
- Smoke: `emu.py --smoke` ok (final frame has content). BPS:
  `dist/hikago_en_gfx_2922bc13.bps`, 201037 B, self-verified (base crc32 `5A6C7537`, result
  `5042B8B4`). Not published, per the standing rule.

## Pass 60 link-atlas tail (2026-11-25): the band closes at `0x3C5A34`, two more dialog records surface

Worker `AtlasTail` (15 min), `tools/tilecells.py` cold boots at f7970 on route
`multiplayer.txt`, nothing painted. Table `work/gfx/p60/cells_tail.tsv` (180 rows), composite
renders `work/gfx/p60/map_*.png`. Doc: `docs/re/multiplayer.md` §Atlas RE, *Tail sweep*. Index:
`gfx.linkmsg.atlas` stays `open`, ranges now `0x3C2FA4+0x20,0x3C43B4+0x1680`.

- 181 windows of `0x20` filled one at a time (`0x3C43E4`-`0x3C5A44` on the record-tile grid plus
  the inter-record gap `0x3C2FA4`): **every one moves 0 px**; controls re-run first agree with
  `patches/gfx_link_cells.txt:148-150` (`0x3C4234` 58 px @ (48,88); `0x3C4254`/`0x3C4274` 0 px).
  Contiguous with the committed `0x3C43B4/D4/F4` rows, so all of `0x3C43B4`-`0x3C5A34` sits inside
  measured 0-px windows. The `0x20` granularity is right for these records: `0x3C4724`'s tiles sit
  on a `0x14` grid and straddle two windows each, both 0 px.
- The real boundary is the *next* header: `tools/hg04.py --lo 0x3C0000 --hi 0x3C5000` gives the
  chain `0x3C09A4` → pay `0x3C09B4-0x3C1E34`, `0x3C1E34` → `0x3C1E44-0x3C2FC4`, `0x3C2FC4` →
  `0x3C2FD4-0x3C4254` (the shipped dialog), `0x3C4254` → `0x3C4264-0x3C4724` (19 blocks),
  `0x3C4724` → `0x3C4734-0x3C5A34` (76 blocks), next header `0x3C5A34`.
- New structure: those four headers are entries of a **16-byte record table at `0x2CF250`**
  (field 1 = header pointer; later entries `0x3C66C4`, `0x3C7794`, `0x3C88A4`), each paired with an
  `HG4848` 24x8 BG map — `0x33DB6C`, `0x33DCFC`, `0x33DE8C` (entries `F0|tile`, stride `0x190`).
- Compositing each record's chunky tiles through its own map (control `work/gfx/p60/map_2FC4.png`
  renders the shipped dialog line cleanly) reads record `0x3C4724` as **通信に失敗しました** plus a
  second line, and `0x3C4254` as a short label line. So the tail is not `gfx.match.deadtwins`
  plumbing — it is the **link-failure dialog**, sole copy: only 14 of 95 payload tiles have any
  byte-identical twin, and `0x3C3014` paints 64 px while its copy `0x3C4774` paints 0.
- Verdict `open`, not `dead`: 0 px only proves "not DMA'd while the STARTING LINK PLAY dialog is
  up", and the atlas is in none of the 17 VRAM dumps the repo holds. Plan in the row notes = the
  151 tiles map `0x33DE8C` places (`0x3C4754-0x3C5A14`) plus the 37 map `0x33DCFC` places
  (`0x3C4284-0x3C4704`), shipped `gfx_link_dialog` colour roles (BG bank 0, index-0 frame, white
  ink, dark-blue outline), map-derived boxes (40,40)-(216,104) and (88,56)-(168,88) calibrated on
  the measured live cells. Gap `0x3C2FA4` = all-zero padding, nothing there.

## Shot audit (2026-11-25): the catalogue is complete against every screen we can route

Read-only worker `ShotAudit` (13 min) reading all 19 EN battery shots for Japanese no row
accounts for, and for paint-quality damage. Nothing was painted; index +3 rows/1 box fix
(`bbeca2b7b6`).

- **No unpainted drawn Japanese anywhere.** Every readable string in every EN shot maps to a row
  with status painted/shipped, or to a deliberate keep. The only Japanese still on screen is the
  *player's own* kana name (typed on the kept keypad, shown on seven screens) and the 3-4 px
  monitor pseudo-glyphs.
- Two accepted keeps existed only as prose (pass-18 status log, `docs/re/chrome.md` §Label 3a/3b),
  so they got rows: `gfx.hub.mangacover` (kept-jp — red display-style lettering on the desk manga
  cover, (77,100)-(120,140), 8bpp container `0x5C5640+0x5D340`, glyphs ≤5 px so nothing is
  transcribable) and `gfx.hub.wallpicture` (nothing — the framed brush scribble has no
  letterforms).
- `gfx.title.brushkanji` box widened to (14,8)-(82,128): the brush ink reaches x82/y128 in
  `title_en.png`, ~20 px past the old box. Still kept-jp under ruling 8.
- Flags logged, none a regression: the name-entry marquee's EN tail (`… PRESS THE OK BUTTON`) runs
  past the screen edge — the JP strip overflows identically, so it needs a scroll check, not a
  paint; a lone engine `i` at ≈(224,28) on the in-match right panel where JP shows 「り」; the
  16×32 `NONE` value cell reads as a barcode at 1× (legibility, not ink); options underlines strike
  the bottoms of the capitals (byte-identical JP art, accepted pass 18).
- Caveat on its numbers: `ShotAudit` had no shell, so its px-diff table came from
  `work/qa/battery47.log` (pre-panel build) and two screens had no logged number. The authoritative
  numbers are the 19-screen run above.
- Catalogue after this: 83 rows — 62 painted, 6 shipped, 5 kept-jp, 3 out-of-scope, 3 dead, 3
  nothing, **1 open** (`gfx.linkmsg.atlas`).

## Pass 61 integrated (coordinator, 2026-11-25)
- Worker `LinkFail` proved the trigger, measured the boxes and painted both sibling records on a scratch
  ROM; the coordinator landed it: `patches/gfx_linkmsg.tsv` (185 rows, 4419 B) in `GFX_STAGES`, the cell
  maps committed as `patches/gfx_linkfail_cells.txt` / `patches/gfx_linkwait_cells.txt`, and
  `tests/test_gfx_linkmsg.py` re-running the painter to demand this build byte-exactly (commit `ecd33fb2e4`).
- The integration bug worth remembering: **the label record cannot reuse the shipped dialog as its colour
  roles base.** Its cells sit over different plate colours in that frame, so `roles()` assigns ink and
  outline to the other indices and every painted byte differs, even though both frames use nibble 15 for
  fill and 1 for the halo. Committed fix: `docs/re/graphics/link_label_forced.png` (entry 1 forced at
  f7970) is the label pass's `--base`.
- Proof on the **shipped** build rather than a scratch ROM: `work/gfx/p61/poke.tsv` / `poke2.tsv` applied to
  `build/Hikaru no Go (English).gba` give `work/qa/mgba/verify_fail_gba_f007970.png` (red
  `LINK FAILED. / CHECK THAT THE CABLE IS / CONNECTED CORRECTLY.`) and `verify_label_gba_f007970.png`
  (blue `CONNECTING...`); JP control `work/gfx/p61/jp_*_gba_f007970.png`, crops
  `docs/re/graphics/link_fail_pair.png`, `docs/re/graphics/link_label_pair.png`.
- Index: `gfx.linkmsg` re-scoped to the live-but-inkless bytes (`nothing`), `gfx.linkmsg.atlas` `painted`
  with ranges `0x3C2FA4+0x20,0x3C4264+0x4C0,0x3C4734+0x1300`.
- Battery 19 screens byte-for-byte the same numbers as the pass-56+58 run, smoke ok,
  `dist/hikago_en_gfx_29a72059.bps` 203519 B self-verified (base crc32 `5A6C7537` -> result `04DE8BDD`).

## Pass 62 the link-dialog record table (2026-11-25, agent `LinkRecords`, static only)
- The table at `0x2CF250` is 13 x 16-byte entries `{map ptr, HG-04 record ptr, HG-03 palette ptr, 0}`; the
  13 record payloads are exactly the pass-59 chain `0x3C2FC4`-`0x3CEC54` (`hdr[n+1] == hdr[n]+16+blocks*64`,
  pinned by a test). The entry at `0x2CF320` has the same shape but HG-02/HG-05/HG-03 containers - the
  OBJ plate-label dialog family of passes 23/59 - and is not walked.
- Placement rule: map entry `0xF000|tile`, tile `t` -> the 32-byte chunky 4bpp tile at `payload+32*t`; map
  cell `(col,row)` -> screen `(24+8c, 40+8r)`. For the shipped record that reproduces all 147 measured live
  cells of `patches/gfx_link_cells.txt` and nothing else.
- A payload is one pre-rasterised sentence stored row-major (24 slices wide), **not** a kerned glyph set: EN
  must be re-rendered whole, and two records sharing a sentence have only 10 byte-identical tiles. Ink block
  inside the 64-px map area: `y=7-57` for 3 lines, `14-49` for 2, `22-42` for 1 - so the 1- and 2-line
  dialogs use shorter boxes than the measured 3-line `(32,40)-(208,104)`.
- All 13 compose to legible kana; transcriptions and proposed English in `docs/re/link-records.md` (also
  `work/gfx/p62/rows.tsv`, 13 renders `work/gfx/p62/record_*.png` and crops `work/gfx/p62/lines/`). The two
  error records take the red palette `0x3252B0`, the other 11 take `0x325280`.
- New promoted tool `tools/hgmap.py` (`--list` / `--all` / `--crop` / `--scale` / `--lo` / `--hi`) with
  `tests/test_hgmap.py` (table extent + pairing + chain, placements == measured cells, codec round-trip).
- Registered: 9 rows `open`, `gfx.linkmsg.friend` (`0x3C5A34`) `dead` by judgement - `友達`/`登録` appear
  nowhere else in the index or any route and this title links by cable only, which is not proof.
- Open risks from that pass: no emulator was run, so every screen guess is from the copy plus the
  pass-59/60 measurements, and the on-screen boxes of the 1- and 2-line records are unmeasured. The
  `初めから` menu label named inside `0x3CB864`'s copy is not in this table.

## Pass 63b the setup and interrupted-data link dialogs (2026-11-25, agent `LinkSaved`, landed by the coordinator)
- Five records of the `0x2CF250` table lettered: `0x3CA3C4` SETTING UP THE / GAME. PLEASE WAIT.,
  `0x3CB094` GAME READY TO START., and the three 中断データ dialogs `0x3CB864` (SAVED GAME DATA EXISTS. /
  CHOOSING START OVER / ERASES THE SAVED DATA.), `0x3CCB74` (SAVED GAME DATA / EXISTS BUT THE OPPONENT /
  IS DIFFERENT) and `0x3CD8C4` (IF YOU DELETE THE SAVED / GAME, IT WILL COUNT AS A / DRAW. ARE YOU SURE?).
- Each live box measured at f7970 of `tools/routes/multiplayer.txt` on a scratch ROM with the box-script
  entry operand at `0x2CF59C` repointed at its table entry, then mapped cold with `tools/tilecells.py`;
  each record painted from **its own** roles frame (pass 61's trap, still true).
- Copy decisions: the pass-62 proposal `YOU CAN START THE GAME.` is 137 px and that record's one-line band
  is 128 px, so the line became `GAME READY TO START.` (119 px) - nothing abbreviated; the 中断データ record
  `0x3CCB74` re-wraps to three lines because its two-line wrap needs 149 px in a band 144 px wide;
  `0x3CD8C4` needed new comma and question-mark glyphs in `tools/gfx_font.py` (`78d78ae2be`). `初めから`
  (START) is nowhere in `text/*.tsv`, so `START OVER` stands as new copy.
- Landed: `patches/gfx_linksetup.tsv`, `gfx_linkstartable.tsv`, `gfx_linksaved{1,2,3}.tsv`; maps
  `patches/gfx_link{setup,startable,saved1,saved2,saved3}_cells.txt`; roles bases and build proof pairs in
  `docs/re/graphics/link_*_{forced,pair}.png`; report `docs/re/link-records-63b.md`; index rows
  `gfx.linkmsg.{setup,startable,saved1,saved2,saved3}` -> `painted`.
- Measurement trap that pass paid for: a luminance mask (`lum > 700`) counts the plate's white sheen band as
  kana and pulls every line ~17 px left. Promoted `tools/gfx_inklines.py` (kana `B-R > 40`, painted ink
  `B > 200 and B-R > 15`), recorded in `docs/skill-gotchas.md`.

## Pass 63a the connection-status and link-error dialogs (2026-11-25, agent `LinkPair`, landed by the coordinator)
- The other four reachable records: `0x3C66C4` CONNECTED AS 1P. / DO NOT UNPLUG THE CABLE / UNTIL THE LINK
  ENDS., `0x3C7794` the same with AS 2P., `0x3C88A4` LINK ENDED., and `0x3C9074` COMMUNICATION ERROR
  OCCURRED / CHECK THAT THE CABLE IS / CONNECTED CORRECTLY. (red palette `0x3252B0`).
- **What a 1-line dialog's live box actually is:** the kana sit at screen y 62..81 as pass 62 guessed, but
  the DMA'd slices cover **four** cell rows (y 56..87) x 16 columns (x 56..183) - a 1-line box is not one
  row. No 2-line record has been measured live yet, so `y=14..49` is still unconfirmed.
- `roles()` cannot resolve ink/outline from the red record's own frame (its halo nibble is `(248,48,48)`,
  not blue) and paints nothing; the roles base is the same forced frame shot with entry 7's palette pointer
  swapped to blue (`work/gfx/p63a/poke7blue.tsv`) - committed as `docs/re/graphics/link_error_blue_forced.png`.
- Copy matched to shipped v0.3, not to the pass-62 proposal: `text/untranslated.tsv` 0x684b0/0x684c0 already
  say "Communication error occurred". Line 1 of the error dialog is set at x=40 without its final period -
  cell (32,48)'s JP tile carries only the palest halo ramp (8 px usable), so a leading `C` at x=32 would
  lose its left stroke. The 1P/2P pair is lettered together (JP extents agree to the pixel) but needs two
  tile maps: index-aligned only 109/134 slots match and 2p has one extra window at cell (136,80).
- Landed as one stage `patches/gfx_linkconn.tsv` (405 rows, disjoint payloads) with maps
  `patches/gfx_link{1p,2p,ended,error}_cells.txt`; proof pairs cut from **build** shots
  (`work/gfx/en_b4..b7_gba_f007970.png`) against the worker's JP controls; report
  `docs/re/link-records-63a.md`; index rows `gfx.linkmsg.{1p,2p,ended,error}` -> `painted`.
- Coordinator checks before landing: re-applied the stage to the worker's `text.gba` and the paint chain
  reproduced byte-identically; all 11 link records now re-paint from committed inputs inside
  `tests/test_gfx_linkmsg.py`; the four new dialogs read clean on the shipped build (the pairs above).
- Promoted `work/gfx/p63a/applypoke.py` to `tools/applypoke.py` (passes 61/63 all drive it; the build
  proof shots above are poked build copies).