## Pass 222 (2026-12-19): class a header fill-cap lever - reopen stable, cap field falsified, not landed
Slice: class-A record header (open-bugs OPEN), fill-side cap lever at 0x08025510 per the
pass-221 trace. Assignment order: reopen trace first, then land or falsify. Result:
**reopen risk falsified as far as measurable; the raise target is falsified by three
crash/blank measurements; nothing landed - docs-only pass.**

### Reopen trace (tools/rowtrace.py, work/gfx/p222/rt_first_en.log vs rt_reopen_en.log)
Compose marker-group loop (pc=08025336/08025340, lr=080252A3) hits 94 in the first-entry
window and 94 in the reopen window: the marker-group count is re-staged per open, not
cumulative, and the region offsets (0 / 7 / 18 in the 0x0200DFF8 row buffer) do not shift
on reopen. The pass-221 open risk ("raising cap may shift row-buffer region offsets on
panel reopen") is falsified as far as measurable: whatever bounds the compose count is
restored identically on a second open.

### Label experiment splits class A into two defects (work/gfx/p222/exp_name.gba)
Byte patch at 0x68418: stopgap label "N\0" -> "Name \0\0\0" (the decision-50 undo, data
only). Scratch run on record_panel + rec8.sav: the name APPENDS - the header renders
"Name AA" on ONE line, clipped at 7 cells (no mid-word wrap; decision-51's wrap fear does
not reproduce in this configuration). Controls: rec7.sav (7-char name) still renders the
blank cell with the "N" label, so the append failure is not length-caused; the named-save
evidence (coordinator, work/accel/r1x/f007500_2x.png) shows the blank cell on the shipped
ROM too. So class A = append failure (blank name cell, "N" label) PLUS a 7-cell draw clip
that bites once the append works. The fill-side cap lever only addresses the second half.

### Cave attempts at the raise (all dead; measurements kept in work/gfx/p222/)
- Attempt A - raise [desc+0x12]/[desc+0x16] with desc = [r7+0xC] at the fill tail:
  black screen from the panel-entry frame. Post-mortem: [r7+0xC] is not a pointer (the
  region bytes live there); the deref faults. Dead.
- Gate encoding lesson (isolated with a replay-only minimal cave, proof_min.gba: also
  black): a keystone `bl #abs` encoded WITHOUT the site origin puts the offset from pc=0
  and jumps to garbage - both black screens were the gate, not the cave body. Fixed with
  `addr=<site VA>`; the fixed gate (44f0 28f9) renders.
- Attempt B - raise row-table entry-0 halfwords +0x12/+0x16 at 0x02010898 when
  strlen(region string) > 8: with the fixed gate the panel renders but the name cell
  BLANKS. The low byte of entry +0x12 is the row FLAG (bit0 read at 0x080250D0; the clear
  fn 0x0802534-0x08025574 zeroes +0x10/+0x11 when the flag is set) - raising it flips the
  flag and blanks the row. Negative measurement: entry +0x12/+0x16 are NOT the draw cap,
  and pass-221's "cap/lim 7/7" reading of those halfwords was a flag-field misread.
- Field survey: across 0x08025000-0x08026400 the only +0x12 read is the byte flag above.
  The remaining cap candidate is the region-struct count byte +0x11 ([r7+0x11] drives the
  compose marker loop at 0x080254A8/0x080254CE and the fill's marker group): raising it
  moves the marker groups into the next packed region (offsets 0/7/18) - exactly the
  coupling open-bugs warns about - so it is not raisable blind either.

### Verdict and next lever
Not landed: no hook stage, no caves.tsv row, no new gate test (nothing shipped; the cave
builder and TSV were moved to work/gfx/p222/). Next lever, in order:
1. Per-frame draw bound: extend rowtrace (this pass's FILL/CMP windows, committed below,
   pin 0x08025496 / 0x08025336-08025340) with a draw window and trace WHICH field
   bounds the glyph count each frame; the producer's staging stores at 0x08028506-0x0802851E
   (entry hw +0x0C/+0x0E/+0x10/+0x12/+0x14/+0x16 from r5/r6/r7/r8) are the provenance to
   trace backwards.
2. Data-side prerequisite: the decision-50 undo ("Name " label) is proven by experiment
   above but insufficient alone (clip persists at cap 7); it ships with the cap fix, not
   before.

### Dead leads (do not re-probe)
desc deref [r7+0xC]; entry hw +0x12/+0x16 as cap; origin-less keystone BL gate (fixed,
lesson recorded); exp_label.gba probes (no shots retained; superseded by the rec7 control);
region +0x11 count as a blind raise target (compose-coupled).

### Tree state
Commit carries: this entry, its one status.md Pass-log line, and the pass-222 rowtrace
extension (FILL_PC/FILL_LR/CMP_A/CMP_B windows in tools/rowtrace.py + the matching gate
expectations in tests/test_rowtrace.py, gate green). tools/mgba_run.py,
tests/test_mgba_state.py, tools/vision_clip.py, tests/test_vision_clip.py and the
state-warp entry in the tree are the coordinator's in-flight work, untouched here.
No build/, no qa_shots, no images committed.