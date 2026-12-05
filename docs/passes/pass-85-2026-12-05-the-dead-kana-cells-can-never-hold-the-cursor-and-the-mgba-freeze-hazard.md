## Pass 85 (2026-12-05): the dead kana cells can never hold the cursor, and the mGBA freeze hazard

### Scope

User ask (2026-12-05): on the name-entry screen the three dead kana buttons (row 5, cols 7/9/11 -
the 平仮名/片仮名/特殊 faces blanked by passes 71/76) must be **impossible to select**, not merely
blanked; and the session's multiplayer-route stickiness had to be root-caused. (The OK label's
centreing was already shipped by pass 75 - bbox (5,1)-(26,14) in the 32x16 cell, pinned by
`tests/test_gfx_platedrop.py::test_confirm_cell_reads_ok`; re-verified on the shot this pass.)

### What shipped

- `patches/nameentry_keys.tsv` - 4 in-place THUMB bytes, no hook, offsets/old bytes verified
  against the base JP ROM:
  - RIGHT handler (`0x1AAD4` `bls`->`blt`, `0x1AAE0` `adds r0,r2,#2`->`movs r0,#13`): at col 6 on
    row 5 the cursor falls into the button region and jumps straight to OK (col 13).
  - Common snap (`0x1ABC0`/`0x1ABCA`): in the button region any dead col (7-12) ejects back to
    col 6; col 13 (OK) preserved; row hard-clamped to 5 (DOWN reaches row 6 on the special-char
    row and an unclamped row stuck off-grid - freeplay_side repro).
- `tools/routes/namekey_eject.txt` - new route: walks the keypad to OK and presses LEFT, the
  eject path's trigger.
- Ruling 38 in `docs/decisions.md`; findings in `docs/re/name-entry.md` (new subsections:
  freeze hazard, eject proof); `docs/text-index.tsv` row `nameentry.keys` already described the
  shipped design (unchanged, `--check` green).

### The freeze hazard (the reason the shape is what it is)

An earlier rewrite of the snap padded the dead row block with `0x00bf` nops and a `beq #0`
sentinel. On that build mGBA froze mid-game on the name-entry path: the frame counter stops
ticking and the watchpoint on the name buffer storms at `0x1abce` (the nop region). A bisect over
the name-entry commits exonerated the RIGHT-handler patch; the snap shape was the trigger. The
shipped form uses real branch offsets only (one backward `bls`, like the gate at `0x1AAD8` which
already proves real-offset backward branches execute, plus one `b`), no nops, no `#0` branches;
every encoding capstone-verified against the patched ROM.

### Proofs (cold runs on the build)

- **Eject probe** (`ramwp.py --route namekey_eject.txt --addr 0x0200B14C --type change` +
  per-frame dumps of `0x0200B144`): f6510-6518 col=13; f6520 col=6 (handler writes 12, gate+snap
  eject to 6 in the same frame); f6526-6560 col 6->5->4 at the auto-repeat cadence. Dead cols
  7-12 never rested on; death counter keeps ticking (no freeze); 2094 watchpoint hits, all
  legitimate pcs.
- **Death probe** (`multiplayer.txt` to f6600): counter ticks f6296-f6520, state=5 at the name
  confirm, 1985 hits with the healthy pc distribution - no storm, no freeze.
- **freeplay_side to f14000**: cursor col=13 row=5 slot=2 mode=0 on base and build; the build
  types `AA`, the base ああ (ruling 36 holds).
- **Shot f5000** (`multiplayer.txt`): keypad shows the blanked dead cells and the centred `OK`.

### Gates

- `tools/check.py`: 232 passed, 1 skipped (baseline count).
- `tools/smoke.py`: green on the rebuilt ROM.
- Battery (`tools/qa_shots.py`, 19 screens, build `687c7401…`): SAME `boot` `archive` `title`
  `modes` `hub`; `name_entry` 11312 and `name_warn` 10790 px - **unchanged** from the pass-76
  run (code-only patch, zero pixel delta); kana counts match `tools/qa_kana.tsv`. The options /
  komi / hcap / match_setup deltas vs the pass-76 row are passes 80-84's art, not this pass.
