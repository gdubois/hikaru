## Pass 223 (2026-12-19): class a header - ruling, three symptoms two upstream stores, fill-tail lever dead
Slice: coordinator continuation of the pass-222 entry's next lever - trace the per-frame
draw bound backwards through the producer staging stores 0x08028506-0x0802851E and rule
whether the blank name cell and the 7-cell clip are one store or several. Result:
**ruling landed on trace evidence; the fill-tail lever at 0x08025510 is falsified for
BOTH symptoms; no patch line at that site exists. Falsification entry, nothing landed.**

### Trace measurement (pass-222 committed rowtrace windows, work/gfx/p222/rt_first_en.log, EN "N" label + rec8 named save, entry frame f7094-7095)
BUF-writer parse (work/gfx/p223/parse_buf.py) of the entry frame, in step order:
1. clear: pc=08007458 lr=08025035 (memset-like) zeroes the row window 0x00-0x1F, then
   pc=08025048 lr=08025035 refills with ff.
2. compose: pc=08025336/08025340 lr=080252A3 writes the marker groups (81 40 pairs) -
   including window offsets 0x10/0x11 (the next row's group start), i.e. the compose loop
   bound and the group count come from the same staged per-row field the producer stages.
3. fill: pc=08060DEE lr=08025505 writes window offset 0x00: 81->4e ('N') and
   pc=08025516 lr=0802550D writes offset 0x01: 40->00 - the fill memcpy copies a
   ONE-BYTE string "N" + NUL over the markers. The name was never in the string the fill
   copies. Second fill (lr=08025505 at offsets 0x10/0x11: 52 'R', 61 'a') copies "/Rank"
   for the next row and is unclipped (5 cells == its staged count).
So at fill time the region string for the header row is the label alone: the append
(label+name concat) happens upstream of the producer/fill, in the scene caller chain
(indirect caller 0x0807261C per pass-221), and it fails on the "N" stopgap label
length-independently (pass-222 rec7 control: 7-char name also blank).

### Ruling
- (a) Blank name cell = the scene-side append site (0x0807261C caller chain). The
  producer and the fill tail are faithful copies of what compose left; no store between
  producer entry and 0x08025510 touches the string content.
- (b) 7-cell clip = the staged per-row cell-count bound shared by the compose marker loop
  ([r7+0x11]-1 at 0x080254A8/0x080254CE) and the draw: with the "Name " label (pass-222
  experiment) the composed string carries 13 bytes but only 7 cells stage/draw. The
  producer staging stores 0x08028506-0x0802851E write entry hw +0x0C/+0x0E/+0x10/+0x12/
  +0x14/+0x16 from r5/r6/r7/r8 computed at 0x0802849C-0x080284C2 off the 0x08028a64
  measure call - that is the provenance of the bound, but pass-222's raise experiments
  falsified the entry +0x12/+0x16 halfwords as the cap (their low byte is the row flag,
  bit0 read at 0x080250D0; raising blanks the row), so the bound field itself is still
  unnamed.
- Three symptoms (blank cell with "N", clipped "Name AA" with the undo label, JP 4-of-8
  name clip), TWO stores, both upstream of 0x08025510: the scene append site and the
  staged cell-count bound. The fill-tail lever cannot fix either: it runs after both.

### Next levers (in order, with addresses)
1. Scene append site: trace the caller chain at 0x0807261C on the entry frame (rowtrace
   PROD/FILL windows + a new scene window) to find the concat/length check that rejects
   the "N" label; the decision-50 undo ("Name " label) is proven to route around it but
   ships with the clip fix, not alone.
2. Cell-count bound: trace the 0x08028a64 measure-call inputs at producer 0x0802849C-
   0x080284C2 (what feeds r5/r6/r7/r8) to name the field that holds 7 for the header row
   before any raise attempt; regions are packed (string extents 0-12 / 15-20 / 26-44 in
   the 0x68 window), so a count raise must move the row extents with it.

### Dead leads (do not re-probe)
Fill-tail cap raise at 0x08025510 for either symptom (this pass); entry hw +0x12/+0x16
as cap (pass-222); [r7+0xC] deref (pass-222); origin-less keystone BL gate (pass-222).

### Tree state
Docs-only commit: this entry plus its one status.md Pass-log line. Scratch artifacts
(parse_buf.py, trace logs) stay in work/ (gitignored). No build/, no qa_shots, no images
committed; no patch proof was possible because no patch line exists at the falsified site.