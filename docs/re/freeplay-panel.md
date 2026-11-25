# Free-play in-match side panel (pass 52)

The right-hand column of the free-play board screen (x176-240, y0-160): a `GAME`/対局 title, the
opponent avatar, then two identical player boxes, each with a name row, an `アゲハマ` label row, a
`モクスウ` label row, and their value cells (`0`, `OFF`). Nothing is painted yet in this column
except what v0.3 already shipped (see §Already shipped).

All of this was measured cold - `tools/routes/freeplay_side.txt`, screenshot at f14000. Two boots of
the same ROM differ by 0 px there (`mgba_sweep.py` prints `cold boot reproducible, 0 px differ`), so
every claim below is a causal ROM->pixel result, not a byte match. The state-based lookers
(`ss_obj.py`, `work/gfx/p52/sideinv.txt`) were the source of the two earlier wrong claims; see the
warp gotcha in `docs/skill-gotchas.md`.

## Reach

`tools/routes/freeplay_side.txt` - hub -> go salon -> 9x9 board vs 藤崎あかり, then idle. The panel
is a permanent part of the board screen; it needs **no** SELECT press, no tab probe and no
savestate (the earlier assumption that it was a sub-window of the SELECT action bar is wrong - the
SELECT bar is a different overlay, `docs/re/graphics.md` §bar words).

    export LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so
    python3 -X utf8 tools/mgba_run.py "rom/Hikaru no Go (Japan).gba" \
        --route tools/routes/freeplay_side.txt --frames 14000 --shot 14000 --shot-out work/gfx/p52/p52

JP vs verified build at f14000 (`work/gfx/p52/p52_pair_full.png`, JP | EN): 268 px differ over the
whole frame, 124 of them inside the panel column - and they are exactly two elements: the title
(y1-12, x196-219) and the name row (y71-77, x194-231). The label rows are byte-identical: still
Japanese.

## Layers, and what feeds each

Two independent sources, both proven:

1. **Linear canvas pool, ROM `0x3AA780`-`0x3AC3FF`** - the plate, the separators, the avatar frame
   and the **baked label kana**. 0x200 per 8 screen rows of the 64 px column:
   `0x3AAC00`->y64-72, `0x3AAE00`->y72-80, `0x3AB000`->y80-88, `0x3AB200`->y88-96,
   `0x3AB400`->y96-104, `0x3AB600`->y104-112, `0x3AB800`->y112-120, `0x3ABA00`->y120-128,
   `0x3ABC00`->y128-136, `0x3ABE00`->y136-144, `0x3AC000`->y144-152, `0x3AC200`->y152-160.
   160 of the 192 0x20 windows in `0x3AB000`-`0x3AC400` move panel pixels
   (`work/gfx/p52/sweep_labelcells.log`); each moves exactly 32 px inside one 8-px-wide column.
   The packing is *not* a plain 4bpp tile sheet - see §Paint plan.
2. **Shared kana/latin font, ROM ~`0x6D000`-`0x6F4FF`** (duplicated at `0x70A00`-`0x718FF`), pushed
   into OBJ VRAM at runtime; 8x8 4bpp, OBJ pal bank 3. Only the *engine text* cells come from here:
   the name row and the value digits/`OFF`.

OBJ table at f14000 (`tools/objmap.py` on the cold dumps, `work/gfx/p52/cold_obj.log`) - entries
#24-#44, all 8x8 4bpp pal 3:

    y71  x193,201,209,217,225   tiles 0x2C0-0x2C4   runs 0x8303C 0x7AC1C 0x6F2DC 0x6F3FC 0x6FBDC   (name)
    y87  x209,217,225           tiles 0x2C7-0x2C9   no run, no run, 0x6E8DC                        (value "0")
    y103 x201,209,217,225       tiles 0x2CD-0x2D0   no run, 0x6ECBC/0x70BFC/0x717DC, 0x6EB9C x2
    y116 x193,201               tiles 0x2C5,0x2C6   0x6F2DC x2                                     ("OFF" letters)
    y132 x209,217,225           tiles 0x2CA-0x2CC   as the y87 row                                  (box 2)
    y148 x201,209,217,225       tiles 0x2D1-0x2D4   as the y103 row                                 (box 2)

