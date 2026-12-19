"""GBA internal-RAM region classification for the trace dumps.

pcbreak.py and rambbp.py print a hexdump of the RAM window a register points
into when a trace stop lands. The region arithmetic lived inline in both tools
- and both once masked the register with 0xFFFFFF before classifying it,
which zeroes every 0x02xxxxxx / 0x03xxxxxx pointer, so the dump silently
skipped the very registers worth printing. One fact, one place: classify()
maps a raw register value to (region, offset), or None when the value does
not point into internal RAM.

Boundaries: wram 0x02000000-0x02FFFFFF, iwram 0x03000000-0x03007FFF
(the trace tools' window cap 0x03008000 is exclusive). Cartridge ROM,
palette/VRAM/OAM and SRAM are not internal RAM and classify as None.
"""

WRAM_BASE = 0x02000000
IWRAM_BASE = 0x03000000
IWRAM_END = 0x03008000


def classify(v):
    """(region, offset) for a raw register value; None outside internal RAM."""
    if WRAM_BASE <= v < IWRAM_END:
        reg = "iwram" if v >= IWRAM_BASE else "wram"
        base = IWRAM_BASE if reg == "iwram" else WRAM_BASE
        return reg, v - base
    return None