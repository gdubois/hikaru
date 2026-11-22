#!/usr/bin/env python3
"""Which ROM bytes feed a screen band? Cold-boot mGBA with one background on, match
each 8 px cell of the shot against every 4bpp block in VRAM (any palette/flip, near
exact through the live palette), then grep the ROM for the matched tile's raw bytes.

    LD_PRELOAD=tools/mgba-build/mgba-shim.so python3 tools/p14_layermap.py \
        work/gfx/p14_jp.gba --band 196,4,40,32 --keep 0
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mgba_run as R  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("rom")
ap.add_argument("--route", default="tools/routes/freeplay.txt")
ap.add_argument("--frame", type=int, default=13800)
ap.add_argument("--band", default="196,4,40,32", help="x,y,w,h of the screen region")
ap.add_argument("--keep", type=int, default=0, help="background to leave enabled")
a = ap.parse_args()
x0, y0, w, h = (int(v) for v in a.band.split(","))

core = R.mgba.core.load_path(a.rom)
fb = R.mgba.image.Image(*core.desired_video_dimensions())
core.set_video_buffer(fb)
core.reset()
r = core._native.video.renderer
for i in range(4):
    if i != a.keep:
        r.disableBG[i] = True
frame = 0
for span, keys in R.plan_of(a.route):
    mask = 0
    for k in keys.split("|"):
        if k in R.KEYS:
            mask |= 1 << getattr(core, R.KEYS[k])
    while span and frame < a.frame:
        core.set_keys(raw=mask)
        core.run_frame()
        span, frame = span - 1, frame + 1
    core.set_keys(raw=0)
while frame < a.frame:
    core.set_keys(raw=0)
    core.run_frame()
    frame += 1
shot = fb.to_pil().convert("RGB")
shot.save("work/gfx/layermap_%s.png" % a.band.replace(",", "_"))

vram = np.frombuffer(bytes(R.ffi.buffer(core._native.video.vram, 0x18000)), np.uint8)
pal = np.frombuffer(bytes(R.ffi.buffer(core._native.video.palette, 512)), np.uint16)
COL = ((pal.reshape(16, 16)[:, :, None] >> np.array([0, 5, 10])[None, None, :]) & 31)
COL = (COL.astype(np.float32) * 255 / 31).round().astype(np.int16)

idx = (vram.reshape(-1, 4)[:, None, :] >> np.array([0, 4])[None, :, None]) & 15
T = idx.reshape(-1, 64)
F = [T] + [T.reshape(-1, 8, 8)[:, ::s, ::t].reshape(-1, 64)
           for s in (-1, 1) for t in (-1, 1) if (s, t) != (1, 1)]
INV = [{tuple(int(c) for c in COL[p, i]): i for i in range(16)} for p in range(16)]

rom = open(a.rom, "rb").read()
vbytes = bytes(vram)
sp = shot.load()
for cy in range(y0, y0 + h, 8):
    row = []
    for cx in range(x0, x0 + w, 8):
        want = [sp[cx + i, cy + j] for j in range(8) for i in range(8)]
        uniq = {}
        for i, c in enumerate(want):
            uniq.setdefault(c, i)
        probes = sorted(uniq.items(), key=lambda kv: -want.count(kv[0]))[:4]
        hits = []
        for p in range(16):
            inv = INV[p]
            keep = [(c, pos) for c, pos in probes if c in inv]
            if len(keep) < 2:
                continue
            need = [(pos, inv[c]) for c, pos in keep]
            for o, tiles in enumerate(F):
                ok = np.ones(len(tiles), bool)
                for pos, want_idx in need:
                    ok &= tiles[:, pos] == want_idx
                for t in np.flatnonzero(ok):
                    tile = F[o][t]
                    pred = COL[p][tile]
                    bad = sum(1 for i in range(64) if tile[i] and tuple(pred[i]) != want[i])
                    if bad <= 10:
                        hits.append((bad, int(t), p, o))
        if hits:
            bad, t, p, o = min(hits)
            voff = t * 0x20
            # a display flip does not change the stored bytes
            src = rom.find(vbytes[voff:voff + 0x20])
            row.append("v%05X(p%d,r%d,%dbad)@%s" % (voff, p, o, bad,
                                                    hex(src) if src >= 0 else "-"))
        else:
            row.append(".")
    print("%d,%d: %s" % (x0, cy, " ".join(row)))
