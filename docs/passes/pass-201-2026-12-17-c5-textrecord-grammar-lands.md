## Pass 201 - 2026-12-17 c5 textrecord grammar lands

Slice: architecture candidate C5 from the 2026-12-17 review - the five text tools each
re-derived the record grammar (column contract, pointer in-place-vs-repoint semantics,
control-token semantics) in their own source.

- Landed `tools/textrecord.py` (main repo, same submodule-push rationale as C4): row
  reading rides on shared `tsvread` (`read_rows`/`read_records` with `ncols`/
  `drop_header` options); `parse_row`/`format_row` own the column contract; pointer math
  (`parse_ptrs`, `free_at`, `en_bytes`, `fits_in_place`, `reloc_spans`, `already_placed`,
  `first_dangling`, `next_free`) captures text2.insert()'s in-place-vs-repoint semantics
  verbatim; token semantics (`BREAK`, `SPEAKER_*`, `TOKEN_RE`, `GLYPH_TOKENS`,
  `ENGINE_TOKENS`, `strip_tokens`, `collapse_breaks`, `token_names`, `token_leaks`).
- Five tools converted to adapters: text2 (extract writer, read_tsv, insert's placement
  chain), audit (text_rows, free frontier, idempotence mirror, chain placement,
  resv/resv_all), textreview (rows + token helpers), retrans_gap (`ncols=None` for the
  narrower batch TSVs), compliance (`read_records` + `parse_ptrs`; dead `norm()` deleted).
  Dead `bad = TOKEN.findall(en)` removed from textreview's scan.
- Proof: work/parity/run.sh (extract + build.py's exact text chain, audit default+verbose,
  textreview report+patterns+fit, retrans_gap default+with-slot, compliance) re-run
  post-refactor; `sha256sum -c work/parity/BEFORE.sha256` all five OK, and the coordinator
  re-ran the same check independently. `git status --porcelain -- patches/ text/` empty.
  tests/test_textrecord.py: 9 tests (round-trip over every row of all three corpus TSVs,
  extract-writer shape, cp932 fit boundary with the pass-114 2-byte Ⅱ trap, reloc-span
  filtering, chain placement past reserved spans, idempotence + dangling-pointer
  detection, ↓ kept by scan but normalized only by collapse, ⅠⅡ kept + measured,
  `@NAME@` flagged while engine tokens pass). `python -X utf8 tools/check.py`: 557 passed /
  12 skipped; pre-commit hook re-ran it green at commit.
- Notes: `text2.read_tsv` kept as a thin delegate - jpen_uniq.py and
  test_carried_rulings.py read through it intentionally. Malformed column counts now raise
  tsvread's SystemExit instead of text2's AssertionError; valid-data stdout unaffected
  (parity proves it). audit's `resv_all` is now sorted (row-order before): observable only
  in which rekeyed record a gfx-overlap error names when findings exist; currently zero
  findings, stdout identical.
- Commit: 752c209 (8 files, +357/-111). Not pushed: push is user-gated.