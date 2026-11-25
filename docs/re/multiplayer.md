# Multiplayer + match-setup screens (pass 19, 2026-11-23, agent `RouteMP`)

Both screens are reachable cold from the title, no hardware link needed.

| screen | route | stable frame | shot |
|---|---|---|---|
| 通信設定 (link-cable menu) | `tools/routes/multiplayer.txt` | up from f7150, holds indefinitely; shot at **f7970** | `work/gfx/p19/mp/Hikaru_no_Go__English__gba_f007970.png` (3x: `work/gfx/p19/mp/shot7970_3x.png`) |
| 対局設定 (match setup: board / komi / strength) | `tools/routes/match_setup.txt` | up from f10600, stable through f12000; shot at **f11200** | `work/gfx/p19/ms/Hikaru_no_Go__English__gba_f011200.png` (3x: `work/gfx/p19/ms/shot11200_3x.png`) |

Reproduce:

```
python3 tools/mgba_run.py "build/Hikaru no Go (English).gba" --frames 7970 \
    --route tools/routes/multiplayer.txt --shot 7970 --shot-out work/gfx/p19/mp
python3 tools/mgba_run.py "build/Hikaru no Go (English).gba" --frames 11200 \
    --route tools/routes/match_setup.txt --shot 11200 --shot-out work/gfx/p19/ms
```

The link menu enters with no partner: it shows the "check the cable" dialog, so every
drawn label on it is probeable solo. The match-setup screen is the free-play path
(hub → go salon → Ishikawa → opponent card → "Akari-chan?" → send-off); the setup
screen itself shows no visible reaction to A (the buttons need the d-pad).

Layer state at the shot frames (`tools/p19_layers.py`, dumps under
`work/gfx/p19/{mp,ms}/layf_*.png`):

* 通信設定 `DISPCNT=1740` → BG0+BG1+BG2 + OBJ (1D mapping). Metal grid + purple panels
  = BG; all readable JP words = OBJ tiles.
* 対局設定 `DISPCNT=1140` → BG0+BG2 + OBJ. Same split.

Every ROM run below was found by OAM decode (`tools/p16_objmap.py` /
`tools/p19_objmap.py`, dumps `oam7970.bin`, `oam11200.bin`) then confirmed live by
`tools/mgba_sweep.py --step 0x20 --set 0xFF` (per-window bboxes in
`work/gfx/p19/{mp,ms}/sw_*.txt`). Encoding is the archive-family one already documented
in `docs/re/graphics.md`: 4 bpp chunky, 8x8 tiles, 32 B/tile, low nibble = left pixel,
index 0 transparent, ink ramp 1..7, blocks DMA'd into OBJ VRAM verbatim (no LZ77).
OBJ palette bank: 2 for both screens' menu text (3 for the dot/star icons, 1 for the
name-plate star, 0 for the blank text slots).

Tile order is written as *measured from the sweep* (cols x rows of the tile grid that the
run actually paints, row-major, left-to-right, top-to-bottom). Caveat: `p16_objmap`'s
size decode is unreliable for non-square OBJ entries here — it under-reports the drawn
box of several glyphs (e.g. 「初」 prints 32x8 but paints 32x32, 「目半」 prints 32x32 but
paints 16x32). Tile counts / grids below come from the sweep, not from the attr bits.

## 通信設定 (link-cable menu), f7970

Label boxes are screen pixels `(x, y, w, h)`.

| JP label | screen box | OBJ entry (VRAM window) | ROM base + size | tile order | in-place repaint |
|---|---|---|---|---|---|
| 設定 (title, right half) | (200,4,32,16) | #0 @ 0x10C00-0x10CFF | **0x4F30BC +0x100** | 4x2 (8 tiles) | yes |
| 通信 (title, left half) | (168,4,32,16) | #1 @ 0x10D00-0x10DFF | **0x4F31BC +0x100** | 4x2 (8) | yes |
| 接続 (menu row, big) | (20,104,64,32) | #2 @ 0x10400-0x107FF | **0x4F32D4 +0x400** | 8x4 (32) | yes |
| 自宅へ戻る (whole line, one run stored right-to-left) | (20,136,80,16) | #5 @ 0x10980, #4 @ 0x10880, #3 @ 0x10800 | **0x4F36FC +0x280** contiguous: 0x4F36FC+0x80 = る (16x16), 0x4F377C+0x100 = へ戻 (32x16, 4x2), 0x4F387C+0x100 = 自宅 (32x16, 4x2) | per word 4x2; words in ROM order る→へ戻→自宅 | yes |
| 「Rank」 (already Latin, name plate) | 4 letters (18,25,8,16) (26,26,8,16) (34,26,8,16) (42,26,8,16) | #54-#57 (8x32) @ 0x12B80/0x12BC0/0x12C00/0x12C40 | **0x06A3FC +0x40**, **0x06A7BC +0x40**, **0x06AAFC +0x40**, **0x06AA3C +0x40** (2 tiles each, non-contiguous, from the 0x06A400-0x06AC00 plate sheet) | each letter 1x2 | yes, but 8 px-wide cells only |
| ★ rank star | (82,25,8,8) | #29 @ 0x10080 | **0x50138C +0x40** (identical bytes at 0x501974 are inert) | 2x1 | art, not text |
| name kana (「ああ」 placeholder) | (26,9,24,8) | #6/#7 @ 0x12000/0x12080 | no verbatim per-screen run; atlas tiles 0x93304 family (sweep 0x93300-0x93360 repaints exactly this box) | — | **no** — engine (atlas) work |
| cyan dialog 「通信を開始します / ケーブルが正しく接続されているか確認してください」 | ~(30,58,186,48) | no OBJ covers it; the 16x8 slots #10-#25 over the panel (y105-113, y137-145) hold **all-zero tiles** | not tile art: sweeping the 0x93300-0x93420 atlas on this route changes 0 px; BG0/BG1/BG2 are live at this frame | — | **no** — BG text engine |
| cursor ball (yellow) | (2,112,8,8) | #51 @ 0x15C00 | 0x4E1FB4 +0x80 | 2x1 | icon |
| purple panel + metal grid | whole screen | BG0/BG1/BG2 | not OBJ | — | BG chrome |

