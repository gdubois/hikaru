## Pass 71 (2026-11-27): the dead mode-plates dropped; the release becomes a v0.3 addendum

### Scope
Finish the ruling-36 art half (blank the three dead 平仮名/片仮名/英数字 button plates on the
LIVE A-Z-mode keypad), then repackage the patch as an addendum to upstream v0.3 and publish,
per the user's instruction.

### The live button row is raw tiles, not the blob the pass-70 paint touched
The pass-70 engine patch made the engine compose the A-Z-mode row from art operand
`0x083E9044` - a second HG-04 record (header at 0x3E9044, 181 blocks). A tile-aligned zeroing
sweep at f4600 (`work/qa/p71/azart_sweep.txt`, `mgba_sweep.py --step 0x20`, boot mode only -
the only mode the patched engine reaches) mapped every live tile: label/plate tiles
0x3E90E0-0x3E94F0, divider chrome 0x3E2BF4-0x3E2E34 (pairs per tile row), x112 edge column
0x3E2814/0x3E2834. Blanked to modal face: `tools/gfx_platedrop.py` -> `patches/gfx_platedrop.tsv`
(886 B / 122 runs). The pass-12 `patches/gfx_namebuttons.tsv` (it painted the kana-mode blob,
0 references after pass 70) is deleted; `tools/gfx_labelpaint.py` and its sweep log stay as
probes.

### Dead ends, do not re-derive
- Panel outlines survive every sweep: 0x2CE900-0x2D1000, 0x3E0000-0x3EA000 (+0x20 offset grid),
  0x354000-0x354600 (the shared UI tileset vramfind points at), 0x68000-0x69400. The partial
  BG-map decode at scroll (0xB8,0xB8) is noise. The outlines are engine-drawn panel furniture.
- Repointing the body art operand 0x083E9044 -> 0x083E3324 (the pass-70-lettered kana-mode
  setA) draws at the wrong anchor: the body record carries the position, shifting the blob's
  header byte 0x3E332F does nothing (cand6/cand7). Engine slice, not data.
- Lettering OK over the confirm cell ghosts: the 決定 tiles are double-drawn (glyph ink at
  y144-151 and y148-155); any FONT6 lettering shows twice (cand5, `work/qa/p71/ok_cell.png`).
  The JP 決定 label is kept intact (tiles whose sweep bbox reaches x212+ are excluded from
  LABELS). An English confirm label is an engine-side art swap.

### Cutover
- `build.py` GFX_STAGES: `gfx_namebuttons.tsv` -> `gfx_platedrop.tsv`.
- `tests/test_gfx_namebuttons.py` -> `tests/test_gfx_platedrop.py` (runs stay inside the
  sweep-mapped windows; the emitter had a run-merge bug - old_hex was one byte for multi-byte
  runs - fixed while wiring, caught by the build's length assert).
- `docs/text-index.tsv` `gfx.namebuttons` row repointed to the new stage+spans; `--md`
  regenerated; `docs/re/seam.tsv` test row renamed; `docs/re/name-entry.md` §"What remains
  for ruling 36" rewritten; `docs/re/graphics.md` stage list updated.

### Verification
`build.py` clean (build sha1 `a6296d8fc27e89c2bc713c490deb140233e8dafa`); `audit.py` 0
findings (2114 gfx runs); `textindex.py --check` 94 rows green; `check.py` 167 passed
6 skipped; battery 22 screens: `name_entry` 10516->11648, `name_warn` 10010->11142, all
other rows unchanged; `smoke.py` clean.

### Release repackage (user: "release asm only at my request" -> addendum model)
Our full BPS embeds upstream v0.3's copyrighted text bytes. The published artifact is now
`dist/hikago_en_gfx_addendum.bps` (69,483 B, self-verified): base = JP dump + v0.3 text patch
(sha1 `6fa52f27…`, built as `work/qa/addendum/v03.gba`), result = our build. README rewritten
(install = your dump -> v0.3 from the RHN page -> our addendum; or build from source, which
chains both automatically).
