## Pass 171 (2026-12-15): b09-b11 fold lands the gap rows; decision 50 rules slots vs drift; the token-stray fix

## What landed

- **b09 (405 rows) + b10 (101 rows)** folded as replace rows; **b11 (471 rows)** folded as 384
  replace + 72 appended gap rows (`tools/retrans_merge.py --gap work/retrans/batches/b11_full.tsv
  work/ret/b11r/b11.tsv` after splitting the batch by corpus membership - `b11_full.tsv` is NOT
  gap-only: 384 of its addrs already exist, so both the positional batch mode and a pure `--gap`
  call reject it; the split files live in `work/ret/b11r/replace.tsv` + `gapfull.tsv`/`gapout.tsv`;
  the gap fold is `tools/gapfold.py --rom BUILD --base JP_ROM --gapout ... --corpus ...`).
  Of the 87 gapout addrs, 15 drop: 4 compliance collisions and 11 records an earlier pass repointed
  away from the JP address (no live cell reaches it; the live string is already English elsewhere).
  The 72 kept rows carry max_len 0 (repoint path), ptrs = the live cells scanned in the built ROM,
  and the jp column = the record's bytes in the BASE JP ROM - not the batch's xml variant (which
  drops trailing punctuation: 0x2d5800 loses its 。) and not the built ROM (v0.3 translated 85 of
  the 87 in place, so the built address holds EN; RT3's en replaces it through the repoint and
  orphans the v0.3 in-place string). Corpus 3637 -> 3709 rows. Build sha1
  `855508c4fb10526624022951c8ba3437bd1b4909`.
- **b11 re-pass (RT3)**: the delivered b11 carried no ↓ markers although its JP source has 75 across
  66 rows; b01-b10's policy is EN mirrors the JP break exactly. Re-pass changed only the 66 arrow
  rows (EN ↓ = 73; two documented omissions: a JP break before content the truncated EN cell drops,
  and one where an `@NEWLINE@` token already breaks). Rulings accepted as delivered: ruby-internal
  JP ↓ (kanji+furigana pairs) place one ↓ before the EN term markup; mid-word ↓ at the analogous
  auxiliary|main-verb split; reordered clauses at the EN word-order boundary.
- **Decision 50**: confirms decision 48's eleven whitelisted display slots (黒/白 leading spaces,
  パス case, 半目 `.5`) - a first pass at unifying them was reverted when the jp-column pointer test
  caught that 0x68418's JP string carries a trailing 0x20 in the ROM; 0x68418 `Name ` and 0x68e00
  ` Right` both keep their JP-mirroring whitespace. 急所 stays `key point` (shipped majority);
  RT3's `vital point` rejected. Glossary gained the 急所 row + the b11 wave-2 term row.
- **Compliance**: uniqueness sweep re-run shows only decision-48/49 groups divergent (the inline
  sweep's one extra "group" is the nine empty-JP symbol rows collapsing under one key - an artifact,
  not drift). textreview binding went 116 -> 0: 13 W/B tokens waived as record-capacity (every one
  `--fit` NO - White/Black overflows the slot; decision 49 capacity family), one genuine stray
  fixed (0x270769 `Huh? ...The` -> `Huh?...The`, corpus ellipses attach), and the stray rule itself
  fixed: `strip_tokens` substituted engine tokens with a space, so `amazing, @NAME@!` read as
  `amazing,  !` and fired stray on 100+ clean dialog rows - tokens are visible glyphs, now
  substituted with their inner name; regression test in tests/test_textreview.py.

## Dead measurements / leads

- Merging a gap batch through the positional batch mode fails `addr not in any corpus` - gap rows
  have no row to replace; `--gap` alone fails `already a corpus row` on the 384 replace rows.
  Split first.
- The first gap-row shape (off = JP addr, max = len(jp), ptr = xml slot, jp = xml variant) fails
  tbl_validate on the base ROM: the xml jp drops trailing punctuation, and the xml slot is not the
  live cell wherever an earlier pass repointed the record. The row shape above is what passes.
- Dropping the rows v0.3 translated in place (live bytes != base bytes) is wrong: those records
  still need RT3's en; the base ROM is the only place their JP string survives.
- Comparing a fixed byte window (addr..addr+64) built-vs-base straddles the NUL into the neighbour
  record and flags untouched records as translated; compare the NUL-terminated string itself.
- The inline duplicate-JP sweep must skip empty jp cells; nine button/symbol rows share one key.
- Auditing waivers by addr instead of lineno would be more durable, but waivers.tsv is lineno-keyed
  by design; the 13 new wb waivers pin linenos 485-1100 and will need re-pinning after any insert
  above line 485.

## Gates

build `855508c4…`; textreview --check 0 binding unwaived (115 findings, 34 waived); audit 0
findings; uniqueness sweep 18 divergent dup-jp groups, all whitelisted by decisions 48/49; check
449 passed / 9 skipped; smoke green through WSL (native Windows cannot launch the Mesen AppImage,
docs/skill-gotchas.md).
