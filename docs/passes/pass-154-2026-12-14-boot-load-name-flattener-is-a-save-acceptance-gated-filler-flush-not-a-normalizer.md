## Pass 154 (2026-12-14) - Boot-load name flattener is a save-acceptance-gated filler flush, not a normalizer
Slice owner: NormalizerHunt. Base JP ROM `rom/Hikaru no Go (Japan).gba`; scratch/probes under
`work/gfx/p154/` (route `r_name.txt`; disasm probe `work/gfx/p154/disasm_helper.py`; saves reused
from prior passes: `work/gfx/p149/save8.sav`, `work/gfx/p150/save9b.sav`). No build, no commit, no
status.md edit. Continues blocker #3 (boot-load name normalization) from pass 149/152. This pass
**locates the writer** and **falsifies the byte-level-normalizer framing**: the "flattening" is a
filler-source flush gated by save-body acceptance, not an SJIS lead-byte conversion.

## Verdict
The writer that turns SRAM `0x0E0002A0` into `81 40`×4+NUL is the generic `memcpy`-class byte-copy
routine at **`0x08028DB8`** (the store is `strb r0,[r4]` at **`0x08028DDC`**; the watchpoint reports
pc `0x08028DE0`, the following `adds r4,#1`), called from **`lr=0x028EFD`** (bl site `0x08028EF8`).
It copies whatever its source buffer holds — it performs no lead-byte/SJIS validation. The
"normalization" is therefore two distinct, mutually exclusive contexts:
- **Accepted save** (`save8`, rich body): the loaded name is written back to SRAM at **f15–f20**
  (11 hits, ~2/frame) from the name struct (masked `r5=0x007D18` ≈ IWRAM `0x03007D18`), writing
  `0x41` over `0x41` — the injected `41 42 43 44 45 46 47 48 00` is **preserved**. SRAM reads
  `ABCDEGH` at f20 / f100 / f4567 / f4570. **No flattening, no f4568 hit.**
- **Unaccepted save** (`save9b`, zero/default body): **no** write-back at all; the single SRAM write
  of the whole boot is the **f4568** name-scene pad flush, which copies a **default-filler buffer**
  (masked `r5=0x007E20` ≈ IWRAM `0x03007E20`, `0x108` past the name struct) over the injected name,
  giving `old=0x41 new=0x81` at byte 0 and `81 40 81 40 81 40 81 40 00` by f4570.
The gate is **save-body acceptance** (rich/valid body vs zero/default), not a character-class check.

## Writer disassembly (verbatim, base.gba; `disasm_one`-safe, no data-trap)
```
08028DB8  push   {r4, r5, lr}
08028DBA  adds   r5, r0, #0        ; r5 = src
08028DBC  adds   r4, r1, #0        ; r4 = dst
08028DBE  adds   r3, r2, #0        ; r3 = n
08028DC0  ldr    r2, [pc, #0x2c]   ; r2 = 0x04000204  (pool @0x08028DF0)
08028DC2  ldrh   r0, [r2]          ; read  u16 @0x04000204
08028DC4  ldr    r1, [pc, #0x2c]   ; r1 = 0x0000FFFC  (pool @0x08028DF4)
08028DC6  ands   r0, r1            ; clear bits 0-1
08028DC8  movs   r1, #3
08028DCA  orrs   r0, r1            ; set bits 0-1
08028DCC  strh   r0, [r2]          ; write u16 @0x04000204  (RMW latch, every call)
08028DCE  subs   r3, #1
08028DD0  movs   r0, #1
08028DD2  rsbs   r0, r0, #0        ; r0 = -1
08028DD4  cmp    r3, r0
08028DD6  beq    0x8028de8         ; n==0 -> skip loop
08028DD8  adds   r1, r0, #0
08028DDA  ldrb   r0, [r5]          ; <copy loop> load src byte
08028DDC  strb   r0, [r4]          ; store dst byte   <-- THE WRITE
08028DDE  adds   r5, #1
08028DE0  adds   r4, #1
08028DE2  subs   r3, #1
08028DE4  cmp    r3, r1
08028DE6  bne    0x8028dda
08028DE8  pop    {r4, r5}
08028DEA  pop    {r0}
08028DEC  bx     r0
```
The pre-copy latch is a read-modify-write on I/O `0x04000204` (mask `0xFFFC`, OR `3` → set bits 0–1,
preserve bits 2–15) on **every** call — a write-enable/latch side effect of the shared copy helper,
not name logic. The caller `0x08028EE0..0x08028F02` loops the copy (counter `r7` = 0..2) around
`bl 0x08028db8`, which explains the repeated per-frame hits in the accepted case.

