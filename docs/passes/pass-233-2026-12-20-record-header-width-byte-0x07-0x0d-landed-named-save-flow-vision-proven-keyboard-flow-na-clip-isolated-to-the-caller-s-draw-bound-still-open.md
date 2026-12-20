## Pass 233 (2026-12-20): record-header width byte 0x07->0x0d landed (named-save flow, vision-proven); keyboard-flow "Na" clip isolated to the caller's draw bound, still open

### Landed

`patches/record_hdr.tsv` (registered in `tools/stages.py`, frozen tuple in
`tests/test_stages.py`): one byte, ROM offset 2945488 (0x2CF1D0), 0x07 -> 0x0d.
The row-0 descriptor word is 0x83000007; its low byte sets the compose cap
`2*byte+1` at 0x080251A6-0x080251B0 / 0x080252A2-0x080252AC, so 0x07 caps the
header at 15 pairs and clips "Name AAAAAAAA /Rank"; 0x0d raises the cap to 27.

Vision proof (hard gate, cold routes on the built ROM, 6320851f...):
- `record_panel` (named save, rec8.sav): header reads "Name AAAAAAAA /Rank"
  in full; Total "1W 0L 0D", Tsum. 0, Comp. 3% clean.
- Battery re-run on the same build: crt_record f9500 and record_details
  f10400 still read "Na /Rank" (keyboard flow, below). The stage does not
  touch the keyboard flow; it is not a regression.

Gates after the last edit: `tools/check.py` 650 passed, 16 skipped;
`tools/smoke.py` ok; `tools/qa_shots.py` ran on build sha1 6320851f...
(record_hdr stage previously lived as `patches/record_hdr_hook.tsv`; renamed
because it is a data byte, not a code hook - the cave gate and text-index
gates now cover it as such. `tests/test_record_hdr.py` pins the single row
and the base-ROM byte; the pass-209 cave-hook test contract is deleted with
the cave implementation.)

### Keyboard-flow defect (crt_record / record_details, still open)

Cold route `crt_record.txt` types "AA" and shows "Na /Rank". Traces this
pass (tools/rowtrace.py, EN build, read-only):

- The compose BUF (0x0200DFF8) is correct at fill time: "Name\x00AA\x00..."
  (BUF dump at pc 0x08025516). The fill is not the drop site.
- The draw loop (0x08025420) renders only 2 glyphs of the D0 segment in
  the keyboard flow, the full segment in the named-save flow.
- Struct fields are IDENTICAL between flows at compose: 0x0200DE24 = 0x94,
  0x0200DE28 = 0x00, 0x0200DE2C walks E0->E4->E8->EC, descriptor walk
  D0->D4->D8->DC at pc 0x08025452. The byte+0x0d cap, byte+1 (0x1B) and
  byte+2 (0x00) changes were each falsified by vision.
- Therefore the differing bound is passed in by the caller: the draw-loop
  end pointer at [sp,#0x28] (r0 at compose entry 0x080250E0). 0x080250E0
  has NO direct BL callers (indirect dispatch, as pass-232 found for the
  producer). rowtrace has no register dump, so the r0 value per flow is
  still unmeasured.

Next lever, when resumed: add a register dump at pc 0x080250E0 to
rowtrace (or watch the caller's store of r0) and compare the keyboard vs
named-save flows; the bound source is then one store away. Do not re-run
the falsified levers: fill tail, entry hw +0x12/+0x16, append drop,
byte+1/byte+2, deferral, D0/D4/D8 descriptor byte.

### Tree state

One commit: stage + registry + frozen tuple + text-index row + md view +
test rewrite + this entry + status/open-bugs updates. build/ regenerated
(sha1 6320851f...). No hook, no cave.
