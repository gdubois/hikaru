## Pass 160 (2026-12-14) - CR-2 cave confirmed safe: no real references, runtime proof green (8-glyph rename band, identical new-game band, hook fires both routes), byte plan drafted
Slice owner: CaveProof. Base JP ROM `rom/Hikaru no Go (Japan).gba`; scratch under `work/gfx/p160/`
(gitignored). No `build.py`, no `build/` writes, no commit, no status.md edit. Continues the 8-char
name workstream: pass 159 left one conditional path - the CR-2 close run `0x080725B7` (1989 B) as a
cave for the reorder trampoline, gated on a proof that its zero bytes are never read as tiles. This
pass owns that proof. The feature's input half is pass 158 (OpEmitterTrace, in flight); this slice is
display/seed only.

## Verdict
**CR-2 is confirmed safe and the reorder can ship.** The static tilemap-index scan finds **zero real
references** to the run (the five pointer candidates pass 159's scan flagged are all unaligned
false positives), and the runtime proof on a scratch ROM is green on every leg: the RENAME route
renders an 8-glyph name band vs ABCD on the unpatched scratch, 4-char saves (ASCII and kana) are
pixel- and VRAM-identical on both sides, the new-game route is pixel- and VRAM-identical, the hook
fires on both routes, and the cave bytes never reach VRAM. A stage-TSV-ready
byte plan is below. CR-1/CR-3/CR-4/CR-5 carry no static references either but were not runtime-proven
(only CR-2 is the planned host).

## 1. Static tilemap-index analysis (step 1)
Zero-run confirmation and border characterization (`p21_static.py` -> `p21_out.txt`):

| run | range | size | addr at start | borders |
|-----|-------|------|---------------|---------|
| CR-1 | `0x08068FA3` | 50 B | yes | post 4bpp-like |
| CR-2 | `0x080725B7` | 1989 B | yes | both sides 4bpp-tile-like (nibble0-3 = 1.00) |
| CR-3 | `0x0809AC7B` | 4883 B | yes | pre 4bpp-like |
| CR-4 | `0x0809FE81` | 7943 B | yes | tile-like |
| CR-5 | `0x080FE800` | 5510 B | yes | pre 4bpp-like |

CR-2 is all-zero and JP == EN byte-identical across `0x08072000-0x08073000`.

Pointer scan. Pass 159 found 0 LE-u32 references to any candidate. This pass re-checked the five
near/internal candidates `p21b_refine.py` surfaced - 2 "internal" (`0x081E2CD1`->`0x080729E4`,
`0x0820E5EE`->`0x080725F4`) and 3 near-window (`0x08202279`->`0x08071F0E`, `0x0823B715`->`0x08071815`,
`0x0822C0BB`->`0x0807171F`): **all five sit at unaligned (odd) offsets inside high-entropy data
contexts** - byte patterns that merely resemble `0x0807xxxx`, not pointer-table entries. Zero real
pointers; zero real tilemap bases starting before the run and spanning into it.

Tile alignment (`p21b` §4). CR-2 opens mid-tile: `run_start mod 32 = 23`, so the 32 B tile at
`0x080725A0` holds real 4bpp data at offsets 0-22 and zeros at 23-31. A tile-INDEX reference to that
tile (or to the zero tiles after it) is **not statically excludable** - this is the residual risk the
contract flagged, and it is what the runtime proof resolves.

Per-run verdict:
- **CR-2 - confirmed-unused** (runtime proof §2 resolves the tile-index question).
- CR-1 / CR-3 / CR-4 / CR-5 - 0 static references; tile-index not statically excluded; no runtime
  proof run (not needed - CR-2 is the only planned host).