Screen ink boxes measured on the JP f14000 frame (bright pixels, x measured excluding the x176-181
frame column):

    name row 1      y69-77   x194-231
    label row 1     y80-88   x182-215   アゲハマ   (4 kana, 8 px pitch)
    value "0"       y88-100  x222-232
    label row 2     y96-110  x182-214   モクスウ   (3 kana)
    value "OFF"     y112-124 x204-236
    name row 2      y121-124 x194-201   (empty profile name: two あ)
    label row 1'    y125-133 x182-215   アゲハマ
    label row 2'    y141-155 x182-214   モクスウ
    value "OFF'     y155-160 x204-236

## Causal source proof (cold, zero-fill, one boot per window)

Commands: `tools/mgba_sweep.py ROM --route tools/routes/freeplay_side.txt --shot 14000
--from LO --to HI --step S` (prints only the windows that move pixels), and
`tools/patchdiff.py ROM --route ... --shot 14000 --patch NAME=LO:LEN ...` (named patches, prints the
changed-pixel bbox; `--mask` prints the shape).

| window | result | reading |
| --- | --- | --- |
| `0x63D5F0:0x3C0`, 30 windows step `0x20` | **0 px** | claim A's "kana sheet at 0x63D5F0, tiles 0x2C0-0x2D5, pitch 0x20" is dead. Its tile numbers are the *OBJ VRAM* slot indices, which is exactly how the byte match fooled it. |
| `0x3AC5A0`-`0x3ACE80`, 7 windows step `0x200` | **0 px** | claim B's "second copy" is dead. |
| `0x3A73B4:0x200` | **0 px** | claim B's second ROM copy is dead. |
| `0x3A5BA4:0x200` | 14694 px, bbox (8,8)-(152,152) | claim B's first ROM copy feeds the **board**, not the panel. |
| `0x3AA780:0x200` .. `0x3AC200:0x200` | 400-6000 px each, bboxes exactly the 8-row band listed above | the live canvas pool is `0x3AA780`-`0x3AC3FF`. |
| `0x3AB000+0x200 , 0x3AB200+0x200` (label row 1 band) | 1008 px, (176,80)-(240,100) | the plate **and the label kana** go black together. |
| `0x3AB400+0x200 , 0x3AB600+0x200` (label row 2 band) | 978 px, (176,96)-(240,116) | same for モクスウ. |
| `0x6E8DC:0x20` | 32 px, (227,87)-(232,139) | font tile -> the `0` value cell in **both** boxes (OBJ #33/#36). |
| `0x6EB9C:0x20` | 56 px, (219,103)-(231,154) | font tile -> 4 value cells in both boxes. |
| `0x6F2DC:0x20` | 72 px, (194,71)-(217,123) | one font glyph used 3x (a name glyph + two `OFF` letters). |
| `0x6F3FC:0x20` | 19 px, (218,71)-(225,78) | one name kana, one cell. |
| `0x6ECBC:0x20`, `0x70BFC:0x20`, `0x717DC:0x20` | 0 px | the other identical copies of that glyph; the game uses the `0x6Exxx` one. |
| whole kana region `0x6D000`-`0x71800`, step `0x20` | hits only in the rows above | **no font tile feeds the label kana** -> the label kana are canvas art. |

Verdict: **claim A wrong** (dead region). **Claim B half right**: the panel really is fed by a
linear canvas pool, but its offsets are wrong (`0x3A5BA4` = board, `0x3A73B4` and the
`0x3AC5xx` copy dead) and the live pool is `0x3AA780`-`0x3AC3FF`. The kana *labels* are baked in
that pool; the font region feeds only the engine-text cells (name, digits, `OFF`).

- Name row 藤崎あかり -> `Akari`, y71-77, engine SJIS name record (`gfx.hud.namelabel`,
  out-of-scope for a different reason; the build proves the OBJ text path renders **latin** glyph
  codes from the shared font).

- Panel title 対局 -> `GAME`, screen y1-12 x196-219 (changed JP->EN at f14000; glossary row
  `終局 | END / GAME`). Not part of this canvas pool - it lives above y16.
- Name row 藤崎あかり -> `Akari`, y71-227, engine SJIS name record (`gfx.hud.namelabel`,
  out-of-scope for a different reason; the build proves the OBJ text path renders **latin** glyph
  codes from the shared font).
- The value cells already read `0` and `OFF` in both languages (latin in the font): no work.

## Readings and wording candidates

| JP | reading | meaning | space | candidate | rejected |
| --- | --- | --- | --- | --- | --- |
| アゲハマ | agetama | prisoners (stones captured) | 34x13 px label box, 4 kana cells | `PRIS` / `CAPT` | `PRISONERS` (9 chars at ~3.8 px), `GOT` |
| モクスウ | 手数 mosuu | moves played / move numbers | 33x15 px label box, 3 kana cells | `MOVES` (5 x ~6.6 px) | `MVS`, `MOV` |

`text/script.tsv` renders アゲハマ as "prisoners" in 15 dialogue rows, so `PRIS(ONERS)` is the
glossary-consistent stem. モクスウ appears nowhere in the script table: its value is `OFF` (a
toggle, not a count), so the copy owner may prefer `MOVE #` / `MOVES: off` - flagged, not decided.
Note the panel has **no** アタマ row (the pass-50 note guessed one); the two label rows per box are
アゲハマ and モクスウ only.

## Paint plan (nothing painted in this pass)

1. Only the canvas pool needs art: 8 label boxes total (2 per player box x 2 boxes). Keep plate
   indices 8-15 and ink index 3 (the earlier index notes on this column; re-verify against the
   f14000 OBJ/BG pal dump with `tools/rgb555.py`).
2. **Decode the pool packing first.** Each 0x20 window feeds exactly 32 visible px in one 8-px-wide
   column, consecutive windows advance x by ~4 px and wrap every 8 columns
   (`work/gfx/p52/sweep_labelcells.log`, and the masks in `work/gfx/p52/patchdiff/`). So it is not a
   straight 4bpp tile sheet: it looks like half-cells / 4-px column strips. Probe with
   `tools/patchdiff.py --mask --patch p=LO:0x20:0x11` on a scratch ROM: a known byte pattern shows
   the bit layout directly. Do not write a stage until that mapping is written down.
3. Then re-encode the two label rows per box as English (font: whatever 6-8 px latin the pool's own
   letterforms use, or the kana-row pitch of 8 px/cell) and stage them as a `patches/gfx_*.tsv` the
   usual way, verifying with `tools/patchdiff.py --crop 176,60,64,100` against a scratch ROM under
   `work/gfx/` - never `build/`.
4. English fit: `CAPT`/`MOVES` at 8 px pitch fit the 34 px box exactly (4 and 5 cells; the box is
   4.25 cells wide, so `MOVES` needs ~6.6 px pitch or `MOVE`). At pitch 8 the pool's label rows are
   4 rows of canvas tall, so a 13-px latin cap-height fits with a 1 px descender budget.

## Next lever (not done here)

The value cells' glyph codes come from a per-frame sprite pass: writing OBJ tile VRAM
(`0x060158E0`, tile slot 0x2C7) traps at ROM `0x08005188` (LR `0x080050A3`), and OAM word2
(`0x070000F4`, entry #30 = `0x0EC6` = tile 0x2C6 pal 3) is rebuilt every frame at ROM `0x08006110`
(LR `0x08007F6B`) - `tools/ramwp.py` output. Those matter only if a future copy decision wants to
*replace the value wording* (e.g. print `OFF` as a word of its own); for the label rows nothing in
the OBJ path has to change.

## Pass 58: the in-match side panel lettered

**Packing decoded, and it is not a codec.** The pool is raw 8bpp: one byte per screen pixel, colour
index straight into the BG palette (the panel uses `0x38`-`0x5f`). A `0x20`-byte entry feeds one
**4-px wide x 8-row strip**, and the entries are in **diagonal column-pair order** - the pair of
screen columns a strip covers advances 1 every 2 entries, so x steps 4 px per *two* entries. That is
why every 4bpp tile model failed: the data has no planes, no tile index, no compression.

For the region `0x3AAE00` (`POOLS` in `tools/gfx_panel.py`), rendered at `(176, 72)`:

```
m = (offset - 0x3AAE00) // 0x200        band;  screen y = 72 + 8*m + r     (r = byte // 4)
k = ((offset - 0x3AAE00) % 0x200) // 0x20   entry;  s = byte % 4
k even:  G = k + (r % 2 == 0)                       V = 3 + (r + 1) // 2
k odd:   G = k + (0 if r == 0 else 1 + (r % 2 == 0))   V = 7 if r == 0 else (r - 1) // 2
         x = 176 + 4 * (G % 16) + s      (G >= 16 wraps: the band has 16 pairs, 64 px wide)
```

`gfx_panel.py --selftest` asserts the map is a bijection (5632 bytes -> 5632 distinct pixels,
x176-239 y72-159, `rcell` inverts `cell`); it is cross-checked against pass 57's `--mask` probe matrix in
`work/gfx/p52/patchdiff/`: the `0x3AB000`/`0x3AB200` staircase maps to x176-191 y80-87,
`0x3AA800` maps to the `GAME` plate, and `0x3AA980` to the avatar head, exactly as the masks showed.
One correction to §Pool above: it is 8bpp raw, not 4bpp, and the band is 16 column pairs (64 px), so
the plate spans x176-239 with no wraparound gap.

**Palette.** The plate is a vertical grey-lavender ramp: `0x5f` = light top edge, `0x4e`/`0x4d` =
body, `0x40` = dark bottom edge; the kana ink is `0x3f` (white). Zeroing a label window drops ink
*and* plate together, so the paint re-emits the whole box: ramp + `0x5d`/`0x5c` bevels + `0x3f` ink.

**Copy.** `PRISONERS` (full word, not `CAPT`) and `MOVES`. **Ruling 26 needs an exception the user
should confirm**: `PRISONERS` in 5x7 capitals at pitch 6 is 54 px and the usable plate (the name row
is engine text and ends at x183) is 50 px, so it is drawn in the repo's other capital family,
`gfx_font.FONT4` - 4x6 at pitch 5 = 44 px - while `MOVES` stays at the ruling's 5x7 pitch 6 (35 px).
Both are legible at 3x zoom, and the JP ink is fully removed: 240 ink pixels sat in the four label
rows and every one is cleared or overdrawn. The clear must reach the kana's right edge at x215, which
is *past* the drawn word rectangle - an earlier cut returned only the rectangle as "touched" and left
an 8 px ink stub beside both `MOVES`; the tool now asserts the applied ROM equals the intended paint
pixel-for-pixel, which is what caught it.

**Stage.** `tools/gfx_panel.py` (registered in `tools/README.md`) -> `patches/gfx_panel.tsv`: 264 rows,
442 bytes, `0x3AAEA2`-`0x3AC0F7` - only the cells whose index actually changes are written, so plate
pixels the kana never touched are byte-identical. Registered in `docs/text-index.tsv` as
`gfx.freeplay.panel` = `painted`, ranges `*`.

**Proof** (`tools/routes/freeplay_side.txt`, cold, shot f14000):

- `work/gfx/p58/p58_pair.png` - JP `work/gfx/p58/jp/` vs the text+stage scratch `work/gfx/p58/scratch/`
  (`sheet.py --crop 176,16,64,144 --zoom 3 --compare`): both rows lettered in both player boxes.
- `patchdiff.py work/gfx/p58/pre_gfx.gba --route tools/routes/freeplay_side.txt --shot 14000
  --patch stage=@patches/gfx_panel.tsv` -> `442 px  bbox (185,79)-(229,147)`: causal, inside the
  panel box, one changed byte per changed pixel.
- Collateral: same command on `menu1` (f1300), `options` (f6000), `modes` (f8940) -> `0 px`;
  `match_start` (f20900) shows the same 442 px in the same box, because a ranked match draws this
  very panel - the labels are lettered there too. `gfx_stagescan.py diff` over
  `pre_gfx.gba`/`scratch.gba`: `264 changed runs (442 bytes); 0 fall outside a declared stage row`.
- `tools/gfx_panel.py --dump` of the stage-applied ROM reads the words back at exactly
  (185,79)/(185,95)/(185,124)/(185,140).

`patchdiff.py` gained `--patch NAME=@STAGE.TSV` so any build stage can be A/B'd cold; note its
default shot frame is the *longest* press line of the route, not the route total - pass `--shot`.
