## Pass 214 (2026-12-18): door-line and intro-name-join garble

- **Ticket**: open-bugs U7 (door-box L1 overlap garble "gāhe is ending." at repro_door f9500)
  and U8 (match-start intro L1 name/line join "iAkarright, I'll do my" at f17800).
- **Repro, pre-fix**: scratch of the shipping chain (sha1 b4caf937...), 8x crops
  work/gfx/p214/repro_door_L1_8x.png / repro_intro_L1_8x.png reproduce both ledger shapes.
  Variant isolation (work/gfx/p214/build_variant.py): nohook_door_L1_8x.png clean with the
  caret-hook stage removed; var187_door_L1_8x.png and var_gfx_p205_crush_hook_door_L1_8x.png
  garble with the hook present - the hook is the cause, on both surfaces.
- **Cause**: the U5 caret hook trampoline (0x08005814 -> cave 0x0809FF00) transformed EVERY
  object0 band store, halving X. Door box and match intro object0 ride the same store with
  band-segment X = 8 + 32*k; halving lands them on the previous segment's tail and the writer
  double-prints the first cells of L1 (U7 overlap, U8 name/line join). The en rows are NOT the
  cause: script.tsv 0x282550 and 0x3148ad still carry the control ↓ / token Ⅲ...Ⅰ placement
  pass-187 proved on screen (tests/test_u7_u8_dialog_break_pins.py pins it) - the ledger's
  control-byte pin was a dead lead.
- **Fix (owner ruling, Main)**: BegTerrRuntime owns tools/build_caret_hook.py +
  patches/caret_u5_hook.tsv + tests/test_caret_gate_conjunctive.py; she landed the conjunctive
  gate (r5 == object0 shadow AND (newX & 15) == 10, the caret family 90+16*slot) with a
  Thumb-1-only cave. My slice verifies U7/U8 on her stage and owns the residual below.
- **Dead measurement**: the first working-tree regeneration of the cave emitted `ands r2,r1,#15`
  as a 32-bit Thumb-2 halfword - illegal on ARM7TDMI, black frame on every routed scene
  (scratch build sha1 93c78e86...). Superseded by her lsls/lsrs #28 Thumb-1 cave; the shipped
  TSV (regenerated 20:29, builder mtime <= TSV mtime, her ping) is 16-bit clean.
- **Proof, post-fix**: scratch work/gfx/p214/scratch.gba sha1 61d4d0cc003c17340e1dd82aa2717c1cf895e047
  built from patches/caret_u5_hook.tsv sha1 6931e2d94f9709c5e244de5f4f87965716dc6cba (mtime
  2026-12-18 20:29:51, builder mtime 20:27:21 <= TSV mtime, her landing ping) - matches her beg
  read 61d4d0cc. BegTerrRuntime's pending gate commit (pass 215) must land in the same push;
  her TSV sha1 equals the proved one, so no repro re-run was needed.
  - Door f9500 (repro_door): fix_door_L1_8x.png reads "The game is ending." clean; full box
    shots_fix_door/scratch_gba_f009500.png - L2/L3 unchanged.
  - Intro f17800 (match_start; tools/routes/match_intro.txt does not exist - dead route name,
    the surface is match_start.txt): fix_intro_L1_8x.png reads cyan "Akari" + white
    '"Alright, I'll do my' with a clean boundary, no stray leading glyph; L2 "best!"
    (shots_fix_intro/scratch_gba_f017800.png).
  - U5 regression: caret tracks the 8 px pitch, fix_caret_5220_8x.png / fix_caret_5400_8x.png
    caret snug at the trailing glyph.
  - JP base untouched (pair read): rom/Hikaru no Go (Japan).gba vs jp_pair.gba (JP base + the
    hook TSV rows applied with decimal-offset asserts) - full-frame md5 IDENTICAL at
    match_start f17800 (64e07e33..., JP intro band present, jp_pair_gba_f017800_8x.png) and
    repro_door f9500 (7faf1d11...; JP never opens the box, pass-205 dead pair, recorded).
- **Residual**: none - both garbles die with the conjunctive gate; no writer/name-token change
  needed.
- **Tests**: tests/test_u7_u8_dialog_break_pins.py (2 passed under WSL) pins the two en rows'
  control ↓ at word edges and the token/space boundary, catching a retranslation that moves a
  control or loses the name/line space (the U7/U8 text-side shape). The conjunctive-gate
  contract test is BegTerrRuntime's commit gate, not this slice's.