Label sheets: `work/gfx/p19/mp/labels_mp.png`; per-label crops `work/gfx/p19/mp/g_通信設定.png`,
`g_接続.png`, `g_自宅へ戻る.png`, `g_card.png`; OBJ-only renders `mp_objs2x.png`, `mp7970_objs2x.png`.
Sweep logs: `sw_E1.txt` (title words), `sw_E2.txt` (接続), `sw_F.txt` (自宅へ戻る),
`sw_G/H/I.txt` (star, cursor, atlas name), `sw_N5.txt`, `sw_S2-S4.txt` (Rank letters;
0x44D9D4 candidate is inert).

## 対局設定 (match setup), f11200

| JP label | screen box | OBJ entry (VRAM window) | ROM base + size | tile order | in-place repaint |
|---|---|---|---|---|---|
| 自動 | (2,4,32,16) | #18 @ 0x11600-0x116FF | **0x4EB1EC +0x100** | 4x2 | yes |
| 設定 | (34,4,32,16) | #17 @ 0x11500-0x115FF | **0x4EB0EC +0x100** | 4x2 | yes |
| OFF | (70,4,32,16) | #16 @ 0x11400-0x114FF | **0x4EB2EC +0x100** (byte-identical copies at 0x4EAEB8 and 0x4EF7A4 are inert: swept, 0 px) | 4x2 | yes |
| ON | (32,42,32,16) | #14 @ 0x13400-0x134FF | **0x4EA9BC +0x100** (8bpp-atlas lookalikes at 0x7F0DC8 inert) | 4x2 | yes |
| 演出 | (0,26,32,64) | #15 @ 0x13500-0x138FF | **0x4EAABC +0x400** | 4x8 (32) | yes |
| 九路盤 (top-right column; object extends off-screen, only x207-239 visible) | (207,0,32,64) | #0 @ 0x10000-0x103FF | **0x4E6634 +0x400** | 4x8 (32) | yes |
| 黒番 (lower-right column) | (192,62,32,64) | #3 @ 0x12800-0x12BFF | **0x4E729C +0x400** | 4x8 (32) | yes |
| 五 (komi, big) | (24,92,32,32) | #12 @ 0x11080-0x110FF | **0x4EA474 +0x200** (the first VRAM cell's bytes also sit at 0x4E857C / 0x4E8C84 / 0x4E9B6C — all inert when painted) | 4x4 (16) | yes |
| 目半 (komi, small, stacked) | (56,108,16,32) | #13 @ 0x11280-0x11460 | **0x4E9CF4 +0x100** (the 4 slots whose bytes match 0x727D60 are inert) | 2x4 (8) | yes |
| 初 (big) | (2,126,32,32) | #10 @ 0x10D80-0x10DFF | **0x4E97DC +0x200** | 4x4 (16) | yes |
| 心者 | (34,142,32,16) | #9 @ 0x10C80-0x10D7F | **0x4E96DC +0x100** | 4x2 | yes |
| 設定 (bottom row) | (66,142,32,16) | #8 @ 0x10B80-0x10C7F | **0x4E95DC +0x100** (some tile bytes duplicated at 0x4F27EC/0x4F286C/0x4F313C — those belong to the link-menu family) | 4x2 | yes |
| 置 | (156,142,16,16) | #7 @ 0x10B00-0x10B3F | **0x4E9534 +0x80** (identical bytes at 0x4E8104 inert) | 2x1 | yes |
| き | (172,142,16,16) | #6 @ 0x10A80-0x10ABF | **0x4E94B4 +0x80** | 2x1 | yes |
| 石 | (188,142,16,16) | #5 @ 0x10A00-0x10A3F | **0x4E9434 +0x80** | 2x1 | yes |
| 無 (big) | (204,126,32,32) | #4 @ 0x10800-0x1087F | **0x4E9234 +0x200** | 4x4 (16) | yes |
| 対局 (button) | (103,48,32,16) | #20 @ 0x15400-0x154FF (prio3) | **0x7EF0A0 +0x100** | 4x2 | yes |
| 開始 (button) | (87,64,64,16) | #21 @ 0x15500-0x156FF (slot 0x155E0 blank) | **0x7EF1A0 +0x200** | 8x2 (16) | yes |
| yellow cursor dot | (111,16,8,8) | #19 @ 0x15C00 | 0x4E1FB4 +0x80 | 2x1 | icon |
| grey option dots x8 | (57,72) (111,16) (148,36) (165,72) (147,106) (111,125) (75,106) (76,36) | #22-#29 all share tile 0x2C8 @ 0x15900 | 0x7EF000 +0x40 | 2x1 | icon |

