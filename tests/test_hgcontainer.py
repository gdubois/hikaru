"""hgcontainer grammar: the measured HG container framings parse as documented.

Synthetic containers only - no game ROM. The grammar (headers, record sizes) was
measured against the lesson-band event record on 2026-12-09 (BandCodec,
docs/re/graphics.md "Container decode attempt"); this test pins it so a tool edit
cannot silently misread the framing.
"""
import os
import struct
import sys

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")
sys.path.insert(0, TOOLS)

import hgcontainer  # noqa: E402


def test_type06_metrics_parse(capsys):
    recs = struct.pack("<HHI", 0, 11, 0) + struct.pack("<HHI", 1, 10, 0x11)
    # framing: "HG" + u8 type + u8 pad | u16 0 | u16 cnt | u16 f8 | CD x6 | recs
    rom = b"HG\x06\x00" + struct.pack("<HHH", 0, 2, 2) + b"\xCD" * 6 + recs
    hgcontainer.parse(rom, 0)
    out = capsys.readouterr().out
    assert "type-06 cnt=2 f8=2" in out
    assert "rec1: slot=1 width=10" in out


def test_type03_ramp_channel_order(capsys):
    # framing: "HG" + type + pad | u16 w | u16 h | 8 zero | h x u16 rgb555
    rom = b"HG\x03\x00" + struct.pack("<HH", 8, 2) + b"\0" * 8 \
        + struct.pack("<HH", 0x1D09, 0x0001)
    hgcontainer.parse(rom, 0)
    out = capsys.readouterr().out
    # 0x1D09 is the band ink read as BGR555 -> (57,65,74); rgb555 would be (74,65,57)
    assert "bgr555=( 57, 65, 74)" in out


def test_foreign_bytes_rejected():
    with pytest.raises(AssertionError):
        hgcontainer.parse(b"NO" + b"\0" * 14, 0)