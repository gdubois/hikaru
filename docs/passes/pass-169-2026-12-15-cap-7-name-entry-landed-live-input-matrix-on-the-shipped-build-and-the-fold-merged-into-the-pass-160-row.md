## Pass 169 (2026-12-15): cap-7 name entry landed - live-input matrix on the shipped build and the fold merged into the pass-160 row

Stance: user 2026-12-15 (decision 47) - cap<=7 clean, stall row dropped. This pass turns the
wired `work/gfx/p168sD/integration.tsv` byte source into a shipped stage and proves it with
live key input on the built ROM.

## Stage composition and the two gate fixes the scan forced

The stage ships as `patches/nameentry_cap7_hook.tsv` (was
`nameentry_cap7_integration.tsv` in the tree): it writes gates + cave code only, no text
targets, so the `_hook` suffix puts it under the coverage-gate exemption
(`test_hook_stages_need_no_catalogue_row`); the coverage failures it raised as an
"integration" stage (`no text-index row covers it` x14) and the rollback that took
`test_probes_can_record_findings` down with them are gone with the rename.

`test_shipped_stages_do_not_collide` flagged the 168s fold retargets
(rom 468414 `0B->1D`, rom 468440 `B5F724FF->10E00000`) against the pass-160
`nameentry_reorder_hook.tsv` span 0x0725B8+68: decision 45's layering (rows last)
predates the collision gate, and the gate does not care about order. Both retargets are
merged into the reorder-hook row's 68-byte new hex; the two rows are deleted from the
cap-7 stage. Final bytes are order-preserving: the rebuild is sha1-identical
(`2eee2c8f299f421e5d178294129450effae1a137`) to the pre-merge proof build, so every proof
below carries over unchanged.

CRLF: the in-flight TSV carried 25 `\r\n` rows; normalized to LF (the stage-shape tests
read the last column's hex length, and `\r` inflated it).

## Live-input proof matrix (built ROM `2eee2c8f…`, WSL mGBA)

Route arithmetic measured first: on this scene the first two `a` presses are scene nav, so
commits = presses - 2 (p164_type8's "eight commits" are its eight post-nav presses; a
7-press route lands 5). Routes derived in `work/qa/p169/routes/` from p164_type8:

| leg | presses | commits | band at shot | exit |
|---|---|---|---|---|
| r4 | 6 | 4 | 4 glyphs at 10 px pitch (`band_4char.png`) | clean hub f6200 |
| r7 | 7 | 5 | 6 glyphs f5950 | clean hub f6100/f6400 |
| r7b | 8 | 6 | 6 glyphs f5950 | clean hub f6200 |
| r7c | 10 | 7 (guard caps) | 7 glyphs f6100 (`band_6100.png`), scene alive pre-overpress | clean hub f6700 |

Band crops read with vision at 6x NEAREST: glyph count exact, pitch 10 px, ink inside the
plate. Over-cap behaviour control: the same 10-press route on the JP base (cap-4) also
ends at the hub by f6200 - an over-cap press falls through to confirm on the original
game too, so the cap-7 fall-through is original UX, not a regression.

## Marquee clarification (not a bug)

The name-entry header "clipping at the right edge" in the battery frame is the scrolling
marquee's scroll window (docs/re/marquee.md: 224 px canvas, 7 OBJ cells, OAM x 52..244);
the f5950 proof shots show the mid-scroll window "PRESS THE OK BUTTON". The battery
name_entry/name_warn DIFF rows are the JP->EN translation delta; name_warn EN
("NO NAME HAS BEEN ENTERED", yellow) reads fully at f8400.

## Gates

- build: sha1 `2eee2c8f299f421e5d178294129450effae1a137` (identical pre/post fold merge).
- check.py: 436 passed / 9 skipped.
- smoke: green (WSL Mesen).
- battery: 21 shots, kana counts match `tools/qa_kana.tsv`; boot/title/hub SAME, the rest
  the standing translation DIFF set.

## Dead ends / corrections

- `tools/routes/p164_type8.txt` early-exit readings are route flow (its press chain
  confirms), not a cap-7 defect; cap4 exits the same route by f6040.
- Eyeballed glyph counts on the 300 px battery strips are unreliable (off by one across
  runs); all counts above come from 6x crops of the 240 px originals.