Label sheet: `work/gfx/p19/ms/labels_ms.png`; komi crops `g_komi.png`, `g_komi2.png`;
OBJ-only renders `ms_objs2x.png`, `ms11200_objs2x.png`. Sweep logs:
`sw_C/C2` (自動/設定/OFF/ON/演出), `sw_A/A1/A2/A3` (九路盤, 黒番, panel),
`sw_B/N3/P1/P2/P3/Q3/R1/R3/S1` (bottom band, 五, 目半, 初, buttons),
`sw_D` (対局/開始), `sw_K/M/N1/N2/N4/P4/R2` (negative controls: duplicate copies that
paint 0 px), `sw_Q1/Q2` (atlas + cursor family on this screen = no label hits).

## Repaintability

Every readable label on both screens is a contiguous, uncompressed 4 bpp run in ROM with
row-major tile order (the runs sit in one family: 0x4E6634-0x4EB400 for both screens'
words, plus 0x7EF0A0-0x7EF3A0 for the two setup buttons and 0x4F30BC-0x4F397B for the
link-menu words). So each repaints in place at equal tile count, same as the
options/archive labels. Nothing on these screens needs a length change.

Two things do **not** repaint as tile art:
1. the link menu's cyan dialog block and the name plate's kana — runtime text, not fixed
   art. Both are resolved in §Atlas RE below: the dialog is a BG HG-04 glyph record (codec
   solved), the plate kana is an OBJ glyph bank the engine composes with;
2. the 8 px-wide 「Rank」 letters (Latin already) sit inside a shared plate tileset
   (0x06A400-0x06AC00) — painting them means editing interleaved illustration tiles.

Duplicate-copy hazard for whoever paints: several label tiles are byte-identical to tiles
elsewhere in ROM (0x4E8104, 0x4E857C, 0x4E8C84, 0x4E9B6C, 0x4EAEB8, 0x4EF7A4, 0x4F27EC,
0x4F428C, 0x501974, 0x727D60, 0x7F0DC8, 0x44D9D4). The list above marks which copy is
live by sweep; patching a dead copy silently does nothing.

## Painted (pass 23, 2026-11-23, agent `MatchLabels`)

`tools/gfx_matchlabels.py` → `patches/gfx_matchlabels.tsv` (18 rows, every one equal
length at the JP offset; regenerate from the *unstaged* image — the stage is wired into
`build.py`, so `tools/gfx_unstage.py "build/Hikaru no Go (English).gba" --tsv
patches/gfx_matchlabels.tsv --out prestage.gba` first).
`tests/test_gfx_matchlabels.py` re-derives each row from its
old bytes and checks the rows do not overlap, that nothing is painted outside its box,
and that no word is hyphen-split). Lettering is the 5x7 capital set
(`tools/gfx5x7.py`), INK = OBJ index 1 — the darkest ramp entry, (33,33,33) grey on
both screens' menu bank and orange on the two setup buttons — index 0 = transparent so
the metal panel shows through, centred in the measured JP ink box at the JP line rhythm
(the bubble rule, `tools/gfx_bubbles.py`). House rule: a word is never broken mid-word —
one word per cell, one word across a contiguous run of cells, or a split only at a real
word boundary; a 16 px-wide cell takes the 3 px set (`gfx5x7.FONT3`, pitch 4) instead.

