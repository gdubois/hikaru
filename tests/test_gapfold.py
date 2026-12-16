"""gapfold must append rows that text2.py insert repoints through LIVE pointer
cells. The plausible bug: a gap record whose xml slot went stale when an earlier
pass repointed it - folding through the slot patches a cell another record owns
(or one no longer pointing at the record) and the player keeps seeing the old
string; or an in-place write at the stale JP address clobbers the neighbour's
slot. So: ptrs come from a scan of the built ROM; a record no live pointer
reaches is not a gap (an earlier pass repointed it and its live string is
already English) and drops; records compliance.tsv already owns drop instead
of declaring the record twice."""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import gapfold  # noqa: E402

ROM_SIZE = 0x100
# the xml variant drops the trailing 。 the live string carries (0x2d5800 in the
# real corpus); the row's jp column must be the ROM's bytes, not the xml's.
LIVE_JP = "あ。".encode("cp932") + b"\x00"
GAP_OUT = "0x10\tKana retranslated\n"
COMPLIANCE = ""


def put_ptr(rom, cell, target):
    struct.pack_into("<I", rom, cell, 0x08000000 + target)


def setup(tmp_path, rom, compliance=COMPLIANCE, base=None):
    paths = {}
    for name, text in (("gapout", GAP_OUT),
                       ("corpus", "0x80\t4\tき\tKi\t0x60\n"),
                       ("compliance", compliance)):
        p = tmp_path / (name + ".tsv")
        p.write_text(text, encoding="utf-8")
        paths[name] = str(p)
    rom_path = tmp_path / "rom.gba"
    rom_path.write_bytes(bytes(rom))
    paths["rom"] = str(rom_path)
    base_path = tmp_path / "base.gba"
    base_path.write_bytes(bytes(base if base is not None else rom))
    paths["base"] = str(base_path)
    return paths


def rows_for(paths, **kw):
    rom = open(paths["rom"], "rb").read()
    base = open(paths["base"], "rb").read()
    return [r for r, _ in gapfold.gap_rows(rom, base, paths["gapout"],
                                           kw.get("compliance")) if r]


def test_discovered_cell_wins_over_stale_slot(tmp_path):
    rom = bytearray(ROM_SIZE)
    rom[0x10:0x10 + len(LIVE_JP)] = LIVE_JP
    put_ptr(rom, 0x20, 0x10)  # the only live reference to the record
    put_ptr(rom, 0x40, 0x30)  # the xml slot now belongs to another record
    paths = setup(tmp_path, rom)
    rows = rows_for(paths)
    assert len(rows) == 1
    assert rows[0] == ["0x10", "0", "あ。", "Kana retranslated", "0x20"]


def test_repointed_record_is_dropped(tmp_path):
    rom = bytearray(ROM_SIZE)  # no cell points at 0x10 anymore
    put_ptr(rom, 0x40, 0x50)  # slot holds a pool copy: the live string moved
    paths = setup(tmp_path, rom)
    assert rows_for(paths) == []


def test_inplace_v03_record_keeps_base_jp(tmp_path):
    rom = bytearray(ROM_SIZE)
    rom[0x10:0x16] = b"Kana\x00"  # v0.3 wrote EN at the JP address in place
    put_ptr(rom, 0x20, 0x10)
    base = bytearray(ROM_SIZE)
    base[0x10:0x10 + len(LIVE_JP)] = LIVE_JP
    paths = setup(tmp_path, rom, base=base)
    rows = rows_for(paths)
    assert len(rows) == 1
    assert rows[0] == ["0x10", "0", "あ。", "Kana retranslated", "0x20"]


def test_dead_record_is_dropped(tmp_path):
    rom = bytearray(ROM_SIZE)
    rom[0x10:0x10 + len(LIVE_JP)] = LIVE_JP
    paths = setup(tmp_path, rom)  # slot 0x40 holds zero: nothing references the record
    assert rows_for(paths) == []


def test_compliance_owned_record_is_dropped(tmp_path):
    rom = bytearray(ROM_SIZE)
    rom[0x10:0x10 + len(LIVE_JP)] = LIVE_JP
    put_ptr(rom, 0x20, 0x10)
    paths = setup(tmp_path, rom, compliance="0x10\t4\tひ\tHi\t0x20\n")
    assert rows_for(paths, compliance=paths["compliance"]) == []


def test_main_appends_wellformed_row_to_corpus(tmp_path):
    rom = bytearray(ROM_SIZE)
    rom[0x10:0x10 + len(LIVE_JP)] = LIVE_JP
    put_ptr(rom, 0x20, 0x10)
    paths = setup(tmp_path, rom)
    gapfold.main(["--rom", paths["rom"], "--base", paths["base"],
                  "--gapout", paths["gapout"], "--corpus", paths["corpus"]])
    lines = open(paths["corpus"], encoding="utf-8").read().split("\n")
    assert lines[1] == "0x10\t0\tあ。\tKana retranslated\t0x20"
    assert lines[0] == "0x80\t4\tき\tKi\t0x60"
