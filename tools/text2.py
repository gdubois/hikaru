"""Second-text-set tools: the SJIS strings v0.3 left untranslated.

  python3 tools/text2.py extract BUILT jp_ptrs.txt OUT.tsv
  python3 tools/text2.py insert  BUILT IN.tsv OUT
  python3 tools/text2.py selftest

extract: reads a jp_left.py --gba-ptrs listing (rows `OFF  NB  TEXT  <- PTRS`),
keeps only rows with pointers, decodes each full record (up to the next NUL)
as cp932 (plain shift_jis raises on the 0x8740/41 control pairs v0.3 uses),
measures max_len = bytes until the next non-zero byte (records
abut inside their block), writes TSV:
  offset<TAB>max_len<TAB>jp<TAB>en<TAB>ptrs   (ptrs = space-separated hex
  locations of the 4-byte GBA pointers; en empty = leave row alone)

insert: writes `en` as cp932 + NUL at each offset, NUL-pads to max_len.
If en doesn't fit in place, it goes to the free area at the end of the ROM (chained past
whatever the previous insert stage put there) and every
pointer in the row is repointed (values verified to reference the old string).
Rows already rekeyed into the free zone (TSV offset >= RELOC_FLOOR) are repaired in
place: a fresh build still points them at the pre-rekey string.
Byte-for-byte round trip with en=jp is asserted by selftest.
"""
import re
import struct
import sys

import numpy as np

TSV_COLS = 5
FREE = 0x7FC748  # floor: 0x7FC730 + 24 = the last used record (岸本薫); ROM end is NUL from here
RELOC_FLOOR = 0x7FC78C  # first rekeyed record (pass 103). A row at or above it lives in the
                        # free zone; a fresh build's pointers still reference the pre-rekey
                        # slot, so the in-place write must repair them (see insert()).


def free_at(rom):
    """Where the next overflow string goes: one byte past the start of the trailing NUL
    run, so the string already there keeps its terminator, never below FREE. build.py runs
    two insert stages over the same ROM, so the second chains past the first's overflow
    strings - with a fixed FREE the second wrote on top of the first."""
    a = np.frombuffer(rom, dtype=np.uint8)
    nz = np.flatnonzero(a)
    return max(int(nz[-1]) + 2, FREE) if nz.size else FREE


def load_ptrs(path):
    out = []
    for line in open(path, encoding="utf-8"):
        m = re.match(r"0x([0-9a-fA-F]{6})\s+\d+B\s+(.+?)\s+<-\s+(.*)$", line)
        if m:
            out.append((int(m.group(1), 16), [int(x, 16) for x in re.findall(r"0x([0-9a-fA-F]{6})", m.group(3))]))
    return out


def extract(built, ptrs_file, tsv):
    rom = open(built, "rb").read()
    rows = []
    for off, ptrs in load_ptrs(ptrs_file):
        end = off
        while end < len(rom) and rom[end] != 0:
            end += 1
        try:
            jp = rom[off:end].decode("cp932")
        except UnicodeDecodeError:
            continue  # garbage/false-positive run
        if len(jp) < 2:
            continue
        nxt = end + 1
        while nxt < len(rom) and rom[nxt] == 0:
            nxt += 1
        rows.append((off, nxt - off, jp, ptrs))
    with open(tsv, "w", encoding="utf-8", newline="") as f:
        for off, m, jp, ptrs in rows:
            f.write("\t".join([hex(off), str(m), jp, "", " ".join(hex(p) for p in ptrs)]) + "\n")
    print(f"{len(rows)} rows -> {tsv}")


def read_tsv(tsv):
    rows = []
    for line in open(tsv, encoding="utf-8"):
        if line.startswith("#"):
            continue
        if not line.strip():
            continue
        parts = line.rstrip("\n").split("\t")
        assert len(parts) == TSV_COLS, f"bad column count in {tsv}: {parts!r}"
        rows.append(parts)
    return rows


