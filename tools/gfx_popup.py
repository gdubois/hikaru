#!/usr/bin/env python3
"""gfx_popup.py - repaint the beginner-page option pop-ups with English, in place.

The pop-ups are transient 16x16 OBJ sprites (dest 0x1C80 / 0x2800 / 0x3000 /
0x3800 in the VRAM charblock), loaded from the 19-record node tree at
0x2CA908. Each record is a header (cnt, dest, size) + entry table of
(offset, byte-size) pairs + 4bpp tile data; the loader copies each entry's
tiles into the charblock and the descriptors position the sprites. The
records are decoded in full in docs/passes/pass-240-*.md: 10 are icons /
panels, 9 carry Japanese kanji (the pop-ups that flash when an option is
cycled with L/R or opened with A). This tool repaints those 9 records'
tile data with English caps, keeping every entry's tile count, offset and
size, so the loader and descriptors are untouched.

English is gfx_font's 5x7 GLYPHS at scale 2 (10x14, pitch 11, 1 px drop
shadow in index 12 behind index 8 - the two ink levels the JP glyphs use).
An 8-tile entry (32x16) holds 3 letters, a 4-tile entry 1, a 16-tile entry
5; wording is shortened to fit (fitting ladder, TRANSLATION-RULES rule 14):
対局開始設定 -> START, 対局表示警告 -> WARNING, 対局表示設定 -> DISPLAY,
ヒント数選択 -> HINT, 地合表示 -> COUNT, 対局設定 -> SETUP,
対局表示設定 (0x4F26B4) -> DISPLAY SETUP, 初心者設定切替 -> BEGINNER.

    python3 tools/gfx_popup.py "rom/Hikaru no Go (Japan).gba" --tsv patches/gfx_popup.tsv
    python3 tools/gfx_popup.py "rom/Hikaru no Go (Japan).gba" --scratch work/gfx/p241/scratch.gba
"""
import argparse
import os
import struct

import _boot  # noqa: F401
from gfx_font import GLYPHS  # noqa: E402

TILE = 32  # bytes per 8x8 4bpp tile
SCALE = 2
PITCH = 11
BODY, SHADOW = 8, 12

# (name, rom offset, English) - entry tile counts are read from the record.
RECORDS = [
    ("ring-select", 0x4EB3EC, "RING"),
    ("turn-select", 0x4EB60C, "TURN"),
    ("handicap-ratio", 0x4EB82C, "RATIO"),
    ("beginner-value", 0x4EBAD4, "NOVICE"),
    ("trash-setup", 0x4EBD7C, "TRASH"),
    ("area-display", 0x4EBF9C, "SWITCH"),
    ("auto-select", 0x4EC2C4, "AUTO"),
    ("chigai-display", 0x4ED05C, "SELECT"),
    ("game-start-setup", 0x4EE7D4, "START"),
    ("display-warning", 0x4EF8A4, "WARNING"),
    ("display-setup", 0x4EFFFC, "DISPLAY"),
    ("game-setup", 0x4F0844, "SETUP"),
    ("hint-count", 0x4F132C, "HINT"),
    ("setup-display", 0x4F238C, "SETUP"),
    ("display-setup-2800", 0x4F26B4, "DISPLAY SETUP"),
    ("beginner-setup", 0x4F2CEC, "BEGINNER"),
]

