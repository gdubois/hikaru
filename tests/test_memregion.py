"""memregion.classify pins the RAM-window contract the trace dumps ride on.

The bug this catches: a register pointing into EWRAM/IWRAM whose dump was
silently skipped - the inline arithmetic once masked the register first,
which zeroes every internal-RAM pointer, and the region caps were off by
one (0x03008000 read as wram, 0x02FFFFFF as iwram). Both failures make a
trace dump print nothing or the wrong window for a pointer the user asked
about; both are pure-arithmetic here, so no emulator is needed.
"""
from memregion import classify


def test_wram_boundaries():
    assert classify(0x02000000) == ("wram", 0)
    assert classify(0x0200E000) == ("wram", 0xE000)
    assert classify(0x02FFFFFF) == ("wram", 0xFFFFFF)


def test_iwram_boundaries():
    assert classify(0x03000000) == ("iwram", 0)
    assert classify(0x03007FFF) == ("iwram", 0x7FFF)


def test_cap_is_exclusive_and_external_is_none():
    assert classify(0x03008000) is None
    assert classify(0x02000000 - 1) is None
    assert classify(0x01000000) is None      # cartridge ROM
    assert classify(0x06000000) is None      # SRAM
    assert classify(0x04000000) is None      # I/O
    assert classify(0x0) is None