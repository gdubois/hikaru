"""Pass-190 regression locks for the name-plate storage/reader family (D1/D2/D6/D7).

The fix landed as ``patches/nameentry_ascii_hook.tsv`` (the stage registry): the row
table's alnum rows become stride-1 half-width ASCII cells ``(ascii, 0x00)``
and the handler's writer/pad set is converted to stride-1 so the buffer is
``ASCII ASCII ... 00`` in ``0x0200B154..``, which is exactly what the band
composer's stride-1 NUL-terminated copy-until-NUL read expects. The pass-184
``namewidth_hook`` cave (stride-2 ``[SJIS trail, 0]`` writer) is dropped from
GFX_STAGES; these tests pin the landed state so a revert re-trips them:

  * the row table cells are half-width ASCII (``A`` = 0x41), not JIS full-width
    (0x8260) and not the cave's trail-byte assumption;
  * the namewidth cave is no longer called from the pair-store site 0x0801AD72
    (bytes identical to base) and the hook is out of the stage registry;
  * the stride-1 writer/pad edit set is present in the built ROM;
  * the band composer still reads stride-1 NUL-terminated (unchanged engine);
  * the kana mode tables (0x080682C4 / 0x080681F0) are untouched by the build.

The emulator-gated test drives a cold boot to the plate, commits 'A' three
times and asserts the committed codes are consecutive ASCII bytes (catches the
D6 garble ``A``->0x60 and the D1/D2 stride-2 truncation ``41 00``). It skips
outside WSL where the mGBA bindings are absent.
"""
import importlib.util
import os
import struct
import subprocess
import sys

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import _boot # noqa: F401,E402

BASE = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
BUILD = os.path.join(ROOT, "build", "Hikaru no Go (English).gba")
SCRATCH = os.path.join(ROOT, "work", "gfx", "p190", "scratch.gba")

ROW_PTR_ARRAY = 0x08145190     # mode -> row-table pointer array (ad4c literal)
ROW0_TABLE = 0x0806811C        # mode-0 alnum row table (ascii hook target)
KATA_TABLE = 0x080682C4        # mode-1/2 kana tables: must stay untouched
HALF_KATA_TABLE = 0x080681F0
PAIR_SITE = 0x0801AD72         # handler pair store: strb/strb/movs (base form)
COMPOSER = 0x08025494
ZERSEARCH = 0x08060D5C
# Landed addresses = TSV offsets + 0xA0 (builder region shift); verified by the
# base-vs-scratch diff of the handler window.
STRIDE1_EDITS = {              # address -> (base bytes, landed bytes)
    0x0801AD90: (bytes.fromhex("5570"), bytes.fromhex("0000")),  # pad strb r0,[r2,#1] -> nop
    0x0801AD92: (bytes.fromhex("0232"), bytes.fromhex("0132")),  # stride-2 store -> stride-1
    0x0801AD94: (bytes.fromhex("0231"), bytes.fromhex("0131")),  # stride-2 store -> stride-1
    0x0801AD80: (bytes.fromhex("061c"), bytes.fromhex("0020")),  # validator stride fix
}


def _rom():
    path = os.environ.get("PLATEFIX_ROM") or (BUILD if os.path.exists(BUILD) else SCRATCH)
    return open(path, "rb").read()


def _rd(off, n):
    return _rom()[off - 0x08000000: off - 0x08000000 + n]


def test_row_table_is_stride1_ascii():
    """The alnum row table holds half-width ASCII cells, not JIS full-width."""
    ptr = struct.unpack("<I", _rd(ROW_PTR_ARRAY + 8, 4))[0]
    assert ptr == ROW0_TABLE, f"mode-0 row table moved: {ptr:#x}"
    cell_a = _rd(ROW0_TABLE, 2)
    assert cell_a == bytes.fromhex("4100"), (
        f"A cell is {cell_a.hex()}, expected 41 00 (half-width ASCII, NUL-clean)")
    assert cell_a != bytes.fromhex("8260")  # full-width Ａ: pre-fix / reverted state


def test_namewidth_cave_dropped():
    """The pass-184 cave is out of the stage registry; the site keeps its
    strb r0,[r2] head (no bl to 0x08070938) and the AD74 trail store is
    RESTORED (pass 194): strb r1,[r2] with the EN pool 0x2000 writes 0x00 into
    the deleted slot so the validator's early-empty break warns on an erased
    name."""
    base = open(BASE, "rb").read()
    build = _rom()
    site_b = base[PAIR_SITE - 0x08000000: PAIR_SITE - 0x08000000 + 6]
    site_l = build[PAIR_SITE - 0x08000000: PAIR_SITE - 0x08000000 + 6]
    assert site_l[:2] == site_b[:2], \
        "pair-store site 0x0801AD72 head replaced (cave bl re-landed?)"
    assert site_l[2:4] == bytes.fromhex("5170"), \
        "erase-slot store at 0x0801AD74 not restored to strb r1,[r2] (pass-194)"
    import stages
    wired = [os.path.basename(p) for p in stages.stage_paths()]
    assert "namewidth_hook.tsv" not in wired, "namewidth_hook back in the stage registry"
    assert "nameentry_ascii_hook.tsv" in wired, "ascii hook missing from the stage registry"


