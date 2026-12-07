#!/usr/bin/env python3
"""relocate_proof.py - relocate one script.tsv row's string to free space and
prove the relocated string renders, cold, on the win9 result card.

  python3 tools/relocate_proof.py SCRATCH.gba --line N [--text TEXT]
      [--out OUT.gba] [--shot-out DIR] [--start 0x7fc78c]

Copies the row's `en` (or --text) + NUL to the first 4-BYTE-ALIGNED offset at
or after --start whose payload run is all zero, repoints every col-5 pointer
entry of the row to it (u32 LE absolute 0x08xxxxxx - the encoding proven in
docs/re/text-pointer.md), then runs the result cold through
tools/mgba_run.py --route tools/routes/win9_record.txt with --shot at the
frame where the score card is on screen.

4-byte alignment is not optional: the card's line copy does an unaligned-word-
tolerant 32-bit load, and the ARM7TDMI ROTATES unaligned word loads, pulling
neighbouring bytes into the string (pass 91's "Wts"/"Bl-" garble). The tool
refuses unaligned destinations; docs/re/text-pointer.md has the byte-level proof.

Exit 0 = ROM patched and the run completed; read the printed shot to judge the
render. The scratch ROM is patched in place unless --out is given.
"""
import argparse
import os
import struct
import subprocess
import sys

BASE = 0x08000000
ROUTE = "tools/routes/win9_record.txt"
FRAMES = 32100   # the result card is on screen from ~f30000; shot at 32000
SHOT_FRAME = 32000


def find_free(rom, start, need):
    """First 4-aligned offset >= start with `need` zero bytes; None if none."""
    off = (start + 3) & ~3
    while off + need <= len(rom):
        if rom[off:off + need] == b"\0" * need:
            return off
        off += 4
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("rom", help="scratch ROM (patched in place unless --out)")
    ap.add_argument("--line", type=int, required=True, help="1-based script.tsv line")
    ap.add_argument("--text", help="string to render (default: the row's en column)")
    ap.add_argument("--tsv", default="text/script.tsv")
    ap.add_argument("--out", help="output ROM (default: patch the input in place)")
    ap.add_argument("--start", type=int, default=0x7FC78C,
                    help="first candidate free offset, 4-aligned up (build.py prints the free floor)")
    ap.add_argument("--shot-out", default=None, help="mgba_run --shot-out directory")
    ap.add_argument("--frames", type=int, default=FRAMES)
    ap.add_argument("--shot-frame", type=int, default=SHOT_FRAME)
    a = ap.parse_args()

    rom = bytearray(open(a.rom, "rb").read())
    with open(a.tsv, encoding="utf-8") as f:
        rows = [ln.rstrip("\n").split("\t") for ln in f if ln.strip()]
    row = rows[a.line - 1]
    text = a.text if a.text is not None else (row[3] or row[2])
    payload = text.encode("shift_jis") + b"\0"

    off = find_free(rom, a.start, len(payload))
    if off is None:
        raise SystemExit("no free 4-aligned run of %d bytes at/after %#x" % (len(payload), a.start))
    assert off % 4 == 0

    rom[off:off + len(payload)] = payload
    ptrs = row[4].split()
    for p in ptrs:
        struct.pack_into("<I", rom, int(p, 16), BASE + off)

    out = a.out or a.rom
    open(out, "wb").write(bytes(rom))
    print("line %d: %r -> %#x (aligned), repointed %s" % (a.line, text, off, ", ".join(ptrs)))

    shot_dir = a.shot_out or (os.path.splitext(out)[0] + "_shot")
    cmd = [sys.executable, "-X", "utf8", "tools/mgba_run.py", out,
           "--route", ROUTE, "--frames", str(a.frames),
           "--shot", str(a.shot_frame), "--shot-out", shot_dir]
    print("run:", " ".join(cmd))
    r = subprocess.run(cmd)
    if r.returncode != 0:
        return r.returncode
    stem = "".join(c if c.isalnum() else "_" for c in os.path.basename(out))
    shot = os.path.join(shot_dir, "%s_f%06d.png" % (stem, a.shot_frame))
    print("shot:", shot if os.path.exists(shot) else shot + " (NOT WRITTEN - check run above)")
    print("judge: the card line must read %r in full" % text)
    return 0


if __name__ == "__main__":
    sys.exit(main())