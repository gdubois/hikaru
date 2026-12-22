"""Pass-243 gate: the player-name colour caves (patches/name_colour_cave_hook.tsv).

The name token 87 40 is handled by two dialog renderers:

- 0x08026DC0 expands it via 0x08017D8C at 0x08026E32, then copies
  the name out stamping each glyph pair with the mode byte at
  [sp+0x34]. The expander cave (0x0809FF6C) hooks that call and
  zeroes the caller's mode byte after the expander returns.
- 0x080276xx decodes it as pair word 0x8740 and looks it up with
  `movs r1, #0; bl 0x08028bc0` at 0x08027764, blitting with the mode
  at [r5+0x20]. The renderer cave (0x0809FF80) forces that mode to 0
  around the lookup for pair 0x8740 only, restoring it after.

Both caves stay 16-bit Thumb-1 except for their BLs: a 32-bit
Thumb-2 encoding (e.g. keystone's default `pop {r4, lr}`) traps as
a BL on the ARM7TDMI.
"""
from pathlib import Path

from capstone import CS_ARCH_ARM, CS_MODE_THUMB, Cs

ROOT = Path(__file__).resolve().parents[1]
TSV = ROOT / "patches" / "name_colour_cave_hook.tsv"
EXP_CAVE, EXP_SITE = 0x0809FF6C, 0x08026E32
REN_CAVE, REN_SITE = 0x0809FF80, 0x08027764
DRAW_CAVE, DRAW_SITE = 0x0809FFB0, 0x08027FD6


def _rows():
    return [ln.split("\t") for ln in TSV.read_text().splitlines()
            if ln.strip() and not ln.startswith("#")]


def _disasm(hexs, addr):
    return list(Cs(CS_ARCH_ARM, CS_MODE_THUMB).disasm(bytes.fromhex(hexs), addr))


def test_rows_and_call_sites():
    rows = _rows()
    assert len(rows) == 6, rows
    exp_site, exp_cave, ren_site, ren_cave, draw_site, draw_cave = rows
    assert int(exp_site[0]) == EXP_SITE - 0x08000000
    assert exp_site[1] == "f0f7abff", exp_site  # bl 0x08017D8C
    ins = _disasm(exp_site[2], EXP_SITE)
    assert len(ins) == 1 and ins[0].mnemonic == "bl"
    assert int(ins[0].op_str, 16) == EXP_CAVE, ins
    assert int(exp_cave[0]) == EXP_CAVE - 0x08000000
    assert exp_cave[1] == "00" * (len(exp_cave[2]) // 2), exp_cave
    assert int(ren_site[0]) == REN_SITE - 0x08000000
    assert ren_site[1] == "002101f02bfa", ren_site  # movs r1,#0; bl 0x08028bc0
    ins = _disasm(ren_site[2], REN_SITE)
    assert len(ins) == 2 and ins[0].mnemonic == "bl" and ins[1].mnemonic == "nop"
    assert int(ins[0].op_str, 16) == REN_CAVE, ins
    assert int(ren_cave[0]) == REN_CAVE - 0x08000000
    assert ren_cave[1] == "00" * (len(ren_cave[2]) // 2), ren_cave
    assert int(draw_site[0]) == DRAW_SITE - 0x08000000
    assert draw_site[1] == "07d10221", draw_site  # bne 0x08027FE8; movs r1, #2
    ins = _disasm(draw_site[2], DRAW_SITE)
    assert len(ins) == 1 and ins[0].mnemonic == "bl", ins
    assert int(ins[0].op_str, 16) == DRAW_CAVE, ins
    assert int(draw_cave[0]) == DRAW_CAVE - 0x08000000
    assert draw_cave[1] == "00" * (len(draw_cave[2]) // 2), draw_cave


def test_expander_cave_zeroes_mode():
    ins = _disasm(_rows()[1][2], EXP_CAVE)
    assert ins[1].size == 4, ins  # the BL to the expander is Thumb-2
    assert all(i.size == 2 for i in ins[:1] + ins[2:]), \
        [i for i in ins[:1] + ins[2:] if i.size != 2]
    seq = [(i.mnemonic, i.op_str) for i in ins]
    assert seq == [("push", "{lr}"), ("bl", "0x8017d8c"),
                   ("movs", "r1, #0"), ("str", "r1, [sp, #0x38]"),
                   ("pop", "{pc}")], seq


def test_renderer_cave_forces_mode_0_for_name_pair():
    hexs = _rows()[3][2]
    ins = _disasm(hexs[:-8], REN_CAVE)  # last 8 bytes: align pad + 0x8740 pool
    assert all(i.size == 2 for i in ins if i.mnemonic != "bl"), \
        [i for i in ins if i.mnemonic != "bl" and i.size != 2]
    assert all(i.size == 4 for i in ins if i.mnemonic == "bl"), ins
    seq = [(i.mnemonic, i.op_str) for i in ins]
    assert ins[0].mnemonic == "ldr" and "pc" in ins[0].op_str, seq
    assert seq[1] == ("cmp", "r0, r1"), seq
    assert seq[2][0] == "bne" and int(seq[2][1], 16) > REN_CAVE, seq
    # Literal pool: the 0x8740 name-pair constant.
    assert int.from_bytes(bytes.fromhex(_rows()[3][2])[-4:], "little") == 0x8740
    assert ("ldr", "r2, [r5, #0x20]") in seq
    assert ("str", "r1, [r5, #0x20]") in seq
    assert ("str", "r2, [r5, #0x20]") in seq  # mode restored after
    assert seq.count(("bl", "0x8028bc0")) == 2  # name path + normal path
    assert seq[-1] == ("bx", "lr"), seq


def test_draw_loop_cave_zeroes_mode_for_name_token():
    # The draw loop stamps 0x54/0x55/0x56 into [sp+0x614]; the 87 40
    # token falls through to the glyph expansion and must draw mode 0.
    hexs = _rows()[5][2]
    ins = _disasm(hexs[:-8], DRAW_CAVE)  # last 4 bytes: the 0x614 literal
    assert all(i.size in (2, 4) for i in ins), \
        [i for i in ins if i.size not in (2, 4)]
    seq = [(i.mnemonic, i.op_str) for i in ins]
    assert seq[0] == ("cmp", "r0, #0x40"), seq
    assert seq[1][0] == "bne", seq
    assert ("ldr", "r2, [pc, #0x18]") in seq
    assert ("add", "r2, sp, r2") in seq
    assert ("movs", "r0, #0") in seq
    assert ("str", "r0, [r2]") in seq  # mode slot := 0
    assert ("cmp", "r0, #0x56") in seq  # the 0x56 case is re-done
    assert ("movs", "r1, #2") in seq
    assert ("b.w", "0x8027fda") in seq  # shared store for the 0x56 path
    assert seq.count(("b.w", "0x8027fe8")) == 2, seq  # name + other tokens
    assert int.from_bytes(bytes.fromhex(hexs)[-4:], "little") == 0x614
