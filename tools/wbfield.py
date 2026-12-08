#!/usr/bin/env python3
"""wbfield.py - where the field-width cap for the overflow W/B rows comes from.

Pass 107 left the W/B stone-shorthand rows (the "1W cannot escape..." notation and
tutorial prompts) reworded nowhere: their reword (W -> White, B -> Black) is longer
than the row's measured max_len, and the relocation free zone is full (8 bytes).
This tool answers WHERE that cap lives and whether it is breakable.

TSV semantics (tools/scriptmap.py): en_offset/max_len point into the BUILT ROM.
max_len = string + NUL, measured to the next non-NUL byte. v0.3 wrote each EN string
in place over the original JP, so the orphaned JP tail between a string's NUL and the
next row is dead space. The "field" is therefore not a runtime limit - it is the
packer's packing: a reword is safe in place when it fits the row's own territory
(off + len(new) + 1 <= next row off) AND no GBA pointer in the ROM targets the bytes
it would newly cover (the abandoned tail).

Row classes reported:
  widen   - dead orphan tail with enough slack: the reword fits in place;
  region  - packed against the next row (no orphan tail): the reword would clobber it;
  pointed - a pointer targets the orphan tail: widening it would repoint live data.

The widen class is the shipping route for a future pass that can reach the screens
these rows render on (the tsumego problem screens - no key route reaches them yet).

  python3 -X utf8 tools/wbfield.py               # report cap sources per row class
  python3 -X utf8 tools/wbfield.py --json PLAN   # also write the widen plan
  python3 -X utf8 tools/wbfield.py ROM           # probe a different built ROM
"""
import argparse
import bisect
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wbreword  # sibling tool: load, blen, reword, WB, FW

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_ROM = os.path.join(ROOT, "build", "Hikaru no Go (English).gba")
V03_ZONE = 0x7F0000  # v0.3 relocated the multi-line diagram strings up here


def pointer_targets(rom):
    """Sorted set of every 4-byte LE value in the ROM that looks like a GBA pointer.

    A conservative superset of the real pointer table: any byte pattern landing in
    0x08xxxxxx counts, so the check can only over-block, never under-block. Used to
    prove the bytes a reword would newly cover are pointed at by nothing.
    """
    try:
        import numpy as np
        b = np.frombuffer(rom, dtype=np.uint8)
        n = len(rom)
        v = (b[0:n - 3].astype(np.uint32) | (b[1:n - 2].astype(np.uint32) << 8)
             | (b[2:n - 1].astype(np.uint32) << 16) | (b[3:n].astype(np.uint32) << 24))
        mask = (v >= 0x08000000) & (v < 0x08800000)
        targets = v[mask].tolist()
    except ImportError:
        targets = []
        for i in range(0, len(rom) - 3):
            val = rom[i] | (rom[i + 1] << 8) | (rom[i + 2] << 16) | (rom[i + 3] << 24)
            if 0x08000000 <= val < 0x08800000:
                targets.append(val)
    return sorted(set(targets))


def unpointed(sorted_t, lo, hi):
    """True if no pointer target falls in ROM offsets [lo, hi)."""
    j = bisect.bisect_left(sorted_t, 0x08000000 + lo)
    return j >= len(sorted_t) or sorted_t[j] >= 0x08000000 + hi


def classify(rom_path):
    rows = wbreword.load()
    frontier = wbreword.align4(max(off + wbreword.blen(en) + 1
                                   for _i, off, _ml, _jp, en, _p in rows))
    sorted_offs = sorted(r[1] for r in rows)   # next-live-offset lookup, not TSV order
    rom = open(rom_path, "rb").read()
    targets = pointer_targets(rom)

    widen, region, pointed, semantic = [], [], [], []
    for r in rows:
        i, off, ml, jp, en, _ptrs = r
        if not wbreword.WB.search(en):
            continue
        if jp == "勝" or wbreword.FW.search(jp):   # wbreword's semantic skips
            semantic.append({"line": i, "off": off, "en": en})
            continue
        new = wbreword.reword(en)
        newlen = wbreword.blen(new)
        need = newlen + 1 - ml
        if need <= 0:
            continue                               # already fits; not an overflow row
        rec = {"line": i, "off": off, "max_len": ml, "jp": jp, "en": en, "new": new,
               "need": need, "zone": "v0.3" if off >= V03_ZONE else "tsumego"}
        nxt = bisect.bisect_right(sorted_offs, off)
        next_off = sorted_offs[nxt] if nxt < len(sorted_offs) else len(rom)
        if off + newlen + 1 <= next_off:
            # fits the row's territory; is the newly covered tail unpointed?
            if unpointed(targets, off + wbreword.blen(en) + 1, off + newlen + 1):
                widen.append(rec)
            else:
                pointed.append(rec)
        else:
            region.append(rec)
    return {"frontier": frontier, "targets": len(targets), "rom": rom_path,
            "widen": widen, "region": region, "pointed": pointed, "semantic": semantic}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom", nargs="?", default=DEFAULT_ROM, help="built ROM to probe")
    ap.add_argument("--json", metavar="PLAN", help="write the widen plan to PLAN")
    a = ap.parse_args()
    d = classify(a.rom)

    print("ROM %s" % d["rom"])
    print("relocation frontier %#x; pointer-like targets %d" % (d["frontier"], d["targets"]))
    n_w, n_r, n_p, n_s = (len(d[k]) for k in ("widen", "region", "pointed", "semantic"))
    print("W/B rows: %d widen + %d region + %d pointed (+ %d semantic skips)"
          % (n_w, n_r, n_p, n_s))
    for cls in ("widen", "region", "pointed"):
        z = collections.Counter(r["zone"] for r in d[cls])
        print("  %-8s %4d  %s" % (cls, len(d[cls]), dict(z)))
    need = sorted(r["need"] for r in d["widen"])
    if need:
        print("  widen need: min %dB max %dB (median %dB)"
              % (need[0], need[-1], need[len(need) // 2]))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(d, f)
        print("wrote %s" % a.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())