"""Apply a 3-col TSV (rom_offset, old_hex, new_hex) to a copy of a ROM.

Same row form as patches/*.tsv, but for candidate bytes proven on scratch:
the applier refuses any row whose old_hex does not match the source ROM at
the offset, so a stale candidate can never write blind. Usage:
    python3 tools/banner_colour_apply.py CANDIDATE.tsv ROM_IN ROM_OUT
"""
import argparse
import hashlib


def parse_tsv(path):
    rows = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        off, old, new = line.split("\t")
        rows.append((int(off, 0), old, new))
    return rows


def apply_tsv(tsv_path, src_path, dst_path):
    rom = bytearray(open(src_path, "rb").read())
    for off, old, new in parse_tsv(tsv_path):
        cur = rom[off:off + len(old) // 2]
        if cur.hex() != old:
            raise ValueError(f"old_hex mismatch at 0x{off:X}")
        rom[off:off + len(old) // 2] = bytes.fromhex(new)
    out = bytes(rom)
    with open(dst_path, "wb") as f:
        f.write(out)
    return hashlib.sha1(out).hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("tsv")
    ap.add_argument("src")
    ap.add_argument("dst")
    a = ap.parse_args(argv)
    print(apply_tsv(a.tsv, a.src, a.dst))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())