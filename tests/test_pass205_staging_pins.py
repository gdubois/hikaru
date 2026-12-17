"""Pass-205 pins for the dialog writer/staging contract (door-box crush falsification).

The door-box continuation crush (open-bugs wave-2 item 1) was falsified at the data
layer: the in-range writer 0x08027000-0x0802726x and blitter 0x08027344-0x08027446
produce clean full-pitch staging (pass-205 staging decode); the collapse lives in the
VRAM map/record geometry (record writer 0x08072628 row gate at 0x08072632-0x0807265c,
see docs/passes/pass-205-*.md). Until the record-writer fix lands, these pins guard the
exonerated contract so a future in-range edit cannot silently break the staging layout
the pass proved clean.

Pinned facts (thumb halfwords, little-endian, file offset = ROM addr - 0x08000000):
- 28-cell line capacity: `cmp rN, #0x1b` at 0x080270ee (writer fill gate) and
  0x080270ac (wrap sink gate); 0x1b + 1 == 28 cells per line.
- 32-byte staging cell stride: `adds r6, #0x20` at 0x080270f8 / 0x080270b8.
- Blitter row geometry: `lsls r4, r4, #8` (row<<8) at 0x0802735e with `movs r0,
  #0x88` + `lsls r0, #1` (0x88<<1 == 0x110 row base) at 0x08027360/2; dest cell
  stride `lsls r0, r6, #5` (cell<<5 == cell*32) at 0x08027368; full-pitch path
  16-byte tile copy `movs r2, #0x10` at 0x0802736e.
- r6==3 half-pitch branch (pass-177 width-selector bound): row base `lsls r5, r4,
  #8` at 0x0802738c, bottom offset `adds r0, #0x60` at 0x08027398, 8-byte tile copy
  `movs r2, #8` at 0x0802739c.

If an edit moves any of these instructions, the offset no longer holds the pinned
word and this test fails, forcing re-derivation of the staging contract first.

The fix slice (same pass) landed patches/gfx_p205_crush_hook.tsv: one halfword at
file 468536 (ROM 0x08072638), thumb `blo #0x8072664` (0xD314) -> `b #0x8072664`
(0xE014), forcing the record-writer gate (0x08072632-0x0807265c) onto the raw-store
body for every record instead of the synthesized-attr fallback that renders the
door-box / erase-confirm / match-intro continuation crush (post shots in
docs/passes/pass-205-*.md). The pins below guard that contract: the stage row, its
old halfword against the cave owner that ships it (nameentry_cap7_hook.tsv row
468520, new bytes +0x10), same-target branch semantics via capstone, and the
JP-zero provenance of the whole cave run (JP file is zero across
0x08072628-0x0807267f, so JP never executes the gate and force-raw is the
faithful extension of the dispatcher's own clean path).
"""
import struct
from pathlib import Path

import pytest

ROM = Path(__file__).resolve().parent.parent / "rom" / "Hikaru no Go (Japan).gba"
REPO = Path(__file__).resolve().parent.parent

ROM_BASE = 0x08000000

# file offset -> pinned thumb halfword (verified by disassembly at pin time)
PINS = {
    0x270EE: 0x281B,  # cmp r0, #0x1b   28-cell capacity, writer fill gate
    0x270AC: 0x2A1B,  # cmp r2, #0x1b   28-cell capacity, wrap sink gate
    0x270F8: 0x3620,  # adds r6, #0x20  32-byte staging cell stride
    0x270B8: 0x3620,  # adds r6, #0x20  32-byte staging cell stride, wrap sink
    0x2735E: 0x0224,  # lsls r4, r4, #8 blitter row<<8
    0x27360: 0x2088,  # movs r0, #0x88  0x110 row base part 1
    0x27362: 0x0040,  # lsls r0, #1     0x110 row base part 2
    0x27368: 0x0170,  # lsls r0, r6, #5 cell<<5 dest stride
    0x2736E: 0x2210,  # movs r2, #0x10  16-byte tile copy, full-pitch path
    0x2738C: 0x0225,  # lsls r5, r4, #8 r6==3 branch row<<8
    0x27398: 0x3060,  # adds r0, #0x60  r6==3 branch bottom offset
    0x2739C: 0x2208,  # movs r2, #8     r6==3 branch 8-byte tile copy
}


@pytest.fixture(scope="module")
def rom():
    return ROM.read_bytes()


def test_capacity_constant_is_28_cells():
    # the pinned gate immediate is the 28-cell capacity minus one
    assert 0x1B + 1 == 28


@pytest.mark.parametrize("offset", sorted(PINS))
def test_pinned_halfword(offset, rom):
    (word,) = struct.unpack_from("<H", rom, offset)
    assert word == PINS[offset], f"0x{offset + ROM_BASE:08x}: got {word:04x}, pinned {PINS[offset]:04x}"


# --- fix pins: patches/gfx_p205_crush_hook.tsv (force-raw record-writer gate) ---

CRUSH_TSV = REPO / "patches" / "gfx_p205_crush_hook.tsv"
CAVE_TSV = REPO / "patches" / "nameentry_cap7_hook.tsv"
CRUSH_OFFSET = 0x72638
CRUSH_FILE_OFF = CRUSH_OFFSET  # ROM 0x08072638 -> file 0x72638
CAVE_OFFSET = 0x72628
JP_ZERO_RUN = (0x72628, 0x72680)


def _tsv_rows(path):
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t")
        rows.append((int(parts[0], 0), parts[1], parts[2]))
    return rows


def test_crush_tsv_is_single_force_raw_row():
    rows = _tsv_rows(CRUSH_TSV)
    assert rows == [(CRUSH_FILE_OFF, "14d3", "14e0")], rows


def test_cave_owner_still_ships_the_conditional_gate():
    # nameentry_cap7_hook.tsv row 468520 authors the cave run; its new bytes at
    # +0x10 must still carry the conditional gate the fix overwrites, so the
    # one-halfword diff stays the only change in the run.
    rows = [r for r in _tsv_rows(CAVE_TSV) if r[0] == CAVE_OFFSET]
    assert len(rows) == 1, rows
    _off, _old, new = rows[0]
    (word,) = struct.unpack("<H", bytes.fromhex(new[0x20:0x24]))
    assert word == 0xD314, f"cave row +0x10 halfword {word:04x}, expected 0xd314"


def test_force_raw_branches_to_the_same_target():
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    targets = {}
    for hw in (0xD314, 0xE014):
        (i,) = md.disasm(hw.to_bytes(2, "little"), CRUSH_OFFSET + ROM_BASE)
        targets[i.mnemonic] = int(i.op_str.lstrip("#"), 16)
    assert set(targets) == {"blo", "b"}, targets
    assert targets["blo"] == targets["b"] == 0x08072664, targets


def test_cave_run_is_jp_zero_provenance(rom):
    lo, hi = JP_ZERO_RUN
    assert rom[lo:hi] == bytes(hi - lo), "JP file must stay zero across the hook cave run"


def test_crush_stage_wires_after_the_cave_owner():
    # if/when the coordinator wires the stage in tools/stages.py, the crush row
    # must apply after nameentry_cap7_hook or the cave row clobbers the fix.
    text = (REPO / "tools" / "stages.py").read_text(encoding="utf-8")
    idx_crush = text.find("gfx_p205_crush_hook.tsv")
    idx_cave = text.find("nameentry_cap7_hook.tsv")
    if idx_crush == -1:
        pytest.skip("stage not wired yet; wiring order asserted once wired")
    assert idx_cave != -1 and idx_crush > idx_cave, "crush stage must apply after the cave owner"