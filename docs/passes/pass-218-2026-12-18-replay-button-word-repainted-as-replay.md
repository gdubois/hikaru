## Pass 218 (2026-12-18): replay button word repainted as replay

## Ask
The EN GAMES page (record-replay list, route `tools/routes/record_games.txt`, proof
frame f10400) draws its replay button label as CJK: the JP source word is 棋譜再生
(4 glyphs), the EN cell reads as a 3-glyph garble (譜再生). Ledger:
`docs/passes/open-bugs.md` tail, 2026-12-18 "pass-217 surfaced, OPEN for fix".
Reference crops: `work/gfx/p217/s_fix/Hikaru_no_Go__English__gba_f010400.png` (EN),
`work/gfx/p217/s_fix_jp/` same frame (JP draws 棋譜再生).

## Mechanism (measured, not guessed)
The label is one contiguous 384 B ROM run at `0x4deb4c` - a 48x16 canvas as 12 8x8
4bpp tiles, re-uploaded verbatim every frame (VRAM 0x111C0 bytes == ROM run bytes at
f10400, objmap). The EN corruption is **not an atlas mis-mapping**: `patches/gfx_kifu.tsv`
(pass-92 wave, the GAMES/SAVE/END button stage) carried 13 rows whose write ranges fall
inside this run (original row offsets 5106645, 5106649, 5106651, 5106661, 5106665,
5106676, 5106679, 5106764, 5106771, 5106777, 5106781, 5106796, 5106813) that partially
blanked it: tile 4 (screen col 0 row 0) zeroed outright, tile 5 zeroed except stray
`0x70 0x77` nibble pairs at 0x4debfe-0x4dec06, and three more rows zeroing the tile 9/10
band leaving a stray `0x77 0x77` pair at 0x4dec72-73. A half-finished blanking of the
first glyph's tiles against a verbatim-copy engine reads as the garbled 譜再生. No stage
other than gfx_kifu ever wrote the run (grep of `patches/*.tsv` for 51065xx-51068xx).

## Repaint
- Term: glossary.md row 50 maps 棋譜 -> GAMES with candidates KIFU/REPLAY; the button
  replays the selected record -> **REPLAY** (action term), uppercase like the page's
  END/GAMES labels.
- Font: the page's narrow half-width face = the repo GLYPHS 5x7 caps at pitch 6 (measured
  on the EN page: END glyphs 5 px wide, pitch 6, `work/gfx/p218/en_end_8x.png`).
  REPLAY = 6*6-1 = 35 px wide, centred in the 48 px cell (canvas cols 6-40, rows 4-10):
  fits with 13 px to spare - **no TRANSLATION-RULES fitting-ladder step needed**.
- Ink: window palette index 7. Measured ramp on this window idx 3..7 = 222, 231, 239,
  247, 255 on-screen; the JP word core and the END label both read 255 -> idx 7. (The
  pass-211 "OBJ palette group 0" indices are the marker window's, not this one's: idx 3
  rendered 222 here, dead lead.)
- Tile-to-screen mapping: objmap row-major - obj#23 (32x16) supplies screen cols 0-3
  (tiles 4-7 row 0, 8-11 row 1), obj#22 (16x16) cols 4-5 (tiles 0-1 row 0, 2-3 row 1);
  left pixel of a nibble pair = low nibble. Verified by the first scratch shot: the word
  landed upright and legible with no remap.
- Painter: `tools/gfx_replay_label.py` (render -> tile encode -> TSV/scratch/preview,
  round-trip self-check), stage row `patches/gfx_replay_label.tsv` (one row,
  0x4deb4c+0x180, old = JP base bytes), registered in `tools/stages.py` +
  `tests/test_stages.py` FROZEN_ORDER. Tests: `tests/test_gfx_replay_label.py` (nibble
  order, per-cell tile placement, fit/centre, shipped-row vs painter) - 4 tests green.
- `patches/gfx_kifu.tsv`: the 13 dead blanking rows above removed. They were the only
  bytes gfx_kifu wrote inside the run, superseded by the whole-run repaint; removing them
  also makes gfx_kifu's write-set disjoint from 0x4deb4c+0x180, which the text-index
  overlap gate requires (its row `gfx.kifu.buttons` claims `*` = the whole stage write
  set, and catalogue rows are append-only this run).
- Catalogue: `docs/text-index.tsv` row `gfx.games.replay` appended +
  `docs/text-index.md` regenerated (`tools/textindex.py --md`), slice extended by Main
  2026-12-18 (row-append only). `tools/textindex.py --check` GREEN.

## Proof
- EN, working chain with the stage's exact bytes (`work/gfx/p218/scratch_label.gba`,
  EN build + the 384 B run replaced), route shot f10400 ->
  `work/gfx/p218/s_label/scratch_label_gba_f010400.png`; 8x crop
  `work/gfx/p218/s_label_btn8x.png` read with vision: **"REPLAY" legible in pure white
  (255 core), 5x7 narrow caps at pitch 6, 35 px centred in the 48 px window, no CJK ink,
  glyph metrics matching the page's END label**.
- JP pair, same route on `rom/Hikaru no Go (Japan).gba` ->
  `work/gfx/p218/s_jp/Hikaru_no_Go__Japan__gba_f010400.png`, 8x crop
  `work/gfx/p218/s_jp_btn8x.png`: button unchanged, 棋譜再生 (the stage is EN-pipeline
  only; shot confirms the JP art path is untouched).
- Full-stage scratch `work/gfx/p218/scratch.gba` (sha1 b41a868f17aa192d8acdf54f69e408f87e4e20b4)
  builds clean (drift assert passes: the row's old matches the JP base bytes at apply
  time). **Dead lead:** its f10400 shot is a black frame and the route hangs mid-way -
  the known open blocker "the record scene renders black on any new-chain artifact"
  (open-bugs.md, 2026-12-16 wave). Control: `work/gfx/p218/scratch_nolabel.gba` (same
  build with the run reverted to base bytes) black-hangs identically -> not this stage;
  the byte-equivalent proof above rides the working EN chain instead. Frames 100/1000 of
  the scratch boot and run normally (`work/gfx/p218/s_scratch2/`).

## Gates at hand-off
- `pytest tests/test_gfx_replay_label.py tests/test_stages.py tests/test_textindex.py
  tests/test_gfxpatch.py -q`: 22 passed, 1 failed =
  `tests/test_gfxpatch.py::test_no_stage_row_matches_neither_side_of_the_built_rom`
  (expected red: the shipped build still holds the pre-stage bytes at 0x4deb4c; goes
  green on the coordinator's join build). Not weakened, not deleted.
- `tools/textindex.py --check` GREEN; `docs/text-index.md` regenerated.
- Untouched: `docs/passes/open-bugs.md`, `docs/status.md` (coordinator owns them). The
  2026-12-18 open-bugs item for this button is addressed by this pass; closing it is
  the coordinator's call at join.

## Dead measurements / dead leads (for the next prober)
- Decoding the JP word's tiles and comparing layer-vs-screen at f10400 disagrees past
  screen col 3: the 4-glyph word's glyph boundaries are not tile-aligned (4 glyphs in
  48 px), so tile-decode-vs-screen alignment is not a usable layout check here; the
  empirical scratch shot is.
- Palette indices from the pass-211 kifu-marker probe (group 0: 1=188, 2=220, 3=252)
  do not transfer to this window: measured ramp here 3..7 = 222..255.
- mgba_run on the new-chain scratch hangs past ~f5000 on this route (same open blocker);
  budget shots on the working chain, not on new-chain artifacts, until ring D1/D2 is
  re-proven.