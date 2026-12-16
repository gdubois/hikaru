# Pipeline vocabulary

One line per noun the passes, `docs/status.md` and the RE notes lean on. These files define nouns;
`glossary.md` defines translation terms and `tools/README.md` defines tools. Where a noun carries two
senses in the corpus, both are listed.

- **stage** - one `patches/gfx_*.tsv` file: a single painting pass `build.py` applies, in `GFX_STAGES`
  order.
- **stage TSV** - the rows of a stage: contiguous ROM runs (offset, old bytes, new bytes); no two rows
  claim the same bytes (`gfx_stagescan.py` gates that).
- **cell** - one 8x8 tile position in a BG tilemap: the unit a repaint addresses on screen.
- **cellmap** - a drawn word/label mapped to its on-screen cells as OFF-x-y pairs (`gfx_wordmap.py` from
  a sentinel log); partial and internally inconsistent on some screens (pass 133).
- **run (text)** - a contiguous Japanese string run in the text tables (`untranslated.md` counts them).
- **run (TSV)** - a contiguous span of ROM bytes inside a stage TSV (`gfx_diff2tsv.py` emits them).
- **band** - a horizontal strip of the tilemap that draws as one visual unit (the options underline band
  at y53); repaints treat its cells together.
- **slot** - one 8x8 tile position in a charbase atlas; repaints write slots, and slots shared with
  untouched art are preserved pixel-for-pixel.
- **charbase** - the ROM-side tile atlas drawn text and plates borrow glyphs from; distinct from the
  tilemap, which only places tiles on screen.
- **atlas** - the shared-package tooling family over charbases (encode/decode, grid layout, halfwidth).
- **plate** - the drawn background panel art behind a screen's labels (the options plate); repainted by
  the plate painter as one unit, not per glyph.
- **op stream** - the per-frame chain of dispatcher calls; an op-stream trace records which handler runs
  on which input, traced from live frames.
- **scene loop** - the update loop of the active scene that selects which input update runs each frame
  (the selection a pin must catch: `cmp r4,#3` @ 0x0800104A stops invoking the name-input update).
- **keypad dispatch** - the key-press dispatch and handler table at 0x1A988 (state machine; the state-4
  write path is where committed characters land).
- **route** - a key-sequence file `tools/routes/<name>.txt` that drives the emulator to a screen.
- **battery** - the screen battery (`tools/qa_shots.py`): every routed screen shot on the base JP ROM and
  the build, printed SAME/DIFF under a sha1 header.
- **pair sheet** - `docs/re/graphics/<name>_pair.png`: the JP control shot and the EN build shot of one
  frame, side by side; the reviewer's primary evidence.
- **cold run** - a run from power-on through a route's keys; a savestate warp proves only what a record
  would draw, a cold run proves the screen.
- **pin** - to fix a value or address once from live state (sentinel/savestate) and treat it as the
  authority, replacing static inference.
- **falsified** - a claimed mechanism a probe showed false; recorded in passes/status so later sessions
  do not re-chase it.
- **ink box** - the measured bounding extent of a drawn label's non-background ink; fit is judged against
  it, not against box numbers.
- **palette bank** - a 16-color RGB555 palette in ROM/OAM (16 colors, 5th-gen RGB555); dumped as
  `palette:0:1024`.
- **repoint** - to change a pointer record so it reads relocated or repainted data instead of its
  original target.
- **warp** - `tools/mgba_warp.py`: load a savestate snapshot to reach a mid-game scene; the state freezes
  RAM, not ROM, so it is looker-only.
- **sentinel** - `tools/sentinel.py`: maps many windows per boot to exact screen boxes.
- **label token** - the marker characters wrapping speaker names in `text/script.tsv` rows (pass 126: the
  classroom speaker's white is carried by a token in the string).
- **seam** - the boundary between this repo and the shared package; `docs/re/seam.tsv` +
  `docs/re/tool-seam.md` are the inventory and the per-tool stay verdicts.
- **scratch ROM** - a subagent's patched copy (`work/gfx/pNN/scratch.gba`): proof before the coordinator
  builds; a live subagent never writes `build/`.