def insert(built, tsv, out, pool=0):
    rom = bytearray(open(built, "rb").read())
    limit = len(rom)  # the cart as handed in: a write past it grows the image silently
    free = max(free_at(rom), pool)
    rows = read_tsv(tsv)
    # Rekeyed records live in the free zone with live pointers into them: the
    # overflow chain skips past their spans instead of chaining onto them
    reserved = sorted((int(o, 16), int(o, 16) + int(m))
                      for o, m, *_ in rows if int(o, 16) >= RELOC_FLOOR)
    for off_s, max_s, jp, en, ptrs_s in rows:
        off, max_len = int(off_s, 16), int(max_s)
        if not en.strip():
            continue
        data = en.encode("cp932")
        if len(data) + 1 <= max_len:
            rom[off:off + max_len] = data + b"\0" * (max_len - len(data))
            if off >= RELOC_FLOOR:
                for p in [int(x, 16) for x in ptrs_s.split()]:
                    struct.pack_into("<I", rom, p, 0x08000000 + off)
            continue
        # repoint: place in free area, fix every verified pointer
        ptrs = [int(x, 16) for x in ptrs_s.split()]
        if not ptrs:
            raise SystemExit(f"0x{off:06X}: en needs {len(data)+1}B, only {max_len}B, no pointers to repoint")
        span = len(data) + 1
        # idempotence: every pointer already lands on this exact string, so the row
        # was repointed by an earlier build - inserting into a built ROM is a noop
        done = True
        for p in ptrs:
            c = int.from_bytes(rom[p:p + 4], "little") - 0x08000000
            if not (0 <= c < limit) or rom[c:c + span] != data + b"\0":
                done = False
                break
        if done:
            continue
        # pointers carry this row's whole history: the original slot, a relocation
        # copy at a free-area frontier, a region-gap copy, or an earlier pool copy.
        # Only an out-of-ROM pointer means the TSV column is wrong.
        for p in ptrs:
            c = int.from_bytes(rom[p:p + 4], "little") - 0x08000000
            if not (0 <= c < limit):
                raise SystemExit(f"0x{off:06X}: pointer at {hex(p)} does not reference the string")
        new = free
        moved = True
        while moved:
            moved = False
            for a, b in reserved:
                if new < b and a < new + span:
                    new, moved = b, True
        rom[new:new + span] = data + b"\0"
        free = new + span
        if free > limit:
            raise SystemExit("free area exhausted")
        rom[off:off + max_len] = b"\0" * max_len
        for p in ptrs:
            struct.pack_into("<I", rom, p, 0x08000000 + new)
    open(out, "wb").write(bytes(rom))
    print(f"wrote {out} (free now {hex(free)})")


def extend(path, size):
    """Pad the image with NULs up to size; idempotent. The 8 MB cart has no free
    region left for relocations (pass 110: free zone FULL at 0x7FFFF8), but the GBA
    address space runs to 0x0DFFFFFF and the game never reads past 0x7FADD7, so a
    16 MB image is inert space the relocated text pool can use."""
    n = len(open(path, "rb").read())
    if n >= size:
        print("already 0x%X bytes" % n)
        return
    with open(path, "ab") as f:
        f.write(b"\0" * (size - n))
    print("extended to 0x%X bytes" % size)


def repack(tsv):
    """Repack the rekeyed rows (off >= RELOC_FLOOR) edge-to-edge from RELOC_FLOOR.
    The free zone holds them with 1-3 B dead gaps between the old placements, so
    the overflow chain has no contiguous block left anywhere; repacking frees the
    zone tail as one piece. insert() repoints each row's pointers, so nothing but
    the TSV references the old offsets."""
    rows = read_tsv(tsv)
    assert all(len(r) == TSV_COLS for r in rows), "ragged tsv"
    cur, moved, out = RELOC_FLOOR, 0, []
    for off_s, max_s, jp, en, ptrs_s in rows:
        if en.strip() and int(off_s, 16) >= RELOC_FLOOR:
            n = len(en.encode("cp932")) + 1
            off_s, max_s = "0x%x" % cur, str(n)
            cur += n
            moved += 1
        out.append((off_s, max_s, jp, en, ptrs_s))
    with open(tsv, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join("\t".join(r) for r in out) + "\n")
    print("repacked %d rows, zone now 0x%X-0x%X" % (moved, RELOC_FLOOR, cur))


def selftest(built="build/Hikaru no Go (English).gba"):
    import os
    tmp = "/tmp/text2_selftest"
    os.makedirs(tmp, exist_ok=True)
    extract(built, "text/jp_ptrs2.txt", f"{tmp}/t.tsv")
    rows = read_tsv(f"{tmp}/t.tsv")
    assert rows, "extract produced no rows"
    assert all(len(r) == TSV_COLS for r in rows)
    with open(f"{tmp}/t.tsv", "w", encoding="utf-8", newline="") as f:
        f.write("\n".join("\t".join(r[:3] + [r[2], r[4]]) for r in rows) + "\n")
    insert(built, f"{tmp}/t.tsv", f"{tmp}/t.gba")
    same = open(f"{tmp}/t.gba", "rb").read() == open(built, "rb").read()
    assert same, "round trip not byte-identical"
    print("selftest ok:", len(rows), "rows round-trip byte-identical")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "extract":
        extract(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "insert":
        pool, args = 0, []
        for a in sys.argv[2:]:
            if a.startswith("--pool="):
                pool = int(a.split("=", 1)[1], 0)
            else:
                args.append(a)
        insert(args[0], args[1], args[2], pool)
    elif cmd == "extend":
        extend(sys.argv[2], int(sys.argv[3], 0))
    elif cmd == "selftest":
        selftest()
    else:
        raise SystemExit("usage: text2.py extract|insert|repack|selftest|extend ROM SIZE [--pool=HEX]")
