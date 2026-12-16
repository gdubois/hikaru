## Pass 176 (2026-12-16): Name token bytes restored, and the audit sim must mirror insert idempotence

## The user's three bugs (2026-12-16)

1. `wrong_rendering.ss0` / `wrong_rendering.4x.png`: the Teacher classroom dialog clips at the
   right frame edge with a crushed garble fragment under line 1. Diagnosis slice dispatched
   (DlgWrap) - outcome lands in the next entry.
2. `@name@.ss0`: a player name renders on screen as the literal string `@NAME@`. The engine has
   no placeholder substitution; `@NAME@` was our own token, invented when the lines were first
   translated, and the printer puts it on screen verbatim.
3. "the name entry only allows 4-5 chars to be entered". Evidence and doc landed in
   `docs/re/name-entry.md` §"Cap-7 entry landed + the entry-time display wall": the entry cap is
   7 (pass 169, decision 47, `patches/nameentry_cap7_hook.tsv`, live-input matrix on the built
   ROM); what the user saw as a 4-5 char wall is the entry-time display band, 5 cells of plate
   art, which is a plate-art redraw slice queued in `docs/status.md` Next, not a cap.

## Bug 2 fix: 48 rows, `@NAME@` -> the engine's own name token bytes

`text/script.tsv`: every en cell carrying `@NAME@` now carries the engine token `Ⅲ①Ⅰ`
(cp932 `\x87V\x87@\x87T`), the same bytes the engine-native strings use and the same bytes
v0.3's in-place copy of each line already carries. 48 rows, all length-neutral in cp932
(6 bytes either way), so no record span, pointer slot or free-area span moves on their account.
Build sha1 after the edit: `8cf937a35303354d157c21ace7570524333b62a2`.

## The consequence nobody predicted: insert() skips those rows, and the audit said otherwise

`tools/text2.py insert()` has an idempotence branch: when every pointer of a row already lands on
exactly that row's string (`rom[c:c+span] == data + b"\0"`), the row is a noop - the intent is
"re-inserting into a built ROM changes nothing". Making en byte-identical to v0.3's in-place copy
trips that branch on a *fresh* build: the v0.3 patch wrote the token bytes in place at the row's
original offset (e.g. `0x2FD2E3`), the pointers still land there, so insert() skips all 48 rows and
the free-area chain never advances past them. The built ROM is correct - the pointers reference
the right strings in place - but `tools/audit.py`'s chain simulation places every overflow row into
the free area without mirroring the skip, so it expected 48 copies that were never written and
reported 28 findings (first: `free string not where the chain says: text/script.tsv 2FD2E3`), with
every later row's chain position off by the cumulative skipped spans.

The audit is the gate, not the ROM: the sim now mirrors insert() exactly - a row whose pointers
already reference `data + b"\0"` is skipped (no free-area placement, no frontier advance) and its
pointers are still verified, content-equality against the en cell at whatever offset they land.
A pointer to a corrupted in-place copy still fails the gate, which is the whole point of the
mirror.

## Gate test

`tests/test_audit.py::test_idempotent_inplace_row_still_gated` finds the first row whose pointer
lands in place on its exact en string, flips one byte of that in-place copy in a temp ROM, and
demands `audit.main(built_path=...) == 1`. Without the mirror the test is trivially red (the sim
mis-places the chain); with the mirror it is red only when the gate stops catching a corrupted
in-place string. `audit.main` gained an optional `built_path` so tests can point it at a temp ROM.

## Measurements on the token build (8cf937a3)

- `tools/check.py`: 466 passed, 10 skipped (includes the new audit test and the full-ROM audit).
- Battery (`tools/qa_shots.py` under WSL, 2026-12-16): 21 shots, kana counts match
  `tools/qa_kana.tsv`; 5 SAME vs the JP base (boot, archive, title, modes, hub - drawn art
  untouched there), 16 DIFF.
- Vision gate (`tools/vision_gate.py`): record + real-model verdicts are taken on the *final*
  build of the wave, after bug 1's verdict, because any text or stage edit stales the render pin
  and the manifest refuses verdicts taken on different tables.

## Dead ends / traps paid for

- The two-variant build diff is only trustworthy inside one shell call: interleaving `build.py`,
  `git checkout` and file copies across turns produced three mutually contradictory readings of
  the same sha1 before the clean experiment pinned head=`fc8eadb7` / token=`8cf937a3`.
- `insert()`'s idempotence branch reads "repointed by an earlier build" in its comment; on a fresh
  build it also fires when upstream v0.3 already shipped the identical bytes in place. Both cases
  are content-correct; the gate has to know both.
