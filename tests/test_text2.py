"""Round-trip gate for the untranslated-text tools: extract from the built ROM,
re-insert with en=jp, result must be byte-identical. Skips without rom/."""
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILT = os.path.join(ROOT, "build", "Hikaru no Go (English).gba")


def test_text2_roundtrip(tmp_path):
    if not os.path.exists(BUILT):
        pytest.skip("built ROM not present (run build.py; needs gitignored rom/)")
    ptrs = os.path.join(ROOT, "text", "jp_ptrs2.txt")
    assert os.path.exists(ptrs)
    tsv = tmp_path / "t.tsv"
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "text2.py"),
                        "extract", BUILT, str(ptrs), str(tsv)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    rows = [ln.split("\t") for ln in tsv.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(rows) > 50, f"only {len(rows)} rows extracted"
    assert all(len(p) == 5 for p in rows)
    tsv.write_text("\n".join("\t".join(p[:3] + [p[2], p[4]]) for p in rows) + "\n", encoding="utf-8")
    out = tmp_path / "t.gba"
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "text2.py"),
                        "insert", BUILT, str(tsv), str(out)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert out.read_bytes() == open(BUILT, "rb").read()


def test_text2_rejects_overflow(tmp_path):
    if not os.path.exists(BUILT):
        pytest.skip("built ROM not present")
    tsv = tmp_path / "t.tsv"
    # an entry deliberately longer than the 8-byte record at 0x6716c
    tsv.write_text("0x06716c\t8\tX\t" + "Y" * 40 + "\t\n", encoding="utf-8")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "text2.py"),
                        "insert", BUILT, str(tsv), str(tmp_path / "o.gba")],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "needs 41B, only 8B" in r.stderr + r.stdout


def test_text2_stages_chain(tmp_path):
    """build.py runs two insert stages over the same ROM: the second must chain past the
    first's overflow strings - a fixed free-area floor let it write on top of them."""
    import struct

    rom = bytearray(b"\0" * 0x7FC800)
    rom[0x1000:0x1005] = b"AAAAA"
    rom[0x1100:0x1105] = b"BBBBB"
    struct.pack_into("<I", rom, 0x200, 0x08001000)
    struct.pack_into("<I", rom, 0x204, 0x08001100)
    src = tmp_path / "src.gba"
    src.write_bytes(bytes(rom))
    rows = (("a.tsv", "0x001000\t8\tAAAAA\t" + "A" * 40 + "\t0x200\n", "A" * 40, 0x200),
            ("b.tsv", "0x001100\t8\tBBBBB\t" + "B" * 40 + "\t0x204\n", "B" * 40, 0x204))
    for name, row, en, slot in rows:
        tsv = tmp_path / name
        tsv.write_text(row, encoding="utf-8")
        out = tmp_path / name.replace(".tsv", ".gba")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "text2.py"),
                            "insert", str(src), str(tsv), str(out)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        src = out
    rom = src.read_bytes()
    for _name, _row, en, slot in rows:
        tgt = int.from_bytes(rom[slot:slot + 4], "little") - 0x08000000
        got = rom[tgt:rom.index(b"\0", tgt)].decode("ascii")
        assert got == en, "%s -> %s: %r != %r" % (hex(slot), hex(tgt), got, en)


def test_text2_rekeys_relocated_row(tmp_path):
    """A row rekeyed into the free zone (col-0 >= RELOC_FLOOR) must have its pointers
    repaired on insert: the base ROM's pointer still references the pre-rekey slot, so
    without the repair a fresh build renders the old string on that row's screens."""
    import struct

    rom = bytearray(b"\0" * 0x7FC800)
    rom[0x1200:0x1205] = b"OLD!!"
    struct.pack_into("<I", rom, 0x200, 0x08001200)
    src = tmp_path / "src.gba"
    src.write_bytes(bytes(rom))
    tsv = tmp_path / "t.tsv"
    tsv.write_text("0x07FC78C\t8\tOLD!!\tNEW\t0x200\n", encoding="utf-8")
    out = tmp_path / "o.gba"
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "text2.py"),
                        "insert", str(src), str(tsv), str(out)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    rom = out.read_bytes()
    assert rom[0x7FC78C:0x7FC78C + 4] == b"NEW\0"
    assert struct.unpack_from("<I", rom, 0x200)[0] == 0x087FC78C