| JP | live base + size | EN | fit note |
|---|---|---|---|
| 自動 | 0x4EB1EC +0x100 | AUTO | 4 caps in a 31 px box |
| 設定 | 0x4EB0EC +0x100 | SETUP | 29 px in a 29 px box — exactly full |
| 演出 | 0x4EAABC +0x400 | FX | ON/OFF toggle in a 30 px box; "EFFECTS" is 41 px. No v0.3 wording for it; short word by Main's ruling |
| 九 (board-size value) | 0x4E6A74 +0x200 | 9 | the units half of the size plate, so a bare digit (pass 37); v0.3 "9x9" cannot fit three sizes in two shared cells |
| 三 (board-size units) | 0x4E6E74 +0x200 | 3 | 十三 units half (pass 37); English box (0,0,14,31) hugs the tens cell |
| 十 (board-size tens) | 0x4E7074 +0x200 | 1 | tens half of 十三 *and* 十九 (pass 37); English box (15,0,29,31) |
| 路盤 | 0x4E6634 +0x400 | BOARD | v0.3 "board" |
| 黒番 | 0x4E729C +0x400 | BLACK | v0.3 "Black" |
| 五 (komi value) | 0x4EA474 +0x200 | 5.5 | the glyph *is* the digit five (the 半 of 目半 = half) |
| 目半 | 0x4E9CF4 +0x100 | KOMI | 16 px wide × 32 tall → 5x7 caps fit 2 a line, so the 3 px set (FONT3, pitch 4): 15 px on one line, the same fit the 16 px SELECT-bar tabs use; v0.3 "komi" |
| 初心者 (初 + 心者) | 0x4E96DC +0x300 | BEGINNER | one contiguous run: 心者 (4x2) then 初 (4x4). v0.3 "beginner", 47 px, centred in the 16 px band the two cells share (screen y142-157), so it reads as one word |
| 設定 (bottom row) | 0x4E95DC +0x100 | SETUP | 29 px in 32, same band → the row reads "BEGINNER SETUP" |
| 置き石 (置+き+石) | 0x4E9434 +0x180 | HANDICAP | v0.3 "handicap"; 47 px in 48, one line. One contiguous run stored right-to-left: +0x00 = 石, +0x80 = き, +0x100 = 置 |
| 無 (big) | 0x4E9234 +0x200 | NONE | v0.3 "None" |
| 対局 (button) | 0x7EF0A0 +0x100 | GAME | v0.3 "game" |
| 開始 (button) | 0x7EF1A0 +0x400 | START | |
| 設定 (menu title) | 0x4F30BC +0x100 | SETUP | |
| 通信 | 0x4F31BC +0x100 | LINK | no v0.3 wording for this menu → standard link-cable term. Upstream's own map name for the hub icon is "multiplayer", 11 caps that no 32 px cell holds |
| 接続 | 0x4F32D4 +0x400 | CONNECT | 35 px in 58 |
| 自宅へ戻る | 0x4F36FC +0x280 | RETURN HOME | 47 px in 73; one run, stored right-to-left (る, へ戻, 自宅) |

Corrections to the pass-19 table (decode + sweep of the live copy):
- 九路盤 is **two** OBJ cells, not one: the value glyph 九 at (175,2) 4x4 =
  0x4E6A74 +0x200 (absent from the table) and the fixed 路/盤 column (207,0) 4x8 =
  0x4E6634 +0x400. Patching only the column leaves 九 on screen.
- 開始 is 8x4 tiles (64x32; JP ink runs y64..93), not 8x2 — the run is +0x400, and
  slot 0x155E0 is not blank.
- 置 / き / 石 are one contiguous run (0x4E9434 +0x180, right-to-left) → one row.
- The 目半 row is 8 tiles (+0x100); its OBJ cell's other VRAM slots come from other
  labels' bytes (0x727D60, 0x4EAEB8) and paint 0 px, as the hazard list says.
- 初心 + 心者 are one contiguous run (0x4E96DC +0x300) and share the 16 px band
  y142-157: one row there puts **BEGINNER** across both cells and 設定 beside them takes
  **SETUP**, so the bottom row reads as one line.

Reworded after review (pass 23b, same day) — the cold shots on the wired build were read
back and mid-word hyphens ruled out: 演出 EF-/FECT → **FX** (11 px in a 30 px cell),
目半 KO/MI → **KOMI** in the 3 px set (15 px in 16, one line), 初/心者/設定
BEGIN-NER SET-UP → **BEGINNER** (one run, 初+心者) + **SETUP**; rows 19 → 18. 自動 was
reported clipped at the left screen edge — measured on both shots: AUTO's ink is screen
x7..29 y8..14 where the JP 自 sits x3..33 y4..19, so nothing is cut and no run was
shifted. Shots re-taken: 9147 changed px on match setup and 2702 on the link menu, still
0 px outside the labels' OBJ cells.

Left unpainted on purpose:
- OFF (0x4EB2EC +0x100), ON (0x4EA9BC +0x100) — Latin already, nothing to repaint.
- The 「Rank」 plate letters (0x06A3FC / 0x06A7BC / 0x06AAFC / 0x06AA3C) — Latin
  already, and each letter interleaves with illustration tiles in the shared
  0x06A400-0x06AC00 plate sheet: not safe to repaint in place.
- The link menu's cyan dialog block and the name-plate kana — runtime text, not tile
  art (see "Repaintability").
