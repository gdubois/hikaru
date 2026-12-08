# Text (recon)

Source of truth: `docs/re/hikago/` (upstream patch source, applied into `patches/hikago_v0.3_text.bps`).
Both are **untracked local inputs** — purged from git history 2026-11-25, fetch/verify per `docs/re/upstream.md`.

Upstream revisions: `patches/hikago_v0.3_text.bps` is the applied base (matches `rom/Hikaru no Go (English v0.3).gba`). `patches/upstream/hikago-2017-07-18.zip` holds an older `_hikago.ips` (1817 records; 1549 byte-identical to the build, the rest are strings relocated into free space in v0.3). Same translation lineage — do NOT mix wordings.

- Encoding: game text is **Shift-JIS** (2-byte units; ASCII kept), NUL-terminated. Upstream `readText` emits byte pairs to `.sjs` files. `jp_left.py --sjis` works on this game.
- Pointers: 4-byte little-endian GBA pointers (`0x08xxxxxx` → ROM offset − `0x08000000`) in tables; `hikago.xml` lists **3826 `<text pointer="…">`** elements — the pointer locations themselves.
- Long-string overflow: upstream writes replacements into free space `0x7fade0..0x7fffff` (~2 KB, tight) and repoints.
- Control strings (XML token → bytes):
  - `@NAME@` player-name variable; `@NEWLINE@` = 81 AB;
  - `@DPAD@` 84 42; `@ABUTTON@` 87 55 84 43 87 54; `@BBUTTON@` 87 56 84 44 87 54;
  - `@LBUTTON@` 84 47; `@RBUTTON@` 84 46; `@SELECTBUTTON@` 84 48 84 49; `@STARTBUTTON@` 84 4A 84 4B; `@STARTICON@` 84 4C;
  - `@RED@` 87 55; `@YELLOW@` 87 56; `@ENDCOLOR@` 87 54.
- Text is already fully translated in the build. Do NOT re-extract/insert text unless fixing a bug or overflow; if needed, rebuild the tbl around the `hikago.xml` pointer list rather than rescanning.

## Script review + corrections (user-facing)
`text/script.tsv` (generated): one row per string in play —
`en_offset<TAB>max_len<TAB>jp<TAB>en<TAB>ptr locations`. 3520 rows; the 193
unmapped XML pointers are RAM (0x082D…) runtime-composed strings.
To correct text: edit the `en` column and run `python3 -X utf8 build.py` —
`text2.py insert` applies edits (repoints to free space if too long; hard-fails
if the row is stale). Keep odd SJIS glyphs intact — 0x81AB/0x84xx/0x87xx pairs
are game tokens (newline/buttons/colors). Regenerate after editing
`text/untranslated.tsv`: `python3 -X utf8 tools/scriptmap.py`
(tests/test_scriptmap.py gates staleness + byte-identical no-op insert).

## In-match right-panel top label: not a text bug (pass 25, verified)

The lone `i` in the build (JP shows `り` at the same spot, freeplay f13400) is the **name
record**, not a v0.3 UI word: ROM `0x679F8` (JP `藤崎あかり` -> EN `Akari`,
`text/script.tsv` row 53, max_len 6), referenced by the 4-byte pointer at `0x67888`.
`hikago.xml` `GA` @0x27e574 / `GAME` @0x27e58c are **rejected**: the drawn glyphs decode
byte-for-byte from `0x679F8`, and `tools/p24_hunt.py --probe 0x679f8 --text …` changing those
bytes changes exactly that 8x8 cell (frame diff == box diff, 16/13/6 px).

Slot geometry, f13400, identical in the JP base and the build (OAM + OBJ-VRAM dumps
`work/qa/hud/hud_oam.bin`, `work/qa/hud/jp_oam.bin`, `work/qa/hud/hud_vram.bin`):

- The label is 5 OBJs (OAM entries 20-24), x = 193, 201, 209, 217, 225 (8-px pitch), y = 71,
  4bpp tiles 0x2C0-0x2C4 (OBJ VRAM `0x15800`+), palette 0, **OBJ priority 3** (attr2 bits 10-11).
  The EN cells decode to `A k a r i`, the JP cells to 5 kanji/kana; same x/y in both ROMs.
- BG1 (BGCNT 0x1D80 = priority 0) is opaque across x193-226 and transparent (colour 0) from
  x227; BG2/BG3 are transparent there and BG0 is priority 3. The priority ladder therefore paints
  the room art over the text: only the 5th cell (x225-232) shows, and only its x227-232 (~6 px).
- Layer isolation on a frozen frame (`tools/p24_layers.py`; `tools/p24_poke.py` with BG1 disabled)
  renders the full word at x203-232, proving BG1 is the only cover. Note `core.memory.io.u16`
  writes do not stick, so BGCNT cannot be poked at runtime.
- Length probes on `0x679F8` (`tools/p24_hunt.py --probe 0x679f8 --text`): `Akarz` -> visible
  glyph becomes `z`; ` Akar` -> visible glyph is the string's 5th character `r` (left-anchored at
  x193); `Z` -> the cell goes blank, because the single cell lands at x193 under the art. So the
  slot always shows the **5th character** of the name and nothing else: no English word of any
  length can read there, and JP shows exactly one glyph too.

Mesen reproduces mGBA glyph-for-glyph at f13400 (`work/qa/hud/label_cmp_mesen.png` vs
`work/qa/hud/label_cmp.png`), so this is the game's own priority layout, not an emulator
artifact. Nothing regressed: `Akari` and `藤崎あかり` are both 5 glyphs and both lose all but the
last to the room art. A real fix would be a code patch raising those OBJs' priority (or moving
them right), which is out of text scope and changes JP-faithful behaviour.
