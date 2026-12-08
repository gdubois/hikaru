## Pass 115 (2026-12-08): the cart grew to 16 MB - yellow speaker names and the White/Black reword both landed on it

## What changed

- **`text2.py extend <rom> <size>`** pads the image with NULs up to `size` (idempotent),
  and **`insert --pool=ADDR`** packs overflow copies into the extended region and repoints
  the row's pointers there. `build.py` now runs `extend ... 0x1000000` before the insert
  stages and passes `--pool=0x800000` for `text/script.tsv`. The gfx write gate is numpy
  (`flatnonzero` over a bool mask), not a 16 M-iteration Python loop.
- **Insert's pointer guard is bounds-only.** The old `want` check demanded every pointer
  still sit on the row's original slot, which broke the moment a row's pointer moved -
  relocation copies (pass 103/107), region-gap copies (wb-overflow's "region" class) and
  pool copies are all this row's own history. An out-of-ROM pointer is still rejected.
- **Yellow speaker names**: 913 `Name "..."` rows in `text/script.tsv` carry the engine's
  own colour tokens (`Ⅲ` U+2162 = `87 56` yellow open, `Ⅰ` U+2160 = `87 54` close; the
  base ROM ships 16 such spans, so the dialog renderer consumes them by design - pass 114).
  All 913 verified byte-exact at their pointers; ~38.5 KB of pool.
- **White/Black reword**: `wbreword.py --pool` rewords every queued row without rekeying
  (insert repoints the overflow): 761 rows across 333/333 templates; the 16 semantic skips
  (record-header `W` = wins, fullwidth diagram labels) stay skipped. `0x286670` now reads
  `Black's turn. How to capture White?`. All 3522 script rows verified byte-exact.
- **Reliability**: a pytest gate (`tests/test_no_shift_jis.py`) bans `"shift_jis"` literals
  in `tools/` - the codec cannot encode the cp932 extension characters the pools carry
  (pass 114's crash class). Five sites moved to `cp932` (hunt, sjis, relocate_proof,
  romkin docstring, shared `test_enc`). New tests: `extend` idempotence, pool repoint +
  re-repoint idempotence.

## Proof

- `tools/check.py`: 348 passed, 6 skipped (before the TSV work; the TSV stages are gated by
  the build's own byte checks below).
- **`tools/audit.py` caught up with the pool**: rule 3 mirrored the pre-pool insert (it
  re-derived the frontier from the trailing NUL run per overflow row - an 8 MB Python walk
  per row on the 16 MB cart, so the gate hung), and knew nothing of the pool. It now mirrors
  `insert()` exactly: one frontier per stage, `max(free_at, that stage's pool)` read from
  build.py's own `--pool=` args, chain skipping every reserved rekeyed span of every tsv.
  `free_at()` and `ranges_of()` are numpy now (C-speed trailing-run scan and diff); the diff
  covers the whole built image with the extension as v0.3's NULs. Audit: 0 findings in 1.4 s,
  was a >120 s hang. The verbose branch's undefined `cur` prints the chain end instead.
- Build: `extend` to 0x1000000, pool frontier 0x811975 (~74 KB used), sha1 c9130218.
- Byte-verify: 3522/3522 script rows match their TSV at the pointer the build resolves.
- `tools/smoke.py`: ok on the 16 MB cart (mGBA boots it; the GBA header carries no ROM-size
  field, so no header edit is needed or possible).
- `tools/qa_shots.py`: 21 shots, counts match `tools/qa_kana.tsv` (see status for the run).

## Known limits

- **No on-screen shot of a named dialogue line exists yet**: no key route reaches a
  dialogue scene (pass 114: the classroom first-sighting is unrouted). A warp into
  `save_states/archive_main.ss0` plus A-presses stays in the room hub - the story trigger
  is not key-reachable from that state. The token bytes are engine-native and the
  resign/confirm dialogs ship them today, so the render path is not in doubt; the user's
  playtest of the test BPS is the on-screen proof.
- The reworded template lines are width-wrapped dialog/system text; the battery pairs are
  the clip check for the routed surfaces. Chip/card surfaces carry no W/B shorthand
  (0 surface rows), so no fixed-box row was reworded.