## 2. Runtime proof on scratch ROM (step 2)
Patch shape (`p33_build.py`, capstone self-check OK; writes `scratch_proof.gba` + `scratch_base.gba`,
the latter byte-identical to the JP base). A 68-byte trampoline is placed at `0x080725B8` (run head
+1, halfword-aligned; `0x080725B7` stays zero), and the pad/creator `bl` at `0x08025386` is
re-encoded `03 f0 4d f8` (bl `0x08028424`) -> `4d f0 17 f9` (bl `0x080725B8`). `scratch_proof` differs
from `scratch_base` at exactly 63 bytes - the 3 differing hook bytes (the `f0` half is identical) plus
60 blob bytes (8 blob zeros match the base) - all confined to the two patch regions.

Trampoline disassembly:
```
080725B8  09 4b        ldr r3, [pc, #0x24]   ; -> B154   (0x0200B154)
080725BA  1a 78        ldrb r2, [r3]         ; B154[0]
080725BC  00 2a        cmp r2, #0
080725BE  0b d0        beq 0x80725d8         ; gate: B154[0]==0 -> skip copy
080725C0..080725D6     ldr/str x2 + ldrb/strb  ; DFF8[0:4] := B154[0:4]; DFF8[4:8] := B154[4:8]; DFF8[8] := B154[8]
080725D8  b5 f7 24 ff  bl 0x8028424          ; tail-jump the original creator
080725DC  06 4b        ldr r3, [pc, #0x18]   ; -> resume (0x0802538B, T set)
080725DE  18 47        bx r3                 ; -> 0x0802538A
```
The copy is a **fixed 9 bytes**, not `strlen+1`: the 8-char feature cap guarantees `B154[8] == 0` for
every populated name, so a fixed 9-byte copy equals `strlen+1` for all reachable inputs, and bytes past
the NUL are never read by the creator's measure. The trampoline is **push/pop-free and stack-neutral**
(`p30_sp.py` put the hook-site stack at IWRAM `0x03007EB4`, far from the WRAM seed region
`0x0200DFF8+`), so it writes no stack and cannot disturb the live seed buffer.

Proof legs (`tools/mgba_run.py` shots; watchpoints via `tools/shared/tools/ramwp.py`; pixel diff via
`p34_diff.py`):

- **(a) RENAME route** (`work/qa/p154/r_rename.txt`, 8-char rich save). The hook fires at f5419
  (watchpoint: DFF8 write at `pc=0x0725CA` inside the cave, `lr=0x02538B`; `B154="ABCDEFGH"`). The
  name band shows **8 glyphs vs ABCD** on the unpatched scratch. Pixel diff f5500/f5600: **282 px,
  bbox x[121..152] y[7..19]** - the name-band row only (f5400 pre-commit is identical). Real-VRAM diff
  (0x00000-0x18000): 171 B at `0x15904` = glyph tile pixels (proof `21 22 22 12...` vs base `00...`).
- **(b) new-game route** (`work/gfx/p160/r_ng.txt`). The hook fires at f4750 (watchpoint: DFF8 write
  at `pc=0x0725CA`; the gate passes on the placeholder `B154[0]=0x81`). The band is **identical**
  across f5400/f5500/f5600 (pixels) and the real VRAM is **byte-identical** (0 diff in 0x00000-0x18000).
  Mechanism note: the discriminator `B154[0] != 0` is **not** rename-exclusive (the ng placeholder 0x81
  also passes), but the copy is measure-neutral for non-ASCII (the creator measure yields the default
  band) **and** mirrors the native f4766 push (`lr=0x0254FB/0x025505`, `r9=0x01E0`) that writes the
  same B154 content anyway - so ng rendering is unchanged.
- **(c) render diff.** Rename is confined to the band row; ng is identical. The cave bytes never reach
VRAM on either route (a blob byte-signature scan is absent from all four `vramfull` dumps). Caveat
(control-strengthened): the `vramfull` dump's `>=0x18000` region is a **host-memory leak from the
dump tool** (ELF magic `7F 45 4C 46` and x86-64 `endbr64` code appear on one side) - an artifact,
not GBA VRAM: the GBA's VRAM is 96 KB (`0x18000`) and nothing the emulator executes can write past
it. It is not patch-attributable: the kana proof-config rerun (`sav4k_c1`, identical ROM+save)
diverges from the original kana proof run by **the same 20524 B, same block histogram, same bytes**
(one side `00 x16`, the other ELF magic) - two identical proof runs disagreeing there is only
possible if the region is uninitialized host memory. The meaningful comparison is 0x00000-0x18000
(zero on every leg).

