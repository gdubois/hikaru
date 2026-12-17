"""Pin the arithmetic tools/ewram_step.py reports settle writers with."""
import _boot  # noqa: F401
import ewram_step


def test_changed_windows_flags_the_record_ring_window():
    prev = [b"\x00" * 8, b"\x00" * 8, b"\x00" * 8]
    cur = [b"\x00" * 8, b"\x00" * 8, b"\x01\x00" + b"\x00" * 6]
    # A change in the LAST window must not be missed: pinning the wrong
    # writer (tile ring while the record ring moved) sent slices to the
    # wrong function.
    assert ewram_step.changed_windows(prev, cur) == [2]


def test_changed_windows_empty_when_identical():
    same = [b"\x01" * 8] * 3
    assert ewram_step.changed_windows(same, list(same)) == []


def test_rec_index_does_not_wrap_below_base():
    # Thumb cmp wraps a below-base record to a huge unsigned value; the
    # pass-197 gate misrouted head records with exactly that wrap.
    assert ewram_step.rec_index(0x02005FB8, 0x02005FD8) == -4
    assert ewram_step.rec_index(0x02005FE0, 0x02005FD8) == 1
    assert ewram_step.rec_index(0x02005FD8, 0x02005FD8) == 0