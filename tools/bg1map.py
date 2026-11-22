"""Which BG1 tiles draw the in-match tab strip and action bar?

Cold-boot mGBA with only BG1 enabled, then match every 8x8 cell of that shot
against every 4bpp block in VRAM (any palette, any flip). Colour lookups are
resolved through the live palette, so no PPU registers are needed (mgba's io
region reads as garbage through the FFI).
"""
import os
import sys
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mgba_run as R  # noqa: E402

ROM, FRAME = "build/Hikaru no Go (English).gba", 13800
OUT = "work/qa/bg1_only.png"
core = R.mgba.core.load_path(ROM)
fb = R.mgba.image.Image(*core.desired_video_dimensions())
core.set_video_buffer(fb)
core.reset()
r = core._native.video.renderer
for i in (0, 2, 3):
    r.disableBG[i] = True
frame = 0
for span, keys in R.plan_of("tools/routes/freeplay.txt"):
    mask = 0
    for k in keys.split("|"):
        if k in R.KEYS:
            mask |= 1 << getattr(core, R.KEYS[k])
    while span and frame < FRAME:
        core.set_keys(raw=mask)
        core.run_frame()
        span, frame = span - 1, frame + 1
    core.set_keys(raw=0)
while frame < FRAME:
    core.set_keys(raw=0)
    core.run_frame()
    frame += 1
shot = fb.to_pil().convert("RGB")
shot.save(OUT)

vram = np.frombuffer(bytes(R.ffi.buffer(core._native.video.vram, 0x18000)), np.uint8)
pal = np.frombuffer(bytes(R.ffi.buffer(core._native.video.palette, 512)), np.uint16)
# 5-bit -> 8-bit, 16 palettes x 16 colours
COL = ((pal.reshape(16, 16)[:, :, None] >> np.array([0, 5, 10])[None, None, :]) & 31)
COL = (COL.astype(np.float32) * 255 / 31).round().astype(np.int16)

# every 4bpp block in VRAM as 64 indices, plus hflip/vflip variants
idx = (vram.reshape(-1, 4)[:, None, :] >> np.array([0, 4])[None, :, None]) & 15
T = idx.reshape(-1, 64)
F = [T] + [T.reshape(-1, 8, 8)[:, ::s, ::t].reshape(-1, 64)
           for s in (-1, 1) for t in (-1, 1) if (s, t) != (1, 1)]
# palette index lookup: colour -> index within each palette
INV = [{tuple(int(c) for c in COL[p, i]): i for i in range(16)}
        for p in range(16)]

rom = open(ROM, "rb").read()

sp = shot.load()
for x0, y0, w, h in ((14, 0, 218, 44), (32, 44, 184, 36)):
    for cy in range(y0, y0 + h, 8):
        row = []
        for cx in range(x0, x0 + w, 8):
            want = [sp[cx + i, cy + j] for j in range(8) for i in range(8)]
            uniq = {}
            for i, c in enumerate(want):
                uniq.setdefault(c, i)
            probes = list(uniq.items())[:4]
            hits = []
            for p in range(16):
                inv = INV[p]
                if not all(c in inv for c, _ in probes):
                    continue
                need = [(pos, inv[c]) for c, pos in probes]
                for o, tiles in enumerate(F):
                    ok = np.ones(len(tiles), bool)
                    for pos, want_idx in need:
                        ok &= tiles[:, pos] == want_idx
                    for t in np.flatnonzero(ok):
                        tile = F[o][t]
                        pred = COL[p][tile]
                        if all(tile[i] == 0 or tuple(pred[i]) == want[i]
                               for i in range(64)):
                            hits.append((int(t), p, o))
            if hits:
                a, p, b = hits[0]
                blk = F[b][a].reshape(8, 8)
                row.append("%d:%d/%d" % (a, b, p))
        print("%d,%d: %s" % (x0, cy, " ".join(row)))
