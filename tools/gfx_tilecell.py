#!/usr/bin/env python3
"""Causal probe: paint tile(s) with a constant in a scratch ROM, shoot, diff vs baseline.

probe_zero.py asks "what does this tile feed?"; this asks the inverse for tiles that
carry no ink of their own: paint every byte of each named tile, and the bbox of the
shot diff is the screen cell that tile feeds (NO CHANGE = cell off-screen or unused).
usage: gfx_tilecell.py ROM BASE_SHOT NAME FILL OFF[:LEN] [OFF[:LEN]...]
"""
import os
import subprocess
import sys

from PIL import Image, ImageChops

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(argv):
    rom_path, base_shot, name, fill, *specs = argv[1:]
    rom = bytearray(open(rom_path, "rb").read())
    for s in specs:
        off, _, ln = s.partition(":")
        off, ln = int(off, 0), int(ln) if ln else 32
        rom[off:off + ln] = bytes([int(fill, 16)]) * ln
    tmp = os.path.join(BASE, "work", "gfx", "p96", "cell_%s.gba" % name)
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    open(tmp, "wb").write(rom)
    shots = os.path.join(BASE, "work", "gfx", "p96", "shots")
    r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(BASE, "tools/mgba_run.py"),
                        tmp, "--frames", "5300", "--route", "tools/routes/options.txt",
                        "--shot", "5300", "--shot-out", shots],
                       capture_output=True, text=True, cwd=BASE)
    if r.returncode != 0:
        print(r.stderr[-400:])
        sys.exit(1)
    shot = os.path.join(shots, "cell_%s_gba_f005300.png" % name)
    a = Image.open(base_shot).convert("RGB")
    b = Image.open(shot).convert("RGB")
    bbox = ImageChops.difference(a, b).getbbox()
    if not bbox:
        print(name, "NO CHANGE")
        return
    print(name, "cell x%d-%d y%d-%d" % (bbox[0], bbox[2] - 1, bbox[1], bbox[3] - 1))


if __name__ == "__main__":
    main(sys.argv)