def test_text2_repoint_skips_rekeyed_rows(tmp_path):
    """A repoint must not land on an address a rekeyed row owns: that row's in-place
    repair then clobbers the new string (pass 113: row 0x2707b8's overflow landed on
    the 0x7fc78c '%s+Res.' record and the classroom line shipped as garbage)."""
    import struct

    rom = bytearray(b"\0" * 0x7FC800)
    rom[0x1300:0x1305] = b"OLD!!"
    rom[0x7FC780:0x7FC78B] = b"XXXXXXXXXXX"   # pins free_at() at 0x7FC78C
    struct.pack_into("<I", rom, 0x200, 0x08001300)
    struct.pack_into("<I", rom, 0x204, 0x08001300)
    src = tmp_path / "src.gba"
    src.write_bytes(bytes(rom))
    tsv = tmp_path / "t.tsv"
    tsv.write_text("0x001300\t8\tOLD!!\t" + "Y" * 40 + "\t0x204\n"
                   "0x07FC78C\t8\tXXXXXXXXXXX\tNEW\t0x200\n", encoding="utf-8")
    out = tmp_path / "o.gba"
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "text2.py"),
                        "insert", str(src), str(tsv), str(out)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    rom = out.read_bytes()
    assert rom[0x7FC78C:0x7FC790] == b"NEW\0", "rekeyed row clobbered"
    tgt = struct.unpack_from("<I", rom, 0x204)[0] - 0x08000000
    assert rom[tgt:tgt + 40] == b"Y" * 40, "repointed string clobbered at %s" % hex(tgt)


def test_text2_extend_pads_idempotent(tmp_path):
    """extend pads the image with NULs up to the requested size and is a no-op once
    the image is big enough (build.py pads before the pool insert)."""
    src = tmp_path / "s.gba"
    src.write_bytes(b"\xAA" * 0x100)
    for size, want in (("0x200", 0x200), ("0x200", 0x200), ("0x100", 0x200)):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "text2.py"),
                            "extend", str(src), size], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        assert len(src.read_bytes()) == want


def test_text2_pool_repoints_overflow_rows(tmp_path):
    """--pool places an overflow copy in the extended region and repoints the
    pointer at it; a second insert over the extended ROM is a byte-identical noop."""
    import struct
    rom = bytearray(b"\0" * 0x7FC800)
    rom[0x1300:0x1305] = b"OLD!!"
    struct.pack_into("<I", rom, 0x200, 0x08001300)
    src = tmp_path / "src.gba"
    src.write_bytes(bytes(rom))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "text2.py"),
                        "extend", str(src), "0x800200"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    tsv = tmp_path / "t.tsv"
    tsv.write_text("0x001300\t8\tOLD!!\t" + "Y" * 40 + "\t0x200\n", encoding="utf-8")
    out = tmp_path / "o.gba"
    cmd = [sys.executable, os.path.join(ROOT, "tools", "text2.py"), "insert",
           str(src), str(tsv), str(out), "--pool=0x800000"]
    assert subprocess.run(cmd, capture_output=True, text=True).returncode == 0
    rom = out.read_bytes()
    assert rom[0x800000:0x800029] == b"Y" * 40 + b"\0"
    assert struct.unpack_from("<I", rom, 0x200)[0] == 0x08800000
    assert subprocess.run(cmd, capture_output=True, text=True).returncode == 0
    assert out.read_bytes() == rom, "insert over an extended ROM is not idempotent"
    tsv.write_text("0x001300\t8\tOLD!!\t" + "Z" * 40 + "\t0x200\n", encoding="utf-8")
    out2 = tmp_path / "o2.gba"
    cmd2 = [sys.executable, os.path.join(ROOT, "tools", "text2.py"), "insert",
            str(out), str(tsv), str(out2), "--pool=0x800000"]
    assert subprocess.run(cmd2, capture_output=True, text=True).returncode == 0
    rom2 = out2.read_bytes()
    p2 = struct.unpack_from("<I", rom2, 0x200)[0] - 0x08000000
    assert p2 != 0x800000 and rom2[p2:p2 + 41] == b"Z" * 40 + b"\0"
    assert subprocess.run(cmd2, capture_output=True, text=True).returncode == 0
    assert out2.read_bytes() == rom2, "re-repoint over an already-repointed ROM is not idempotent"