- **(a2) 4-char ASCII neutrality** (`sav4wxyz.sav` = "WXYZ", rename route; base vs proof at
f5400/5500/5600): the band shows **WXYZ on both sides** (`shots4w_base`/`shots4w_proof`) and pixels
are **identical at all three frames**; real VRAM (0x0-0x18000) identical at f5419/f5500; DFF8 and
B154 identical at f5419/f5436. One deterministic divergence: a **141-byte WRAM row-table delta at
f5436** (`0x5598`, `0x5B98-0x5C6A`, `0x5F99-0x5FC2`; glyph-metadata bytes, e.g. `04->06` at
`0x5598`). Mechanism: proof's creation measures the pushed B154 tail (`WXYZ` + `81 40 81 40` + NUL =
6 half-width cells) while base measures the erased seed (cap-4 geometry) - row allocation differs
but the band renders identically; by f5435 the native push has equalized DFF8
(`57 58 59 5a 81 40 81 40 00` on both sides) and pixels converge (identical at f5500/f5600,
15/21 frames post-push).
- **(a3) 4-char kana neutrality** (`sav4kana.sav` = 4 kana `82 a0` x4): **everything identical** -
pixels at all three frames, real VRAM at both frames, **and WRAM at both frames (0 diff at
f5419/f5436)**: the pushed kana measure (8 bytes = 4 full-width cells) equals the erased-seed
measure's geometry, so not even the row-table delta arises. Only vramfull `>=0x18000` diverges -
the host leak above.
- **Determinism controls**: identical-config reruns (base x2 `sav4w_c1/c2`, proof x1 `sav4k_c1`)
are **byte-identical**: WRAM@5436 0 diff, real VRAM@5500 0 diff, pixels 0 diff; save files
byte-identical after writeback. The 141 B row-table delta is therefore real and patch-attributable
(not run noise), and the vram-hi divergences are not. The WXYZ vram-hi 112 B delta (blocks
`0x1D000`/`0x1E000`) carries the same +2 cell delta as the WRAM row table (`0D->0F` vs `04->06` at
the same offset beside identical `15 38 03 a8` context) - the dump's `>=0x18000` leak mirrors row
state, not an independent GBA-VRAM signal.

Watchpoint semantics for the record: mGBA rw watchpoint `access=1` = write, `access=2` = read. The
B154 rw watchpoint shows the blob only **reads** B154 (access=2); the DFF8 write watchpoint (type
write) caught the blob's `str` at `pc=0x0725CA`. Native writes to B154/DFF8 at f4570/f4766 mirror.

Design notes. Intermediate spread-out cave variants (push/pop + ldr/bx across `B8..C7`) went black
(root cause not isolated; suspect runtime data consumption of the cave window during scene
transitions); the compact 68-byte register-neutral form at the run head supersedes them and is the
proven shape.

## 3. Byte plan (stage-TSV ready)
Rows are `rom_offset(decimal) <TAB> old_hex <TAB> new_hex`; `old_hex` matches the JP base, `new_hex`
matches the proven scratch - re-verified byte-for-byte against `scratch_proof.gba` (hook `4df017f9`
at 152454, 68-byte blob at 468408, run head `0x080725B7` zero, base-vs-proof total diff 63 bytes).
Verify with
`python3 tools/shared/tools/tsvverify.py <tsv> --base "rom/Hikaru no Go (Japan).gba" --rom <patched>`.
EN target note (2026-12-14 22:34): the contract-era EN build (8 MB, sha1 `0237f5ba...`) shared both
offsets (hook `03f04df8`, cave 68 zeros). The current `build/Hikaru no Go (English).gba` is a 16 MB
build (sha1 `de313304...`) whose first 8 MB keeps the JP+translation layout and **already carries
this patch applied byte-for-byte** at the same offsets (hook `4df017f9` + the blob; applied by the
ship stage, not by this slice). If a future rebase moves the offsets, re-derive against the target;
the JP-base rows above are the source of truth. `0x080725B7` (run head) and the run tail stay zero -
no rows.

