#!/usr/bin/env python3
"""Where does one ROM tile actually land on screen? Fill it, diff the shot, print px.

    python3 tmp/p13_where.py ROM OFF[:LEN] [OFF[:LEN]...]
"""
import subprocess
import sys
import zlib
import struct
ROM = sys.argv[1]
def parse(a):
    p = a.split(":")
    ln = int(p[1], 16) if len(p) > 1 and p[1] else 32
    val = int(p[2], 16) if len(p) > 2 else 0x25
    return int(p[0], 16), ln, val


offs = [parse(a) for a in sys.argv[2:]]


def read_png(path):
    d = open(path, "rb").read()
    i, w, h, raw = 8, 0, 0, b""
    while i < len(d):
        ln = struct.unpack(">I", d[i:i + 4])[0]
        t, b = d[i + 4:i + 8], d[i + 8:i + 8 + ln]
        if t == b"IHDR":
            w, h = struct.unpack(">II", b[:8])
        elif t == b"IDAT":
            raw += b
        i += 12 + ln
    f = zlib.decompress(raw)
    out, prev, p = bytearray(w * h * 3), bytearray(w * h * 3), 0
    for y in range(h):
        ft = f[p]; p += 1
        line = bytearray(f[p:p + w * 3]); p += w * 3
        if ft == 1:
            for x in range(3, len(line)):
                line[x] = (line[x] + line[x - 3]) & 255
        elif ft == 2:
            for x in range(len(line)):
                line[x] = (line[x] + prev[x]) & 255
        elif ft == 3:
            for x in range(len(line)):
                a = line[x - 3] if x >= 3 else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif ft == 4:
            for x in range(len(line)):
                a = line[x - 3] if x >= 3 else 0
                bb, c = prev[x], prev[x - 3] if x >= 3 else 0
                q = a + bb - c
                pa, pb, pc = abs(q - a), abs(q - bb), abs(q - c)
                pr = a if pa <= pb and pa <= pc else (bb if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        out[y * w * 3:(y + 1) * w * 3] = line
        prev = line
    return w, h, out


base = bytearray(open(ROM, "rb").read())
W, H, ref = read_png("work/gfx/p13shot/f013800.png")
for off, ln, val in offs:
    rom = bytearray(base)
    print("bytes@%s:" % hex(off), " ".join("%02X" % base[off + i] for i in range(min(ln, 8))))
    for i in range(ln):
        rom[off + i] = val
    open("work/tmp_where.gba", "wb").write(rom)
    subprocess.run(["python3", "tools/mgba_run.py", "work/tmp_where.gba",
                    "--route", "tools/routes/freeplay.txt", "--frames", "13810",
                    "--shot", "13800", "--shot-out", "work/gfx/where"],
                   check=True, capture_output=True)
    _, _, cur = read_png("work/gfx/where/tmp_where_gba_f013800.png")
    pts = [(x, y) for y in range(H) for x in range(W)
           if cur[(y * W + x) * 3:(y * W + x) * 3 + 3] != ref[(y * W + x) * 3:(y * W + x) * 3 + 3]]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    print("%s -> %d px  x %s  y %s" % (hex(off), len(pts),
                                       sorted(set(xs)), sorted(set(ys))))
