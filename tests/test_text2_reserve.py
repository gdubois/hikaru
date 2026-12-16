"""Cross-stage free-zone reservation: every insert stage chains its overflow
strings past the RELOC spans of the SIBLING stages too, not just its own rows.

The free zone is shared: build.py runs text2.py insert three times over the same
ROM. A chain that lands inside a sibling's in-place RELOC span gets cut
mid-string when that sibling's stage writes its own record over it - the clobber
the 2026-12-16 audit caught ('Sa Black' at 0x7FC78A was the script stage's
' Black' at 0x7FC78C slicing the untranslated stage's chained 'Save data is
damaged...'). The negative control below reproduces exactly that shape.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tools"))
import text2  # noqa: E402

ROM_SIZE = 0x800000
EN1 = b"E1" * 6          # 12 chars, repoints (max 8): span 13 at 0x7FC780
EN2 = b"S2" * 9          # 18 chars, repoints (max 12): span 19, would land
                         # on the sibling's RELOC span without the reservation
JP = "jp"


def write_tsv(path, off, max_len, en, ptr):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\t".join([hex(off), str(max_len), JP, en.decode(), ptr]) + "\n")


def seed_rom(path):
    rom = bytearray(ROM_SIZE)
    rom[0x7FC77E] = 0x01          # free_at -> 0x7FC780
    for slot, off in ((0x2D5000, 0x7FC700), (0x2D5004, 0x7FC720),
                      (0x2D5008, 0x7FC78C)):
        struct.pack_into("<I", rom, slot, 0x08000000 + off)
    with open(path, "wb") as f:
        f.write(bytes(rom))


def read_slot(path, ptr):
    rom = open(path, "rb").read()
    return rom, int.from_bytes(rom[0x2D5004:0x2D5008], "little") - 0x08000000


def test_chain_skips_sibling_reloc_span(tmp_path):
    rom0 = tmp_path / "rom0.gba"
    tsv_a = tmp_path / "a.tsv"
    tsv_b = tmp_path / "b.tsv"
    seed_rom(rom0)
    write_tsv(tsv_a, 0x7FC78C, 16, b"A" * 8, "0x2D5008")   # sibling RELOC row
    write_tsv(tsv_b, 0x7FC700, 8, EN1, "0x2D5000")
    write_tsv(tsv_b, 0x7FC720, 12, EN2, "0x2D5004")
    out1 = tmp_path / "out1.gba"
    out2 = tmp_path / "out2.gba"
    text2.insert(str(rom0), str(tsv_b), str(out1), reserve_tsvs=(str(tsv_a),))
    text2.insert(str(out1), str(tsv_a), str(out2))
    rom, c = read_slot(str(out2), 0x2D5004)
    assert c >= 0x7FC79C, "chain landed inside the sibling's RELOC span"
    assert rom[c:c + len(EN2) + 1] == EN2 + b"\0"


def test_without_reservation_the_sibling_clobbers_the_chain(tmp_path):
    """Negative control: the pre-fix call shape reproduces the cut string."""
    rom0 = tmp_path / "rom0.gba"
    tsv_a = tmp_path / "a.tsv"
    tsv_b = tmp_path / "b.tsv"
    seed_rom(rom0)
    write_tsv(tsv_a, 0x7FC78C, 16, b"A" * 8, "0x2D5008")
    write_tsv(tsv_b, 0x7FC700, 8, EN1, "0x2D5000")
    write_tsv(tsv_b, 0x7FC720, 12, EN2, "0x2D5004")
    out1 = tmp_path / "out1.gba"
    out2 = tmp_path / "out2.gba"
    text2.insert(str(rom0), str(tsv_b), str(out1))
    text2.insert(str(out1), str(tsv_a), str(out2))
    rom, c = read_slot(str(out2), 0x2D5004)
    assert rom[c:c + len(EN2) + 1] != EN2 + b"\0", "clobber no longer reproduces"