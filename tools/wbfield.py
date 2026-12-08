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
  pointed - a pointer the runtime reads targets the orphan tail: widening would
            repoint live data.

The pointer predicate (tightened 2026-12-08 after the 22-row audit, see
docs/re/wb-overflow.md §Pointed-row audit): a candidate word blocks a widen only
if it is 4-byte aligned AND sits in a region the runtime reads as pointers -
a table run (>= MIN_TABLE_RUN consecutive pointer-like words on the 4-aligned
grid; the shape of every documented pointer table: the dense tsumego record
table 0x1453bc-0x14594c, the 3-pointer dialog records at 0x2CF250), a col-5
scriptmap slot (text/script.tsv, proven end to end in docs/re/text-pointer.md),
or the kifu-name record pointer 0x67888. Coincidental words in code, tile or
compressed data do not block. --superset restores the old conservative scan
(any 0x08xxxxxx word at any offset blocks) for auditability.

The widen class is the shipping route for a future pass that can reach the screens
these rows render on (the tsumego problem screens - no key route reaches them yet).

  python3 -X utf8 tools/wbfield.py               # report cap sources per row class
  python3 -X utf8 tools/wbfield.py --superset    # old conservative predicate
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

MIN_TABLE_RUN = 3       # pointer-word runs of this length (stride 4, aligned grid) are table-shaped
KIFU_REC_PTR = 0x67888  # the kifu-name record pointer (pass 98; docs/re/kifu-name.md)


def table_runs(rom, min_run=MIN_TABLE_RUN):
    """(lo, hi) byte ranges of maximal runs of >= min_run consecutive
    pointer-like words on the 4-aligned grid.

    The shape of every runtime pointer table the repo documents: the dense
    tsumego record table (0x1453bc-0x14594c, 356 entries), the 3-pointer
    dialog records at 0x2CF250, the name-entry keypad table. Coincidental
    3-word runs in code or graphics are rare (~1e-5 of positions) and only
    over-block where they occur - the safe direction."""
    try:
        import numpy as np
        n = (len(rom) - 3) // 4
        a = np.frombuffer(rom, dtype="<u4", count=n)
        pm = (a >= 0x08000000) & (a < 0x08800000)
        d = np.diff(np.concatenate(([0], pm.view(np.uint8), [0])))
        starts, ends = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
        return [(int(s) * 4, int(e) * 4) for s, e in zip(starts, ends)
                if e - s >= min_run]
    except ImportError:
        n = (len(rom) - 3) // 4
        runs, s = [], None
        for k in range(n):
            val = int.from_bytes(rom[4 * k:4 * k + 4], "little")
            if 0x08000000 <= val < 0x08800000:
                if s is None:
                    s = k
            elif s is not None:
                if k - s >= min_run:
                    runs.append((s * 4, k * 4))
                s = None
        if s is not None and n - s >= min_run:
            runs.append((s * 4, n * 4))
        return runs


def pointer_hits(rom):
    """Sorted (target, addr): every LE word in the ROM that looks like a GBA
    pointer to the cart (0x08xxxxxx), at any byte offset. target = the ROM
    offset the word points at (value minus 0x08000000)."""
    try:
        import numpy as np
        b = np.frombuffer(rom, dtype=np.uint8)
        n = len(rom)
        v = (b[0:n - 3].astype(np.uint32) | (b[1:n - 2].astype(np.uint32) << 8)
             | (b[2:n - 1].astype(np.uint32) << 16) | (b[3:n].astype(np.uint32) << 24))
        idx = np.nonzero((v >= 0x08000000) & (v < 0x08800000))[0]
        return sorted((int(v[i]) - 0x08000000, int(i)) for i in idx)
    except ImportError:
        pairs = []
        for i in range(0, len(rom) - 3):
            val = rom[i] | (rom[i + 1] << 8) | (rom[i + 2] << 16) | (rom[i + 3] << 24)
            if 0x08000000 <= val < 0x08800000:
                pairs.append((val - 0x08000000, i))
        pairs.sort()
        return pairs


def audit_hits(hits, runs, slots):
    """The tightened predicate. Annotate each (target, addr) hit: it blocks a
    widen only if 4-byte aligned AND the runtime reads that location as a
    pointer - a table run, a col-5 scriptmap slot, or the kifu record pointer.
    Returns (addr, target, blocks, context) per hit."""
    out = []
    for target, addr in hits:
        if addr % 4:
            out.append((addr, target, False, "unaligned"))
        elif addr in slots:
            out.append((addr, target, True, "scriptmap slot"))
        elif addr == KIFU_REC_PTR:
            out.append((addr, target, True, "kifu record pointer"))
        else:
            ctx = None
            for lo, hi in runs:
                if lo <= addr < hi:
                    ctx = "table run %#x-%#x" % (lo, hi)
                    break
            out.append((addr, target, ctx is not None, ctx or "no table context"))
    return out


def classify(rom_path, superset=False):
    rows = wbreword.load()
    frontier = wbreword.align4(max(off + wbreword.blen(en) + 1
                                   for _i, off, _ml, _jp, en, _p in rows))
    sorted_offs = sorted(r[1] for r in rows)   # next-live-offset lookup, not TSV order
    rom = open(rom_path, "rb").read()
    if superset:
        targets = pointer_targets(rom)
    else:
        runs = table_runs(rom)
        phits = pointer_hits(rom)
        ptargets = [t for t, _ in phits]
        slots = set()
        for r in rows:
            for p in r[5].split():
                slots.add(int(p, 16))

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
            # fits the row's territory; do any live pointers target the new tail?
            tail_lo = off + wbreword.blen(en) + 1
            tail_hi = off + newlen + 1
            if superset:
                if unpointed(targets, tail_lo, tail_hi):
                    widen.append(rec)
                else:
                    pointed.append(rec)
            else:
                j = bisect.bisect_left(ptargets, tail_lo)
                hits = []
                while j < len(phits) and phits[j][0] < tail_hi:
                    hits.append(phits[j])
                    j += 1
                aud = audit_hits(hits, runs, slots)
                block = [x for x in aud if x[2]]
                if block:
                    rec["hits"] = [{"addr": a, "target": t, "context": c}
                                   for a, t, _b, c in block]
                    pointed.append(rec)
                else:
                    if aud:
                        rec["audit"] = [{"addr": a, "target": t, "why": c}
                                        for a, t, _b, c in aud]
                    widen.append(rec)
        else:
            region.append(rec)
    return {"frontier": frontier, "predicate": "superset" if superset else "tightened",
            "pointer_words": len(targets) if superset else len(phits), "rom": rom_path,
            "widen": widen, "region": region, "pointed": pointed, "semantic": semantic}



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom", nargs="?", default=DEFAULT_ROM, help="built ROM to probe")
    ap.add_argument("--json", metavar="PLAN", help="write the widen plan to PLAN")
    ap.add_argument("--superset", action="store_true",
                    help="old conservative predicate: any 0x08xxxxxx word blocks")
    a = ap.parse_args()
    d = classify(a.rom, superset=a.superset)

    print("ROM %s" % d["rom"])
    print("relocation frontier %#x; predicate %s; pointer-like words %d"
          % (d["frontier"], d["predicate"], d["pointer_words"]))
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
    for r in d["pointed"]:
        for h in r.get("hits", []):
            print("  pointed %#x: hit %#x -> %#x (%s)"
                  % (r["off"], h["addr"], 0x08000000 + h["target"], h["context"]))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(d, f)
        print("wrote %s" % a.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())