- Board sizes are **painted** (pass 37, 2026-11-24). Pass 23's "the setup screen ignores
  up/down/left/right" was measured with the ring cursor still parked on the top dot: the
  d-pad walks a dot grid, so on the setup screen RIGHT steps onto 盤面選択, A opens its
  submenu (九 / 十三 / 十九 — runtime text, not tile art), DOWN steps the selector, A
  confirms and the value cells reload — the tail of `tools/routes/match_setup.txt`,
  13x13 at f14080, 19x19 at f15340 (`work/gfx/p37/en2/`). The value is a tens + units
  pair of 0x200 blocks DMA'd into OBJ VRAM 0x10600 (cell 143,2) and 0x10400 (cell 175,2)
  out of the family 九 | blank | 三 | 十 at 0x4E6A74 / 0x4E6C74 / 0x4E6E74 / 0x4E7074;
  十九 shares 九's units block, so no per-size string can read 9x9 / 13x13 / 19x19 — the
  cells carry bare digits instead: 9 / 13 / 19 over BOARD, `gfx.link.board9`'s "9X9"
  dropped with it (docs/re/graphics.md, "Match-setup board-size digits").
- The *other* states of the value cells (komi values other than 五目半, the handicap
  counts under 無, 白番): pass 19 pinned only what the stable frames draw, and the strips
  the game DMAs in when a value is cycled were never swept, so those cells still show
  Japanese after the player changes a setting. What pass 24 needs:
  - the labels/records are listed in a pointer table at 0x2C7F90-0x2C8178
    (`HG\x05` record headers, each paired with an `HG\x02\xcd` string entry);
  - the komi number cell takes a family of 32 px digit canvases in 0x4E9A74-0x4EA674
    (七 / 早? / 六 / 二 / 四 / 五 = the live 五目半 digit), not on a uniform stride —
    目半 (4x2) sits inside the stream, so sweep each before painting;
  - the record at 0x4E7E9C-0x4E9204 is the dead-twin family (it contains the flagged
    dead copies 0x4E8104, 0x4E857C, 0x4E8C84), not the live one.
- None of the dead twins (0x4E8104, 0x4E857C, 0x4E8C84, 0x4E9B6C, 0x4EAEB8, 0x4EF7A4,
  0x4F27EC, 0x4F428C, 0x501974, 0x727D60, 0x7F0DC8, 0x44D9D4) got a row.

Proof, `work/gfx/p23/`: `Hikaru_no_Go__English__gba_f0{07970,11200}.png` (the unwired
pre-stage build ROM = the image these rows start from) against
`scratch_matchlabels_gba_f0{...}.png` (a scratch ROM with the rows applied). Every
per-label diff bbox sits inside that label's box; 0 changed pixels lie outside all the
boxes (2702 px changed on the link menu at f007970, 9147 on match setup at f011200,
identical at f011600). `en_<base>.png` (contact sheet `en_sheet.png`) are
`tools/gfx_strippng.py --painter gfx_matchlabels` renders of all 18 patched canvases.
`chk_*.png` are 4-5x JP|EN crops of the komi pair, the two buttons and the 九/路盤
column; `jp_objs2x_{match_setup,multiplayer}.png` are OBJ-only renders of the JP ROM.

Wire-up: `"patches/gfx_matchlabels.tsv"` is already last in the stage tuple at build.py:42-45.
Its ranges touch no other gfx stage's bytes (checked against all six existing tsvs).

## Atlas RE (pass 59, 2026-11-25, agent `AtlasRE`, read-only)

The two rows `§Repaintability` left open resolve. Nothing was measured in this pass: every
number below is a committed measurement under `work/gfx/p19`, `work/gfx/p31` or `patches/`,
and the commands that would extend it are written on the `gfx.linkmsg.atlas` index row
(`tools/textindex.py --dump gfx.linkmsg.atlas`).

**The `0x3C2000`-`0x3C4B00` band is a chain of HG type-04 records, and the arithmetic
closes.** `tools/hg04.py` grammar: payload = header + 16, `len = N*64`. The dialog record's
header is `0x3C2FC4`, N=74, bpp=4, so its payload is `0x3C2FD4`–`0x3C4254`; the shipped
stage `patches/gfx_link_dialog.tsv` is `0x3C2FF4+0x1260` and ends at `0x3C4254` too. The
open range therefore started exactly at the record's end, and its other half
(`0x3C2FA4+0x50`) is: the `0x20` gap after the options-label payload
(`gfx.options.labels` = `0x3C2064+0xF40`), then that header, then payload tile 0 — the
plate fill, which moves 27185 px across all 480 cells (`patches/gfx_link_cells.txt` line 1)
and carries no kana, so it sits deliberately outside the stage.
Measured dead: `0x3C4254`–`0x3C4414`, fourteen windows at **0 px** each
(`patches/gfx_link_cells.txt:149-162`) while the window immediately before, `0x3C4234`,
moves 58 px at cell (48,88). Still unmeasured: `0x3C4414`–`0x3C4800` (31 windows) plus the
gap — kept open as `gfx.linkmsg.atlas`. Four windows in that tail are byte-identical copies
of tiles that are live at f7970 (BG `08220`←`0x3C4644` vs live `0x3C31F4`; `08040`←`0x3C4774`
vs `0x3C3014`; `08060`←`0x3C4794` vs `0x3C3034`; `080C0`←`0x3C47F4` vs `0x3C3094`,
`work/gfx/p31/vf2.txt:1015,1016,1019,1030`) — the `gfx.match.deadtwins` class. The band
continues past `0x3C4800`, so the row's old `+0x5AC` was not a boundary either.

