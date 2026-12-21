#!/usr/bin/env python3
"""nameentry_ascii: stride-1 half-width ASCII name storage (pass-190).

Root-cause family fix for the pass-189 name-entry / rename plate defects D1, D2,
D6, D7. The pass-184 namewidth_hook stored the typed name as stride-2 pairs
[trail, 0x00], where "trail" was the raw SJIS trail byte of the cell, NOT the
cell's half-width ASCII. The band composer byte-copies the name buffer until the
first NUL, so the 0x00 trail byte truncated the band after one glyph (D1/D2), the
committed code was the SJIS trail rather than the pressed cell (D6), and the
caret/tick artifacts followed (D7).

This stage converts the name-entry alnum row table (0x0806811C, 6 rows x 15 cols,
codes 0-89) to stride-1 half-width ASCII cells ((ascii<<8)|0) and applies the
pass-148 stride-1 writer/validator edit set, so the keypad handler stores ONE
ASCII byte per character at buffer[slot] with stride 1, NUL-clean, and the
validator treats 0x20 (space) as the blank filler. Supersedes
patches/namewidth_hook.tsv (dropped from GFX_STAGES).

Every edit site is verified byte-exact against rom/Hikaru no Go (Japan).gba and
every new halfword is decoded with capstone (ARMv4T / Thumb-1, no T32).
"""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(ROOT, ".."))
BASE = os.path.join(REPO, "rom", "Hikaru no Go (Japan).gba")
OUT = os.path.join(REPO, "patches", "nameentry_ascii_hook.tsv")

ROWTABLE = 0x6811C  # file offset of the alnum row table (GBA 0x0806811C)
NCELLS = 90         # 6 rows x 15 cols; rows 6-7 are other-mode data, never typed

# (file_offset, old_hex, new_hex). Pass-148 stride-1 set; 0x1AD7C byte-order is
# corrected here (pass-148 wrote "2620", which decodes to movs r0,#0x26; the
# intended movs r6,#0x20 is "2026").
EDITS = [
    (0x1AA9C, "40810000", "00000000"),  # erase blank 0x0000: writer hi-store
    # at 0x1AD72 writes buf[slot]; 0x2000 left byte 0 == 0x20, warn never fired
    (0x1AD6C, "5300", "1300"),          # lsls r3,r2,#1 -> movs r3,r2 (slot*1)
    (0x1AD74, "5170", "0000"),          # lo-store removed (movs r0,r0)
    (0x1AD7C, "7f20", "2026"),          # movs r6,#0x20 (blank fill byte)
    (0x1AD7E, "4042", "0020"),          # movs r0,#0 (filler, no r6 clobber)
    (0x1AD80, "061c", "0020"),          # movs r0,#0 (filler, no r6 clobber)
    (0x1AD90, "5570", "0000"),          # second pad store removed
    (0x1AD92, "0232", "0132"),          # pad ptr step 2 -> 1
    (0x1AD94, "0231", "0131"),          # pad counter step 2 -> 1
    (0x1ADAE, "0232", "0132"),          # validator offset step 2 -> 1
    (0x1ADBC, "8128", "2028"),          # blank test 0x81 -> 0x20
    (0x1ADC0, "4878", "f5e7"),          # b 0x1ADAE (blank -> continue)
    (0x1ADC2, "4028", "0000"),          # dead (was cmp r0,#0x40)
    (0x1ADC4, "f3d0", "0000"),          # dead (was beq 0x1ADAE)
]

# Full-width punctuation -> half-width ASCII (U+FF01..U+FF5E minus 0xFEE0).
FW_PUNCT = {
    0x8143: 0x2C,  # ， -> ,
    0x8144: 0x2E,  # ． -> .
    0x8146: 0x3A,  # ： -> :
    0x8147: 0x3B,  # ； -> ;
    0x8148: 0x3F,  # ？ -> ?
    0x8149: 0x21,  # ！ -> !
    0x815E: 0x2F,  # ／ -> /
    0x8194: 0x23,  # ＃ -> #
    0x8195: 0x26,  # ＆ -> &
    0x8196: 0x2A,  # ＊ -> *
    0x8197: 0x40,  # ＠ -> @
}


def cell_ascii(c):
    """Half-width ASCII for an alnum-table cell code, or 0x20 if none."""
    if 0x824F <= c <= 0x8258:
        return c - 0x824F + 0x30  # 0-9
    if 0x8260 <= c <= 0x8279:
        return c - 0x8260 + 0x41  # A-Z
    if 0x8281 <= c <= 0x829A:
        return c - 0x8281 + 0x61  # a-z
    if c in FW_PUNCT:
        return FW_PUNCT[c]
    return 0x20  # ideographic space, quotes, star, note, Cyrillic, blanks


def main():
    rom = bytearray(open(BASE, "rb").read())
    rows = []
    for fo, old, new in EDITS:
        n = len(old) // 2
        got = rom[fo:fo + n].hex()
        if got != old:
            print("EDIT MISMATCH 0x%X: base %s != expected %s" % (fo, got, old))
            return 1
        rows.append("%d\t%s\t%s" % (fo, old, new))

    old_bytes = bytes(rom[ROWTABLE:ROWTABLE + NCELLS * 2])
    new_cells = []
    for i in range(NCELLS):
        c = struct.unpack_from(">H", old_bytes, i * 2)[0]
        a = cell_ascii(c)
        new_cells.append(struct.pack(">H", (a << 8) & 0xFF00))
    new_bytes = b"".join(new_cells)
    rows.append("%d\t%s\t%s" % (ROWTABLE, old_bytes.hex(), new_bytes.hex()))

    hdr = [
        "# nameentry_ascii_hook - stride-1 half-width ASCII name storage (pass-190).",
        "# Supersedes namewidth_hook (dropped from GFX_STAGES). Converts the name-entry",
        "# alnum row table to (ascii<<8)|0 and applies the stride-1 writer/validator set",
        "# so the keypad stores ONE ASCII byte per char at buffer[slot], stride 1, NUL-clean.",
        "# Fixes D1 (band never renders typed chars), D2 (saved name invisible on arrival),",
        "# D6 (committed codes garbled vs pressed cell), D7 (caret/tick artifacts). 3-col form.",
    ]
    with open(OUT, "w") as f:
        for h in hdr:
            f.write(h + "\n")
        for r in rows:
            f.write(r + "\n")
    print("wrote %s (%d rows)" % (OUT, len(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