## Evidence (SRAM watchpoint `0x0E0002A0`, armed frame 0, route `r_name.txt`)
- `save9b` (unaccepted): dumps f100 and f4567 = `41 42 43 44 45 46 47 48 00`; **one** hit —
  f4568 `pc=028DE0 lr=028EFD old=0x41 new=0x81 r5=007E20 r4=0002A0`; dump f4570 =
  `81 40 81 40 81 40 81 40 00`. Ran 4800 frames, 1 hit.
- `save8` (accepted): **11** hits, all f15–f20 `pc=028DE0 lr=028EFD old=0x41 new=0x41 r5=007D18
  r4=0002A0` (f15:1, f16:2, f17:2, f18:2, f19:2, f20:2); dumps f20 / f100 / f4567 / f4570 =
  `41 42 43 44 45 46 47 48 00` (preserved). No f4568 hit. Ran 4800 frames, 11 hits.
Repro:
`wsl -e python3 tools/shared/tools/ramwp.py "rom/Hikaru no Go (Japan).gba" --route work/gfx/p154/r_name.txt --frames 4800 --from 0 --addr 0x0E0002A0 --type write --max 40 --sav <save> --dump 100:0x0E0002A0:16 --dump 4567:0x0E0002A0:16 --dump 4570:0x0E0002A0:16`

## Discrepancy with pass 149/152
Pass 149/152 reported the name "flattened by f100" with the f4568 hit's old byte already `0x81`, and
concluded a watchpoint-invisible f0–f100 normalizer window. **Not reproduced.** With frame-0 arming
both saves hold `ABCDEGH` at f100, and the only flattening is the f4568 filler flush (old byte
`0x41`). Also pass 152 placed the pad-flush source at the name struct `0x03007D18`; this pass
measures masked `0x007E20` (≈`0x03007E20`) for the unaccepted filler flush — `0x108` from the struct,
i.e. a distinct default-filler buffer, not the loaded-name struct. The earlier "invisible window" is
most plausibly late arming or a save-specific effect, not a hidden normalizer.

## Per-lead verdicts
- **(i) `0x060D10` callers / table-driven validity — dead as the flattener.** The boot-load SRAM
  flattener is `0x08028DB8`, a plain byte copy with **no** table or lead-byte lookup. `0x060D10` is
  the typing/commit-path strcpy-class writer (word-chase copy until NUL into the save block, per
  `docs/re/name-entry.md`), a different routine on a different path; it is not the boot-load writer.
  No lead-class/validity lookup driven by the `0x081AD4C` / `0x0806C7FC` table family exists in the
  flush path — the validity decision lives at save acceptance, above the copy.
- **(ii) f100 observation SRAM vs RAM struct — the flatten is a direct SRAM write, not a struct
  copy.** The f4568 filler flush writes SRAM `0x2A0` directly (watchpoint on `0x0E0002A0` catches
  it). The name struct (`~0x03007D18`) is separately watchable (save-load writes it) but is not the
  flattening mechanism; the filler flush reads a different buffer (`~0x03007E20`). An EWRAM/IWRAM
  struct-field watchpoint would not reveal the flattening because the flatten never round-trips the
  struct — it overwrites SRAM straight from the filler buffer.
- **(iii) early watchpoint arming — frame 0 is the earliest and suffices.** `ramwp.py` gates arming
  on `if frame == a.frm`, evaluated *before* that frame's `core.run_frame()`; `--from 0` therefore
  arms before the first (BIOS) frame executes. The bindings (`dbg.platform.setWatchpoint`,
  `wp.segment = -1`, all segments) expose no pre-reset / BIOS-internal point — there is no frame -1.
  Frame-0-armed watchpoints caught **every** `0x2A0` write in both runs (write-back f15–f20; filler
  flush f4568). No pre-f0 or f0–f100 write was missed, so no earlier "invisible" write is
  observable on these saves.

## Open / new dead leads
- DEAD: byte-level SJIS normalizer (no lead-byte validation anywhere in the flush path); `0x060D10`
  as the boot-load SRAM flattener; immediate-constant SJIS scans (already dead, pass 149/152).
- OPEN: the exact save-acceptance predicate (why a rich body is accepted and a zero/default body is
  not). Not reverse-engineered here; it is the real gate for an 8-char ASCII name surviving to f4570.
- OPEN (cosmetic): full pointer of the default-filler buffer — only the masked value `0x007E20` is
  measured; IWRAM `0x03007E20` vs EWRAM `0x02007E20` unconfirmed.

## Artifacts
`work/gfx/p154/disasm_helper.py` (disasm probe), route `work/gfx/p154/r_name.txt`; saves
`work/gfx/p149/save8.sav`, `work/gfx/p150/save9b.sav` (prior-pass, reused read-only). Run outputs
quoted above are reproducible via the command in Evidence. All gitignored scratch.