def test_stride1_writer_set_landed():
    """The handler writer/pad edits that make storage stride-1 are present."""
    for off, (old, new) in STRIDE1_EDITS.items():
        got = _rd(off, len(new))
        assert got == new, (
            f"stride-1 edit at {off:#x} is {got.hex()}, expected {new.hex()} "
            f"(base was {old.hex()})")


def test_composer_reads_stride1_nul_terminated():
    """The band composer copies until NUL (stride-1) - unchanged engine side."""
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    code = _rd(COMPOSER, 0x90)
    targets = {i.op_str.lstrip("#") for i in md.disasm(code, COMPOSER)
               if i.mnemonic == "bl"}
    assert f"{ZERSEARCH:#x}" in targets, (
        "composer 0x08025494 no longer calls the zero-search 0x060D5C "
        f"(bl targets: {sorted(targets)})")


def test_kana_mode_tables_untouched():
    """The kana tables stay JP bytes: the D5 draw regression is not table damage."""
    base = open(BASE, "rb").read()
    build = _rom()
    for tbl in (KATA_TABLE, HALF_KATA_TABLE):
        off = tbl - 0x08000000
        assert build[off:off + 180] == base[off:off + 180], \
            f"kana table {tbl:#x} damaged by the build"


def test_committed_codes_are_consecutive_ascii():
    """Cold boot -> commit 'A' x3 -> buffer holds 41 41 41 (D1/D6 user-visible)."""
    try:
        import mgba  # noqa: F401
    except ImportError:
        # the package dir can exist without the C extension (mgba._pylib):
        # only a real import proves the bindings load
        import pytest
        pytest.skip("mGBA bindings absent (run in WSL)")
    route = os.path.join(ROOT, "tools", "routes", "repro_pass190_fix.txt")
    dump = os.path.join(ROOT, "work", "gfx", "p190", "test_fix_buf.bin")
    rom = os.environ.get("PLATEFIX_ROM") or (BUILD if os.path.exists(BUILD) else SCRATCH)
    env = dict(os.environ)
    shim = os.path.join(ROOT, "tools", "mgba-build", "mgba-shim.so")
    if os.path.exists(shim):
        env["LD_PRELOAD"] = shim
    proc = subprocess.run(
        [sys.executable, "-X", "utf8", os.path.join(ROOT, "tools", "mgba_run.py"),
         rom, "--frames", "5600", "--route", route,
         f"--ramdump", f"5400:wram={dump}"],
        capture_output=True, text=True, env=env, timeout=300)
    assert proc.returncode == 0, proc.stderr[-2000:]
    blob = open(dump, "rb").read()
    kp = 0x0200B144 - 0x02000000  # EWRAM window offset in the dump
    buf = blob[kp + 0x10: kp + 0x10 + 3]
    assert buf == bytes.fromhex("414141"), (
        f"committed codes {buf.hex()}: expected 41 41 41 (D6 garble or "
        f"stride-2 truncation regression)")


def test_erased_name_zeroes_slot_byte0():
    """Type two chars, erase both -> slot-buffer byte 0 is 0x00 so validator
    0x0801ADA4 early-empty break warns (pass-194 erase-zero: the pass-190 nop
    left 0x20 there and the warn banner never showed on the EN build)."""
    try:
        import mgba  # noqa: F401
    except ImportError:
        # the package dir can exist without the C extension (mgba._pylib):
        # only a real import proves the bindings load
        import pytest
        pytest.skip("mGBA bindings absent (run in WSL)")
    route = os.path.join(ROOT, "tools", "routes", "name_warn.txt")
    dump = os.path.join(ROOT, "work", "gfx", "p194", "test_erase_buf.bin")
    rom = os.environ.get("PLATEFIX_ROM") or (BUILD if os.path.exists(BUILD) else SCRATCH)
    env = dict(os.environ)
    shim = os.path.join(ROOT, "tools", "mgba-build", "mgba-shim.so")
    if os.path.exists(shim):
        env["LD_PRELOAD"] = shim
    proc = subprocess.run(
        [sys.executable, "-X", "utf8", os.path.join(ROOT, "tools", "mgba_run.py"),
         rom, "--frames", "7600", "--route", route,
         "--ramdump", f"7600:wram={dump}"],
        capture_output=True, text=True, env=env, timeout=300)
    assert proc.returncode == 0, proc.stderr[-2000:]
    blob = open(dump, "rb").read()
    kp = 0x0200B144 - 0x02000000  # EWRAM window offset in the dump
    assert blob[kp + 0x10] == 0x00, (
        f"erased-name buffer byte 0 is {blob[kp + 0x10]:#04x}: expected 0x00 "
        f"(erase store nopped again? the warn banner cannot fire)")