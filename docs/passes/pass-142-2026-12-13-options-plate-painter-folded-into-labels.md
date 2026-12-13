## Pass 142 (2026-12-13) - options plate painter folded into labels

## What landed

The options plate (RENAME / ERASE DATA / END) is repainted by a painter tool instead of byte
surgery: `tools/gfx_options_p142.py` renders the ERASE DATA word from the committed font,
clears the stray kana-era fragments in the word band, fills the RENAME dither-line hole
(tile 0x8A row 0) from its neighbour, and repoints the vacated word-tail cells plus the
top-band cell 18 (stray A-glyph tile 101) onto the cell maps. The painter emits stage rows
`patches/gfx_options_pass142.tsv`.

Those rows overlap `patches/gfx_labels.tsv` at 67 offsets (the charbase word tiles and the
tilemap blob windows), which the collision gate forbids as two writers. Instead of cutting
over, `tools/gfx_supersede.py` folds the later stage's overlaps into the earlier stage at
byte level: for each intersecting pair it asserts the later row's old side equals what the
earlier row leaves on the build chain (a broken chain exits without writing), overlays the
later bytes onto the earlier window, and deletes the folded later rows. A 2-byte repoint
inside a 32-byte blob window merges inside that window; a same-range charbase row replaces
the earlier new side wholesale. Untouched rows keep their bytes verbatim. 67 rows folded;
the one repoint with no labels row to merge into (top-band cell 18, `0x33D3D0+0x2`) stayed
in the p142 stage and is catalogued as `gfx.options.tilemap.pass142`.

Catalog: `nameentry.8char` (row-table half-width conversion) moved to status **open** with
no stage - the stage TSV and build wiring were drafted in pass 141 but never landed, and the
catalog must not reference a missing path. `docs/re/name-entry.md`'s "pass 141 landed"
section retitled to the truth: proposal, not landed.

## Platform gate fixes (pre-existing, native Windows)

`check.py` was red on native Windows for two platform reasons unrelated to this pass:
`tests/test_release.py` searched the dry-run plan for slash-joined `tools/check.py` while
`release.py` prints `os.path.join` (backslashes on Windows) - the test now normalises
separators. `tests/test_mgba_state.py` ran the mGBA runner, which needs the Linux-only
vendored bindings (`tools/mgba-build/mgba-shim.so` preloaded via LD_PRELOAD) - the module
now skips when `mgba._pylib` cannot be found. Emulator gates (smoke, battery) run under
WSL; check runs green natively (411 passed / 9 skipped).

## Gates

- check green: 411 passed / 9 skipped (was 403/8 at v0.7.9; +9 tests from the two new tools).
- build `89c1b86446a2a252394aa32b845306e285b2ae71`; the fold is byte-preserving - the build
  sha1 is identical before and after folding.
- battery: 21 screens, options DIFF 4981 px vs the JP base (the repaint); all other rows
  as expected. 8x crop sheet `work/qa/shots/options_plate_8x.png` vision-read: apexes
  filled, underlines continuous on all three rows, no strays, no dither hole.
- smoke green under WSL.

## Dead measurements / traps paid for

- supersede v1 compared hex-char counts against byte offsets (`bend = off + len(new)` on a
  hex string): every overlap mis-sliced and the width assert fired. Offsets are bytes;
  hex sides are 2 chars per byte.
- supersede v1 rule "delete the superseded row, keep the later one" loses bytes when the
  later row is a subset of an earlier window (the 2-byte repoint inside a 32-byte blob):
  the merged window must keep the earlier bytes outside the overlap. Merge, don't cutover.
- supersede v2 re-emitted every superseded row lowercase, rewriting untouched rows' hex
  case. Only merged rows are re-emitted.

## Open after this pass

- NameDisplay slice (`work/gfx/p142/display_report.md`, untracked): the name band's live
  render trigger is dead upstream of the display slice in EN (blank for every content
  variant while JP renders live); the record row already renders ASCII narrow and clean,
  so no display-code change is needed there. Input-side regression found: EN `0x1aa9c`
  (the B-delete char's SJIS literal `8140`) is zeroed by a landed stage - B-delete writes
  0x0000. Proposal D1 (composer fill-stride hygiene) runtime-proven on a scratch copy but
  not landed. The 5-char cap itself is still unpatched (GuardTrace probes stand).