## Pass 224 (2026-12-19): class a header - lever 1, append drop falsified between compose and fill, scene-side resume logged
Slice: coordinator continuation (pass 224 window), levers IN ORDER per the pass-223 entry.
Coordinator handoff note mid-run: finish the CURRENT step only, commit what the ruling
supports, record the resume state in this entry, then STOP - lever 2 not started.
Result: **lever 1 ruled on trace evidence: no store between compose and the fill's
offset-0x00 write drops the name bytes - the name never reaches the compose stage on this
route; the drop site is upstream (scene compose), identity not yet named. RESUME STATE
RECORDED BELOW. Falsification-flavored partial entry, nothing landed.**

### Lever 1 measurement (tools/rowtrace.py --watch, EN build ROM read-only, rec8_run.sav, route record_panel, step 7080-7100; log work/gfx/p224/rt_watch.log)
Watched 0x0200DFF8-FFB (row-0 region head) and 0x0200DE18-1B (row descriptor[0] glyph-table pointer).
- 0x0200DE18[0] is staged 0x082CF1D0 at f7093 by pc=0x0802509C lr=0x08025099, then walks
  D0 -> D4 -> D8 -> DC by three stores at pc=0x08025452 at f7094 (lr=0x080252A3 compose
  loop, lr=0x08004BBF, lr=0x08028BA3). The walk SELECTS a table entry; it does not write
  glyphs.
- Between the compose marker writes (pc=08025336/08025340, step ~340840-340859) and the
  fill's offset-0x00 write (pc=08060DEE lr=0x08025505, step 360446), the ONLY writes to
  the watched region are that pointer walk and the fill itself. No store writes name
  glyphs anywhere in the window: there is nothing to drop - the name bytes were never
  staged between compose and fill.
- The producer call on this route runs through the nameentry_cap7_hook trampoline cave at
  0x080725FC (build ROM disasm 0x725FC-0x7261E): its cap-7 force condition
  ([r0]==[r0+4]==sentinel && [r0+8]==0 -> str sentinel to +8/+0xC, 0 to +0x10) is FALSE
  for record rows (descriptor[0]=pointer, [4]=0), so the cave is a pass-through
  (bl 0x08028424 then tail out). The cave is NOT the drop store either.
- Ruling: the append drop lives UPSTREAM of producer entry - at scene compose time, before
  the label-only source buffer exists (pass-223 already showed the fill copies a one-byte
  label string; the rec7 control showed length-independence). The exact scene store that
  composes label-only is NOT yet named: the fill's source pointer is computed inside the
  fill body from descriptor fields, and the source buffer was not in the watched window.

### Resume state for the next session (exact)
- Logs/artifacts left in work/gfx/p224/: rt_watch.log (this pass's WATCH trace). Prior
  pass artifacts in work/gfx/p222/ (rt_first_en.log, rt_reopen_en.log, rec8_run.sav,
  rec8_fresh.sav, exp_name.gba, exp_label.gba, proof_min.gba). work/gfx/p223/parse_buf.py
  (BUF-writer parser for rt logs).
- Next window (lever 1 continuation, NOT started): name the scene compose store. Steps:
  1. disasm the fill body 0x080254E0-0x08025520 in the EN build ROM to get the source
     pointer computation (r6 at memcpy 0x08060DA0); 2. rowtrace with --watch on that
     source buffer's bytes from step ~310000 (pre-compose) to catch the writer that
     stages label-only; 3. the two caller lr's already caught at the pointer walk
     (0x08004BBF, 0x08028BA3) and the f7093 stager pc=0x0802509C are the candidate
     chains to walk.
- Lever 2 (NOT started): trace the 0x08028a64 measure-call inputs at producer
  0x0802849C-0x080284C2 to name the count field behind [r7+0x11]-1 at 0x080254A8/
  0x080254CE, with the packed-extent coupling (string extents 0-12/15-20/26-44 in the
  0x68 window) in view - a count raise must move the extents with it or it is not a line.
  Pass-222/223 dead facts that constrain it: entry hw +0x12/+0x16 low byte = row flag
  (bit0 read at 0x080250D0); raising it blanks the row.
- House rules unchanged: scratch proof only (work/gfx/pNNN/scratch.gba), never build/ or
  qa_shots; stage-TSV change -> ping agent://Main "commit point" first; every landable
  line closes on 8x emulator re-read of crt_record + record_details plus the named-save
  case (work/accel/rec8_panel.ss0 valid against the current build ROM - docs-only commits
  since its capture); falsification entries welcome; if both levers falsify, class-A
  investigation chain closes and Main routes the residual clip as a known limit.

### Tree state
Docs-only commit: this entry plus its one status.md Pass-log line. No hook stage, no
caves.tsv row, no gate test (nothing landed). No build/ writes, no qa_shots, no images
committed; the EN build ROM was read-only trace input this pass.