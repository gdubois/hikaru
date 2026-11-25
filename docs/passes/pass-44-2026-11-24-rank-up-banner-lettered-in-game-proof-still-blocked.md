## Pass 44 (2026-11-24): rank-up banner lettered (in-game proof still blocked)

- The 「ランクが上がりました」 bubble - `0x4FFF04` (64x64, hikago.xml `rankup1`) + `0x4FFB04`
  (32x64, `rankup2`), **chunky 4bpp** row-major 8x8 - is English now: `YOUR RANK` / `WENT UP`,
  5x7 caps at pitch 6 in index 1 = the kana's own stroke index. The banner palette has never been
  seen on screen, so the paint is index-preserving (body 15, outline/tail 5-14, stroke 1-4,
  0 transparent), the same route as the in-match bubbles. New stage `patches/gfx_rankup.tsv`
  (2 rows: `0x4FFF04+0x800`, 395 of 2048 bytes changed; `0x4FFB04+0x400`, 84 of 1024), wired into
  `build.py` and `tools/audit.py` GFX_STAGES.
- `tools/gfx_rankup.py` (the renamed pass-8 tool, `p8_rankup.py`, rewritten: its plan was never staged):
  read both objects as one 96x64 strip; the outline+tail is the only component touching the canvas
  edge, keep it; the other 11 components (618 px of kana stroke + antialias halo, all inside rows
  7-32) clear
  to body; letter 5x7 caps centred in the JP line bands, asserting every landed pixel was body.
  `--dump PNG` renders any ROM's shipped banner bytes as a grey ramp (the read-back tool).
- Wording: the full sentence fits, so no abbreviation (decisions.md #11). JP kana rows 7-32, x 9-81,
  centre x=45; body interior x 2-88 at the two bands; 53 px / 41 px land at x 21-69 (rows 9-15) and
  x 27-63 (rows 23-29).
- Superseded: two `patches/gfx_labels.tsv` rows at these offsets carried pass 8's repaint through a
  sheared canvas (543 differing bytes, unreadable `RANK UP!`) - deleted, `tests/test_gfx_labels.py`
  still green. Pass-41's "three small pop-SFX bubbles at rows 43-56" is not in the art: rows 43-53
  are the bubble tail inside the outline component.
- Byte-level proof (the scene is unreachable, so bytes are the proof) - `tests/test_gfx_rankup.py`:
  `old` columns equal the JP ROM bytes at both offsets (no text stage touches them);
  `block_put(block_get(..., "chunky"))` reproduces both JP blocks byte-for-byte (69/69 tiles), which
  is the chunky-encode gate; the painter reproduces the shipped `new` columns; and only kana pixels
  change - outline/tail/body/transparency keep their JP bytes, and the only index 1-4 pixels in the
  English canvas are the 224 drawn letter pixels. Read-back off the built ROM
  (`sha1 70c658b3e009463124d72363b2be5414bd6a0ef7`): `gfx_rankup.py <built> --dump` ->
  `work/gfx/p44/en_strip.png` reads `YOUR RANK / WENT UP` over an intact bubble, no kana.
- QA on that build: `tools/check.py` green (75 passed, 5 skipped, incl. the new stage test and
  `textindex --check`); `tools/qa_shots.py` battery 15 rows identical to pass 42 - match_setup 9878,
  multiplayer 10090, match_tabs 3937, records 5392 (all three), options 2457, name_entry 2436,
  name_warn 2173, freeplay 1951, boot/archive/title/modes/hub SAME: no bleed from the new stage;
  mesen boot smoke ok (`work/qa/smoke`).
- Still blocked: in-game proof. The banner needs a rank/points *transition* and that field is still
  unidentified (pass 41's wall stands); the next attack is the pass-41 plan - find the `SWI 0x0E`
  chunky->planar DMA that feeds `0x4FFF04`, read its branch, force it with `mgba_run.py --poke`.
- Docs: `docs/re/graphics.md` §Rank-up banner gains **Painted (pass 44)** (offsets, byte counts,
  wording, fit numbers, chunky + ink-only proofs, read-back command) and the pass-41 spark claim is
  corrected; `docs/text-index.tsv` rows `gfx.rankup.{left,right}` now point at
  `patches/gfx_rankup.tsv` / `painted` with the codec and jp/en columns fixed (was `rankup1` as an
  "encoding"), `docs/text-index.md` regenerated; `docs/decisions.md` #11; `tools/README.md` line
  updated.

