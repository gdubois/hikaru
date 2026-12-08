#!/usr/bin/env python3
"""Retouch the plus/cross outline baked into the options BG2 plate sheet.

The options background plate (BG2, sheet `0x5E90C0..0x5F90C0`, sequential
tilemap cell `32+32r+c`, 8 bpp) carries a large stepped-plus outline drawn
with the same dark line bytes as the panel's 18 px grid lattice.  The JP
labels are wide enough to cover the cross; the EN labels are not, so the
cross's off-lattice segments show as stray dark fragments (L-bracket right
of RENAME, dash right of the ERASE DATA underline, bracket below END -
build/messy_options.ss0).

The cross bytes are intermixed with the ramp/texture (values 49-52 against
face 55-77 and lattice 51-54), so no byte-value rewrite separates them
(pass 87/108 majority rules miss them).  This tool locates the cross
by byte class - the 49s and the phase-52s inside the label panel -
and repaints each of its pixels with the local texture it displaced:

  * a pixel on a lattice column/row (the cross's 49-byte line sits exactly
    on the lattice, offset +1 from the cross's 52-byte line) takes the
    lattice value from the same axis one period away, keeping the ramp;
  * a pixel on a face column/row takes its neighbour's face byte, keeping
    the plate's plateau noise structure;
  * corners and intersections follow the lattice rule (the line wins over
    face there in the original texture too).

Everything else - face, lattice, label art, the lower panels - is left
byte-identical.  Run on the staged image (the sheet carries stage rows from
gfx_plategrid/gfx_gridlines), it emits one row per touched tile in the
`patches/gfx_*.tsv` contract.

    python3 tools/gfx_crossretouch.py ROM out.tsv
"""
import sys

import numpy as np

LO, HI = 0x5E90C0, 0x5F90C0
# panel lattice: 1 px lines every 18 px; the cross outline is drawn at -1
# phase on both axes (52-byte line on the face line, 49-byte line on it).
LATT_X, LATT_Y = 11, 7          # lattice column/row phase mod 18
CROSS_X, CROSS_Y = 10, 6        # cross face-side column/row phase mod 18
def decode(rom):
    # tile-major bytes -> screen-major image: tile t=(r,c) is 64 row-major
    # bytes at LO+64*t, cell(r,c) = 32+32r+c (pass 108).
    return np.frombuffer(rom[LO:HI], np.uint8).reshape(
        32, 32, 8, 8).transpose(0, 2, 1, 3).reshape(256, 256).copy()


def sheet(rom):
    return decode(rom)

def cross_mask(idx):
    """Cross-outline bytes: the 49s and the phase-52s inside the label panel.

    The lattice lives at phase 11/7 mod 18 and never carries a 49; face
    never carries a 52.  The 49s/52s outside the panel window (right-edge
    ramp, lower panels) are other art and stay untouched.
    """
    ys, xs = np.mgrid[0:256, 0:256]
    inwin = (ys < 140) & (xs >= 56) & (xs <= 200)   # cross ends y133, tick art y150+
    return inwin & ((idx == 49) | ((idx == 52) & ((xs % 18 == CROSS_X) | (ys % 18 == CROSS_Y))))


def _axis(out, mask, y, x, col):
    """Lattice value from clean texture on the same lattice line.

    First the neighbouring lattice column/row one period away (same ramp
    position, period 18), then a +-8 px walk along this line: cross rows
    and columns mask the line's own bytes, but a stepped cross covers any
    one line only over its segment.
    """
    offs = ((0, 18), (0, -18), (0, 36), (0, -36), (0, 54), (0, -54)) if col else \
           ((18, 0), (-18, 0), (36, 0), (-36, 0), (54, 0), (-54, 0))
    for dy, dx in offs:
        ny, nx = y + dy, x + dx
        if 0 <= ny < 256 and 0 <= nx < 256 and not mask[ny, nx]:
            return out[ny, nx]
    for d in (1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, -7, 8, -8):
        ny, nx = (y + d, x) if col else (y, x + d)
        if 0 <= ny < 256 and 0 <= nx < 256 and not mask[ny, nx]:
            return out[ny, nx]
    raise SystemExit("cross retouch: no clean lattice source for (%d,%d)" % (y, x))


def retouch(idx):
    mask = cross_mask(idx)
    out = idx.copy()
    for y, x in zip(*np.where(mask)):
        if x % 18 == LATT_X or y % 18 == LATT_Y:
            try:
                v = _axis(out, mask, y, x, col=(x % 18 == LATT_X))
            except SystemExit:
                # intersection inside a step corner: every lattice source on
                # this line is covered too; take a face neighbour instead.
                v = next(out[y + dy, x + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                         if (dy, dx) != (0, 0) and not mask[y + dy, x + dx])
            out[y, x] = v
        elif x % 18 == CROSS_X:                   # face column: keep plateau
            out[y, x] = out[y, x - 1]
        else:                                     # face row: keep plateau
            out[y, x] = out[y - 1, x]
    return out, mask, int(mask.sum())


def rows(rom, out_idx):
    old = decode(rom)
    diff = old != out_idx
    touched = sorted({(y // 8) * 32 + x // 8 for y, x in zip(*np.where(diff))})
    lines = []
    for t in touched:
        off = LO + 64 * t
        o = rom[off:off + 64]
        r, c = divmod(t, 32)
        n = out_idx[r * 8:r * 8 + 8, c * 8:c * 8 + 8].tobytes()
        assert o != n
        lines.append("%d\t%s\t%s" % (off, o.hex(), n.hex()))
    return lines, touched


def main():
    rom = open(sys.argv[1], "rb").read()
    out_path = sys.argv[2] if len(sys.argv) > 2 else "work/crossretouch.tsv"
    idx = sheet(rom)
    out, mask, changed = retouch(idx)
    lines, touched = rows(rom, out)
    open(out_path, "w").write("\n".join(lines) + "\n")
    ys, xs = np.where(mask)
    print("%d cross px in %d tiles -> %s" % (changed, len(lines), out_path))
    print("mask bbox y %d-%d x %d-%d" % (ys.min(), ys.max(), xs.min(), xs.max()))
    print("tile addr range 0x%08X-0x%08X" % (LO + 64 * min(touched),
                                              LO + 64 * max(touched) + 63))


if __name__ == "__main__":
    main()
