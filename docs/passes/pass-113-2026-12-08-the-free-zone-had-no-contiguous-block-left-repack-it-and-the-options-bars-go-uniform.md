## Pass 113 (2026-12-08): the free zone had no contiguous block left; repack it, and the options bars go uniform

Two defects from the playtest round closed in one pass.

## The 49-byte script string had nowhere to live

`text/script.tsv` grew one overflow row (en 48 B + NUL) whose string does not fit its
`max_len` slot. `insert()` chains overflows from the free-zone cursor, but the zone was
fragmented: the 413 rekeyed records sit edge-to-edge with 1-3 B dead gaps between the old
placements (351 gaps, 497 B), leaving 11 contiguous bytes at the tail - too small for 49 B.
The first attempt padded the cart to 16 MiB to fake space; that boots black (smoke flat),
so it was reverted.

Fix: `text2.py repack` reassigns every rekeyed row (off >= RELOC_FLOOR) edge-to-edge from
RELOC_FLOOR with `max_len = len(en)+1`. Nothing but the TSV references the old offsets -
`insert()` repoints each row's pointer columns, v0.3's zone image is zero there, and the
audit's declared spans are computed from the TSV. The zone now ends 0x7FFD04 and the tail
holds the 49 B string at 0x7FFD04. `audit.py` rule 3 now mirrors `insert()` exactly (one
pass per TSV over a simulated ROM, cursor = `free_at()` of the sim, reserved rekey spans
skipped) instead of assuming one contiguous run from `free_start`; rule 4 reports gfx runs
that land on reserved rekey spans instead of failing on the old `chain_end` guess.
`insert()` also got an idempotency guard: a row whose pointer already targets a placed
string is a no-op, so re-inserting over a built ROM is byte-stable.

## The options underlines: trampoline dropped, blue rows shipped

The playtest asked for all three option underlines at the ERASE DATA length.
`tools/gfx_underline_hook.py` generated six rows: teal-window extensions via a "band"
cell (0x508C, sheet slot 140), blue-row extensions, and a Thumb trampoline at the options
tilemap writer's exit (0x08003802) with a relocated span copy in the cave at 0x7F1F04.
A per-row smoke bisect (six variants, one row each over the pre-hook build) showed the
trampoline row alone leaves the final frame flat; the other five boot. Slot 140 turned out
to be a grid tile, so the teal fill never rendered; filling the teal windows with an
existing mid-teal tile dashed the bar instead (the palette dumps of the screen do not even
contain the on-screen teal, so tile-index hunts through them are noise).

Shipped stage = the two blue-row windows only (tsv offsets 3397562, 3398102): the
blue/violet bar is uniform at the ERASE DATA length under all three labels, the teal
under-word runs stay word-width like the JP original. The blue-only variant is
frame-identical to the five-row variant (cmp on the f6000 options shot), so the teal
windows and cave blob were dropped as dead weight. The first cut stopped at col24
(x56-199), 8 px short of the ERASE DATA span; the UnderlineHook2 slice extends both
windows one cell to col25 (38 B each, each row's own bar cell 0x5082/0x5011), so all
three bars span x56-207 identically - cold-boot f5300 proof, byte-matched on scratch.

## Verification

- `python3 -X utf8 tools/check.py`: 345 passed, 6 skipped.
- `python3 -X utf8 tools/audit.py`: findings 0 on the rebuilt ROM (`1cf38a62…`).
- `python3 -X utf8 tools/smoke.py`: ok on the final build.
- Options shot f5300, cold boot via `tools/routes/options.txt`: RENAME/ERASE DATA/END
  bars all span x56-207, labels clean.
- Per-row boot bisect artifacts under `work/bisect/` (v0-v5, vnohook, vblue, vteal).
