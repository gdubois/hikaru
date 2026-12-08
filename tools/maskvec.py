#!/usr/bin/env python3
"""maskvec.py - ROM-wide palette-invariant mask sweep of a shot glyph box.

usage: python3 tools/maskvec.py SHOT --box X Y W H [--bpp 4|8] [--tile 8|16]
       [--tol N] [--thresh L] [--brmin B] [--start OFF] [--end OFF] [--top N]
       [--rom ROM] [--no-dihedral]

shot_tilefind packs shot pixels as raw bytes and dies on dithered plates; this one
binarises the glyph box to an ink mask and sweeps every ROM tile of the depth under
every ink-index hypothesis, matching:
  raw        box == tile grid
  contain    box sits inside a larger tile (every offset)
  nn         tile mask resampled nearest-neighbour to the box (floor / round)
so an 8 px atlas glyph can match an 11 px scaled draw. Dihedral transforms are done
target-side (rot^k(tile) vs tgt  ==  tile vs rot^-k(tgt)), all 8 variants, unless
--no-dihedral. Chunked numpy; reports best + top-N (mismatch, ROM offset, ink
index, transform). Range via --start/--end.
"""
import argparse
import sys

import numpy as np
from PIL import Image

STRIDE = {(4, 8): 32, (4, 16): 128, (8, 8): 64, (8, 16): 256}
XF = 8  # dihedral group size

