"""Tilemap-writer trace contract (pass 138 tool, pytest-importable since the
pass-150 window): the watchpoint grid must cover every u16 tilemap cell at the
default step, an explicit step must override it, and the segment map must break
exactly at the 1 MB edges. A wrong grid silently skips cells - the trace then
reports "no writer" for a writer that exists (the pass-137 failure mode) - and
a loose segment edge pokes the wrong memory bus instead of failing loudly."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gfx_tilemap_writer as tw  # pure helpers only; bindings load lazily in main()


def test_default_step_covers_the_u16_cell_grid():
    # The tilemap is a u16 cell grid: one watchpoint per 2 bytes is what makes
    # "every cell watched" true. A step regression (1 or 4) either doubles the
    # watchpoint count past what mGBA handles or silently skips cells.
    addrs = tw.parse_range("0x6000000:2048")
    assert addrs == list(range(0x6000000, 0x6000000 + 2048, 2))
    assert len(addrs) == 1024  # the 0x800-byte grid math from the tool's docstring


def test_explicit_step_overrides_the_default():
    assert tw.parse_range("0x200:32:8") == list(range(0x200, 0x200 + 32, 8))


def test_range_window_is_half_open():
    # LEN bytes from START: the last watched address must stay inside
    # [START, START+LEN) - watching START+LEN would trap writes the caller
    # never asked about.
    assert tw.parse_range("0x6000000:4:2") == [0x6000000, 0x6000002]


def test_specs_are_hex_with_0x_prefix():
    # Every caller writes the grammar as 0x-prefixed hex; int(x, 0) must keep
    # accepting it (a decimal-only parse would crash the run, or worse, watch
    # unrelated addresses).
    assert tw.parse_range("0x02000000:16:4") == [
        0x02000000, 0x02000004, 0x02000008, 0x0200000C]


def test_segment_windows_are_one_mb_each():
    # The tool watches 1 MB windows per RAM type, not the full 16 MB GBA
    # regions: every implemented RAM fits its window (wram 256K, iwram 32K,
    # vram 96K, sram 64K) and the rest of each region is unimplemented hole.
    # A widened or narrowed window silently drops the cells the trace exists
    # to watch.
    assert tw.segment_for(0x02000000) == ("wram", 0x02000000)
    assert tw.segment_for(0x020FFFFF) == ("wram", 0x02000000)   # last byte of the window
    assert tw.segment_for(0x02100000) is None                   # window end exclusive
    assert tw.segment_for(0x03000000) == ("iwram", 0x03000000)
    assert tw.segment_for(0x03007FF0) == ("iwram", 0x03000000)  # trace stack base lives here
    assert tw.segment_for(0x030FFFFF) == ("iwram", 0x03000000)
    assert tw.segment_for(0x03100000) is None
    assert tw.segment_for(0x06000000) == ("vram", 0x06000000)
    assert tw.segment_for(0x060FFFFF) == ("vram", 0x06000000)
    assert tw.segment_for(0x06100000) is None
    assert tw.segment_for(0x0E000000) == ("sram", 0x0E000000)
    assert tw.segment_for(0x0E0FFFFF) == ("sram", 0x0E000000)
    assert tw.segment_for(0x0E100000) is None


def test_non_ram_buses_return_none_so_poke_fails_loudly():
    # ROM (0x08......), the BIOS mirror (0x00......) and anything past SRAM
    # must not map: poke() turns None into SystemExit("no segment ...") instead
    # of writing through a wrong-segment handle.
    assert tw.segment_for(0x08000000) is None
    assert tw.segment_for(0x00000000) is None
    assert tw.segment_for(0x0FFFFFFF) is None
