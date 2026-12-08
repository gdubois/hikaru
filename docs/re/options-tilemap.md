# Options-screen underline tilemap decode (pass 104)

## Question
Are the options-screen underline bar's on-screen cells tilemap cells sourced from a ROM
blob (stage-editable), or written at runtime by code (not stage-editable)?

## Root cause of the prior "garbage cells" decode — VERIFIED
The prior decode (`work/gfx/p102/optmap.py`, via `tools/bgmap.py`) read mGBA's VRAM buffer
for 0x20000 bytes. mGBA's VRAM is only **0x18000** bytes; the trailing 0x8000 is **host
process heap**. Verified in `work/gfx/p104/vfull5300.bin`: offset 0x18000+ holds an ELF
header (`7F 45 4C 46`), CPython runtime strings (`PyErr_Format`, `_Py_TrueStruct`), and
x86-64 machine code. Every prior "hatch/noise / 0-of-1 ROM match" decode was decoding host
heap as a tilemap. This is why the old decode could never be right.

## Real-VRAM scan — VERIFIED
`work/gfx/p104/vram5300.bin` is the true 0x18000-byte VRAM at the options frame (f5300).
Every u16 scanned for a tile index (bits 0-9, charBase 0xC000) in the bar-tile range
103-137 (sheet 0x0600CCE0-0x0600D140, the DMA'd record bar tiles). Hits:

| VRAM off | len | tile idx        | u16 high byte |
|----------|-----|-----------------|---------------|
| 0E8CE    | 11  | 0x67-0x71 (103-113) | 0x50      |
| 0E916    | 5   | 0x86-0x82 desc  | 0x50          |
| 0E990    | 8   | 0x79-0x72 desc  | 0x50          |
| 0F08E    | 23  | 0x67-0x7D (103-125) | 0x00      |
| 0F0C0    | 10  | 0x80-0x89 (128-137) | 0x00      |

These are the only bar-tile-range cells anywhere in the real VRAM.

## Why these are NOT a confirmed tilemap — VERIFIED
- **0F040-0F0E0 is a sequential lookup table, not a map.** The u16 values run
  0x0040, 0x0041, 0x0042, ... 0x009D with periodic 0x0000 separators (at 0F06E, 0F0AE,
  0F0EC). A horizontal bar row repeats a single tile index; it never sequences
  0x40→0x9D. This is a font-glyph / animation-frame tile-index table. The 0F08E and 0F0C0
  "runs" are just the bar-range slices of that table, not bar cells.
- **0E800 region** is dominated by idx-0 cells (454 of 1024) with short scattered bar-tile
  runs (high byte 0x50, lengths 5-11). It could be a tilemap, but its structure is
  unconfirmed and the runs are too short / too sequential for the known bar widths
  (RENAME 64 px = 8 tiles, END 32 px = 4 tiles, ERASE DATA 152 px = 19 tiles).

## ROM-match — VERIFIED
0x800-byte windows of the candidate regions against the base ROM
(`rom/Hikaru no Go (Japan).gba`):
- 0E000, 0E800, 0F000, 0F800 → **no verbatim match**
- 10000 → matches ROM 0x44AD54, but that region is tile *data* (pixel bytes:
  `00 00 ... 42 42 43 43 ...`), not a map

No candidate tilemap region is a verbatim ROM blob.

## Layer-decode gap — OPEN
`work/gfx/p102/bgmap_out.txt` (f5300) decoded BG0/BG1/BG3 only: BG0 enabled, BGCNT 0x1C03
→ charBaseBlock 0 → charBase 0x0000; BG1/BG3 disabled. But the bar sheet lives at
charBase 0xC000 (block 3), which BG0 does **not** cover. DISPCNT 0x1540 was not fully
decoded; BG2 and the window layers WIN0/WIN1 were never inspected. The layer actually
carrying the bar is **unidentified**.

## Verdict: BLOCKED — not stage-editable proven
The bar's on-screen cells cannot yet be tied to a located tilemap. The prior decode's
failure is fully explained (host-heap overread), and the real VRAM has been scanned, but:
1. The only bar-tile-range cells found sit in a sequential lookup table (0F000) or an
   unconfirmed idx-0-dominated region (0E800) — neither is a proven tilemap.
2. No candidate region ROM-matches verbatim.
3. The display layer carrying the bar (beyond BG0) is unidentified.

**Not stage-editable proven. No `patches/gfx_options_tilemap.tsv` shipped. No equal-bar
scratch shot.** Per the ship gate (Main, 2026-12-08), a guessed display-path hook or an
unproven stage is the same risk class that blacked out name entry, so nothing ships.

## Close-out steps
1. Decode DISPCNT 0x1540 fully; list which of BG0-BG3 and WIN0/WIN1 are enabled at f5300.
2. Clamp the VRAM read in `tools/bgmap.py` / `work/gfx/p102/optmap.py` to 0x18000 (the
   overread is the root bug); for each enabled layer compute the correct map base from its
   BGCNT.
3. Dump each enabled layer's tilemap; search for idx 103-137 cells at charBase 0xC000.
4. ROM-match the located tilemap. Verbatim → stage-editable (extend RENAME/END bar cells to
   ERASE DATA's 152 px extent). Not verbatim → runtime-written, hook-only.