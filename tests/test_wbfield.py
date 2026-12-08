"""The tightened pointer predicate in tools/wbfield.py: only words in runtime
pointer contexts (aligned table runs, scriptmap slots, the kifu record pointer)
block a widen. Synthetic bytes only - no ROM needed."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import wbfield


def _rom(words, size=0x100):
    rom = bytearray(size)
    for addr, val in words.items():
        rom[addr:addr + 4] = val.to_bytes(4, "little")
    return bytes(rom)


def test_table_run_shape():
    # 6 consecutive pointer-like words = a table run; 2 = not (min_run 3)
    rom = _rom({0x40 + 4 * k: 0x08000080 + k for k in range(6)})
    assert wbfield.table_runs(rom) == [(0x40, 0x58)]
    rom = _rom({0x40: 0x08000080, 0x44: 0x08000084})
    assert wbfield.table_runs(rom) == []


def test_pointer_hits_finds_unaligned_too():
    rom = _rom({0x40: 0x08000080, 0x82: 0x08000080})  # same word, aligned + unaligned
    hits = wbfield.pointer_hits(rom)
    assert (0x80, 0x40) in hits and (0x80, 0x82) in hits


def test_audit_blocks_table_run_unaligned_and_slots():
    runs = [(0x40, 0x58)]
    slots = {0x60}
    hits = [(0x90, 0x44),        # aligned, inside the run -> blocks
            (0x91, 0x42),        # unaligned -> never blocks
            (0x92, 0x60),        # scriptmap slot -> blocks
            (0x93, 0x70),        # aligned, no context -> does not block
            (0x94, wbfield.KIFU_REC_PTR)]  # kifu record pointer -> blocks
    aud = wbfield.audit_hits(hits, runs, slots)
    assert [a[2] for a in aud] == [True, False, True, False, True]
    assert aud[0][3].startswith("table run")
    assert aud[1][3] == "unaligned"
    assert aud[2][3] == "scriptmap slot"
    assert aud[3][3] == "no table context"
    assert aud[4][3] == "kifu record pointer"


def test_end_to_end_synthetic():
    # a dense record table whose entries point into a "row tail"; one stray
    # aligned word in code-like noise (no table context) must not block.
    tail = 0x80
    rom = bytearray(0xC0)
    for k in range(4):  # table at 0x40: points at tail+k (inside an 8-byte tail)
        rom[0x40 + 4 * k:0x44 + 4 * k] = (0x08000000 + tail + k).to_bytes(4, "little")
    rom[0x88:0x8C] = (0x08000000 + tail + 2).to_bytes(4, "little")  # stray at 0x88 (aligned, no run)
    rom = bytes(rom)
    runs = wbfield.table_runs(rom)
    assert runs == [(0x40, 0x50)]
    hits = [(t, a) for t, a in wbfield.pointer_hits(rom) if tail <= t < tail + 8]
    aud = wbfield.audit_hits(hits, runs, set())
    blocks = {a for a, _t, b, _c in aud if b}
    assert blocks == {0x40, 0x44, 0x48, 0x4C}  # table entries only; 0x88 does not block