## Pass 101 (2026-12-07): the pointer encoding is proven for every row and bulk relocation is safe at 4-byte-aligned destinations

Every text row in the catalogue was validated and the pass-95 relocation queue was unblocked by
proof, not inspection. Write-up: `docs/re/text-pointer.md`; tools: `tools/tbl_validate.py`,
`tools/relocate_proof.py`; gate: `tests/test_tblvalidate.py` (2 passed).

## What was proven

- **Encoding, every entry**: col 5 of `docs/text-index.tsv` is a space-separated list of ROM
  offsets holding u32 LE absolute `0x08xxxxxx` pointers to NUL-terminated Shift-JIS strings. No
  24-bit or base-relative variant exists. `tbl_validate.py` checks all of them: JP ROM
  3,633/3,633 against the `jp` column, build 3,643/3,643 against `en` (10 empty-`jp` v0.3
  button-prompt rows skipped). Layout is 3,639 unique slots scattered `0xa4e0..0x32033c`: no
  single table; the `0x143190` descending stride-8 run is local layout only. 90 rows have 2+
  slots (repoint all of them); 4 slots are self-duplicates inside their own row; none shared.
- **Pass-91 garble root cause, closed at byte level**: the score-card line copy near `0x800d216`
  starts with a 32-bit `ldr r0,[r1]` into buffer `0x20000f8`; ARM7TDMI **rotates unaligned word
  loads** (`ROR(word, 8*(addr&3))`). Measured: `ABCDEFG` at `0x087fc78a` (align 2) with `74 73`
  before it lands in the buffer as `41 42 74 73 45 46 47` ("ABtsEFG") = `ROR16(0x42417374)`
  exactly; overwriting the preceding bytes moved the injected pair with them (expB/expE
  watchpoints). Pass 91's align-2 destinations produced `Wts`/`Bl-` the same way. Align-2/3 JP
  strings render fine elsewhere because the generic renderer is byte-wise; only word-load paths
  rotate. Relocation destinations must therefore be 4-byte aligned.
- **Relocation renders, demo PASS**: `tools/relocate_proof.py` moves a row's string to the first
  4-aligned all-zero offset at/above `--start`, repoints every col-5 slot, cold-runs `win9_record`
  and shoots the card. Demo: row 34 `White` -> `Whites!` at `0x087fc78c`, slot `0xd248` repointed;
  `work/gfx/ptp/proof/proof_gba_f032000.png` shows `Whites!` rendered in full on the card.

## Verdict (unblocks the pass-95 wb queue)

Bulk relocation of the 1,127 queued rows is SAFE, conditional on: 4-byte-aligned destinations
(hard), at/above the free floor, every slot of a row rewritten, NUL-terminated Shift-JIS. The
residual limit is surface width (~8 chars on the score-card line), not pointers: rows whose reword
exceeds the field still need reword-inside-field or an engine slice.