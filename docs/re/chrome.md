# Room-hub + record-screen chrome (pass 16, 2026-11-23)

Scope: three still-Japanese labels — (1) 『棋譜』 on the game-record panel, (2) vertical
Japanese writing said to be on a blackboard in Hikaru's room hub, (3) JP art on the hub's
wall picture / book. Nothing painted; RE + patch plan only.

Helpers written this pass (uncommitted, `tools/p16_*`): `p16_roommap.py`,
`p16_roomtiles.py`, `p16_cellmap.py`, `p16_8bppsheet.py` (now also `--gray`),
`p16_hg04.py`, `p16_crop.py`, `p16_io.py`, `p16_bgcells.py`, `p16_objmap.py`.
Data: `work/gfx/p16/room_match.txt` (tile→cell exact match), `work/gfx/p16/room_tiles.tsv`
(per-32-byte-tile zero sweep: `offset index pixels cells`), shots under `work/gfx/p16/`.

## Verdicts

| label | result |
|---|---|
| 1 『棋譜』 on the 対局記録 panel | **already English in v0.3** (OBJ block `0x4FF8CC` → VRAM `0x10C00`). No other 棋譜-labelled screen is reachable with an empty record list. |
| 2 vertical writing on a blackboard in the room hub | **negative for the room hub**: that screen has no blackboard and no Japanese lettering (see swept ranges + full tile map). The real vertical-Japanese art lives in *other* HG-04 scene containers — pinned below (§Other scenes). |
| 3 wall picture / book cover in the room hub | located and mapped, **paintable** (8bpp verbatim tiles), but the art is abstract/illustrative — no legible kana or kanji to translate. |

## The room-hub screen is one 8bpp container (not OBJ)

Route `tools/routes/p16_hub.txt` (name entry → room), shot `work/gfx/p16/f007000.png`,
dumps `hub_vram/oam/pal/wram/iwram.bin`.

* Container: HG type-04 record, header `0x5C5630`, **payload `0x5C5640`, N = 501 tiles**,
  64 B each, **raw 8x8 8bpp, verbatim, no LZ77** (grammar: `HG 04 00`, u16 N, u16 8,
  u16 flags, u32 len = N*64; `tools/p16_hg04.py`).
* Paint source proven two ways: per-0x40 zero sweep over the whole payload
  (`work/gfx/p16/room_tiles.tsv`, 501 rows — every row changes only room-screen pixels)
  and byte-exact tile→shot matching (`--match` in `p16_8bppsheet.py`): **450 of 501 tiles
  match a shot 8x8 block at 5-bit colour precision, covering 596 of the 600 screen cells**.
  So the whole room screen (240x160 = 30x20 cells) comes from this one block.
* Tile → screen cell (VRAM order, verified by `tools/p16_cellmap.py` on `room_match.txt`):
  **tile i → cell (8·(i mod 32), 8·(i div 32))**, i.e. row-major, stride 32 columns
  (cols 30-31 fall off the 240-px screen). Rows 0-15 hold the 501 distinct tiles; the
  remaining ~100 cells reuse identical tiles — the TSV `cells` column lists every cell a
  tile paints, which is the sharing map.
* Palette: 8bpp indices into **BG palette RAM bank 0-255** (live snapshot at f7000 =
  `work/gfx/p16/hub_pal.bin`). Repainting must reuse existing indices, since the shot
  colours match those entries exactly.
* Byte-identical JP vs EN ROM over `0x5C5640-0x5CD380` → v0.3 never touched this art.

### Label 3a — wall picture (`work/gfx/p16/jpit_pic.png`, `m_piccmp.png`)

Box ≈ (64,0)-(112,32) on screen. Tiles and ROM offsets (payload + 64·i):

```
row0 t8..t12   0x5C5840 0x5C5880 0x5C58C0 0x5C5900 0x5C5940
row1 t40..t44  0x5C6040 0x5C6080 0x5C60C0 0x5C6100 0x5C6140
row2 t72..t76  0x5C6840 0x5C6880 0x5C68C0 0x5C6900 0x5C6940
row3 t104..t108 0x5C7040 0x5C7080 0x5C70C0 0x5C7100 0x5C7140
```

Sharing (from the TSV): `0x5C70C0` also paints 5 cells, `0x5C7140` 7 cells — repaint those
two only if the same change is wanted at the other cells; `0x5C5980` is the wall fill
(44 cells) and must not be edited for picture work. Content = purple/teal brush scribble,
identical in JP and EN builds, **no legible characters** (`jp_pic_8x.png`).

### Label 3b — book / shelf picture (`work/gfx/p16/jpit_book.png`)

Box ≈ (104,88)-(176,128), tiles (row-major, stride 32):

```
y=88  t365..t373  0x5CB180 0x5CB1C0 … 0x5CB380   (step 0x40)
y=96  t397..t405  0x5CB980 … 0x5CBB80
y=104 t429..t437  0x5CC180 … 0x5CC380
y=112 t461..t469  0x5CC980 … 0x5CCB80
y=120 t493..t500  0x5CD180 … 0x5CD340   (last row of the container)
```

Colourful manga-cover illustration, **no legible kana/kanji**; JP == EN bytes.

### Label 2 — negative for this screen

