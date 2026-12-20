## Open bugs
2026-12-20 (pass 229): the record-header name-field label shipped as the single glyph "N" is now
"Name " (text/script.tsv 0x68418), proven by emulator route + vision read (header "Name AA
/Rank"). The class-A name-field clip (2 glyphs on the 8-char save) is unchanged - the label fix is
legibility only; class A stays open below.
2026-12-19 (vision-gate re-run on the pass-218 chain b41a868f, coordinator 1x + 5x/6x reads):
gate 22 pass / 3 fail; the 2026-12-18 "25/25 zero exceptions" claim does NOT reproduce on this
chain and the manifest was re-recorded on it (render pin f10548167752, verdicts
work/qa/vision/verdicts.json, model omp-main-vision-2026-12-19).
- FAIL crt_record + record_details: class A (header cells; pass-227 disposition below). 1x read: header
  "N ... /Rank" plus the Total row rendering column fragments ("DW OL OD") where the strings
  0x68438-0x68440 ship single glyphs W / L / D. Body rows (Tsum. 0 / Comp. 0%) clean. Not a
  regression of the 2026-12-18 wave so much as that wave's crt_record verdict not surviving a
  fresh read; class A stays open pending the engine-side header hook.
  2026-12-19 addendum (pass-221, execution trace tools/rowtrace.py): the indirect caller of
  producer 0x08028424 is 0x0807261C; at producer entry the row buffer is NOT stale (marker
  groups already composed, cap/lim == marker count), so the deferral lever has nothing to defer
  and is falsified; the fill tail 0x080254E0-0x0802552E is LIVE and 0x08025520 is a live return
  (pass-216's "bytes behave as DATA" closure of that site was wrong - corrected here, the old
  entry stands as written); mechanism: fill writes the full concatenated string while the draw
  stops at the staged cap -> "Name AA" + "/Rank" clip, body rows clean because their caps count
  complete static strings.   Next lever: fill-side cap/lim patch at live site 0x08025510, pending
  its own re-entry trace (compose marker groups look cap-coupled; raising cap may shift
  row-buffer region offsets on panel reopen).
  2026-12-19 addendum 2 (coordinator 2x/4x/8x reads + hexdump, gate wave g222): the Total row
  is FAITHFUL, not fragments - build ROM 0x68438-0x68440 hex 57 00 00 00 4c 00 00 00 44 00 00 00
  ships single glyphs W / L / D and the engine draws the count zero before each label, matching
  the JP pair layout 0勝 0敗 0分 (work/qa/p178/judge/g222/crt_record_jp_2x.png); the "DW OL OD"
  fragments claim was a 1x misread of the zero glyph. The defect visible on the gate shot is the
  header only: the label clips to "N" and the name cell renders blank while the JP pair shows
  "Name  AA  / Rank" - the pass-221 fill-cap clip (fill writes the full string, draw stops at
  the staged cap). Verdicts: both screens fail with known_open on this bug; gate otherwise
  24/24 pass on the g222 manifest.
  2026-12-19 disposition (pass-227): class A dispositioned KNOWN LIMIT. Root cause confirmed by
  disassembling producer 0x08028424 / measure 0x08028a64 / fill 0x080254E0-0x08025520 on the EN
  build ROM: the scene caller 0x0807261C hands the row producer a string already missing the
  player name; the generic measure counts it and the producer rewrites the cap/total field
  (slot+0x12) every frame. Lever 1 (append) falsified pass-224 (drop upstream/scene); lever 2
  (cap field) producer-owned so a patch is inert (pass-222), and a count raise needs re-packing
  the packed row extents (pass-223) - structural, not local. Per user "finish, don't loop", this
  pass records the disposition instead of tracing a confirmed-dead mechanism. Fix = name + patch
  the scene string-composition site or re-pack extents (deep RE, 6+ passes failed); follow-up
  available on user say-so. Entry: docs/passes/pass-227-*.md.
  2026-12-20 addendum (pass-232): the two remaining candidate levers were put to the vision
  gate and falsified. DFF8-tail 0x81 restore (nameentry cave): terminator-eating form blacks
  out crt_record (DFF8[name_len]=0 is the next slot's scan terminator); terminator-preserving
  form renders but is inert (measure stops at NUL). Descriptor w 7->13 at 0x082CF1D0: a build
  carrying 0x0d still reads "Na" / "/Rank" at 8x — staging is not the binding cap. Statically,
  producer 0x08028424 has no direct `bl` and no stored pointer in the base ROM (indirect
  dispatch via handler 0x080250E0); 0x0807261C is an EN-build cave, not scene code — the scene
  composition site is still unnamed. Both candidate stages reverted; class A stays OPEN
  known-limit. Next real step: tight rowtrace PROD window on the first producer entry after
  the A press on crt_record. Entry: docs/passes/pass-232-*.md.
- CLOSED (pass-220, 2026-12-19): beginner_page FAIL - the crushed blob after UNDO at bottom
  right was the 有 16x16 undo-state cell (0x4EFBFC + twin 0x7F18C8) carrying decision 24's
  stretched 3 px YES; repainted `ON` in the 5x7 family at both copies (decision 55), gate
  test_undo_state_cell_is_not_a_stretched_sliver, 6x vision beg_br_en_new_6x.png reads clean.
  The 2026-12-16 class-C beginner reads corrected by the same 5x crops stand: GAME/SETUP is
  adjacent-not-overlapping (beg_bottom_strip.png) and the "WARHING" misread stays withdrawn.
- CLOSED (pass-220, 2026-12-19, by-design): the in-match bar "mid-word wrap" (PA USE / UN DO /
  SET UP) is the recorded stacked-tab fit, not a copy-rule violation: decision 10 ruled stacked
  full words in the 16 px tab chips and the glossary 中断 row records the rejected alternatives
  (BRK, SAVE); the no-mid-word rule governs flowing dialog text, where the word-aware wrap
  landed (U3, pass 213). Reopening needs a user ruling for abbreviations or cell-widening
  surgery. Evidence kept: work/qa/shots/freeplay_en.png.
- CLOSED (user ruling 2026-12-19, decision 56): title/intro card brushed-gold vertical 進藤 name
  cartouche next to the portrait (work/qa/shots/title_en.png; battery SAME row proves v0.3 left
  it) - KEEP as seal/logo art, documented as a known limit, not a repaint target: English
  manga/anime precedent leaves name chops, and Latin repaint would mean inventing brush-
  typeface at ~20 px glyphs. Evidence: work/qa/p178/judge/title_cartouche_6x.png.
- match_tabs right side column: stacked vertical Latin glyphs confirmed faithful at 6x against
  the JP crop (work/qa/p178/judge/mt_right_jp.png) - same vertical orientation on both ROMs,
  legible; not a defect. The class-C tab-4 tail question stays open (different region).
  2026-12-19 closure (pass-220 chain, build b808e927): both sub-questions runtime-confirmed at
  8x and NOT defects - work/qa/p178/judge/mt_tab4_8x_new.png shows the PA/USE chip single-drawn
  and clean (the "tail adjacent to the JP brush-icon art" is chip chrome, not a double draw);
  komi_kimi_8x_new.png reads KO / MI = KOMI per catalogue gfx.link.komi (3px FONT3 stretched 2x,
  two lines; a 3 px M is H-shaped at this scale, the 1x "K/I/MI" read was a misread), single-drawn
  clean against the JP 目半 pair. Class C is now closed end to end: the confirmed overlaps
  (multiplayer A-slot, hcap PRISONERS, komi PRISONERS chip clip) passed the 2026-12-19 gate reads.
2026-12-18 (post-pass-213 vision-gate re-judge, coordinator 8x reads): three garbles on the
shipping chain, all routed and reproducible; the U3/pass-213 on-screen proofs were taken on
scratch/hooked chains and do not represent the shipped build.
- U6 CLOSED (pass-215): beginner_page TERRITORY label (canvas 0x4ED07C+0x200, stage row 5165180)
  rendered as a scrambled run on the built ROM cold route tools/routes/beg_page.txt f13400 - 8x
  read work/qa/shots/_beg_terr8b.png showed a "TORY|IERRY"-shaped run, not TERRITORY; the judge
  model called the same shot no-garble and the coordinator 8x read governed (pair-sheet protocol).
  Pass-213 proved the ROM row decodes to a centred left-to-right TERRITORY on the hooked scratch
  chain (region md5 110662a722 unchanged), so the scramble was runtime, not stage art: the
  pass-206 shipping caret cave gated on object0 alone, and the beg TERRITORY label slot rides
  object0 with X 192 (192 & 15 == 0) - the unconditional (x + 90) >> 1 drew it at 141 onto the
  neighbour. Conjunctive gate (r5 == object0 shadow AND newX & 15 == 10, the caret family
  90 + 16*slot) in tools/build_caret_hook.py, 16-bit Thumb-1 only (lsls/lsrs family test;
  keystone's 32-bit ands trapped on ARMv4T and black-screened every page reaching the store).
  Proof: scratch 61d4d0cc f13400 8x reads TERRITORY centred left-to-right
  (work/gfx/p215/terr8_fixed.png), full page clean vs JP pair; door f9500 + intro f17800
  non-black and vision-clean on the same scratch; caret pitch gate tools/caret_pitch.py
  --expect 8 green; tests/test_caret_gate_conjunctive.py green under WSL. Rides the same push
  as U7/U8 (pass-214).
- U7 CLOSED (pass-214): door-box line 1 overlap garble ("gāhe is ending." - lowercase g, macron
  a, h/m merge; 8x work/qa/shots/_door8.png) at f9500 on route tools/routes/repro_door.txt, lines
  2-3 clean - the en rows' control bytes were a dead lead; the un-gated caret-hook trampoline
  0x08005814 -> cave 0x0809FF00 halved every object0 band store (door X = 8 + 32*k) onto the
  previous segment's tail. Conjunctive gate (r5 == object0 shadow AND newX & 15 == 10) skips band
  residues; scratch 61d4d0cc f9500 8x reads L1 "The game is ending." clean, L2/L3 unchanged;
  JP base vs JP+hook f9500 full-frame md5 identical (pass-214). CLOSED-on-vision: the gate
  commit (pass 215, BegTerrRuntime) must land in the same push - proof rides TSV sha1 6931e2d9.
- U8 CLOSED (pass-214): match-start intro line 1 (text/script.tsv:2989, token ⅢAkari + quoted
  line + ↓) "iAkarright, I'll do my / best!" (8x work/qa/shots/_mi8.png, f17800) - same gate:
  band object0 X halved by the un-gated caret hook, name/line prints overlapped. Scratch 61d4d0cc
  f17800 8x reads cyan "Akari" + white '"Alright, I'll do my' with clean boundary, no stray lead
  glyph, L2 "best!"; caret pitch regression clean; JP pair md5 identical (pass-214). Route note:
  tools/routes/match_intro.txt does not exist; the surface rides tools/routes/match_start.txt.
  CLOSED-on-vision: the gate commit (pass 215, BegTerrRuntime) must land in the same push -
  proof rides TSV sha1 6931e2d9.
2026-12-17 (user reopen after 0.7.11): U5 name-entry write caret advances at the engine's 16 px
slot pitch while the EN name glyphs advance 8 px (shipped namewidth hook), so the gap after the
last glyph grows 8 px per committed character (slot 3: glyph ink ends 112, caret starts 138;
base JP aligned because its glyphs also advance 16 px). Reproduced on the built ROM by
`tools/routes/name_entry_caret.txt` (shots f5220/f5400; lavender caret bbox f5220 (122-134),
f5400 (138-150), y7-19; yellow grid cursor identical base vs build - not part of this bug).
Writer unpinned: composer 0x25494-0x25574 and keypad machine 0x1a988-0x1ac36 carry no caret x;
CPU watchpoint on the changing map rows 0 hits (writes are DMA or another surface); WRAM canvas
diff, OAM scan and ROM lookup-table scan all silent. Dead-ends and next probes in
docs/passes/pass-206-*.md. CLOSED 2026-12-17 (pass-206 fix-landed addendum): writer pinned to the
object0 OAM-shadow store; site 0x08005814 -> cave 0x0809FF00 re-renders caretX to 90 + 8*slot;
gate tools/caret_pitch.py green on build 0b8c7be5, WSL name_entry_caret route md5-stable.
2026-12-16 (user wave 2 + code review of 089739f0ed...62e9926): ledger opened for three user bugs
(U1-U3; shots build/only_4_chars.ss0, build/name_render.ss0, build/hyphenation.ss0) and the two-axis
review findings (S1-S7 standards, P1-P6 spec). Dispositions inline; fix tracking lives in docs/status.md.
- U1 CLOSED (pass-185): name-entry cap-7 input proven (pass 169 live-input matrix,
work/qa/p176/bed_sheet.png) but the display band plate art is 5 cells; chars 6-7 render past the
plate as empty-bracket markers on grey (docs/re/name-entry.md display-wall section; status Next
queue). The user shot reads as a 4-char limit. Fix = plate-art widen to 7 cells + live 7-char proof.
Disposition: widen falsified (plate is 8 cells at the shipped 10 px pitch, pass 178) - the wall on
the current tree was the pass-180 beg-gate skip sink assembled right after the gate push: every
entry fell into the site's original stores and returned, the five range compares + pitch-10 cave
were dead code, band stayed on the 16 px engine layout. Fix = gate reorder in
tools/build_beg_oam_hook.py (sink after pin body; TSV regenerated), scratch live 7-char proof
(work/gfx/p185/shots7b) + reachability pytest; plate art and cap7 hook untouched. See
docs/passes/pass-185-*.md.
- U2 CLOSED for the dialog/band class (pass-188): the name-entry grid handler's custom full-width
  pair (lead 0x82 + ASCII trail) is converted to one half-width byte by the namewidth cave
  (patches/namewidth_hook.tsv, stage wired last). Gate re-pinned from live registers: r0 = lead
  (unhooked lsrs at 0x0801AD70), r1 = pair word whose low byte is the trail - pass-184 masked r1
  for the lead and hit the ldrsb garbage byte, which is why its conversion never fired; masks are
  16-bit only (ARMv4T has no T32). RAM-proven: B154 flips 82 60 -> 60 00, DFF8 inherits; miss path
  replays the original stores byte-exact; tests pin the cave + a T32 guard. Residual proof gap,
  stated: no routed surface prints the player name in a dialog line (token absent from every WRAM
  dump; classroom unreachable), so the on-screen accept rests on the RAM dumps + the pass-149
  printer classification pin + the match-intro shot where an ASCII speaker literal draws tight.
- U4 CLOSED (pass-194/195, premise falsified; opened at pass-188 measurement): two routed
  surfaces draw EN text at full-width wide-pitch while
  their bytes are plain ASCII - the in-match side-panel name row (freeplay_panel "A k a r i" gaps
  vs the same panel's tight PRISONERS/MOVES/OFF) and the name_warn banner. WRAM probe at f41000
  (work/gfx/p189_wram.bin): "Akari" appears ONLY as contiguous ASCII (0xa714/0xa79c/0xe154), no
  pairs, no stride-2 - the drawers force a full-width stride/mode (or wide-atlas tile indices)
  independent of byte encoding, so the B154 hook cannot touch them. Fix = pin each surface's
  drawer (row stager stride/mode or tile-index source) and fix per surface; not yet sliced.
  Resolution (pass-194 WideStrideU4 + pass-195/198): the wide-stride premise is falsified - the
  name row has its own art/advance and shares no stride register with the banner; the name_warn
  divergence was the OK gate (erase-store nop), fixed and landed (pass-194); banner colour landed
  (pass-195, ink in pass-198). The in-match panel 8-char clip stays a documented limitation
  (known limits (e), pass 165). Line was stale-open until the 2026-12-17 ledger audit.
- U3 CLOSED (pass-187): mid-word dialog wraps (build/hyphenation.ss0: "anythin" / "g."). The en
  cells now carry the engine's forced-break control (↓, 0x81AB) at word boundaries and the wrap
  gate (tools/dlgwrap.py + tests/test_dlgwrap.py, capacity 28 / 3 slots, menu rows unrouted) reads
  0 offending rows. On-screen proof on scratch: door box r4 f9500 and match-start intro f17800
  break exactly at the ↓ = word edge with no stray glyph; EWRAM slot dump at f9500 holds three
  NUL-terminated segments <= 28 cells split precisely on the ↓ cells; writer pins 0x08026df8-
  0x08026e20 consume the control (never drawn). Residual: the continuation-line renderer crush on
  door L2/L3 is the pass-177 open draw range, NOT a wrap failure (see item 1 addendum below).
- U5 CLOSED (decision 52, user ruling 2026-12-17; opened at 2026-12-17 ledger audit): the にぎる
  verb family was split. 0x7fb17c/0x7fb194 ship
  "I'll take it." / "Let me take it." (pass-170 post-merge retranslation, P5 applied), while the
  nine remaining verb rows (0x2cbe63-0x2cbf23, 0x2d9c37) still ship "I'll nigiri." / "I will
  nigiri."; tone-review.md:325 "kept deliberately" predates that retranslation, so the two
  rulings contradict and the shipped text is inconsistent. Noun rows (0x279c7e, 0x2d9be7,
  0x2d9c10) are unruled. Fix = controller ruling, then one width-gated batch (repoint where en
  overflows max_len); no routed scene proves the surface on-screen (known limits (d)).
  Resolution: nigiri is a recognised Go term (Sensei's Library "Nigiri", Go-term keyword); family
  unified on the nominalised form ("I'll do the nigiri." / "Let me do the nigiri." / "I will do
  the nigiri.") across all 11 verb rows, the 2 "take it" rows reverted; glossary row + rule 6
  nominalisation sentence added. Noun rows were already on the term.
- S1 HARD stale contract: AGENTS.md lines 68-69 + docs/skill-gotchas.md line 140 claim build.py has
  NO --scratch flag and a hardcoded OUT; build.py resolve_out + main(argv) shipped in 16058fc.
  Fix: correct both docs. CLOSED STALE 2026-12-17 (coordinator verified): AGENTS.md rulings block and
  docs/skill-gotchas.md both carry the --scratch contract as of the current tree; no edit needed.
- S2 tool map: re-verified 2026-12-17 - tools/README.md lines 191-193 + 201 already list retrans_gap,
  retrans_merge, gapfold and vision_gate. CLOSED STALE, no edit needed.
- S3 smell Duplicated Code: the GFX_STAGES ast-parse is duplicated in tools/audit.py gfx_stages()
  and tools/gfx_stagescan.py stage_order(). Fix: one shared helper.
- S4 smell Duplicated Code: the TSV comment/skip/width-check loop is duplicated in gapfold.read_cols,
  retrans_gap.corpus_jp and retrans_merge.read_corpus. Fix: one shared reader.
- S5 smell Primitive Obsession: the font-pick ternary (FONT3,3)/(FONT4,4)/(GLYPHS,5) keyed on rec[5]
  is duplicated in gfx_begpage.py and gfx_matchlabels.py. Fix: named-field helper.
- S6 probe rule: tests/test_gfx_beg_oam_hook.py::_regen runs the gitignored
  work/gfx/p174/build_beg_oam_hook.py; a fresh clone cannot regenerate patches/beg_oam_hook.tsv.
  Fix: commit the builder under tools/.
- S7 minor: resolve_out falls through to build/ when --scratch is the last argv (the docstring
  promises a scratch run never writes there); gapfold.py carries a triple blank line and a dead
  return in a generator; ~8 new files lack trailing newlines. Fix: error on bare --scratch + cosmetics.
- P1 spec missing: decision 46's gates include the JP->EN uniqueness sweep and decision 48's
  whitelist, but no committed tool/test implements them (prose only; decision 48's eleven addresses
  live only in prose). Fix: commit the sweep as tool + test.
- P2 spec partial: equals U1; the plate widen closes it.
- P3 scope creep ACCEPTED + recorded: build.py --scratch redirect and the splitstatus Resume-cap
  extension were never asked for; QA/doc hygiene, both tested. Disposition: accept, recorded here.
- P4 spec wrong: the stopgap `N` at script.tsv 0x68418 overrides decision 50 ("Name " trailing
  space kept) with no superseding ruling; the undo is deferred until a code cave into 0x0802561c
  lands (pass-181 falsification). Fix: superseding decision row recording the stopgap and the
  undo condition.
- P5 spec unexecuted: the pass-170 carried ruling - the にぎる pair at 0x7fb17c/0x7fb194, shipped as
  "nigiri", retranslated post-merge as "I'll take it." / "Let me take it." - was never applied;
  HEAD still ships "nigiri". Fix: apply the two rows.
- P6 spec gate miss: the @NAME@ placeholder shipped to users before any gate caught it (pass 176
  closed the data side). Fix: verify the token-stray gate covers the class; add a regression test
  if it does not.

2026-12-16 (wave-2 fixes in flight, coordinator): classes B/C/D root-caused to the ungated
pass-168s pitch-10 OAM cave (pass 179 source map). Fix = two gates chained on the cave chain:
site 0x08005E18 bl -> 0x08072700 (ring gate, the 9 measured (lo,span) pairs of pass 179 §2,
miss bl 0x08072790) -> 0x08072790 (beg/speaker gate, ranges 0xEC0/0x8010/0xE1A0/0x3280/0xB06C,
miss = original cave body). Arbitration 2026-12-16: RSG's 158-160 B gate does not fit the 132 B
cap at 0x08072674, so its entry moved to 0x08072790; 0x08072674..0x080726F8 becomes unused
zero padding; stage order beg_oam_hook before ring_oam_hook holds (build.py GFX_STAGES).
Non-OAM repaints in the same wave: beginner WARNING glyph-4 cell copied from the glyph-6 N
(gfx_begpage row 5174180, canvas 0x4EF3A4+0x400); komi PRISONERS chip repaint via
tools/gfx_matchlabels.py (row 5149748) so 9 glyphs sit on the 40 px chip. Class A (records
header) stays OPEN: source pinned to text/script.tsv 0x68418-0x68440 header words; the overlap is
NOT tilemap slot layout - `tools/bgmap.py` over the header band returns identical tile-index rows
on JP and EN - the header cells are static JP-art geometry the runtime draw never overwrites, and
the EN atlas repack lands wrong glyphs into those JP cells (pass-180 addendum, RSG 2026-12-16).
Clean fix class: engine-side runtime redraw of the header cells from the WRAM row buffer
(0x0200E000), hook class, mirroring what makes body rows clean; pin the draw routine's
header-vs-body distinction first. Blocker at open time: the record scene renders black on any
new-chain artifact until the ring D1/D2 fix is re-proven (stale build carries the old ring);
string-side abbreviation is out per TRANSLATION-RULES, glyph-scatter cave hook out per Main. Commit order: one integrated build, then
SSG commit, then RSG; then battery re-shoot, re-record pins, re-judge changed screens, green check.

2026-12-18 (join probe, Main): the record-scene black blocker did NOT reproduce on the current
chain. A scratch built from the current stage registry (sha1 b41a868f - byte-identical to the
pass-218 "full-stage scratch") ran the repaired record_games route to f10400 in 2.7 s with no
hang; the shot (work/gfx/joinprobe/scratch_gba_f010400.png) shows the GAMES page: "No record",
the 1/24 pager, REPLAY and END buttons legible, no black frame. Both the pass-218
"hangs past ~f5000 on this route" observation and the 2026-12-16 "black on any new-chain
artifact" note are falsified as chain properties for this frame; treat them as run-level
artifacts until reproduced on a cold route run. Class A stays OPEN for its own reason
(header cells are static JP-art geometry), not for this blocker.

2026-12-16 (vision-gate wave): first full `tools/vision_gate.py` run - 21 screens recorded, verdicts
from `work/qa/vision/verdicts.json` (model omp-main-vision-2026-12-16) merged; gate FAILs 11 on
`garble`, 10 pass. Zoom evidence in `work/qa/p178/judge/`. Four classes:
A. Records stats header stacks per character (crt_record, record_details; the record_games shot is
   byte-identical - that route never advances). Header columns read "N/a/tal" plus "am l t" /
   "ODm+t" / "t al" fragments; body rows (Tsum. 0, Comp. 0%) clean. The header words are absent
   from every text/*.tsv (coordinator grep 2026-12-16) -> source unpinned. Owner RecordSpeakerGarble
   (pass 180).
B. Crushed white glyph run above the BOARD label - same slot on match_setup, komi_values,
   hcap_values. Owner SetupSlotGarble (pass 179).
C. Overlapping double-drawn label slots: match_tabs tab 4; freeplay tab 4; beginner_page
   bottom-left GAME SETUP (overlap read AMBIGUOUS at 8x - runtime confirm owned by the slice);
   multiplayer "A"-slot run ("Raak"+ghost); hcap_values PRISONERS (glyphs overlap each other, confirmed at 8x); komi_values PRISONERS chip
   clipped by its 40 px chip box (the 1x "CAPTURE" read was the wrong word); the komi K/I/MI
   column and the match_tabs tab-4 tail are NOT confirmed at 8x (komi_kimi.png shows bare grid;
   mt_tab4.png shows the tab-label tail adjacent to the JP brush-icon art) - the slice must
   runtime-confirm before any repaint. Owner SetupSlotGarble. freeplay_panel GAME header was DROPPED from this
   class 2026-12-16: 8x zoom (fp_head.png) shows it single-drawn and clean - the 1x "GAMIE" read
   was a misread and the verdict flipped to pass. Separately, the beginner_page WARNING is a WRONG
   GLYPH, not a crush: 4th glyph drawn as H instead of N ("WARHING") at 8x (beg_warning.png); pass
   175's stale-close did not check glyph-by-glyph. Fix = canvas repaint (gfx_begpage, ROM
   0x4EF3A4, canvas rows 29-42), owned by SetupSlotGarble.
D. Freeplay speaker-name band above the dialog bubble smears to ~2 px (fp_speaker.png zoom).
   Owner RecordSpeakerGarble.
Route weaknesses (separate from garble): CLOSED 2026-12-18 (pass 217). The record_games half was
true pre-217: the old tail pressed A with the glove on the stats row and buttons only respond with
the glove ON the button row, so the shot stayed byte-identical to crt_record. Repaired tail =
panel-open / one down-tap onto the button row / A; proof work/gfx/p217/s_fix/
Hikaru_no_Go__English__gba_f010400.png md5 3d2f0b95 != crt_record's d2e0b022, 8x reads clean on
both ROMs. The credits half of the claim was stale from the start: credits_en.png md5 9b78f785 !=
kifu_saved's 0c7a0d1d, the route reaches the intended terminal kifu summary and 8x reads it clean
(pass 217). Detail: docs/passes/pass-217-2026-12-18-route-weakness-games-page-down-tap.md.

2026-12-16 (user-reported wave, three bugs from save-state shots; evidence crops live in the user's
`wrong_rendering.ss0` / `@name@.ss0` Mesen saves, frames not in any routed tour):
1. Teacher classroom dialog garble - CLOSED stale 2026-12-18 (coordinator door proof, addendum
   below); diagnosis closed 2026-12-16 (DlgWrap, pass-177):
   the intro dialog line 1 clips at the right frame edge, line 2 renders as a bare fragment at the
   left margin, and a crushed garble fragment overlaps under line 1. Measured shape: EN line 1 is
   48 chars ("Everyone, today I'll introduce our new student.") against JP's 38 bytes in the same
   dialog box; the fragment's pitch reads half-width, i.e. a full-width line squeezed into narrow
   cells. Mechanism class (b): the dialog line splitter/writer (row struct 0x0200E104, slots
   0x0200E154, code 0x08027000-0x0802726x, 28-cell capacity constant at 0x080270ee/0x080270ac)
   chunks at capacity with a boundary off-by-one and a 25-char truncation, and the renderer crushes
   continuation lines from glyph 5 (crushed pixels match no VRAM char tile). The Teacher frame is
   unreachable by every route (r1-r16 incl. classroom_speaker); the same writer reproduces on the
   door box (route work/gfx/p176diag/r4.txt, f9500). Fix-slice ladder L1/L2 unclosed in budget -
   nothing shipped; pins, dead leads and falsification in pass-177. Final slice (2026-12-16) closed
   diagnosis with a finite consumer pin set from a literal-pool scan of 0x08027000-0x08028740:
   flag 0x0200E150 at 0x0802719e/0x080271bc, splitobj 0x0200E104 at 0x080271dc/0x080271fc/
   0x0802722c/0x0802729a/0x080272f4/0x08027332; row-table base 0x02010838 referenced only inside
   the 0x08028424/0x08028590 trio, cross-checking the trio's idleness on the door scene (row table
   slot00 fl=0x10 at f9500). Last slice: per-chunk draw caller pinned (BL sites 0x080267a8/0x08026840/
   0x080268f2/0x0802698e/0x08026a0e; chunk loop 0x0802688e-0x0802696e; line advance 0x080267f8-
   0x08026812), but the "stale splitobj+0xc mode bit consumed by the blitter" mask-match premise is
   falsified - the blitter reads no +0xc; its width selector is the r2 arg (0x08028c50 lookup result)
   plus an r6==3 branch switching 64-byte vs 32-byte tile copies on a 32-byte cell stride. Open
  range bounded to 0x080267f8-0x0802696e + 0x08027344-0x08027446; JP live diff blocked on the
  EN-tuned r4 route. Still OPEN for fix; no further slices - falsification paragraphs in pass-177.
  Addendum 2026-12-17 (pass-187): the door box on the routed r4 route (f9500, EN scratch) now
  reproduces the continuation crush on a routed screen - L2 clean for ~4-6 glyphs then half-pitch
  crushed, L3 starting at slot-2 cell ~9 - so the open draw range has a routed proof surface
  without waiting on the classroom. The wrap class itself closed as U3/pass-187.
  CLOSED stale 2026-12-18 (coordinator proof): the routed proof surface reads clean on the
  SHIPPING build - tools/routes/repro_door.txt f9500 and f10000, 8x vision-read, all three lines
  full-pitch and legible ("The game is ending." / "Please turn off the power." / "Press B: Return
  to title"; shots work/gfx/p216coord/door/*_8x.png). The pass-205 record-writer gate
  (0x08072638 blo->b) covers the settled-collapse source pass-192 pinned, and the wrap class
  closed as U3; both mechanisms this item's garble needed are gone on the door surface. The
  teacher-classroom dialog itself stays unreachable by every route (known-limit class (d), the
  user's evidence is a Mesen save state this repo cannot load), so the surface closes on the
  door proof plus the same-writer argument; a user playtest report reopens it with that context.
2. Literal `@NAME@` on screen - CLOSED 2026-12-16 (pass 176): `@NAME@` was our own placeholder,
   never an engine token; the printer ships it verbatim. 48 en cells in `text/script.tsv` now carry
   the engine's name-token bytes (`Ⅲ①Ⅰ`, cp932 `87 56 87 40 87 54`), length-neutral per cell.
   Side effect measured and gated: the rows became byte-identical to v0.3's in-place copies, so
   `insert()`'s idempotence branch skips them and `tools/audit.py`'s chain sim now mirrors that skip
   (pass 176); on-screen confirmation rides the wave's vision-gate pass.
3. Name entry "only 4-5 chars" - split and documented 2026-12-16 in `docs/re/name-entry.md`
   §"Cap-7 entry landed + the entry-time display wall": entry cap is 7 and proven on the built ROM
   (pass 169 live-input matrix, `work/qa/p176/bed_sheet.png` shows 7 chars); what the user hits
   while typing is the display band - 5 cells of plate art - which is a plate-art redraw slice
   queued in `docs/status.md` Next, not a cap. In-match panel / record-row clipping stay
   document-not-fix (pass 165).

2026-12-15 (pass 172, beginner_page, pre-existing - present in pre-fix shots): three drawn-text
defects on the beginner setup page, measured but not fixed:
1. Stray garble fragment at screen ~(137-161, 101-107) (above the black stone, left of OFF) -
   CLOSED 2026-12-15 (pass 174): not tile aliasing; the pass-168s C3 cave applies the ring's
   stride-10 X layout (79+10*k) to the staging table without a scene gate, so the beg page
   inherited 119/129/139/149 in OAM slots 12-15 instead of JP's static 59/27/2/0 and the
   canvas objects landed shifted. Code hook patches/beg_oam_hook.tsv (trampoline after the
   cave, gated on scene word 0x02007D5E == 4 + the stride-10 fingerprint) pins the X halves;
   the fragment is gone on the f13400 battery shot (beginner_page_pair.png, vision-read).
2. WARNING word (canvas 0x4EF3A4, box x208 y72 32x64, 3 px cap set) - CLOSED STALE 2026-12-15
   (pass 175 live re-identification, no repaint landed): the overlapping stack is not on the
   current build. Frame sweep f12000-f14500 step 500 (work/gfx/p175/shots/, four distinct frames;
   word-region crops byte-identical, md5 27a2fe3e7ad3669dd0e5b4524af20fda) shows the legible word
   in every frame. OAM slot 6 (208,72) tile 0x840 -> VRAM 0x10800 in all six dumps, and
   VRAM 0x10800..0x10BFF == ROM 0x4EF3A4..0x4EF7A4 verbatim (210 ink bytes): the window reads
   exactly the gfx_begpage WARNING canvas, so the addendum's "solid white band" read of 0x4EF3A4
   was a misdecode. canvas() decode (row-major 4x8 chunky, tools/gfx_begpage.py) puts WARNING
   capitals at canvas rows 29-42 = screen (209,101)-(237,114): the 3 px set at scale 1 (pitch 4,
   27 px in the 32 px box) stretched 2x vertically, the fit pass 47 ruled; the "~41 px in a 32 px
   box" arithmetic never described shipped art. No overlapping stack in any swept frame or
   anywhere on the page (full-frame eyeball, four distinct frames). Artifacts:
   work/gfx/p175/warn_crop_s*.png, oam_1*.bin, vram_1*.bin, warn_canvas_decode.txt.
3. JP left-edge vertical column (x~3-18, y~96-158) erased on the built ROM with no EN replacement -
   CLOSED 2026-12-15 (pass 174): same root cause as item 1, not a gfx-stage clear - the hint
   canvas object was misplaced by the same stride-10 slots. The hook restores JP slot positions
   (scratch parse: beg f13400 slots 12-15 X = 59/27/2/0 byte-identical to JP); the EN page reads
   complete with the horizontal HINT NONE label in place of JP's vertical column (pair vision-read).
   Ring regression: f9000 build == JP byte-identical (md5 b59138449085fb8fb6e961f18442a508).

2026-12-15 (pass 172 probe, same three bugs): VRAM upload bases at f13400 (built ROM, linear
payload upload assumption, base = vram_hit - payload_slice_offset): 初心 0x12a00, 設定 0x11000
(+0x11500/0x12900 copies), 目算 0x13600, ヒント 0x11780, 無 0x11680, 警告 0x10800, マル 0x10200,
表示 0x13000, 待 0x10c80, 有 0x10c00, 対局 0x11100, ON 0x12800, OFF 0x10700 (+0x13400 copy).
Suspicion for bugs 1 and 3: 警告's span 0x400 from 0x10800 overlaps OFF's span 0x400 from 0x10700
(0x10800-0x10b00 shared) - if the scene uploads both, the later upload clobbers the earlier's
tiles, which is exactly the class of defect that leaves one object garbled (fragment) or blank
(erased column). Next step: pin the OAM entry layout, list every object window box for the scene,
and match the fragment box and the erased column box to the record whose upload overlaps theirs;
confirm by dumping VRAM at two frames or by poking one upload off.

2026-12-15 (OAM-pin probe, bugs 1+3 resolved to a runtime misposition, not a VRAM clobber): OAM
entry layout pinned on the beg_page route dumps (work/qa/shots/jp/oam_13400.bin vs the EN build's
tr_en_*/op_en_* dumps; 128 entries x 8 B at 0x7000000): byte 0 = Y (bits 0-7), byte 2 = X (bits
0-7; byte 3 bits 14-15 = H/V flip), bytes 4-5 = tile number in bits 0-11, char address = 0x6010000
+ 32 x tile-number (dump offset = 32 x tile-number); byte 1 and the attr high bits carry shape/
mosaic (not needed for these defects). Validated against the pass-46 known windows: #9 待 (142,126)
and #8 った (174,142) tile-numbers 0x86C/0x864 -> 0x10D80/0x10C80 inside the 待った span, #10
設定 (98,142), #11 対局 (34,126) likewise land inside their record spans, #14 ヒント (2,94) 32x64
tile 0x11780, #13 無 (27,99) 32x16 tile 0x11680, #15 大 OFF (0,58) 64x32 tile 0x13200, #12
(59,99) 16x16 tile 0x11600 (blank canvas in JP and EN), ring row #8-#13 y180 x=40+32k / #14-#15
y196 x=8,40. The per-window block offset order inside a span (consecutive rows vs per-block) is
not fully pinned and does not matter here: both defect windows read single-record spans.
Artifact note: work/qa/shots/oam_13400.bin is
byte-identical (md5 5df65e3b) to the JP dump - it was taken on the JP ROM; the EN OAM evidence is
tr_en_12600..14200.bin / op_en_12200/12300.bin (md5 6842db41).
Bug 1 (fragment) and bug 3 (erased left column) share one root cause: the EN build writes wrong X
into OAM slots 12-15. JP static x = 59/27/2/0 (slots 12/13/14/15); EN static x = 119/129/139/149
from f12200 (before the page opens) through f14200; Y, attr and tile bases are identical in both.
EN's four values are the stride-10 family x = 79+10*(slot-8) that the EN build also holds for
slots 8-15 on the ring page (f9000: 79,89,99,109,119,129,139,149 vs JP 40+32k row and 8,40): on
the beg page EN rewrites slots 8-11 with table X but leaves 12-15 on the fallback stride-10 X
carried from the earlier scene chain. Consequences, matched to the measured boxes: slot 13
(y=99, EN x=129, 32x16, attr2 0xA8B4 -> tiles 0x11680-0x1177F, the 無/NONE canvas) paints at
(129,99)-(160,114) and slot 14 (y=94, EN x=139, 32x64, attr2 0xA8BC -> tiles 0x11780-0x11B7F, the
ヒント/HINT canvas) at (139,94)-(170,157): their ink union is the stray fragment (measured
(137-161,101-107), ink extends to x170: fragment rows 102-106 = slot 13's row 0 plus slot 14's
tile row 1 = HINT's lower half, EN ink 24-32 B/tile at 0x11800-0x1187F). Slot 14 absent from
(2,94)-(33,157) leaves the JP left-edge column unpainted in EN (JP dark px 1665, EN 0). Same root
also erases the big OFF word: JP (0,58)-(63,89) dark px 2844 vs EN 666, and the EN big-OFF canvas
0x13200-0x13400 holds only 48 ink bytes vs JP 289 (something earlier repainted it nearly blank;
flag for the stage owner) - with slot 15 misplaced to (149,58) EN shows no big OFF anywhere.
Not a clobber and not a misindex: slot 13 reads exactly the 無 record region [0x11680,0x11780) and
slot 14 exactly the ヒント region [0x11780,0x11B80); EN VRAM ink sits where the gfx stage painted
(NONE at tiles 1-3/5-7 of the mu canvas, HINT at tiles 4-11 of the hint canvas), so both windows
read their own record's payload. The 警告/OFF 0x400-overlap suspicion (0x10800-0x10B00) is cleared
as a cause of bugs 1/3: EN's 警告 ink at 0x10980-0x10B00 and OFF ink at 0x10700-0x107E0 are both
intact in VRAM; the overlap remains relevant only to bug 2's squashed WARNING (known shape defect).
Minimal fix candidates: bugs 1+3 (+ the big-OFF erase) are one fix - force slots 12-15 X to
59/27/2/0 at/after scene settle via a code-hook stage in the existing *_hook.tsv cave-trampoline
mechanism (pass 160/169 precedent); the fallback fingerprint (static x = 79+10*(slot-8), unique to
the EN build and to the ring/beg chain) makes the write intercept scene-safe if gated on the
fallback value or the beg-page scene. No gfx-stage fix exists: the mu/hint canvases are correctly
painted in place (VRAM ink verified), blanking them would remove NONE/HINT everywhere, and the
window X is runtime OAM, so repointing upload bases cannot move the objects. Bug 2 unchanged.

2026-12-15 (coordinator inline probe, bug 2 - description stale vs post-172 art): on the current
build (post pass 172) the beg_page f13400 shot shows WARNING as a legible condensed white-on-black
word at ~(209,101)-(237,114), not the described overlapping stack at (208,72); the JP base draws
警告 as two stacked kanji. Correction (pass 175): the first decode of 0x4EF3A4 as a "solid white
band" was a misdecode - wrong tile-grid assumption; the span holds the word ink (210 bytes) and
VRAM 0x10800..0x10BFF == ROM 0x4EF3A4..0x4EF7A4 verbatim in all six sweep dumps (item 2). Pass
175 ran the re-identification this addendum asked for and closed bug 2 stale.

2026-12-16 (coordinator join re-judgement): the beginner-page WARNING label (gfx.match.begwarn,
32px vertical cell at (208,72)) renders as a legible two-line WARN/ING stack in the 8x zoom of
work/qa/shots/beginner_page_en.png - no overlap, no clipping, so bug 2 stays closed stale per the
2026-12-15 addendum; the mid-word wrap is kept as a cosmetic fit blemish (WARNING at the 5x7 set is
41px against a 32px cell) with no fix queued. The same join re-judged `multiplayer` pass on a
byte-identical shot: the grey stroke edging on the card name is the house card shadow, present in
the JP card art too (multiplayer_jp.png 8x) - the pinned FAIL garble was a misjudge, overturned.
The name_entry f6300 marquee window (line cut at the right edge) matches the JP base cutting the
same scrolling line at the same frame - animation-faithful, not a defect.

2026-11-21: review map live: text/script.tsv (3519 JP=>EN rows) — edit `en` column, rebuild; see docs/re/text.md §Script review. Generator tools/scriptmap.py; staleness gated by tests/test_scriptmap.py.

2026-12-17 (pass-192 probe, D1/D2/D3 erase-dialog settled collapse - ledger lines; detail in
docs/passes/pass-192-erase-dialog-probe.md): repro re-shot cold on scratch (sha1 d7679835...),
every shot vision-read. D1: f5200 typed clean vs f5400/f6100 settled - crushed `the` overlap,
half-height L2 crush, double-drawn `sure`. D2: f18230 (typing) already crushed - `+` tail garble,
`ma +` fragment + half-height L2 run, `re important:~`; f18400 settled same. D3: f9500/f10000 -
L1 clean, `Plea` + crush, double-drawn `to title`. Seam answer: drawer 0x08026700-0x08026970 /
blitter 0x08027324 FALSIFIED as the settled-collapse source - stepper (extended to the native
0x20000 mGBA image map heads 0x18000/0x1A000/0x1C000/0x1E000 via mgba._pylib ffi; core.memory.vram
is 0x18000-only and was map-blind) shows every settle-frame VRAM write comes from the four
low-ROM tile loops (0x08005140/0x08002E90/0x080037A0/0x08004280) plus a NEW fifth writer:
record writer 0x08072628 (8-byte layout records to EWRAM 0x02006000+8k, caller 0x080727BC,
chain 0x0800717F -> 0x080093DB -> 0x08005E1D -> 0x08072765; VRAM map flip at 0x1E000 via
hardware copy). Data layer (WRAM zero diff) and re-layout writer 0x08027E74-0x08027EF8 remain
falsified (pass 191). Verdicts: D1/D2/D3 OPEN - settled re-render geometry (atlas/glyph pitch
vs 8x16 map read; r3=0x40 vs r4/r5=0x20 at 0x37E8; 0x08072628 row/attr packing); next move =
parameter A/B + scratch cave experiments, no patches/ candidate yet. D3 trigger still unknown.

2026-12-17 (pass-194 landing, erase-zero fix - ledger lines; detail in
docs/passes/pass-194-wide-stride-family-pin.md): the warn banner on the name_warn route (f8400)
now renders on the EN build - vision-read pair shows "NO NAME HAS BEEN ENTERED" over the alnum
keypad, JP side the orange banner. Two cosmetic observations on that banner, OPEN, queued with
the narrow-rendering family: (1) colour - EN glyphs render yellow while the JP banner is
orange-red; the redraw palette picked a different entry than the JP banner index. (2) pitch -
EN half-width ASCII draws at the banner drawer's full-width advance, so letters sit with a
one-glyph gap between them while JP kana fill the cell; the banner drawer's stride is per-
surface work (name row and banner share no stride register). Text fits one line; no overflow.


2026-12-17 (pass-195 landing, warn-banner cosmetics - ledger lines; detail in
docs/passes/pass-195-banner-drawer-pitch-colour.md): (1) colour CLOSED FIXED - the EN redraw
collapsed banner ink to palette base-4 entry 9 (JP's highlight entry); JP body is entry 15.
Ink 9->15 over gfx_marquee chunks 8-12 (0x4FDEAC-0x4FE2AC) folded into gfx_marquee.tsv rows
5234348-5235372 + the painter's ruling (tools/gfx_marquee.py, pass 198); the separate
gfx_banner_colour.tsv stage was demoted to work/gfx/p195/ (build.py never wired it). Build sha1
e55efce1... = the scratch proof; name_warn f8400 vision-read orange-red monoline, legible,
keypad untouched. Remaining limitation: monochrome - JP's two-tone
ramp (body 15 + highlight 9) needs an outline pass, not queued. (2) pitch CLOSED FALSIFIED -
column scan: EN advance 6px, ink 5px, intra-letter gap 1px, word gap 7px; JP is a contiguous
139px kana run. The "full-width advance / one-glyph gap" premise is false; a full-width re-lay
overflows (24x11px = 264 > 240). Drawer kept as-is.

2026-12-18 (pass-217 surfaced, OPEN for fix): the EN GAMES page's replay button draws 譜再生 -
CJK art on the EN build, in scope as menu text left in Japanese. The word is absent from every
text/*.tsv (grep 譜再生 / 再生 / REPLAY, 2026-12-18) and the JP source word is 棋譜再生 (4 glyphs)
while the EN cell draws 3 - glyph-corrupted/truncated, cf. the pass-213 atlas-repack wrong-glyph
class. Proof surface gated by the repaired record_games row (pass 217):
work/gfx/p217/s_fix/Hikaru_no_Go__English__gba_f010400.png, 8x crop fix8_replay_end.png; JP pair
work/gfx/p217/s_fix_jp/ same frame. Fix = repaint slice: English label per glossary row 50
(棋譜 -> GAMES, candidates "KIFU"/"REPLAY"; the button replays the selected record, so REPLAY
is the action term) in the narrow half-width font, three-step repaint pipeline (render, pin-map
attribute, encode), 8x vision proof on scratch + JP pair. Owner: wave-2 slice (dispatched).
  CLOSED 2026-12-19 (pass 225 re-proof + coordinator join): the dispatch premise was stale -
  pass 218 (gfx_replay_label.tsv, commit 689a31b) already repaints the 384 B run at 0x4deb4c
  (VRAM 0x111C0, obj#22/23) as REPLAY in narrow 5x7 caps at pitch 6 (glossary-row-50 action
  term; 35 px fits the 48 px cell, KIFU fallback never needed). Fresh scratch reproved:
  record_games route f10200-f10600 dense, 8x vision EN vs JP pair clean (work/gfx/p224_replay/),
  seam re-verified byte-exact at 0x111C0, no cave span. Entry docs/passes/pass-225-*.md.
