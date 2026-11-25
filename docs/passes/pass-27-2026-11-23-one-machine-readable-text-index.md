## Pass 27 (2026-11-23): one machine-readable text index

- `docs/text-index.tsv` (50 rows, header = 12 columns) is now the single catalogue of
  every text target in the patch: engine strings (3 rows), painted tile/OBJ art, dead
  duplicates, kept-JP props, and open leads. Columns:
  `id screen kind encoding jp en palette box stage ranges status notes`.
  `stage` = the patch file that writes it (`patches/gfx_*.tsv`, `text/*.tsv`, the v0.3 BPS)
  or a `file:` pointer to the write-up; `ranges` = ROM ranges (`0xSTART+0xLEN`, comma list)
  or `*` = that stage's whole write-set. Statuses: painted / shipped / open / dead /
  kept-jp / out-of-scope / nothing.
- `tools/textindex.py`: `--check` cross-checks the catalogue against every
  `patches/*.tsv` stage - column counts, unique ids, statuses legal, referenced paths
  exist, no two rows claim overlapping ROM ranges, **every byte any stage writes is
  inside exactly one row's declared range**, and no `open`/`dead`/`kept-jp`/
  `out-of-scope`/`nothing` row has a stage writing inside it. `--md` regenerates
  `docs/text-index.md` (grouped by status), `--dump ID` prints one row.
- Probes write findings into the index instead of only into prose:
  `tools/textindex.py --found ID --status S --ranges 0x..+0x.. --box B --palette P --stage S --notes N`
  updates (or appends) the row, rewrites the whole TSV so column counts cannot drift, then
  re-runs the cross-check and **rolls the write back** if the catalogue would disagree with
  the shipped stages. `--todo` lists the open targets with their ranges and next-step notes.
- `tests/test_textindex.py` gates the cross-check, the md being current, and the writer
  (a row update keeps the file valid; an impossible range is refused and rolled back), so
  the pre-commit hook refuses an index that has drifted from the shipped stages.
- What the checker found on first run (all real): the `0x4FFB04`/`0x4FFF04` rank-up
  banner rows were missing from any list; the 目半->KOMI record (`0x4E9CF4+0x100`) sits
  inside the komi digit family still marked open (`0x4E9A74+0xA00`) - split; the tab
  stage writes 2 bytes at `0x4F597D`, 3 bytes before the declared block (the pass-14
  skew); the marquee message B payload starts `0x4FDCAC` but only `0x4FDEAC+0x500`
  changes; the link-dialog atlas declared at `0x3C2D00+0x1B00` overlaps the *painted*
  options labels at `0x3C2064-0x3C2FA4`, i.e. one shared chrome/label atlas
  `0x3C2044-0x3C4800`, so the open range is now `0x3C2FA4+0x185C` with the overlap noted.
- `tools/p6_gfx.py` (OBJ tilemap render): read the flip bits at bit 10/11 (4bpp) or
  12/13 (8bpp) and honour the per-tile 4bpp OBJ palette bank (attr bits 12-14) when a
  palette dump is given; tile index is 12-bit for 8bpp. The old code ignored the bank,
  which is why the pass-26 OBJ probes rendered the wrong ink colour.
- `python3 -X utf8 tools/check.py`: 39 passed, 1 skipped.

