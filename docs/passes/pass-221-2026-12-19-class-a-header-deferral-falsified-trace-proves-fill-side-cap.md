## Pass 221 (2026-12-19): class a header - deferral falsified, trace proves fill-side cap

Slice: class-A record header (open-bugs.md OPEN). Assignment lever: execution trace on
tools/routes/record_panel.txt to find the indirect caller of producer 0x08028424, then
the producer-body deferral hook at 0x080284a8 (gate entry == 0x02010894) with a
self-triggered re-run. Result: **deferral lever falsified on trace evidence; no landing.**
The trace itself is the durable artifact: tools/rowtrace.py (committed) plus its gate
tests/test_rowtrace.py.

### Trace measurement (tools/rowtrace.py, scratch.gba = tree build WITHOUT hook stage, rec8.sav named save)
- rt1/rt3 (step-from 7090, stop 7100): five PROD entries, all `lr=0807261D`, frame f7094,
  steps 58026/60019/62541/66803/71058, r0 = 0200DFF8 / 0200E007 / 0200E012 / ... / 0200E048.
  **Indirect caller = 0x0807261C** (thumb lr bit), scene code at 0x080726xx.
- Row-buffer snapshot AT producer entry (e00): `8140 x7, 00, ff...` - the buffer is NOT
  stale/short: compose already wrote the marker groups (81 40 pairs = blank-cell
  placeholders) separated by NUL before the producer runs. Order on the entry frame:
  clear (f7093, pc=08025048 memset/fill loop) -> marker compose (f7094, loop
  pc=08025336/08025340 lr=080252A3) -> producer staging (f7094, counts markers:
  e00 cap=7 lim=7, e01 5/5, e02 18/18 from rw_table) -> text fill (f7095).
- rt2 (BUF window 0x0200DFF8+0x68): f7095 hits include step=142550 pc=08060DEE
  lr=08025505 and step=142613 pc=08025516 lr=0802550D - the fill routine is LIVE.
  Fill tail disasm 0x080254E0-0x0802552E: per-row `strb 0` + `bl 0x8060d5c` (string
  length) + `bl 0x8060da0` (memcpy from source string r6) + `bl 0x08028b70` (setter
  window, x from [r7+0xC], r7 = row descriptor) + **0x08025520 = `movs r0,#1; pop; bx lr`
  = a live function return**.
- rt4 (watch 0x020085A4/AC/B4 = row [+4] pointers): written once at f7094 by
  pc=08008A80 lr=08004BBF (pointer table load, not string writes) - dead end for a
  string-scratch hook site.

### Falsification of the deferral premise
1. "Row buffer stale/short at entry for header rows" is FALSE on the current tree: at
   producer entry the buffer holds the composed marker groups, and cap/lim equal the
   marker count (e00 7/7, e01 5/5). Deferring staging past compose would see the same
   markers; a self-triggered re-run would recount the same budget. Nothing to defer.
2. The fill then writes the FULL concatenated string ("Name AAAA\0", "/Rank ..\0") into
   the row buffer (f7095 BUF hits), but the draw (tilemap pass) stops at the staged
   cap: e00 cap=7 renders "Name AA" (7 glyphs), e01 cap=5 renders "/Rank" and clips the
   rest at the right edge. Body rows' cap counts their complete static strings -> clean.
   Defect class = **staged budget (marker count) < filled string length**, not stale
   measurement. Evidence crop of the defect on this scratch build:
   work/gfx/p221/base_hdr_8x.png (8x), base_3x.png (3x), shot f8400.
3. Consequence for pass-216 closures: the 0x080254xx-0x080255xx family is NOT dead -
   0x0802550D/0x08025516 execute at f7095 and 0x08025520 is a live return instruction;
   pass-216's "bytes behave as DATA / pcbreak zero hits" closure of site 0x25520 is
   contradicted by execution evidence (its probe window must have missed f7095). The
   family reopens for the fill-side fix class below; the deferral hook design does not.

### Next lever (designed, NOT landed - open risk blocks it)
Fill-side budget patch at the live site: hook 0x08025510 (`mov r0,r8`, 2 bytes; bl
overwrites it plus `strb r0,[r5]` at 0x08025512 - both replicated in the cave) with a
cave that, when the row descriptor r7 low byte is 0x94 or 0xB0 (header rows e00/e01),
writes the true string length (r0 = result of `bl 0x8060d5c` at 0x08025508) into
[r7+0x12] (cap) and [r7+0x16] (lim) before the draw reads them. Open risk that blocks
landing: the compose marker groups appear budget-coupled to cap (e00 7 markers = cap 7,
e01 5 = cap 5; e02 9 markers vs cap 18 is not uniform), so raising cap/lim at f7095 may
change what compose stages on panel RE-ENTRY (region offsets 0/0xF/0x1A in the row
buffer), i.e. a cross-row corruption risk that needs its own re-entry trace before any
hook stage registers. The assignment's deferral re-run machinery is unnecessary for this
class: the fill already runs once per row on the entry frame.

### Tree state
No hook stage registered; docs/passes/open-bugs.md, docs/status.md, docs/decisions.md
untouched (coordinator folds). work/gfx/p221/ holds the traces (rt1-rt4.log, rw_buf.log,
rw_table.log), scratch.gba and the defect crops. tools/rowtrace.py + tests/test_rowtrace.py
committed as the reusable trace harness (PROD/BUF/TBL windows pinned to the established
row-system geometry: producer 0x08028424, buffer 0x0200DFF8+0x68, table 0x02010838+0x130).