# Entries already written by an earlier stage (gfx_matchlabels pad titles,
# gfx_begpage) keep that stage's painting - the pop-up shows the same
# bytes, so the pad title serves as the pop-up wording. The painter only
# paints entries no other stage owns, splitting the wording across those.
def owned_ranges():
    """(start, end) of every byte another patches/*.tsv stage writes."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = []
    for name in sorted(os.listdir(os.path.join(root, "patches"))):
        if not (name.endswith(".tsv") and name != "gfx_popup.tsv"):
            continue
        for row in open(os.path.join(root, "patches", name), encoding="utf-8"):
            if row.strip() and not row.startswith("#"):
                off, old = row.rstrip("\n").split("\t")[:2]
                out.append((int(off), int(off) + len(bytes.fromhex(old))))
    return out


def entry_data(rom, off):
    """(data_start, [(entry_offset, byte_size), ...]) for one record."""
    cnt = struct.unpack_from("<H", rom, off + 4)[0]
    entries = [struct.unpack_from("<II", rom, off + 0x10 + i * 8) for i in range(cnt)]
    return off + 0x10 + cnt * 8, entries


def _scaled(ch):
    """5x7 GLYPHS at scale 2 -> set of (x, y) ink pixels, 10x14."""
    return {(2 * cx + dx, 2 * ry + dy)
            for ry, row in enumerate(GLYPHS[ch])
            for cx, px in enumerate(row) if px == "#"
            for dx in range(SCALE) for dy in range(SCALE)}


def paint_entry(text, n_tiles):
    """Entry bitmap (tiles_w x 2 tiles, 8x8 4bpp) with `text` in caps.

    Capacity: letters at pitch 11 in an 8*tiles_w-wide row; callers split
    the wording so each entry's share fits. Space consumes a slot, no ink.
    """
    tiles_w = n_tiles // 2  # entries are always 2 tiles tall
    w, h = tiles_w * 8, 16
    grid = [[0] * w for _ in range(h)]
    y0 = (h - 7 * SCALE) // 2  # 14px caps centred in 16px: y0 = 1
    for pass_idx, (idx, val) in enumerate(((1, SHADOW), (0, BODY))):
        for slot, ch in enumerate(text):
            if ch == " ":
                continue
            x0 = slot * PITCH + idx
            for px, py in _scaled(ch):
                x, y = x0 + px, y0 + py + idx
                if 0 <= x < w and 0 <= y < h:
                    grid[y][x] = val
    out = bytearray(n_tiles * TILE)
    for t in range(n_tiles):
        tx, ty = t % tiles_w, t // tiles_w
        for r in range(8):
            for c in range(8):
                v = grid[ty * 8 + r][tx * 8 + c]
                j = t * TILE + r * 4 + (c >> 1)
                out[j] = (out[j] & (0x0F if c & 1 else 0xF0)) | (v << ((c & 1) * 4))
    return bytes(out)


def split_text(text, entries):
    """Split `text` across entries by letter capacity (pitch 11).

    Entries display right-to-left in ROM order: the last entry is the
    leftmost text on screen, entry 0 the rightmost (vision-proved,
    work/gfx/p241). So the first chunk goes to the last entry, and
    chunks are taken from the front of the remaining wording.
    """
    shares = [None] * len(entries)
    rest = text
    for i in range(len(entries) - 1, -1, -1):
        # tiles_w*8 px: letters at x = 0, 11, 22, ... while x + 10 <= width
        width = (entries[i][1] // TILE // 2) * 8
        cap = sum(1 for x in range(0, width - 9, PITCH)) if width >= 10 else 0
        shares[i] = rest[:cap] if cap else ""
        rest = rest[cap:] if cap else rest
    if rest:
        raise ValueError("wording %r overflows its entries" % text)
    return shares


def build_rows(rom, owned):
    """Stage rows for the entries no other stage owns.

    The wording splits across the unowned entries only; owned entries
    keep their earlier stage's painting. Returns (rows, rom) with the
    unowned entries painted into rom.
    """
    rows = []
    for name, off, text in RECORDS:
        data_start, entries = entry_data(rom, off)
        free = [(e, s) for e, s in entries
                if not any(c < data_start + e + s and data_start + e < d
                           for c, d in owned)]
        if not free:
            continue  # every entry owned: earlier stage's painting serves
        for (eoff, size), share in zip(free, split_text(text, free)):
            pos = data_start + eoff
            old = bytes(rom[pos:pos + size])
            new = paint_entry(share, size // TILE)
            if new != old:
                rows.append("%d\t%s\t%s" % (pos, old.hex(), new.hex()))
            rom[pos:pos + size] = new
    return rows, rom


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--tsv")
    ap.add_argument("--scratch")
    a = ap.parse_args()
    rom = bytearray(open(a.rom, "rb").read())
    rows, rom = build_rows(rom, owned_ranges())
    if a.tsv:
        with open(a.tsv, "w", encoding="utf-8", newline="\n") as f:
            f.write("# rom_offset\told_hex\tnew_hex - beginner-page option pop-ups "
                    "(English caps in place, entry tile counts unchanged). Regenerate "
                    "from the unstaged image, see the module docstring "
                    "(tools/gfx_popup.py)\n")
            f.write("\n".join(rows) + "\n")
        print("wrote %s (%d rows)" % (a.tsv, len(rows)))
    if a.scratch:
        open(a.scratch, "wb").write(rom)
        print("wrote %s (%s)" % (a.scratch, ", ".join(r[0] for r in RECORDS)))


if __name__ == "__main__":
    main()
