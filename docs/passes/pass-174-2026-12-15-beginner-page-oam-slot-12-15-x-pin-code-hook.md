## Pass 174 (2026-12-15): beginner-page OAM slot 12-15 X pin - code hook

- **Cause**: the pass-168s C3 "pitch-10" cave (OAM-write path hooked at 0x08005E18 -> cave
  0x08072628) applies the ring's stride-10 X layout (79+10*k) to the staging table without a
  scene gate, so the beginner page inherits the fallback 119/129/139/149 in OAM slots 12-15
  instead of JP's static 59/27/2/0. The canvases are painted correctly in VRAM - the defect is
  placement, so a code hook is the fix, not a gfx repaint.
- **Gate**: scene word 0x02007D5E == 4 on beg, != 4 on ring/transition; the fingerprint
  X == 79+10*k with k = (slot-8) in [4,7] scopes the rewrite so the ring page never fires.
- **Stage**: `patches/beg_oam_hook.tsv` (2 rows). Row 1 retargets the `bl cave` at 0x08005E18
  (old bytes 6cf006fc, installed by nameentry_cap7_hook.tsv) to a free-space trampoline at
  0x08072674; row 2 fills the trampoline: call the cave unchanged, then gated on the scene word
  + fingerprint, rewrite slots 12-15 X to the JP halfwords 0x403b/0x801b/0xc002/0xc000
  (positions 59/27/2/0), keeping Y and attr. ORDER: must run after nameentry_cap7_hook.tsv -
  wired as the last GFX_STAGES entry.
- **Proof**: scratch parse - hooked beg f13400 slots 12-15 X = 59/27/2/0 byte-identical to JP;
  on-screen - beginner_page_pair.png (JP|EN f13400) vision-read: big-OFF at the JP position,
  stray fragment gone, hint canvas back at the left edge, WARNING legible, NORMAL/TERRITORY
  clean; ring regression - match_ring route f9000 build shot == JP shot byte-identical
  (md5 b59138449085fb8fb6e961f18442a508), the scene gate never fires there.
- **Gates on the integrated build** (sha1 fc8eadb7bf9f38e274fa7ca2f12c6ba0d91e0cf3):
  tests/test_gfx_beg_oam_hook.py 3 passed; full check green at commit; battery 21 rows with
  kana counts matching tools/qa_kana.tsv (the z_*/cmp_* diagnostic crops had to leave
  work/qa/shots first - they are not pinned shots and tripped the kana gate); smoke green
  (WSL, the Mesen.exe symlink is an ELF AppRun).
- **Changed**: build.py (stage wiring), patches/beg_oam_hook.tsv (new),
  tests/test_gfx_beg_oam_hook.py (new), open-bugs items 1+3 closed; builder script
  work/gfx/p174/build_beg_oam_hook.py gitignored. Closes open-bugs 1+3; bug 2 closed stale
  in pass 175.
