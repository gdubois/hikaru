#!/usr/bin/env python3
"""bgmap.py - which BG map cells + tile indices + ROM blocks paint a screen band.

An earlier attempt indexed core.memory.io.u16 with byte offsets mixed with element
offsets, so its BGCNT/scroll reads land on the wrong registers for BG2/BG3. This
one reads the PPU registers by absolute GBA address (unambiguous) and can also try
the -4 byte skewed copy the menu-chrome family uses (docs/re/graphics.md, pass 13).

    LD_PRELOAD=tools/mgba-build/mgba-shim.so python3 tools/bgmap.py ROM \
        --route tools/routes/multiplayer.txt --frame 7970 --bg 2 --band 0,48,240,80
"""
import argparse
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

IO = 0x04000000
# mGBA's VRAM is 96KB (GBA SIZE_VRAM). Reading past it yields host-process heap
# bytes, not tilemap data - the pass-104 decode read 0x20000 and decoded the heap.
VRAM_SIZE = 0x18000
SIZES = {0: (256, 256), 1: (512, 256), 2: (512, 512), 3: (1024, 1024)}
CBASE = {0: 0, 1: 0x4000, 2: 0x8000, 3: 0xC000}  # BGCNT bits 2-3 (char-base block)


def map_base(bgcnt):
    """BG tilemap base in VRAM. BGCNT ScreenBase is bits 8-12 (5 bits); mGBA's
    software renderer maps it to vram[ScreenBase << 11] (video-software.c:784), so
    the base is ScreenBase * 0x800 - always inside the 0x18000-byte VRAM. The old
    `0x18000 + (bits 8-9) * 0x800` formula landed past VRAM and masked SBB to 2 bits."""
    return (bgcnt >> 8 & 0x1F) * 0x800


def main():
    import mgba_run as R
    from mgba import ffi

    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--route", required=True)
    ap.add_argument("--frame", type=int, required=True)
    ap.add_argument("--bg", type=int, default=2)
    ap.add_argument("--band", default="0,0,240,160")
    ap.add_argument("--no-pool", action="store_true", help="skip the ROM index (report "
                    "tile indices + VRAM offsets only)")
    a = ap.parse_args()

    rom = open(a.rom, "rb").read()
    pool = None
    if not a.no_pool:
        pool = defaultdict(list)
        for off in range(len(rom) - 31):
            blk = rom[off:off + 32]
            if blk.strip(b"\0"):
                pool[blk].append(off)

    core = R.mgba.core.load_path(a.rom)
    core.reset()
    frame = 0
    for span, keys in R.plan_of(a.route):
        mask = 0
        for k in keys.split("|"):
            if k in R.KEYS:
                mask |= 1 << getattr(core, R.KEYS[k])
        for _ in range(span):
            if frame >= a.frame:
                break
            core.set_keys(raw=mask)
            core.run_frame()
            frame += 1
        core.set_keys(raw=0)
        if frame >= a.frame:
            break
    while frame < a.frame:
        core.set_keys(raw=0)
        core.run_frame()
        frame += 1

    u16 = core.memory.u16
    vram = bytes(ffi.buffer(core._native.video.vram, VRAM_SIZE))
    bg = a.bg
    dispcnt = u16[IO]
    mode = dispcnt & 3
    bgcnt = u16[IO + 0x08 + 2 * bg]
    char_base = CBASE[bgcnt >> 2 & 3]         # BGCNT bits 2-3 (CBB), same for every text BG
    if bg == 2 and mode in (4, 5):
        char_base = 0x4000                    # mode 5: BG2 is 16bpp at 0x4000 whatever CBB says
    mbase = map_base(bgcnt)
    sx, sy = SIZES[bgcnt >> 14 & 3]
    hofs = u16[IO + 0x10 + 4 * bg] & 511
    vofs = u16[IO + 0x12 + 4 * bg] & 511
    bpp16 = bool(bgcnt & 0x20)                # BGCNT bit 5 = 256-colour (modes 0-4)
    if bg == 2 and mode in (4, 5):
        bpp16 = True                          # modes 4/5 force BG2 to 16bpp (DISPCNT bit 15)
    print("f%d DISPCNT %04X BG%d BGCNT %04X charBase %05X mapBase %05X size %dx%d "
          "scroll(%d,%d) %s enabled=%d"
          % (frame, dispcnt, bg, bgcnt, char_base, mbase, sx, sy, hofs, vofs,
             "16bpp" if bpp16 else "4bpp", bool(dispcnt >> (8 + bg) & 1)))   # enables = bits 8-11
    kb = rom.find(vram[mbase:mbase + 0x800])
    print("map blob %05X verbatim in ROM: %s" % (mbase, hex(kb) if kb >= 0 else "no"))

    x0, y0, w, h = (int(v) for v in a.band.split(","))
    tsz = 64 if bpp16 else 32
    seen = {}
    for py in range(y0, y0 + h, 8):
        row = ((py + vofs) % sy) // 8
        line = []
        for px in range(x0, x0 + w, 8):
            col = ((px + hofs) % sx) // 8
            ent = int.from_bytes(vram[mbase + 0x20 * row + 2 * col:
                                      mbase + 0x20 * row + 2 * col + 2], "little")
            idx = ent & 0x3FF
            voff = char_base + idx * tsz
            blk = vram[voff:voff + tsz]
            hits = []
            if pool is not None and blk.strip(b"\0"):
                if tsz == 32:
                    hits = pool.get(blk, [])[:2]
                    if not hits:                      # -4 skewed copy (pass-13 family)
                        t = rom.find(vram[voff + 4:voff + tsz], 0)
                        if t >= 0 and rom[t - 4:t] != b"\0" * 4:
                            hits = [t - 4]
                else:
                    k = rom.find(blk)
                    hits = [] if k < 0 else [k]
            line.append("%03X%s%sp%d%s" % (idx, "h" if ent >> 10 & 1 else "",
                                           "v" if ent >> 9 & 1 else "", ent >> 12,
                                           "@%s" % ",".join(hex(o) for o in hits) if hits else "?"))
            seen[idx] = hits
        print("y%-3d %s" % (py, " ".join(line)))
    print("%d cells; tiles with a verbatim ROM match: %d/%d"
          % (len(line) * ((h + 7) // 8), sum(1 for v in seen.values() if v), len(seen)))


if __name__ == "__main__":
    main()
