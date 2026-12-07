# Text pointers (recon)

How `text/script.tsv` col 5 locates strings, what garbled pass 91's relocation, and the
verdict on relocating the 1,127 wb-queue rows. Tools: `tools/tbl_validate.py` (decode +
check every entry, pytest-gated in `tests/test_tblvalidate.py`), `tools/relocate_proof.py`
(relocate one row to free space and prove the render cold).

## Encoding (proven, every entry)

Each col-5 cell holds one or more space-separated ROM offsets. The u32 little-endian
**absolute GBA pointer** (`0x08xxxxxx`) stored at that offset, minus `0x08000000`, is the
ROM offset of a NUL-terminated **Shift-JIS** string (ASCII passes through; the v0.3 control
glyphs ↓ В Г Д are single SJIS chars). No 24-bit entries, no offset-from-base, no
per-entry width: one 32-bit absolute value for all 3,643 entries.

Verified end to end:

- `rom/Hikaru no Go (Japan).gba`: **3,633/3,633** pointer entries resolve to the `jp`
  column (10 rows skipped: empty `jp` — upstream v0.3 added button-prompt rows with no JP
  source; in the JP ROM their pointers hit whatever was there).
- `build/Hikaru no Go (English).gba`: **3,643/3,643** resolve to the `en` column.

Four slots are listed twice by their own row (lines 70/71/1826/1827 — the same pointer
read by two scenes); no slot is shared by two different rows, so per-row repointing never
conflicts.

## Layout

The 3,639 unique slots are scattered across `0xa4e0..0x32033c` — there is no single text
pointer table. Col 5 names the u32 slots the game's code and tables use to reach each
string (the same slots as upstream's 3,826 `<text pointer>` elements in `hikago.xml`).
The head rows' `0x143174..0x143190` run (descending, mixed 4/8 stride) is just that
region's local layout — order and stride carry no encoding meaning. 90 rows have 2+
slots; a relocation must rewrite **all** of a row's slots (the prover does).

## Pass-91 garble: root cause — ARM7TDMI rotates unaligned word loads

The score-card line copy (Thumb, ~`0x800d216`) takes the string address from the pool
slot (`0x0800d248` for the White row) and copies 7 bytes into the line buffer at
`0x20000f8`: `ldr r0,[r1]` (a 32-bit **word** load) + `ldrh r0,[r1,#4]` + `ldrb r0,[r1,#6]`.

On ARM7TDMI an unaligned `LDR` **rotates**: the result is `ROR(aligned_word, 8*(addr&3))`.
Unaligned `LDRH`/`LDRB` do not rotate. Measured (`work/gfx/ptp/` expB/expE: write/read
watchpoints on `0x20000f8` and on the string address, plus a cold romdump):

- String `ABCDEFG` placed at `0x087fc78a` (align 2), with bytes `74 73` at `0x788-0x789`.
- Buffer at f31439: `41 42 74 73 45 46 47 00` → on-screen `ABtsEFG`.
- The aligned word at `0x087fc788` is `0x42417374`; `ROR16` = `0x73744241` → the stored
  bytes `41 42 74 73`. Exact match.
- Overwriting `0x788-0x789` with `ZZ` changed the buffer to `ABZZEFG` — the injected
  bytes track the ROM bytes immediately **before** the string, proving the rotation source.

So an align-2 destination renders chars 1-2, then two stale bytes, then char 5 onward.
Pass 91 relocated `White`/`Black` to align-2 offsets → the `Wts`/`Bl-` garble. Same
mechanism; nothing remains unexplained.

Why JP strings at align 2-3 (e.g. row 501's target `…de`) render fine everywhere else:
the generic message renderer reads byte-by-byte; only word-load copy paths like the card
line rotate. The original card strings `0x67330`/`0x67338` happen to be 4-aligned.

## Prover recipe

```
cp "build/Hikaru no Go (English).gba" work/gfx/ptp/proof.gba
python3 -X utf8 tools/relocate_proof.py work/gfx/ptp/proof.gba --line 34 --text "Whites!" \
    --shot-out work/gfx/ptp/proof
```

The tool copies the string + NUL to the first **4-byte-aligned** offset at/after `--start`
(default `0x7fc78c`, just above the free floor `build.py` prints) whose run is all zero,
repoints every col-5 slot of the row, then runs the ROM cold through
`tools/mgba_run.py --route tools/routes/win9_record.txt` with a shot at f32000 (the card
is on screen from ~f30000). Default text = the row's `en`; `--text` proves an extended
string (the point of relocation).

**Demo (pass): row 34 `白----` / `White`, slot `0xd248`.** `Whites!` placed at
`0x087fc78c` (align 0), slot repointed, cold run: the f32000 shot
(`work/gfx/ptp/proof/proof_gba_f032000.png`) shows `Whites!` rendered in full on the card,
between the `Akari` and `Black` lines — no truncation, no garble.

## Verdict: bulk relocation of the 1,127 rows is SAFE — yes

Conditions (all enforced or cheap to enforce in a bulk tool):

1. **4-byte-align every destination** — hard requirement; unaligned word-load readers
   rotate (above). Costs ≤3 bytes per string.
2. Place at/above the current free floor (the tool refuses non-zero runs).
3. Rewrite **every** col-5 slot of the row.
4. NUL-terminate; Shift-JIS encode (validator's `expected_bytes` documents the column rule).

Evidence: validator green on both ROMs; the garble mechanism fully explained at byte level
(watchpoint + romdump values match `ROR16` exactly); live proof of a relocated, extended
string rendering on the hardest surface (the card's word-load copy).

Residual limit, not a pointer problem: the card line surface shows ~8 characters (expD:
7 fit, an 8th clips) — a wording/length constraint for card rows only; the message
renderer has no such limit beyond free space.