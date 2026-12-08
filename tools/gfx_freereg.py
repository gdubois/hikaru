#!/usr/bin/env python3
"""gfx_freereg.py - rank the unreferenced free regions of the 8 MB ROM (code-cave survey).

The kifu-name engine slice (ruling 39: widen the band / shrink the row font) needs a
code cave, and the text-relocation free zone is full at frontier 0x7FFFF8
(docs/re/wb-overflow.md). This tool finds the dead space that is left.

Candidate run = a maximal run of one repeated byte, >= --min bytes long (default 64),
that (a) does not overlap the 0xC0-byte cartridge header, (b) no patches/*.tsv stage
row declares (offset + old-hex length; new column sits at the same offset), (c) the
build never writes into (base-vs-built byte diff, when --built is present), and
(d) no 32-bit LE word anywhere in the base or built ROM targets - superset: any
0x08xxxxxx value at any byte offset, thumb bit0 included or not.

Ranks by length, then by clearance to the nearest pointer target on either side (the
deeper inside unused space, the safer the cave), then 4-byte alignment.

python3 -X utf8 tools/gfx_freereg.py [--min 64] [--top 10] [--built PATH] [--tsv-dir DIR]
python3 -X utf8 tools/gfx_freereg.py --selfcheck   # synthetic asserts, no ROM
"""
import argparse
import bisect
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
BASE = 0x08000000
SIZE = 0x800000          # 8 MB image: every 0x08xxxxxx word targets inside the ROM
HEADER = 0xC0            # cartridge header + Nintendo logo: never free
BIG = 1 << 30

try:
    import numpy as np
except ImportError:
    np = None


def runs(rom, min_len=64):
    """Maximal runs of one repeated byte, >= min_len long: (start, length, byte)."""
    pat = re.compile(rb"(.)\1{" + str(min_len - 1).encode() + rb",}")
    return [(m.start(), m.end() - m.start(), m.group(1)[0]) for m in pat.finditer(rom)]


def merge(spans):
    """Sorted, disjoint, adjacent-merged (lo, hi) list."""
    out = []
    for lo, hi in sorted(spans):
        if out and lo <= out[-1][1]:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return [tuple(s) for s in out]


def parse_tsv_text(text):
    """Byte spans a stage file declares: offset + len(old)//2 and len(new)//2 per row.
    Old and new columns write the same offset (in-place), but take the union so a
    length-changing row excludes its whole footprint."""
    spans = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) < 2:
            continue
        try:
            off = int(cols[0], 0)
        except ValueError:
            continue
        for col in cols[1:]:
            n = len(col) // 2
            if n:
                spans.append((off, off + n))
    return merge(spans)


def tsv_spans(tsv_dir):
    spans = []
    for path in sorted(glob.glob(os.path.join(tsv_dir, "*.tsv"))):
        with open(path, encoding="utf-8") as f:
            spans.extend(parse_tsv_text(f.read()))
    return merge(spans)


def pointer_targets(*roms):
    """Offsets any 32-bit LE word in any ROM points at (0x08xxxxxx, every offset,
    thumb bit0 irrelevant). Sorted unique list."""
    out = set()
    for rom in roms:
        if np is not None:
            for k in range(4):  # four shifted views cover every unaligned offset
                m = rom[k:]
                m = m[: len(m) - len(m) % 4]
                w = np.frombuffer(m, dtype="<u4")
                hit = w[(w >= BASE) & (w < BASE + SIZE)]
                out.update((hit - BASE).tolist())
        else:
            for i in range(len(rom) - 3):
                v = int.from_bytes(rom[i:i + 4], "little")
                if BASE <= v < BASE + SIZE:
                    out.add(v - BASE)
    return sorted(out)


def diff_offsets(base, built):
    """Offsets where the built image differs from the base (sorted list)."""
    if len(base) != len(built):
        raise SystemExit("built ROM length differs from base; refusing to guess")
    if np is not None:
        a = np.frombuffer(base, dtype=np.uint8)
        b = np.frombuffer(built, dtype=np.uint8)
        return np.flatnonzero(a != b).tolist()
    return [i for i in range(len(base)) if base[i] != built[i]]


def overlaps(spans, s, e):
    i = bisect.bisect_left(spans, (s, s))
    if i > 0 and spans[i - 1][1] > s:
        return True
    return i < len(spans) and spans[i][0] < e


def count_in(sorted_offsets, s, e):
    return bisect.bisect_right(sorted_offsets, e - 1) - bisect.bisect_left(sorted_offsets, s)


def survey(rom, built=None, spans=(), min_len=64):
    """Candidate runs + per-rejection stats. built/spans may be None/() to skip filters."""
    roms = [rom] if built is None else [rom, built]
    targets = pointer_targets(*roms)
    diffs = diff_offsets(rom, built) if built is not None else []
    cands, stats = [], {"runs": 0, "header": 0, "tsv": 0, "built": 0, "pointed": 0}
    for s, length, byte in runs(rom, min_len):
        stats["runs"] += 1
        if s < HEADER:
            stats["header"] += 1
        elif overlaps(spans, s, s + length):
            stats["tsv"] += 1
        elif count_in(diffs, s, s + length):
            stats["built"] += 1
        else:
            i = bisect.bisect_left(targets, s)
            j = bisect.bisect_left(targets, s + length)
            if j > i:
                stats["pointed"] += 1
                continue
            prev = targets[i - 1] if i else None
            nxt = targets[j] if j < len(targets) else None
            margin = min(s - prev if prev is not None else BIG,
                         nxt - (s + length) if nxt is not None else BIG)
            cands.append({"start": s, "len": length, "byte": byte, "prev": prev,
                          "next": nxt, "margin": margin, "aligned": s % 4 == 0})
    cands.sort(key=lambda c: (-c["len"], -c["margin"], c["start"] % 4, c["start"]))
    return cands, stats


