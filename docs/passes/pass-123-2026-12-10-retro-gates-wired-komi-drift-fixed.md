## Pass 123 (2026-12-10): Retro gates wired, komi drift fixed

## What the retro pass asked for, and where each item ended

The user ran the translate-retro-game skill's retro checklist against this repo and said
"address all". This pass closes the items that needed code or gates; the environment-only
items are recorded in `docs/status.md` Next.

1. **Text gates (`tools/textreview.py`, `text/waivers.tsv`, `tests/test_textreview.py`).**
   `--check` now fails only on *binding* families (wb, nameorder, person, stray, token,
   variants); sentence/punct/case stay report-only because they are judgement calls.
   Waivers are explicit rows `(family, lineno, reason)`; lineno 0 waives a whole family.
   18 waivers shipped, each reviewed: 14 board-diagram point labels the wb family misreads
   as player colours, 2 wins-counter `W` labels (rules 10/11 counter convention), 2 drawn
   plate labels whose wide spacing mirrors the source's full-width spaces.
   The pytest suite now runs the shipped corpus through `--check`
   (`test_shipped_corpus_passes_binding_check`), so the gate reaches `check.py`, the
   pre-commit hook and CI - previously nothing gated the shipped corpus at all.

2. **Two real drift rows fixed (`text/script.tsv` 394, 3517).** The variants family found
   `komi` spelled two ways: `Komi` capitalised mid-sentence in the Meijin dialogue and the
   kifu record line, against 17 lowercase rows and the glossary's v0.3 `komi`. Fixed both;
   rebuilt; the built ROM carries the new strings at the relocated offset `0x8114b5` with the
   pointer at `0x2fc2e8`. The other `Komi` hits in the ROM are sentence-initial (correct) or
   dead v0.3 bytes: the `B 32m-W 19m-Komi…` string at `0x2fc756` has zero pointer references
   and is never read - checked by scanning the ROM for 4-byte little-endian pointers to it.

3. **Build + battery + smoke after the text change.** Build sha1 moved
   `14a270ba…` -> `fea1d8176f3905d03f1c691c373161bf5883ab1c`; battery re-run: 21 rows, all
   the expected build-vs-JP diffs, nothing regressed; smoke ok. **Consequence: the published
   v0.7.7 bps/notes are stale against the build**; the next release (v0.7.8, pending the
   user's say-so) carries the komi fix.

4. **Release driver (`tools/release.py`, `tests/test_release.py`).** One command runs
   check -> smoke -> bps make -> re-apply-to-base sha1 compare -> notes gate (the notes must
   name the build sha1; stale notes shipped once, pass 122) and stops before
   `gh release create` unless `--yes`. `--dry-run` prints the plan. Publishing remains the
   user's decision.

5. **Doc pointers (`AGENTS.md`).** Visual proof: after any rendered-text change READ the
   shot with vision; a SAME/DIFF battery row proves change, never correctness (the speaker
   colour and glyph-top defects the user raised repeatedly were invisible to pixel diffs).
   The skill's `qa_gate.py` needs a `work/qa/**/manifest.tsv` this repo does not ship -
   here the gates are check.py + smoke + battery + screencheck.py. Pass entries record dead
   measurements: consult `docs/passes/` before re-probing (the apex hunt re-ran three dead
   probes across passes). Release-driver line in Commands.

6. **Status Resume cap (`tools/splitstatus.py`, `tests/test_splitstatus.py`).** The Resume
   block had grown to 883 lines of standing status; it is now capped at 2 pass bullets with
   the gate in `--check` (older detail lives in `docs/passes/`). status.md 883 -> 712 lines.

## Measurements worth keeping

- Pointer-reference scan (find the 4-byte LE GBA pointer to a string offset) is the cheap
  way to tell a live string from dead v0.3 residue; used twice here (0x2fc756 dead,
  0x8114b5 live).
- `textreview.py --check` exit code: 0 binding-unwaived=0; the corpus is 3623 strings,
  129 findings, 18 waived after the fixes.

## Checks run after the last edit

- `pytest tests/test_release.py tests/test_splitstatus.py tests/test_statussplit.py
  tests/test_textreview.py` -> 13 passed.
- `tools/textreview.py --check` -> exit 0, "0 binding unwaived".
- `build.py` + `smoke.py` -> ok; battery re-run -> 21 rows green.
- Full `tools/check.py` -> see the commit message / status.