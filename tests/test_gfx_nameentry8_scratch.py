"""The freeze bisect (pass 143 lead 1) runs one edit group per scratch ROM: a scratch
that applies to the wrong offsets, or drifts silently onto a stale image, would send the
bisect to a wrong verdict. These tests pin what each group touches and that drift fails
loudly."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gfx_nameentry8_scratch as sc  # noqa: E402
from gfx_nameentry8 import CODE_EDITS  # noqa: E402

ROM = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")


def _rom():
    if not os.path.exists(ROM):
        pytest.skip("base ROM absent")
    return open(ROM, "rb").read()


def test_empty_group_set_is_a_byte_copy():
    rom = _rom()
    out, applied = sc.build(rom, [])
    assert applied == 0
    assert out == rom


def test_each_group_touches_only_its_own_offsets():
    rom = _rom()
    by_off = {off: (old, new) for off, old, new in CODE_EDITS}
    seen = set()
    for name, offs in sc.GROUPS.items():
        out, applied = sc.build(rom, [name])
        assert applied == len(offs), name
        diff = [i for i in range(len(rom)) if rom[i] != out[i]]
        # every changed byte must belong to one of the group's edits
        touched = set()
        for off in offs:
            old, new = by_off[off]
            touched |= set(range(off, off + len(old)))
        assert set(diff) <= touched, "%s changed outside its edits" % name
        # and every edit byte that differs must have the group's new value
        for off in offs:
            _, new = by_off[off]
            want = bytes.fromhex(new)
            cur = out[off:off + len(want)]
            old = bytes.fromhex(by_off[off][0])
            if cur != old:
                assert cur == want, "%s edit 0x%X did not apply" % (name, off)
        seen |= touched
    # the top-level groups partition the code edits: one edit, one hypothesis
    top = ("CAP", "LIT", "WR", "PAD", "VAL")
    all_offs = [off for g in top for off in sc.GROUPS[g]]
    assert len(all_offs) == len(set(all_offs)), "an edit sits in two top-level groups"
    assert set(all_offs) == {off for off, _, _ in CODE_EDITS}
    # and the half-groups partition their parent exactly
    for parent, halves in (("WR", ("WR_A", "WR_B")), ("PAD", ("PAD_A", "PAD_B"))):
        assert set(sc.GROUPS[halves[0]]) | set(sc.GROUPS[halves[1]]) == set(sc.GROUPS[parent])
        assert not set(sc.GROUPS[halves[0]]) & set(sc.GROUPS[halves[1]])


def test_unknown_group_fails_loudly():
    with pytest.raises(SystemExit):
        sc.build(_rom(), ["WRITERR"])


def test_drift_against_the_rom_fails_loudly(tmp_path):
    rom = bytearray(_rom())
    off = sc.GROUPS["WR_A"][0]
    rom[off] ^= 0xFF
    with pytest.raises(SystemExit):
        sc.build(bytes(rom), ["WR_A"])