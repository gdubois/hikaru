#!/usr/bin/env python3
"""tbl_validate.py - decode and check every text pointer entry named by text/script.tsv.

Encoding (proven in docs/re/text-pointer.md): each col-5 cell holds one or more
space-separated ROM offsets of a u32 little-endian ABSOLUTE GBA pointer
(0x08xxxxxx). The u32 at that offset is the string's GBA address; the target is a
NUL-terminated Shift-JIS string. Table order/stride is layout only, not encoding.

  python3 tools/tbl_validate.py ROM [--tsv text/script.tsv] [--expect en|jp]

--expect en checks the pointer target against the `en` column (built ROM);
--expect jp checks it against the `jp` column (base JP ROM). Prints every
unexplained entry (bad pointer value, missing NUL, byte mismatch) and exits
non-zero if any exist.
"""
import argparse
import struct
import sys

BASE = 0x08000000


def cstr(rom, off):
    """NUL-terminated string bytes at off, or None if no NUL before EOF."""
    if not (0 <= off < len(rom)):
        return None
    end = rom.find(b"\0", off)
    if end < 0:
        return None
    return rom[off:end]


def expected_bytes(text):
    """The ROM bytes a script.tsv column value must appear as (SJIS first)."""
    for enc in ("shift_jis", "utf-8"):
        try:
            return text.encode(enc), enc
        except UnicodeEncodeError:
            continue
    return None, None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("rom")
    ap.add_argument("--tsv", default="text/script.tsv")
    ap.add_argument("--expect", choices=("en", "jp"), default="en")
    ap.add_argument("--max-shown", type=int, default=20)
    a = ap.parse_args()

    rom = open(a.rom, "rb").read()
    with open(a.tsv, encoding="utf-8") as f:
        rows = [ln.rstrip("\n").split("\t") for ln in f if ln.strip()]

    checked = bad = skipped = 0
    shown = 0
    for lineno, r in enumerate(rows, 1):
        want_text = r[3] if a.expect == "en" else r[2]
        want, enc = expected_bytes(want_text)
        if not want_text:
            # upstream-added rows (button prompts) have no source-column text to check
            skipped += len(r[4].split())
            continue
        for p in r[4].split():
            checked += 1
            loc = int(p, 16)
            why = None
            if loc + 4 > len(rom):
                why = "ptr location past EOF"
                got = None
            else:
                pv = struct.unpack_from("<I", rom, loc)[0]
                if not (BASE <= pv < BASE + len(rom)):
                    why = "not an absolute 0x08 pointer"
                    got = None
                else:
                    got = cstr(rom, pv - BASE)
                    if want is None:
                        why = "column not encodable"
                    elif got is None:
                        why = "no NUL terminator at target"
                    elif got != want:
                        why = "bytes differ (%s)" % enc
            if why:
                bad += 1
                if shown < a.max_shown:
                    shown += 1
                    print("line %d ptr@%s: %s (got %r, want %r)"
                          % (lineno, p, why, (got or b"")[:24], (want or b"")[:24]))
    print("%s: %d/%d pointer entries resolve to the %s column%s"
          % (a.rom, checked - bad, checked, a.expect,
             " (%d skipped, empty column)" % skipped if skipped else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())