## Pass 232 (2026-12-20): class A header — restore lever and descriptor lever falsified by vision; producer reach is indirect; class A stays open known limit

Coordinator continuation. Two candidate fixes from the previous session's working tree
were put to the vision gate and both failed. Nothing landed; the tree is HEAD-clean
except the submodule.

### Restore lever (DFF8 tail 0x81 fill, nameentry_reorder_hook.tsv)

- Terminator-eating variant (restore 0x81 at DFF8[name_len..8]): crt_record route
  renders pure black (0 nonzero px at f9600, name_entry f4000 still fine).
  Root cause: DFF8[name_len] = 0x00 is the terminator the next slot's compose scan
  needs; removing it makes the scan run away and corrupt the row table.
- Terminator-preserving variant (restore only name_len+1..8, keep DFF8[name_len]=0):
  renders (38346 nonzero px), header byte-identical to baseline ("Na" / "/Rank").
  The measure 0x08028a64 stops at NUL, so tail bytes past the terminator are never
  counted — the restore is inert. Both forms falsified; TSV reverted to HEAD.

### Descriptor lever (record_hdr_hook.tsv, w 7 -> 13 at 0x082CF1D0)

- The committed build ROM already carried 0x0d. Vision read of its crt_record shot
  (8x, f9500) shows the same "Na" / "/Rank" as the descriptor-less baseline: the
  staged-pair count is not the binding cap — the producer measures the string the
  scene hands it, and that string lacks the name. The "proven on scratch + LLM
  vision" claim in the builder docstring does not reproduce. Stage, builder,
  tests, caves row all reverted.

### Reachability (static, base ROM)

- No direct `bl` to producer 0x08028424 anywhere in the base ROM, and no stored
  pointer to 0x08028424/0x08028425. The producer is reached indirectly (register
  dispatch through the field handler 0x080250E0). 0x0807261C is NOT scene code:
  it is an EN-build cave that `bl`s the producer after a struct check. The real
  scene-side composition site remains unnamed; the drop is upstream of compose
  (pass-224).

### Disposition

Class A (crt_record + record_details header) stays OPEN as a documented known
limit. Gate impact unchanged: 23/25 pass. Next real step, if pursued, is a tight
rowtrace PROD window on the crt_record route (first producer entry after the A
press, step-from ~7840) to capture the exact string the scene hands the producer,
then disassemble the code that built it. No further lever work on the fill tail,
entry hw, append drop, descriptor byte, or DFF8 restore.

### Tree state

Docs-only: this entry + status.md + open-bugs.md. Build rebuilt from the clean
tree (sha1 9a2a9422...); check.py green (647 passed, 1 pre-existing audit
failure cleared by the rebuild).