**The dialog atlas is a BG layer, not OBJ.** Its tiles land in BG char VRAM
`0x08000`–`0x09300` (`work/gfx/p31/vf2.txt` rows `08020`-`09260`) and the dialog text is
absent from the OBJ render `work/gfx/p19/mp/mp7970_objs2x.png`. OBJ 1D mapping cannot even
address `0x80EC`, so the index's old "copied verbatim to VRAM 0x80EC (OBJ indices 1031+)"
was wrong on both counts.

**"Atlas order, not canvas order" has a plain answer: the record is a glyph set.**
`work/gfx/p31/atlasmap.log:165-209` classifies the dialog's own tiles against the
options-screen labels: 42 identical to one label set, 28 to another, 0 to the third. One
kana glyph set feeds both records, which is why a row-major render of the record reads as
noise. The codec was never the blocker (`tools/atlas_codec.py`, `tests/test_atlas_codec.py`).

**`gfx.linkname.plate` is engine text, and the row's premise was wrong.** OBJ VRAM
`0x12000`–`0x1207F` equals ROM `0x093304+0x80` verbatim (`work/gfx/p31/vf2.txt:1982-1985`),
and the causal zero sweep (`work/gfx/p19/mp/sw_I.txt`) moves 112 / 128 / 128 px for the
windows `0x093300`, `0x093320`, `0x093340` — inside bbox (26,9)-(58,24), exactly the name
box — while `0x093360`-`0x093400` move nothing. The index note "atlas sweep
`0x93300-0x93420` changes 0 px" was the dialog's statement mis-copied onto this row;
`§Repaintability` above and line 58 always said the sweep hits the box. What the sweep
proves is composition: the run holds **one** 16×16 glyph (4 tiles, 4-byte prefix at
`0x093300`, blank 4th quadrant at `0x093364`) drawn at two x positions, and pass-19's OBJ
slot `0x12080` has **no** ROM source. The same glyph art sits at `0x44CB14`-`0x44CD14` for
another screen (`vf2.txt:1974-1981`) — per-screen copies of the kana font, the same pattern
as the pass-58 panel rule ("shared kana font `0x6D000`-`0x6F4FF`, never edit those tiles",
`docs/re/freeplay-panel.md`). The name itself is player data with no row in
`text/script.tsv`, like `gfx.hud.namelabel` (shift_jis record `0x679f8`), so painting the
glyph bank would corrupt the name everywhere it appears. Row now `out-of-scope`; the
plate's Latin `Rank` letters are already `gfx.rank.letters` and the star is `0x50138C`.

### Tail sweep (pass 60, 2026-11-25, agent `AtlasTail`)

**The chain closes at `0x3C5A34`, and the tail is a message, not plumbing.**
`tools/hg04.py ROM --lo 0x3C0000 --hi 0x3C5000` gives five well-formed type-04 records:
`0x3C09A4` (payload `0x3C09B4-0x3C1E34`), `0x3C1E34` (`0x3C1E44-0x3C2FC4`), `0x3C2FC4`
(`0x3C2FD4-0x3C4254`, the shipped dialog), `0x3C4254` (`0x3C4264-0x3C4724`, 19 blocks),
`0x3C4724` (`0x3C4734-0x3C5A34`, 76 blocks). The last payload end is a real boundary: the
next header `0x3C5A34` opens another record (`0x3C5A44-0x3C66C4`). The four headers
`0x3C2FC4/0x3C4254/0x3C4724/0x3C5A34` sit in a 16-byte record table at `0x2CF250`
(`field1` = header pointer; it continues `0x3C66C4`, `0x3C7794`, `0x3C88A4`), each entry
paired with an HG-4848 24×8 BG map at `field0` (`0x33DB6C`, `0x33DCFC`, `0x33DE8C`, entries
= `F0|tile`), stride a constant `0x190`.

**Measurement** (`tools/tilecells.py` cold boots at f7970 of `tools/routes/multiplayer.txt`,
one `0x20` window filled per boot, rows in `work/gfx/p60/cells_tail.tsv`): 179 windows from
`0x3C43E4` to `0x3C5A44` on the `0x04 mod 0x20` grid, plus the gap window `0x3C2FA4` —
**every one moves 0 px**. Positive controls re-run in this pass agree with the committed map:
`0x3C4234` moves 58 px at cell (48,88), `0x3C4254` and `0x3C4274` move 0 px
(`patches/gfx_link_cells.txt:148-150`). Coverage of the row's range is contiguous: the
committed `0x3C43B4`/`0x3C43D4`/`0x3C43F4` (0 px, `patches/gfx_link_cells.txt:160-162`) join
the new sweep at `0x3C43E4`, so every byte `0x3C43B4-0x3C5A34` sits in a measured 0-px
window; record `0x3C4724`'s tiles start at `0x3C4734` (`0x14 mod 0x20`) and straddle two
measured windows each, so a live tile would have moved pixels in both halves. `0x3C2FA4` is
all-zero padding (the last tile of the options-label record `0x3C1E34`): 0 px, no VRAM hit.

