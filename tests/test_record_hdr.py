"""Gate for patches/record_hdr.tsv (pass 233).

The pass-209 cave hook was falsified (pass 212: wrong scene gate black-freezes
every build; pass 232: the committed byte patch did not move crt_record).
What survives is the one byte that does work: the row-0 descriptor word at
0x082CF1D0 (file offset 2945488) is 0x83000007; its low byte sets the
compose cap 2*byte+1 (0x251A6-0x251B0 / 0x252A2-0x252AC), so 0x07 caps the
header at 15 pairs and clips "Name AAAAAAAA /Rank". 0x0d raises the cap to
27, and the named-save record_panel header renders in full (vision-proven,
pass 233). The keyboard-flow crt_record clip is a separate scene-side drop
and is NOT fixed by this byte; do not re-litigate byte+1/byte+2 here (both
falsified by vision, pass 233).
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
TSV = os.path.join(ROOT, "patches", "record_hdr.tsv")

OFFSET = 2945488  # 0x2CF1D0, row-0 descriptor word 0x83000007


def test_single_byte_cap_raise():
    rows = [ln.strip().split("\t") for ln in open(TSV) if ln.strip() and not ln.startswith("#")]
    assert rows == [[str(OFFSET), "07", "0d"]]


def test_base_rom_carries_the_old_byte():
    with open(ROM, "rb") as f:
        f.seek(OFFSET)
        assert f.read(1) == b"\x07"