def fmt_margin(m):
    return "none" if m >= BIG else str(m)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("rom", nargs="?", default=os.path.join(REPO, "rom", "Hikaru no Go (Japan).gba"))
    ap.add_argument("--built", default=os.path.join(REPO, "build", "Hikaru no Go (English).gba"),
                    help="built image for the writer-diff filter (default: build/, skipped if absent)")
    ap.add_argument("--tsv-dir", default=os.path.join(REPO, "patches"))
    ap.add_argument("--min", type=int, default=64, dest="min_len")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--selfcheck", action="store_true")
    args = ap.parse_args(argv)
    if args.selfcheck:
        selfcheck()
        print("selfcheck ok")
        return 0

    with open(args.rom, "rb") as f:
        rom = f.read()
    built = None
    if args.built and os.path.exists(args.built):
        with open(args.built, "rb") as f:
            built = f.read()
    spans = tsv_spans(args.tsv_dir)
    cands, stats = survey(rom, built, spans, args.min_len)

    print(f"base {args.rom} ({len(rom):#x} B)"
          + (f" + built {os.path.basename(args.built)}" if built else " (no built image)"))
    print(f"min run {args.min_len} B | tsv spans {len(spans)}"
          f" | runs: {stats['runs']} (header {stats['header']}, tsv {stats['tsv']},"
          f" built {stats['built']}, pointed {stats['pointed']}) -> {len(cands)} candidates")
    print(f"{'rank':>4}  {'offset':>9}  {'len':>6}  byte  {'clearance':>9}  prev -> next target  align")
    for rank, c in enumerate(cands[:args.top], 1):
        prev = f"{c['prev']:#09x}" if c["prev"] is not None else "    --  "
        nxt = f"{c['next']:#09x}" if c["next"] is not None else "    --  "
        print(f"{rank:>4}  {c['start']:#09x}  {c['len']:>6}  0x{c['byte']:02x}  "
              f"{fmt_margin(c['margin']):>9}  {prev} -> {nxt}  {'yes' if c['aligned'] else 'no'}")
    if cands:
        c = cands[0]
        pad = -c["start"] % 4
        usable = c["len"] - pad - (c["len"] - pad) % 4
        print(f"best: {c['start']:#x}..{c['start'] + c['len'] - 1:#x} ({c['start'] | BASE:#010x}..),"
              f" 4-aligned usable {usable} B after {pad} B pad")
    return 0


def selfcheck():
    # run detection: boundaries and the min-length filter
    rom = b"\x11" * 100 + b"\x22" + b"\x00" * 70
    assert runs(rom, 64) == [(0, 100, 0x11), (101, 70, 0x00)]
    assert runs(rom, 80) == [(0, 100, 0x11)]
    # tsv rows: decimal offsets, hex length, merge, comments, malformed, old+new columns
    assert parse_tsv_text("# c\n\n10\t00ff\n20\tffff\n") == [(10, 12), (20, 22)]
    assert parse_tsv_text("10\t00ff\n12\t00\n") == [(10, 13)]
    assert parse_tsv_text("junk\n10\t\nabc\t00ff\n") == []
    assert parse_tsv_text("10\t00ff\tAABB\n") == [(10, 12)]        # real 3-col row: same span
    assert parse_tsv_text("10\t00\tAABBCC\n") == [(10, 13)]        # new longer than old -> union

    # pointer superset: plain and thumb bit0, unaligned offset, non-pointer ignored
    fake = bytearray(64)
    fake[20:24] = (BASE + 0x30).to_bytes(4, "little")
    fake[33:37] = (BASE + 0x31).to_bytes(4, "little")   # unaligned
    fake[50:54] = (0x02000000).to_bytes(4, "little")    # wram pointer: not a ROM target
    assert pointer_targets(bytes(fake)) == [0x30, 0x31]
    assert pointer_targets(bytes(fake), bytes(fake)) == [0x30, 0x31]  # dedup across roms

    # survey rejections + margin, on synthetic images
    r2 = b"\x00" * 0x100 + b"\xAA" + b"\x00" * 0xFF  # run1 hits the header, run3 is clean
    c, st = survey(r2)
    assert st == {"runs": 2, "header": 1, "tsv": 0, "built": 0, "pointed": 0}
    assert len(c) == 1 and c[0]["start"] == 0x101 and c[0]["margin"] == BIG
    c, st = survey(r2, spans=[(0x101, 0x201)])
    assert st["tsv"] == 1 and not c
    built = bytearray(r2)
    built[0x150] = 0xBB
    c, st = survey(r2, built=bytes(built))
    assert st["built"] == 1 and not c
    # pointer inside a run blocks it; other runs stay clean
    r3 = bytearray(b"\xAA" * 0xC0 + b"\x00" * 0x240)
    r3[0x150:0x154] = (BASE + 0x200).to_bytes(4, "little")   # targets inside the 2nd run
    c, st = survey(bytes(r3))
    assert st["pointed"] == 1 and len(c) == 1 and c[0]["start"] == 0xC0
    # clearance = distance to the nearest target outside the run, both sides
    r4 = bytearray(b"\xAA" * 0xC0 + b"\x00" * 0x100 + b"\xAA" * 8)
    r4[0x40:0x44] = (BASE + 0x50).to_bytes(4, "little")    # target before the run
    r4[0x1C4:0x1C8] = (BASE + 0x1C1).to_bytes(4, "little")  # target 1 B past the run end
    c, st = survey(bytes(r4))
    assert len(c) == 1
    assert c[0]["start"] == 0xC0 and c[0]["aligned"] and c[0]["margin"] == 1


if __name__ == "__main__":
    sys.exit(main())