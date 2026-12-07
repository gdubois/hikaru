## Pass 95 (2026-12-06): the text audit becomes a tool, and the Whites arrive without a repoint

## What was asked

Review the cohesion, coherence and rule-adherence of ALL shipped text (v0.3 included), fix what is
found, and keep the tooling so the next game does not start from zero.

## The tool

`tools/textreview.py` scans the merged text corpus (`script.tsv`, `untranslated.tsv`,
`compliance.tsv`, merged by offset with the later stage winning - a compliance override of a
script-translated string must not be double-counted) and reports seven rule families:

| family | count | meaning |
|---|---|---|
| wb | 1130 | bare W/B tokens; glossary wants White/Black |
| variants | 1 | seperated/seperate spelling |
| case | 3 | ALL-CAPS or Title Case where sentences rule wants mixed case |
| sentence | 125 | first letter not capital / no terminal punctuation |
| punct | 19 | space before punctuation, double space |
| stray | 2 | leftover whitespace artefacts |
| nameorder | 0 | surname-first full names (rules want given name first) |

`--patterns` prints distinct wb templates with counts; `--check` exits 1 on any finding.
The fixture test (`tests/test_textreview.py`) pins each family, including names split by the
newline token (`TouyavAkira` is caught: the scanner normalises `v` splits before matching).

## What was fixed

- **W/B -> White/Black, 60 strings** in the tsumo-explanation family (`W cannot escape no
  matter↓what.`, `If W plays here, B dies with↓only 1 eye.` and kin). Shipped through
  `text/compliance.tsv` first, then moved to `text/script.tsv` by regenerating the map from the
  build (`tools/scriptmap.py`): a regenerated script.tsv declares every offset, so a compliance
  row duplicating one is an audit finding ("record declared twice"). Compliance keeps only the
  rows for strings no other TSV declares (the v0.3-side fixes, e.g. Tsutsui `0x275f86`).
- **Four rows could not go in as plain expansions**: `0x67340` (`W %s`, 8-byte field) stays W/B -
  relocation through this pointer table garbles the render (Resume-here block, measured with
  bisect builds); `0x28860f`, `0x299212`, `0x2b8612` were reworded to fit their fields byte-wise
  (`White can't escape↓anyway.`, `... dies with↓1 eye.`, `Black plays here, avoids↓capture &
  kills White.`) so the batch carries zero repoints. Repoints are the suspect path; this batch
  does not touch it.
- **nameorder: zero shipped violations.** Every occurrence in the built ROM is Western order
  (`Akira Touya` x5, `Hikaru Shindou` x2, `Akari Fujisaki` x2), splits included. What a reader
  saw as violations was the jp audit column of `compliance.tsv`, which keeps the pre-fix string
  verbatim so the stage gate can prove the row; the header now says so in four lines.

## Traps paid for here

- `read_tsv` demands five columns: a fitting-table row without the trailing (empty) ptr column
  aborts the whole insert.
- Fit is cp932 BYTES, not characters: `↓` is two bytes, so a char-count fit list silently
  under-counts and the insert then repoints - the path this batch avoids on purpose.
- `tools/audit.py` fails on a row declared in two stage TSVs and on an undeclared write: move
  rows between TSVs as one change, rebuild, re-check.

## Verification

`build.py` -> sha1 `f7ec78482b0653e16957a848eddb63cbc36e8c40`, free `0x7fc78b` (unchanged: zero
repoints). `tools/check.py` 322 passed / 6 skipped. ROM greps: `seperated` 0, `Touya Akira` 0,
`Shindou Hikaru` 0.

## Queued, not done

- stone-count notation (`1W cannot escape↓due to net.` and kin) and the diagram-label `at B`
  row: need rewording inside the field or a proven relocation path.
- sentence-case and punctuation families: bulk compliance pass, queued in status.md.
- `W %s` / `B %d`: only after a relocation render is re-proven (Resume-here block).