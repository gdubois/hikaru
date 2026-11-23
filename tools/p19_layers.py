#!/usr/bin/env python3
"""p19_layers.py - which hardware layer paints which part of a screen? Run a route
to a frame, then re-run one frame with each layer group disabled and shoot.

    LD_PRELOAD=tools/mgba-build/mgba-shim.so python3 tools/p19_layers.py ROM \
        --route tools/routes/multiplayer.txt --frame 7970 --out work/gfx/p19/mp/lay
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mgba_run as R  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("rom")
ap.add_argument("--route", required=True)
ap.add_argument("--frame", type=int, required=True)
ap.add_argument("--out", help="writes OUT_all.png, OUT_noOBJ.png, OUT_objonly.png, "
                "OUT_bg0..3.png (that BG alone)")
a = ap.parse_args()

core = R.mgba.core.load_path(a.rom)
fb = R.mgba.image.Image(*core.desired_video_dimensions())
core.set_video_buffer(fb)
core.reset()
r = core._native.video.renderer


def to(frame):
    core.reset()                      # replay from a cold core; a partial replay
    f = 0                             # would keep pressing into a live screen
    for span, ks in R.plan_of(a.route):
        m = 0
        for k in ks.split("|"):
            if k in R.KEYS:
                m |= 1 << getattr(core, R.KEYS[k])
        while span and f < frame:
            core.set_keys(raw=m)
            core.run_frame()
            f, span = f + 1, span - 1
        core.set_keys(raw=0)
    while f < frame:
        core.set_keys(raw=0)
        core.run_frame()
        f += 1


def shot(tag):
    fb.to_pil().convert("RGB").save("%s_%s.png" % (a.out, tag))


def layers(bg, obj):
    for i in range(4):
        r.disableBG[i] = not bg[i]
    r.disableOBJ = not obj


to(a.frame)
shot("all")
io = core.memory.io.u16
print("DISPCNT=%04X DISPSTAT=%04X VCOUNT=%d BGCNT=%s OFS=%s MOSAIC=%04X WININ=%04X"
      % (io[0x00], io[0x02], io[0x04], [hex(io[0x08 + 2 * i]) for i in range(4)],
         [hex(io[0x10 + 2 * i]) for i in range(8)], io[0x4C], io[0x50]))
layers([True] * 4, False)
r.disableOBJ = True
to(a.frame + 1)
shot("noOBJ")
for i in range(4):
    layers([j == i for j in range(4)], False)
    to(a.frame + 1)
    shot("bg%d" % i)
layers([False] * 4, True)
to(a.frame + 1)
shot("objonly")
print("wrote %s_{all,noOBJ,bg0..3,objonly}.png" % a.out)
