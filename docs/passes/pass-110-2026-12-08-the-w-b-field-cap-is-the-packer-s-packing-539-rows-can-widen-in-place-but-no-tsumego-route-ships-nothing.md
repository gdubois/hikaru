## Pass 110 (2026-12-08): the W/B field cap is the packer's packing - 539 rows can widen in place, but no tsumego route ships nothing

## The ask

Pass 107 stopped at "no field slack + free zone full" for the 761 overflow W/B rows
(the "1W cannot escape..." notation and tutorial prompts). This pass probes WHERE the
field width (`max_len`) actually comes from - the skill default is engine work over
leaving the text short - then rewords what is provably safe, or documents the cap source
per row class with probe evidence.

## Result: cap located, 539 rows widen-able, nothing ships (no route to the screens)

- **The cap is the packer's packing, not a runtime or record cap** (verified off the
  built ROM). v0.3 wrote each EN string over the original JP string; the orphaned JP tail
  left after the EN's NUL is dead space. `max_len` (scriptmap) measures the string + NUL
  to the next non-NUL byte, so a row's real capacity is its **region**
  (`next_row_off - off`), and the orphan tail is slack a reword can grow into. The "field"
  only looks tight because the pool is packed.
- **539 of the 759 overflow rows widen in place** (538 tsumego + 1 v0.3), reword need
  min 3 / median 8 / max 14 B. Blocked: 198 region (packed against the next row, no tail)
  + 22 pointed (a pointer targets the tail - the scan is a conservative superset, so this
  can only over-block) + 16 semantic skips (wbreword's 勝 / fullwidth-A-Z rules). 759 ≈
  pass 107's 761; the 2-row delta is rows whose reword already fits (`need <= 0`).
- **Not a record.** The dialog-geometry hypothesis (pass 60/85: geometry lives in
  stage/ROM-editable records at the 0x3c5a34 band) does not hold here - these are pool
  strings, the cap is pure data layout, and there is no width/scale flag to flip (pass
  100 found none for the kifu row either).
- **Nothing ships.** All 538 widen-able tsumego rows render on the tsumego (詰碁) problem
  screens, and no key route reaches them: the room hub is walk-to-an-object navigation,
  the mode labels are intro plates the hub does not draw, and earlier passes hunted the
  hub cold for the mode menu without success (the gallery is gated; tsumego likewise).
  The reword also lengthens each line while the `↓` breaks were placed for the original
  text, so the on-screen proof is the real gate. Repo ruling: a reword ships only
  scratch-proven on-screen - so no TSV row changes this pass.

## The tool

`tools/wbfield.py` - reports the cap source per row class against a built ROM. A reword
is safe in place when it fits the row's region (`off + len(new) + 1 <= next_row_off`)
AND no 4-byte LE value in `[0x08000000, 0x08800000)` targets the bytes it would newly
cover (a numpy scan over every offset - a conservative superset of the pointer table, so
it can only over-block, never under-block). It reuses wbreword's `load`/`reword`/`WB`/`FW`
and its two semantic skips; `--json PLAN` writes the widen plan for a future pass.

## Evidence

- Byte-level on sample row 0x286670 ("B's turn. How to capture W?" -> "Black's turn. How
  to capture White?"): the reword grows over the orphaned JP tail
  `\x8e\xe6\x82\xea\x82\xdc...` (the original Japanese remainder); 33 bytes changed, all
  inside the row's region; the next row and every pointer read back intact.
- `docs/re/wb-overflow.md` - the full cap-source analysis: row classes, the widen
  mechanism, the route blocker, and the three things a future pass needs (a tsumego route,
  on-screen before/after proof, and the `text2.py`/`max_len` build bookkeeping).

## Files

`tools/wbfield.py`, `docs/re/wb-overflow.md`, this entry. No TSV change, no `status.md`
(coordinator-owned), no build/ touched.