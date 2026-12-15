# Pass 173 (2026-12-15): big-OFF canvas restored by row drop; kept-jp on the 64x32 span

- **Cause**: `patches/gfx_begpage.tsv` row `("OFF", 0x4F1F8C, 0x400)` (TSV off 5185420) - the
  pass-67 (ruling 35) scale-1 cap row. The caps are intentional on the byte-identical twins
  (big ON 0x4F26EC/0x4EAFEC, small OFF copies 0x4EF7A4/0x4F2BEC/0x7F0F68) but the ruling also hit
  the unique 64x32 big-OFF span (sweep: exactly one hit in the ROM), leaving 48 ink bytes where
  JP holds 289 on the validated f13400 dumps.
- **Fix**: the row is dropped and the cell keeps JP pixels - JP art is already English serif
  lettering, so kept-jp is the correct EN art (pass 46's original status). text-index row 72
  `painted` -> `kept-jp`; md view regenerated. Committed 52708ad890.
- **Proof**: scratch replica `work/gfx/p173/scratch.gba` (sha1 == build.py output on the same
  tree, cross-validating the replica pipeline): VRAM 0x13200-0x13600 byte-identical to the JP
  slice, ink 289 == JP 289 (pre-fix EN 64); shot
  `work/qa/shots/begfix/scratch_gba_f013400.png`; preview
  `work/qa/shots/begfix/bigoff_kept_jp_preview.png`.
- **On-screen caveat, attributed**: the word is still invisible on the built ROM because runtime
  OAM slots 12-15 X hold the ring-page fallback 119/129/139/149, parking the 64x32 window at
  x=149 (off-screen). The hook that forces 59/27/2/0 is the sibling BegPageX slice, not in tree.
  With JP X the kept canvas draws the serif OFF at (0,58) - verified by drawing the JP ROM in the
  same env/route/frame.
- **Incident (contract trap)**: the scratch line in the dispatch contract (`build.py --scratch`)
  came from a stale AGENTS.md - build.py hardcodes OUT and parses no argv - so a verbatim run
  clobbered the canonical `build/` image at 20:31Z mid-wave. build/ is treated as provisional
  until the coordinator rebuilds at integration. Trap in docs/skill-gotchas.md; AGENTS.md line
  corrected; both in 55e14b68ff. Post-wave queue: land `--scratch PATH` + a clobber-catching test.
- **Tests**: tests/test_gfx_begpage.py 6 passed (incl. the new `test_big_off_canvas_is_kept_as_jp`:
  JP art stays a word and no `gfx_*.tsv` row may write the span); `tools/textindex.py --check` rc 0;
  full check.py green on the commit (the first attempt was hook-blocked by the stale md view -
  regenerate step is part of the kept-jp convention now).