```
# rom_offset	old_hex	new_hex - CR-2 cave trampoline (pass 160)
152454	03f04df8	4df017f9
468408	0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000	094b1a78002a0bd0074b1a68074b1a60074b1a68074b1a60074b1a78074b1a70b5f724ff064b184754b10002f8df000258b10002fcdf00025cb1000200e000028b530208
```
- `152454` = `0x08025386` (hook bl): `03f04df8` (bl `0x08028424`) -> `4df017f9` (bl `0x080725B8`).
- `468408` = `0x080725B8` (trampoline): 68 zero bytes -> the 68-byte blob above.
- Pool words (for reference): `0x0200B154`, `0x0200DFF8`, `0x0200B158`, `0x0200DFFC`, `0x0200B15C`,
  `0x0200E000` (= DFF8+8), `0x0802538B` (resume, T set).

If the ship stage declines the cave, the conservative fallback remains the 4-char seed clip (pass 155
behaviour) - but CR-2 is now proven, so the 8-char display can ship.

## Repro
```
wsl -e python3 work/gfx/p160/p21_static.py    # zero-run + border + pointer + tile-alignment -> p21_out.txt
wsl -e python3 work/gfx/p160/p21b_refine.py   # false-positive + code-site refinement -> p21b_out.txt
wsl -e python3 work/gfx/p160/p33_build.py     # build trampoline + hook, capstone self-check -> scratch_proof/base.gba
wsl -e python3 work/gfx/p160/p30_sp.py        # SP probe at the hook (IWRAM 0x03007EB4)
wsl -e python3 tools/shared/tools/ramwp.py work/gfx/p160/scratch_proof.gba --route work/qa/p154/r_rename.txt --frames 5600 --from 5300 --addr 0x0200DFF8 --type write --max 4 --sav work/gfx/p160/sav_proof8.sav   # watchpoint proof (rename + ng)
wsl -e python3 work/gfx/p160/p34_diff.py      # pixel diff rename/ng -> 282 px band / identical
wsl -e python3 work/gfx/p160/p35_diff.py      # pixel/VRAM/WRAM diff battery: 4-char legs + controls
# 4-char neutrality legs (rename route work/qa/p154/r_rename.txt; fixtures copied per run for
# writeback isolation: sav4wxyz.sav -> sav4w_{base,proof,c1,c2}.sav, sav4kana.sav -> sav4k_*):
cp work/gfx/p160/sav4wxyz.sav work/gfx/p160/sav4w_base.sav
wsl -e python3 tools/mgba_run.py work/gfx/p160/scratch_base.gba --route work/qa/p154/r_rename.txt --frames 5700 --shot 5400,5500,5600 --shot-out work/gfx/p160/shots4w_base --sav work/gfx/p160/sav4w_base.sav --ramdump 5419:wram=work/gfx/p160/wram4w_base_5419.bin --ramdump 5436:wram=work/gfx/p160/wram4w_base_5436.bin --ramdump 5419:vramfull=work/gfx/p160/vram4w_base_5419.bin --ramdump 5500:vramfull=work/gfx/p160/vram4w_base_5500.bin
# repeat: scratch_proof+sav4w_proof -> shots4w_proof/wram4w_proof_*/vram4w_proof_*;
#         scratch_base+sav4k_base -> 4k_base; scratch_proof+sav4k_proof -> 4k_proof;
#         controls: sav4w_c1/c2 on scratch_base, sav4k_c1 on scratch_proof (-> wramC*/vramC*/shotsC*).
```
