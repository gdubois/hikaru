#!/usr/bin/env python3
"""Pass-102 probe: is the options-screen underline length patchable by painting the
ROM-resident record at 0x3C2044, or is the blit span runtime-bounded (hook-only)?

Pass 97 painted rows 6-7 of band tiles 13/87/96/97 and the teal band-row extended to
x56-63 and x128-143 over plate background - proving the blit copies sheet pixels across
a span wider than the bar ink. This probe pushes further: it paints the record tiles that
WOULD feed the extension cells (band right: 96-99; lower right: 108-113) with the bar
pattern / unique colors, shoots the options screen cold, and measures:
  - how far the band-row teal reaches (does it pass x143?),
  - how far the lower bar (teal/blue/purple rows) reaches (does it pass x127?),
  - collateral: any change outside the bar region (those tiles feed other cells).

usage: gfx_underline_probe.py SCRATCH_ROM OUT_DIR
  SCRATCH_ROM = a copy of the build (proven on a scratch, never build/).
Writes <OUT_DIR>/underline_probe.gba and ..._f005300.png, prints measurements.
"""
import os, subprocess, sys
from PIL import Image, ImageChops

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = 0x3C2044  # options-screen record, ROM-resident (pass 86: patching it changes the bars)

# tile -> (rows to paint, fill byte per row) or None = whole tile one color
BAND_TEAL = [(5, 0xAA), (6, 0xAA), (7, 0xAA)]          # band rows 5-7 teal
LOWER_BAR = [(0, 0xAA), (1, 0x88), (2, 0x99)]          # lower rows 0-2 teal/blue/purple

PAINTS = {
    # band-row right extension: 96/97 proven by pass 97; 98/99 test past x143
    96: BAND_TEAL, 97: BAND_TEAL, 98: BAND_TEAL, 99: BAND_TEAL,
    # lower-row right extension candidates (reverse-order strip: 113,112,111,... feed x128+)
    113: LOWER_BAR, 112: LOWER_BAR, 111: LOWER_BAR, 110: LOWER_BAR,
    109: LOWER_BAR, 108: LOWER_BAR,
}

def paint(rom, tile, rows):
    o = REC + 32 * tile
    for r, fill in rows:
        rom[o + 4*r:o + 4*r + 4] = bytes([fill]) * 4

def main():
    src, outdir = sys.argv[1], sys.argv[2]
    rom = bytearray(open(src, "rb").read())
    for t, rows in PAINTS.items():
        paint(rom, t, rows)
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, "underline_probe.gba")
    open(tmp, "wb").write(rom)
    r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(BASE, "tools/mgba_run.py"),
                        tmp, "--frames", "5300", "--route", "tools/routes/options.txt",
                        "--shot", "5300", "--shot-out", outdir],
                       capture_output=True, text=True, cwd=BASE)
    if r.returncode != 0:
        print(r.stderr[-800:]); sys.exit(1)
    shot = os.path.join(outdir, "underline_probe_gba_f005300.png")
    base = os.path.join(BASE, "work/gfx/p102/shots/scratch_gba_f005300.png")  # clean build 4269b7e1 shot
    a = Image.open(base).convert("RGB"); b = Image.open(shot).convert("RGB")
    pa, pb = a.load(), b.load()
    TEAL, BLUE, PURP = (74,231,206), (0,107,255), (90,16,148)
    def spans(y, targets):
        xs = [x for x in range(240) if any(pb[x,y]==t for t in targets)]
        runs=[]
        for x in xs:
            if runs and x==runs[-1][1]+1: runs[-1][1]=x
            else: runs.append([x,x])
        return [(r[0],r[1]) for r in runs]
    print("== painted bar-row spans (target color runs) ==")
    for label, y, tg in [("band y30", 30, [TEAL]), ("band y31", 31, [TEAL]),
                         ("lower y32", 32, [TEAL]), ("lower y33", 33, [BLUE]),
                         ("lower y34", 34, [PURP]),
                         ("ENDband y102", 102, [TEAL]), ("ENDlow y104", 104, [TEAL]),
                         ("ENDlow y105", 105, [BLUE]), ("ENDlow y106", 106, [PURP]),
                         ("ERASE y66", 66, [TEAL]), ("ERASE y69", 69, [BLUE]),
                         ("ERASE y70", 70, [PURP])]:
        print("%-12s %s" % (label, spans(y, tg)))
    # collateral: changed pixels outside the three bar bands
    d = ImageChops.difference(a, b)
    print("== full diff bbox:", d.getbbox())
    print("shot:", shot)

if __name__ == "__main__":
    main()