**Why the row stays `open`.** 0 px means "not DMA'd while the STARTING LINK PLAY dialog is
up", not "dead". Rendering each record's chunky 4bpp tiles through its own HG-4848 map
(`work/gfx/p60/map_2FC4.png` is the control — it renders the shipped dialog line; then
`map_4724.png`, `ink_4724.png`, `ink_4254.png`) reads the tail records as the **sibling link
dialogs**: `0x3C4724` says 通信に失敗しました over a second line, `0x3C4254` is a short
label/answer line at map rows 2-5. Nor is this the `gfx.match.deadtwins` class: only 14 of
the 95 payload tiles have any byte-identical twin in the band, 10 of them inside the shipped
dialog payload — painting `0x3C3014` moves 64 px while its byte-identical copy `0x3C4774`
moves 0 px — and the rest of the set exists nowhere else. No tile in `0x3C43E4-0x3C5A44`
appears in any VRAM dump the repo holds (f7970/f12000/f30000 in `work/gfx/p19/mp`,
`work/gfx/p31/v7970.bin`, plus 14 routed-screen dumps), so no single-player route reaches
the message.

**Registered `open` with a plan.** Paint the 151 payload tiles that map `0x33DE8C` places
(`0x3C4754-0x3C5A14`) and the 37 that map `0x33DCFC` places (`0x3C4284-0x3C4704`), reusing
the shipped `gfx_link_dialog` colour roles and the `tools/gfx_link.py` copy (BG palette
bank 0, dump `work/gfx/p31/p7970.bin`; index 0 = frame, white ink, dark-blue outline). Boxes
are map-derived — map col *c* → x = 32+8*c*, row *r* → y = 40+8*r*, checked against the live
dialog's measured cells (176,96) and (48,88): failure message (40,40)-(216,104), short label
(88,56)-(168,88). Still unmeasured: the on-screen box, because the failure dialog needs a
link with no partner — settle it with
`LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 -X utf8 tools/tilecells.py ROM --route <that screen's route> --shot <f> --from 0x3C4734 --to 0x3C5A34`.

### Link-failure dialog (pass 61, 2026-11-25, agent `LinkFail`)

**The selector is a message id, not a status word.** The 16-byte record table at `0x2CF250`
is `{map ptr, HG-04 header ptr, text ptr}`: entry 0 = `0833DB6C`/`083C2FC4` (the shipped
STARTING LINK PLAY box), entry 1 = `0833DCFC`/`083C4254`, entry 2 = `0833DE8C`/`083C4724`,
entry 3 = `0833E01C`/`083C5A34`, and so on. Each entry is referenced exactly once in ROM -
by a box script record in the list at `0x2CF580 + 32n`:
`<text ptr> 0x40 <entry ptr> 0x42 18 00 28 00 03 00 01 F8 <id>`, i.e. text, record entry,
screen position (`0x18,0x28` = 24,40), opcode `03 00 01 F8`, then the message id the caller
passes (0,1,2,3,4...). The compositing routine DMA's whichever entry the *running script
record* names - so pass 60's "never DMA'd" is exactly "only id 0's script record runs on a
routed single-player screen", not dead art. Forcing a sibling needs no link partner: repoint
that operand. `work/gfx/p61/poke.tsv` sets `0x2CF59C: 50f22c08 -> 70f22c08` (id 0's record
pointer -> entry 2) and `poke2.tsv` `-> 60f22c08` (entry 1); at f7970 of
`tools/routes/multiplayer.txt` each draws its own dialog over the STARTING LINK PLAY slot,
and with entry 2 forced `44/44` non-blank record tiles sit in BG char VRAM
(`work/gfx/p61/vramfull_en_7970.bin`) - the pass-60 fill windows were 0 px only because the
wrong entry was live.

**Measured boxes** (`tools/tilecells.py` on the poked scratch ROMs; tables and per-window
cell maps in `work/gfx/p61/cells_fail.tsv`, `cells_fail_raw.tsv`, `cells_label_raw.tsv`):

| record | payload | box | JP ink rows / x | windows | EN non-blank tiles after paint |
|---|---|---|---|---|---|
| `0x3C4724` 通信に失敗しました + ケーブルが正しく接続されているか / 確認してください | `0x3C4734-0x3C5A34` | (32,40)-(208,104) | 48-63 x60-178 / 64-79 x35-206 / 80-94 x48-194 | 152 | 44 |
| `0x3C4254` 接続中です | `0x3C4264-0x3C4724` | (80,56)-(176,88) | 62-82 x84-154 | 38 | 19 |

