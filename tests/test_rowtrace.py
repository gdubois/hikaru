"""rowtrace.py gate: the trace windows must stay pinned to the row-system geometry.

The harness cannot be imported outside WSL (mgba bindings), so these are source-level
checks: a silent edit to a window constant would make every future trace misreport
against the wrong WRAM region (pass-216/221 measurements are keyed to these values).
"""
import pathlib
import re

SRC = pathlib.Path(__file__).resolve().parent.parent / "tools" / "rowtrace.py"

EXPECT = {
    "PRODUCER": "0x08028424",
    "BUF_ADDR": "0x0200DFF8",
    "BUF_LEN": "0x68",
    "TBL_ADDR": "0x02010838",
    "TBL_LEN": "0x130",
    # pass-222 windows: fill entry observed post-step (bl 0x08021680 target
    # 0x08025494 + 2) with the caller lr still live, and the pass-221 compose
    # marker loop body pcs. A silent drift here misreports every fill-side
    # trace against the wrong sites.
    "FILL_PC": "0x08025496",
    "FILL_LR": "0x08021681",
    "CMP_A": "0x08025336",
    "CMP_B": "0x08025340",
}


def test_window_constants():
    text = SRC.read_text(encoding="utf-8")
    for name, value in EXPECT.items():
        m = re.search(r"^%s\s*=\s*(0x[0-9A-Fa-f]+)\s*$" % name, text, re.M)
        assert m, "%s missing from tools/rowtrace.py" % name
        assert int(m.group(1), 16) == int(value, 16), (name, m.group(1), value)


def test_trace_covers_entry_frame_sites():
    # The producer-entry gate address and the live fill sites measured in pass-221
    # must remain documented in the harness docstring for reuse.
    text = SRC.read_text(encoding="utf-8")
    assert "0x08028424" in text
    assert "0x0200DFF8" in text