def targets(tgt, bh, bw, use_dih):
    """list of (k, flat grid) target variants: dihedral rotations of the box."""
    out = []
    for k in range(XF if use_dih else 1):
        m = tgt.reshape(bh, bw)
        m = np.rot90(m, k % 4) if k < 4 else np.rot90(m[::-1], k % 4)
        out.append((k, m.ravel()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shot")
    ap.add_argument("--box", type=int, nargs=4, required=True)
    ap.add_argument("--bpp", type=int, default=4)
    ap.add_argument("--tile", type=int, default=8)
    ap.add_argument("--tol", type=int, default=0)
    ap.add_argument("--thresh", type=int, default=150)
    ap.add_argument("--brmin", type=int, default=0)
    ap.add_argument("--start", type=lambda s: int(s, 0), default=0)
    ap.add_argument("--end", type=lambda s: int(s, 0), default=0)
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--no-dihedral", action="store_true")
    ap.add_argument("--rom", default="rom/Hikaru no Go (Japan).gba")
    args = ap.parse_args()

    bx, by, bw, bh = args.box
    img = Image.open(args.shot).convert("RGB")
    box = np.array(img.crop((bx, by, bx + bw, by + bh))).astype(int)
    tgt = (box.sum(-1) / 3 < args.thresh)
    if args.brmin:
        tgt &= (box[..., 2] - box[..., 0]) >= args.brmin
    tgt = tgt.ravel()
    D = bw * bh
    K = int(tgt.sum())
    tgts = targets(tgt, bh, bw, not args.no_dihedral)

    rom = open(args.rom, "rb").read()
    lo, hi = args.start, args.end or len(rom)
    ts = args.tile
    stride = STRIDE[(args.bpp, ts)]
    vals = 16 if args.bpp == 4 else 256
    ntile = (hi - lo) // stride

    raw = (bw, bh) == (ts, ts)
    iy = (np.arange(bh) * ts) // bh
    ix = (np.arange(bw) * ts) // bw
    iy2 = (np.arange(bh) * ts + ts // 2) // bh
    ix2 = (np.arange(bw) * ts + ts // 2) // bw
    wins = ([(oy, ox) for oy in range(ts - bh + 1) for ox in range(ts - bw + 1)]
            if not raw else [])

    best = []
    overall = [None]

    def note(d, off, v, k, hyp):
        if overall[0] is None or d < overall[0][0]:
            overall[0] = (d, off, v, k, hyp)
        if d <= args.tol:
            best.append((d, off, v, k, hyp))

    CH = 1 << 18
    for cs in range(0, ntile, CH):
        ce = min(cs + CH, ntile)
        B = np.frombuffer(rom[lo + cs * stride: lo + ce * stride],
                          dtype=np.uint8).reshape(ce - cs, stride)
        px = np.zeros((ce - cs, ts, ts), dtype=np.uint8)
        if args.bpp == 4:
            nb = ts // 2
            idx = np.arange(ts * ts // 2)
            y, xb = idx // nb, (idx % nb) * 2
            flat = px.reshape(ce - cs, ts * ts)
            flat[:, y * ts + xb] = B & 15
            flat[:, y * ts + xb + 1] = B >> 4
            cand_v = range(vals)
        else:
            px = B.reshape(ce - cs, ts, ts)
            hist = np.zeros((ce - cs, vals), dtype=np.int32)
            for v in range(vals):
                hist[:, v] = (px == v).sum((1, 2))
            cand_v = None

        for v in cand_v if cand_v is not None else ():
            Eq = (px == v)
            cnt = Eq.sum((1, 2))
            keep = np.nonzero((cnt >= K - args.tol - 40) & (cnt <= K + args.tol + 40))[0]
            if not len(keep):
                continue
            sub = Eq[keep]
            offs = lo + (cs + keep) * stride
            for k, Tk in tgts:
                if raw:
                    d = (sub.reshape(len(keep), -1) != Tk).sum(1)
                    note(int(d.min()), int(offs[int(d.argmin())]), v, k, "raw")
                    for j in np.nonzero(d <= args.tol)[0]:
                        note(int(d[j]), int(offs[j]), v, k, "raw")
                if wins:
                    for oy, ox in wins:
                        d = (sub[:, oy:oy + bh, ox:ox + bw].reshape(len(keep), D) != Tk).sum(1)
                        note(int(d.min()), int(offs[int(d.argmin())]), v, k, "cont")
                        for j in np.nonzero(d <= args.tol)[0]:
                            note(int(d[j]), int(offs[j]), v, k, "cont")
                if not raw:
                    for ii, jj, hyp in ((iy, ix, "nn"), (iy2, ix2, "nnr")):
                        d = (sub[:, ii[:, None], jj[None, :]].reshape(len(keep), -1) != Tk).sum(1)
                        note(int(d.min()), int(offs[int(d.argmin())]), v, k, hyp)
                        for j in np.nonzero(d <= args.tol)[0]:
                            note(int(d[j]), int(offs[j]), v, k, hyp)

        if args.bpp == 8:
            top6 = np.argsort(-hist, axis=1)[:, :6]
            for j in range(ce - cs):
                for v in top6[j]:
                    v = int(v)
                    Eq = px[j] == v
                    cnt = int(Eq.sum())
                    if not (K - args.tol - 40 <= cnt <= K + args.tol + 40):
                        continue
                    off = lo + (cs + j) * stride
                    for k, Tk in tgts:
                        if raw:
                            note(int((Eq.ravel() != Tk).sum()), off, v, k, "raw")
                        for oy, ox in wins:
                            note(int((Eq[oy:oy + bh, ox:ox + bw].ravel() != Tk).sum()), off, v, k, "cont")
                        if not raw:
                            for ii, jj, hyp in ((iy, ix, "nn"), (iy2, ix2, "nnr")):
                                note(int((Eq[np.ix_(ii, jj)].ravel() != Tk).sum()), off, v, k, hyp)

    best.sort()
    if overall[0]:
        d, off, v, k, hyp = overall[0]
        print("best mismatch overall: %d at 0x%06X ink %d xform %d %s" % (d, off, v, k, hyp))
    print("tiles %d  target ink %d (%dx%d)  tol %d  dihedral %d  range 0x%X-0x%X"
          % (ntile, K, bw, bh, args.tol, len(tgts), lo, hi))
    if not best:
        print("no hit within tol")
        return 1
    seen = set()
    shown = 0
    for d, off, v, k, hyp in best:
        if (off, hyp) in seen:
            continue
        seen.add((off, hyp))
        print("  mismatch %d at 0x%06X ink %d xform %d %s" % (d, off, v, k, hyp))
        shown += 1
        if shown >= args.top:
            break
    return 0


if __name__ == "__main__":
    sys.exit(main())