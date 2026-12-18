## Pass 208 (2026-12-18) - caret-gate probe closed; shipped object0 gate verified empirically

## Ask
Harden (or replace) the gate on the name-entry caret hook (pass 206, site `0x08005814`,
cave `0x0809FF00`): the shipped gate is object0-only (`r5 == 0x02005F98`). If object0 is
another scene's band object, the `(x+90)>>1` transform would shift that band and garble the
scene. Two questions: (1) does the shipped gate corrupt non-name-entry scenes, (2) is there
a data-backed gate that isolates name entry without RAM probes.

## Findings
1. **Record array located statically.** The builder's literal pool (words at
   `0x57a4/0x57ac/0x57b0`) gives `C = L1+L2 = 0x02005F98` (== SHADOW_OBJ0, sanity) and
   `D = L2+L3 = 0x02005B98`, the per-object record array, stride 8, read at `0x5802`
   (`ldrh r6,[pc,#4]` -> `ldrsh r0,[r6,#2]` = band offset). Record0 per scene, read from
   the existing scene dumps (`ne58/er61/op50`):
   - ne (name entry): b0=32, b1=16, bandoff=192, b4=0; bandoffs obj0-3 = 192/160/128/96
   - er (erase dialog): b0=16, bandoff=12, b4=8
   - op (options): b0=32, bandoff=8, b4=4
   A 3-byte compound gate (`u8[D]==32 & i16[D+2]==192 & u8[D+4]==0`) would isolate name
   entry among the sampled scenes. **Not shipped**: see 2.
2. **Shipped object0 gate is empirically clean.** Shots on the shipped build
   (`work/qa/gate/`, route reps): name entry f5400 caret on-glyph, options f5000 plate
   untouched, erase f6100 rows untouched - all vision-read clean. object0's builder path
   does not garble er/op in practice, so the record gate would add cave bytes for no
   measured gain. Decision: keep the shipped gate; record the record-gate data as the
   fallback if a future scene ever mis-renders through object0.
3. **Debug-cave probe kept, output relocated.** `tools/build_caret_hook.py --debug` emits
   a scratch-only 48-byte cave (same gate + transform, object0 path parks r6/r1/bandoff/r5
   at `0x02001000` first; the r5 store is the slot's self-check). It is NOT wired:
   `patches/` holds registered stages only - the unregistered TSV failed
   test_gfx_stagescan / test_stage_shape / test_textindex (4 failures) until the emit
   path moved to `work/qa/caret_u5_debug.tsv`.
   Probe lesson (dead end, do not repeat): parking the debug stores in WRAM near the
   object shadow hung the scratch build at f800-f900 on the ne route - the store itself
   corrupted transient state. The static-literal + existing-dumps route (1) replaced it
   and needed no emulator run at all.
4. **Gate test.** `tests/test_caret_debug_cave.py` decodes the EMITTED debug cave with
   capstone and pins the documented sequence (park stores, transform, shared-path
   entry), the `bne` target (must land on the shared path's `ldrsh r0,[r6,#2]`, i.e.
   the transform is object0-only), and the two literal slots. 3 green.

## Verification
- `python -X utf8 tools/check.py`: 624 passed / 16 skipped (was 4 failed / 617 passed
  with the stray TSV in `patches/`).
- Shipped stage bytes untouched: `git diff -- patches/` empty (debug TSV never shipped).
- Vision: the three gate shots read clean (caret pitch, options plate, erase rows).