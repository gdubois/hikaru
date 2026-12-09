## Pass 117 (2026-12-09): the apex dash is a jp remnant and a solid marker block hides which record a cell uses

**The complaint:** on the options screen the top of the A in ERASE DATA / RENAME is missing
(`erase_data.ss0`, raised four times). User rulings this session: fix it once and for all,
with real tooling and real test coverage first.

**What the letters actually are.** Not BG0 (plate), not OAM: BG2, 4bpp, charbase 0, map 0xF000
(`tools/bgmap.py --bg 2`, cold route `tools/routes/options.txt` f5300). The word glyphs are
VWF-placed 8x8 tiles whose ROM art lives in the atlas runs (pass 8: `docs/re/graphics.md`
§Options labels, ROM 0x3C2044-0x3C2F84); the stamp is `tools/gfx_bandtext.py`. The cap is 13 px
(DotGothic16 16 px bold, tracking 1, ink from x65), so one glyph spans three tile rows:
row y48 rows 5-7 (mask rows 0-2), y56 rows 0-4, y64 rows 0-1.

**The defect, decoded.** The apex record (e.g. 0x3C2D04 for the A of ERASE) holds a 2-px
*diagonal* dash at rows 5-7 - a leftover stroke of the JP kana (消去データ) at a palette index
outside the stamp's `--clear` list - while the English apex mask was never written, because the
tile map the pass-80 stamp consumed was ink-derived and the apex tile was blank in JP. So the
apex reads as a floating dash detached from the body: "the top of the A is missing".

**Tools written this session** (both committed, both pytest-covered):
- `tools/gfx_cellmap.py` - two-pass marker ROM: overwrite a ROM range with per-block solid
  palette pairs, shoot, read back per 8x8 window, combine the two passes into block indices
  (`write` / `read` subcommands).
- `tools/inkcheck.py` - renders the intended TTF mask (`line_mask`, bold) and diffs it against
  either a shot crop or shipped tiles from a ROM+cell map; per-px missing/extra report, exit
  gate. `tests/test_inkcheck.py` pins apex-row loss, dilation and the colour mode.

**The traps, so nobody repeats them:** inside the marker range every record is solid, so a
window's modal index proves only that the cell's record is *in range* - it cannot say *which*
record the tilemap cell uses. And a bgmap verbatim match is not a source-of-truth: the f5300
dump shows the word tiles' only map entry sitting off-screen, so bgmap's rows and the PPU's
actual map disagree somewhere. Ground truth is the VRAM dump read directly - map entries at the
BGCNT map base, tile bytes at charbase + idx*32 - confirmed against the shot by pixel diff.

**What landed (and what it proved).** The apex re-stamp went into `patches/gfx_labels.tsv`
(the 38 touched offsets are owned by it; `test_shipped_stages_do_not_collide` forbids a second
stage writing them) - and then died on measurement: a VRAM dump at f5300 matches the **0x5EC**
copy of every word tile verbatim and matches nothing at 0x3C2, and shots of the stamped and
unstamped builds are pixel-identical. The 0x3C2 atlas is a decoy on the options screen; the
live source pass 80 actually wrote is 0x5EC. The fold was reverted, the build is byte-identical
to v0.7.5 (`fe9c0c90…`), and the user-visible state is unchanged: DATA's A-top is still missing.
The session's durable gains are the tools and the traps: `gfx_cellmap.py`, `inkcheck.py`, the
`gfx_bandtext` coverage assert (which fired on the first live-map attempt and is why the next
attempt stops early instead of shipping garbage), and two recorded falsehoods - marker decode
inside a solid range proves range membership only, and "the copy bgmap matches verbatim" must
be confirmed against a VRAM dump before any byte is written to it.

**Open (the real fix, and the probe that will find it).**
1. DATA's A-top: stamp the live records. The live cell map is `tools/bgmap.py --bg 2`
   (`@0x5EC…` per cell), but its rows disagree with a direct read of the VRAM map: at f5300 the
   E-glyph tile (idx 0x20F) has exactly one map entry in all of VRAM, 0xF3DE = BG2 cell (15,15)
   = screen (192,192), outside the viewport - yet the word is on screen. So the word layer is
   not addressed by the BG2 map at those pixels at all (a second map/scene load, or a direct
   tile write), and every cell map derived from bgmap's rows is suspect. Next probe: dump the
   map region per scene load, or toggle each BGCNT enable bit with an IO-capable tracer and
   diff shots to find which layer owns screen (65,55); only then stamp, and render-prove.
2. RENAME's stray dash right of the final E (pre-existing since v0.7.5, JP remnant): same
   clear-then-stamp against the live records, one cell.
3. `gfx_bandtext.py --thicken` and the coverage assert only guard the `--text` path; a thicken
   run on a stale map still slips through. Extend the assert to both paths when 1 lands.

**Gates.** `tools/check.py` green on the reverted tree; `tools/smoke.py` ok (build bytes =
v0.7.5, unchanged on screen); options shot f5300 crop 56:8:208:120 recorded as the baseline the
next attempt must beat.