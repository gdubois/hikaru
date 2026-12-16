"""The v0.3-gap sweep must catch a live JP string the corpus missed and must not
report strings the corpus already covers - a miss here ships v0.3 English next to
retranslated lines, the exact inconsistency the full retranslation pass exists to
remove. Fixture ROM is hand-built: pointer-table slots at 0x8/0xc/0x30, strings at
0x10/0x20, one undecodable string at 0x3c."""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import retrans_gap  # noqa: E402

JP1 = "テスト一".encode("shift_jis")
JP2 = "テスト二".encode("shift_jis")


def make_rom():
    rom = bytearray(0x40)
    rom[0x8:0xc] = struct.pack("<I", 0x08000010)   # slot -> string 1
    rom[0xc:0x10] = struct.pack("<I", 0x08000020)  # slot -> string 2
    rom[0x30:0x34] = struct.pack("<I", 0x0800003c) # slot -> undecodable
    rom[0x10:0x10 + len(JP1)] = JP1 + b"\x00"
    rom[0x20:0x20 + len(JP2)] = JP2 + b"\x00"
    rom[0x3c:0x3e] = b"\xff\xff"
    return bytes(rom)


def make_xml(tmp_path):
    xml = tmp_path / "mini.xml"
    xml.write_text(
        "<translation>"
        '<text pointer="8">One</text>'
        '<text pointer="c">Two</text>'
        '<text pointer="8">One again</text>'      # duplicate slot, dedup by offset
        '<text pointer="30">Bad</text>'           # undecodable JP, skipped
        '<text pointer="c">Two &amp; more</text>'  # entity unescape + dedup
        "</translation>",
        encoding="utf-8",
    )
    return str(xml)


def make_corpus(tmp_path):
    corpus = tmp_path / "corpus.tsv"
    corpus.write_text(
        "# comment line\n"
        "0x20\t8\t%s\tTwo\t0x0\n" % JP2.decode("shift_jis"),
        encoding="utf-8",
    )
    return str(corpus)


def test_gap_reports_only_the_missed_live_string(tmp_path):
    rom = make_rom()
    rows = retrans_gap.gap_rows(rom, make_xml(tmp_path), [make_corpus(tmp_path)])
    assert rows == [("0x10", "テスト一", "One")]


def test_entity_unescape_applied_to_en_current(tmp_path):
    rom = make_rom()
    xml = tmp_path / "ent.xml"
    xml.write_text('<text pointer="c">Two &amp; more</text>', encoding="utf-8")
    # corpus does NOT cover string 2 here -> row emitted with unescaped entity
    rows = retrans_gap.gap_rows(rom, str(xml), [])
    assert rows == [("0x20", "テスト二", "Two & more")]