Swept: whole payload `0x5C5640-0x5CD380` at `--step 0x40` (per tile) plus 0x200-chunk
sweeps that first localised the container; the only ROM window whose zeroing changes the
room screen is this container. Coarse `--step 0x4000` over `0x300000-0x600000` on the same
route+frame put the hits in the `0x5C…0x5E` art band (the HG-04 records listed below), not
in a separate text layer. The room contains no blackboard; the only text on the screen is
the glove bubble, which the (already-English) text engine draws. Everything legible on the
monitor's fake desktop is icons, not lettering (`jpmon_win.png`, `jpmon_icons.png`).

## Other scenes: where the vertical Japanese writing actually is

`tools/p16_hg04.py "build/Hikaru no Go (English).gba"` lists **17 HG-04 containers**.
5 with flags `0x4800` are whole scenes that decode at stride 32 with `p16_8bppsheet.py`:
`0x5C5630` (Hikaru's room, above) and four **town/overworld** scenes
(`0x5CD380`, `0x5D6750`, `0x5DFC60`, `0x5E90B0` — streets, schoolyard; sheets
`work/gfx/p16/sheet_5CD390.png` etc., signs are tiny but present).

12 with flags `0x0400` (`0x545BA0`…`0x5BA3E0`): four decode as coherent rooms at stride 32
— `0x5600A0` (office/shelf room), `0x5892A0` (bookstore, shop signs), `0x592870` (tatami
room), `0x5B1360` (club room) — the other seven render as shreds at strides 24/26/28/30
(`m_stride.png`), i.e. per-object atlases, not linear scenes; their palettes also differ
from the room's, so grayscale (`--gray`) is the readable view (`m_gray.png`, `m_scenes.png`).

Vertical Japanese lettering found (all **8bpp verbatim, paintable**, JP == EN bytes):

Offsets are `payload + 64·(32·row + col)`; the box coordinates were read off the decoded
container sheet, so the tile *group* is exact but its on-screen position needs a route to
that scene before a repaint can be QA'd (no route exists yet).

* **Tatami room, hanging scroll (掛け軸)** — header `0x592860`, payload `0x592870`;
  writing at tile cols 19-21, rows 6-11 (3x6 tiles = 24x48 px), seen at sheet px
  (308,96)-(348,185) of `work/gfx/p16/gray_592870.png`:
  ```
  0x595D30 0x595D70 0x595DB0   0x596530 0x596570 0x5965B0   0x596D30 0x596D70 0x596DB0
  0x597530 0x597570 0x5975B0   0x597D30 0x597D70 0x597DB0   0x598530 0x598570 0x5985B0
  ```
* **Club room, vertical banner 「将棋部」** — header `0x5B1350`, payload `0x5B1360`;
  banner at tile cols 1-3, rows 4-14 (3x11 tiles = 24x88 px), sheet px (20,68)-(52,232)
  of `gray_5B1360.png`:
  ```
  0x5B33A0 0x5B33E0 0x5B3420   0x5B3BA0 0x5B3BE0 0x5B3C20   0x5B43A0 0x5B43E0 0x5B4420
  0x5B4BA0 0x5B4BE0 0x5B4C20   0x5B53A0 0x5B53E0 0x5B5420   0x5B5BA0 0x5B5BE0 0x5B5C20
  0x5B63A0 0x5B63E0 0x5B6420   0x5B6BA0 0x5B6BE0 0x5B6C20   0x5B73A0 0x5B73E0 0x5B7420
  0x5B7BA0 0x5B7BE0 0x5B7C20   0x5B83A0 0x5B83E0 0x5B8420
  ```
* **Same club room, blackboard with chalk writing** (top-centre) — tile cols 11-15,
  rows 5-8 (5x4 tiles = 40x32 px):
  ```
  0x5B3E20 0x5B3E60 0x5B3EA0 0x5B3EE0 0x5B3F20   0x5B4620 0x5B4660 0x5B46A0 0x5B46E0 0x5B4720
  0x5B4E20 0x5B4E60 0x5B4EA0 0x5B4EE0 0x5B4F20   0x5B5620 0x5B5660 0x5B56A0 0x5B56E0 0x5B5720
  ```
  The 「本」 shelf signs and the pinned notices in the same scene carry more small
  lettering (see `gray_5B1360.png`).

To repaint any of these: compute cell from tile i with the same stride-32 rule, dump that
scene's live palette (needs a route to the scene — none exists yet; the record/gallery
routes in `tools/routes/archive.txt` never got past the 対局記録 panel), pick palette
indices already used nearby, and write the 64-byte tiles.

## Label 1 detail

`docs/re/graphics.md` (SOLVED - archive-screen chrome) already has the blocks; the panel's
『棋譜』 button is the 4bpp chunky OBJ block at **`0x4FF8CC` → OBJ VRAM `0x10C00`**
(v0.3 = "GAMES"), neighbours: `0x4FF6B4`/`0x4FF7B4` = 個別データ→DETAILS,
`0x4FF9E4` = 終了→END, title strip `0x4FEC74`/`0x4FED74` = 対局記録→RECORDS. Pass-7 sweep
evidence: window `0x4FF800` changed 491 px = the GAMES button. With no saved game records
the panel's buttons do not activate (any d-pad tap closes the panel; glove aim onto a
button before opening missed in 8 patterns — `tools/routes/archive.txt`), so no 棋譜
*viewer* screen was reachable this pass and no further 棋譜 art was found.