The failure box sits exactly under the shipped dialog box `(32,40)-(208,104)`; pass 60's
map-derived `(40,40)-(216,104)` / `(88,56)-(168,88)` is 8 px right of the measurement, so use
the measured numbers. The failure box has **no frame tiles** in the record - the box and the
plate come from other layers, index 0 is the plate colour, and every non-blank tile in the
band is glyph ink plus its white halo.

**Colour roles are index-identical to the shipped dialog** (`work/gfx/p61/nibcols.py` reads
nibble -> rendered colour off each shot): nibble 15 = white fill, 1 = the outline/halo core,
0 = plate. The JP *error* dialog draws nibble 1 from a red palette (the shipped one is blue),
so English inherits the failure palette exactly as Japanese does; the paint reads its roles
from the frame where its own record is on screen, which is why the EN glyphs keep the shipped
stage's nibble pair `(ink 15, outline 1)`. **Each pass needs its own base shot**: the failure
paint reads `docs/re/graphics/link_box_shipped.png`, the label paint reads
`docs/re/graphics/link_label_forced.png` (entry 1 forced, f7970 - now committed, was
`work/gfx/p61/scratch2_gba_f007970.png`). Those label cells sit over different plate colours in
the two frames, so with the shipped shot the ink/outline indices resolve the other way round and
the painted bytes differ - the same nibble set is not the same role assignment.

**Painted and proven on a scratch ROM.** `tools/gfx_atlas_text.py` twice over the post-text
image `work/gfx/p61/text.gba` (base + `patches/hikago_v0.3_text.bps` + the two `text2.py`
inserts; the text patch leaves the atlas band and every table pointer alone, so the stage's
old bytes match the shipped pipeline point):

```
tools/gfx_atlas_text.py work/gfx/p61/text.gba --run 0x3C4734 \
    --map patches/gfx_linkfail_cells.txt --base docs/re/graphics/link_box_shipped.png \
    --line 48,83:"LINK FAILED." --line 64,51:"CHECK THAT THE CABLE IS" \
    --line 80,61:"CONNECTED CORRECTLY." --out work/gfx/p61/painted1.gba
tools/gfx_atlas_text.py work/gfx/p61/painted1.gba --run 0x3C4264 \
    --map patches/gfx_linkwait_cells.txt --base docs/re/graphics/link_label_forced.png \
    --line 68,86:"CONNECTING..." --out work/gfx/p61/painted2.gba
tools/gfx_diff2tsv.py work/gfx/p61/painted2.gba work/gfx/p61/gfx_linkmsg.tsv --base work/gfx/p61/text.gba
```

The two cell maps are committed (`patches/gfx_linkfail_cells.txt`,
`patches/gfx_linkwait_cells.txt`); this is exactly what `tests/test_gfx_linkmsg.py` re-runs.

185 rows, 4419 bytes; each English line is centred on its JP ink centre. The three failure lines
are narrower than the kana they replace (72/138/120 px against JP 119/172/147); the label line is
78 px against 67 px of kana but stays inside the label plate box (`x86..164` of 80-176). Tiles the
English leaves empty are written index 0, which kills the kana remnants.

**Proof:** `work/gfx/p61/jp_gba_f007970.png` vs `en_gba_f007970.png`, `jp_label_`/`en_label_`,
and the committed 4x JP|EN crops `docs/re/graphics/link_fail_pair.png`,
`docs/re/graphics/link_label_pair.png`. On the **shipped** build (not a scratch ROM) the pokes
`work/gfx/p61/poke.tsv` / `poke2.tsv` applied to `build/Hikaru no Go (English).gba` give
`work/qa/mgba/verify_fail_gba_f007970.png` / `verify_label_gba_f007970.png`.

**Shipped (coordinator, same day).** `patches/gfx_linkmsg.tsv` is in `GFX_STAGES`;
`tests/test_gfx_linkmsg.py` reproduces the stage byte-exactly from the maps, the two base shots
and the line recipes; row `gfx.linkmsg` is re-scoped to the live-but-inkless bytes
(`0x3C2FC4+0x10,0x3C2FD4+0x20,0x3C4254+0x10`, `nothing`) and `gfx.linkmsg.atlas` widened to
`0x3C2FA4+0x20,0x3C4264+0x4C0,0x3C4734+0x1300` (`painted`). Free space unchanged.

### Friend-registration prompt, the last record (pass 64, 2026-11-25)

Entry 3 (`0x2CF280`, record `0x3C5A34`, map `0x33E01C`) is painted too, so all 13 table records
carry English: `NOT REGISTERED AS A` / `FRIEND. REGISTER?` -> `patches/gfx_linkfriend.tsv`. Its
measured box is `(40,48)-(200,96)`, the same 2-line box as `setup`/`saved2`, which settles the
"1- and 2-line boxes unmeasured" risk in `docs/re/link-records.md`: credited glyph cells fill cell
rows 48-88 between x40 and x199 and equal the HG-01 placements exactly (98 glyph tiles, tile 0 the
plate on the other 90). Forced the same way - the entry operand at `0x2CF59C` set to `80f22c08`.
Measurement, copy arithmetic and proof: `docs/re/link-records-64.md`.
