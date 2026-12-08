#!/usr/bin/env python3
"""Build patches/gfx_options_underline_hook.tsv: equal-length options underlines.

The bar length is bounded by BG1 tilemap cells written at runtime (pass 105), so the
fix is two-fold:
  * blob rows - extend the RENAME/END bar runs in the ROM row blobs the runtime DMAs
    into BG1 to col 7..25 = x56..207, the ERASE DATA length.
  * hook - the extended band cells need a band-only tile (rows 6-7 teal, rows 0-5
    blank). No clean sheet slot holds one (the sheet is DMA'd with indirection), so a
    trampoline at the options tilemap writer's exit paints sheet slot 140 once per
    draw, gated on the options map already holding the patched band cell (0x508C).
    END's bottom run crosses the grid tick at map row 13 col 14 (tile 37); the run is
    filled with the plain bottom tile (BOT_END) so all three bars are solid like ERASE
    DATA - the tick composite was dropped (unproven, and its strh offsets ran past the
    32-byte tile).
The relocated span copy lives in the free cave at 0x087F1F04; the span's far branch and
call get build-r3 + bx-r3 stubs (r8-r15 are not encodable in the 16-bit movs/lsls8/orrs
chain). The call target 0x08004134 is a function epilogue that returns via a stack pop
(pop {r1}; bx r1) and ignores LR, so a plain bx tail-jump is exact - blx would be
undefined on the ARMv4T.
Run: python3 -X utf8 tools/gfx_underline_hook.py   (reads rom/, writes patches/)

STATUS (pass U / UnderlineHook2) - cave 0x087F1F04 (652B zero run, overlay-safe per
pass 100); BAND slot = tile 140 (0x0600D180, matches BAND_CELL 0x508C). Fixed five
latent bugs the prior slice left: build_half lacked the lsls8 (emitted 0x00Lo, not
0xLoLo -> dashed bars); the gate value 0x508C was built with build_half (impossible for
a non-0xLoLo value - now build_addr); the gate branch was beq with an off-by-one
immediate (would paint on the wrong pages - now bne, imm -2); the bl stub used blx
(undefined on ARMv4T - now bx); the far-branch/call stubs built the target in r12, which
the 16-bit movs/lsls8/orrs chain cannot encode (r8-r15 need 32-bit ops) - now r3, which
is dead across both B_TGT paths (written by B_TGT's first ldr and the epilogue's pop).
Prove with a scratch cold-route shot at f5300.
STATUS (pass 113, SHIPPED TRIMMED): the trampoline row (0x08003802) breaks boot - a
per-row smoke bisect showed the final frame flat with it and good without it - and band
slot 140 turns out to be a grid tile (the teal fill never rendered; filling the teal
windows with an existing mid-teal tile dashed the bar instead). The shipped stage is
hand-trimmed to the two blue-row windows (3397562, 3398102), which alone make the
blue/violet bar uniform at the ERASE DATA length; the teal under-word runs stay
word-width like the JP original. Do not wire a regenerated six-row file.
docs/re/graphics.md §Options labels.
"""
import os, struct

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(TOOLS, "rom", "Hikaru no Go (Japan).gba")
OUT = os.path.join(TOOLS, "patches", "gfx_options_underline_hook.tsv")
VRAM = os.path.join(TOOLS, "work", "gfx", "p106", "vram5300b.bin")

HOOK_ADDR = 0x08003802          # tilemap-writer exit span (16 hw)
CAVE_ADDR = 0x087F1F04 # free-space cave (652B zero run, overlay-safe per pass 100)
BAND_SLOT = 0x0600D180 # BG1 sheet tile 140 (matches BAND_CELL 0x508C)
GATE_ADDR = 0x0600E8CE          # BG1 map row 3 col 7 - patched band cell lives here
GATE_VAL = 0x508C               # 0x5000 | tile 140
RET_ADDR = 0x08003822           # span end = hook return
B_TGT = 0x080036F0              # span hw[4] branch target (outside span)
BL_TGT = 0x08004134             # span hw[5-6] call target (outside cave reach)
BAND_CELL = 0x508C              # 0x5000 | 140
BOT_RENAME = 0x5082             # tile 130, bottom-only (a,8,9 rows 0-2)
BOT_END = 0x5011                # tile 17, bottom-only

# ---- Thumb encoders ---------------------------------------------------------
def movs(rd, imm):  return 0x2000 | (rd << 8) | imm
def lsls8(rd):      return 0x0200 | (rd << 3) | rd
def orrs(rd, rm):   return 0x4300 | (rm << 3) | rd   # ORRS (register) T1; 0x4340 is MULS
def strh(off, rb, rn): return 0x8000 | ((off >> 1) << 6) | (rn << 3) | rb
def ldrh(rt, rn):   return 0x8800 | (rn << 3) | rt
def cmp_rr(rn, rm): return 0x4280 | (rn << 3) | rm
def bx(rm):         return 0x4700 | (rm << 3)
PUSH2, POP2, LIST = 0xE92D, 0xE8BD, 0x100F   # PUSH/POP T2 {r0-r3,r12}

def build_addr(rd, addr, scratch):
    """movs/lsls8/orrs chain putting a 32-bit addr in rd (skips zero bytes)."""
    hw = [movs(rd, addr & 0xFF)]
    for sh in (1, 2, 3):
        b = (addr >> (8 * sh)) & 0xFF
        if b:
            hw += [movs(scratch, b), lsls8(scratch)] + [lsls8(scratch)] * (sh - 1)
            hw += [orrs(rd, scratch)]
    return hw

def build_half(rd, hwval, scratch):
    """0xLoLo pattern in rd (4 hw)."""
    lo = hwval & 0xFF
    return [movs(rd, lo), movs(scratch, lo), lsls8(scratch), orrs(rd, scratch)]

def build():
    rom = open(ROM, "rb").read()
    # ---- hook: push {r0-r3,r12}; r0 = CAVE|1; bx r0; nop pad (16 hw) ----
    hook = [PUSH2, LIST] + build_addr(0, CAVE_ADDR + 1, 1) + [bx(0)]
    hook += [0xBF00] * (16 - len(hook))
    assert len(hook) == 16

    # ---- cave ----
    cave = []
    cave += build_addr(2, GATE_ADDR, 3)                 # r2 = gate map cell addr
    cave += [ldrh(3, 2)]                                # r3 = map[r2]
    cave += build_addr(1, GATE_VAL, 2)                  # r1 = 0x508C
    cave += [cmp_rr(1, 3), 0xD100 | 0]                  # bne -> pop (imm fixed below)
    bne_idx = len(cave) - 1
    cave += build_addr(0, BAND_SLOT, 2)                 # r0 = band slot
    cave += [movs(1, 0)]
    for k in range(12): cave += [strh(k * 2, 1, 0)]     # rows 0-5 blank
    cave += build_half(1, 0xAAAA, 2)
    for k in range(4): cave += [strh(24 + k * 2, 1, 0)] # rows 6-7 = teal
    pop_idx = len(cave)
    cave += [POP2, LIST]
    cave += [0xBF00]                                    # align pad
    rel_start = len(cave)
    orig = list(struct.unpack("<16H", rom[HOOK_ADDR - 0x08000000:
                                           HOOK_ADDR - 0x08000000 + 32]))
    rel = []
    bge_idx = blx_start = None
    for i, hw in enumerate(orig):
        if i == 3:
            bge_idx = len(rel)
            rel += [0xDA00]                          # bge -> relocated bl stub (imm patched below)
        elif i == 4:
            rel += build_addr(3, B_TGT + 1, 2) + [bx(3)]
        elif i == 5:
            blx_start = len(rel)
            rel += build_addr(3, BL_TGT + 1, 2) + [bx(3)]
        elif i == 6:
            pass
        else:
            rel += [hw]
    cave += rel
    cave[rel_start + bge_idx] = 0xDA00 | (blx_start - bge_idx - 2)
    cave += build_addr(0, RET_ADDR + 1, 2) + [bx(0)]
    cave[bne_idx] = 0xD100 | (pop_idx - bne_idx - 2)

    # ---- blob rows: extend bar runs to col 7..25 ----
    vram = open(VRAM, "rb").read()
    rules = {  # row: (col, cell) overwrites on top of the found 19-cell run
        3:  [(7, BAND_CELL)] + [(c, BAND_CELL) for c in range(16, 26)],
        4:  [(7, BOT_RENAME)] + [(c, BOT_RENAME) for c in range(16, 26)],
        12: [(7, BAND_CELL)] + [(c, BAND_CELL) for c in range(12, 26)],
        13: [(7, BOT_END)] + [(c, BOT_END) for c in range(12, 26)],
    }
    # The live tilemap is one contiguous ROM blob (30 cells/row, 60 B stride) the writer
    # DMA-reads into BG1. A 19-cell pattern can also match stray ROM elsewhere (a row-3
    # copy sits at 0x33D2BE, 0x4C0 before the blob); a real match must have every other
    # rule row's run exactly stride-aligned from it (row_diff * 60), which only the live
    # blob satisfies - so anchor on that instead of patching every pattern hit.
    pats = {row: struct.pack("<19H", *struct.unpack_from("<19H", vram, 0xE800 + row * 64 + 14))
            for row in rules}
    anchor = None
    for row in sorted(rules):
        k = rom.find(pats[row])
        while k != -1 and anchor is None:
            if all(rom[k + (r2 - row) * 60: k + (r2 - row) * 60 + 38] == pats[r2]
                   for r2 in rules):
                anchor = k
            k = rom.find(pats[row], k + 1)
    assert anchor is not None, "no stride-consistent tilemap blob anchor in ROM"
    blob_rows = []
    for row, over in rules.items():
        k = anchor + (row - min(rules)) * 60
        old = rom[k:k + 38]
        new = bytearray(old)
        for c, cell in over:
            new[(c - 7) * 2:(c - 7) * 2 + 2] = struct.pack("<H", cell)
        blob_rows.append((k, bytes(old), bytes(new)))

    rowsout = [
        (HOOK_ADDR - 0x08000000,
         rom[HOOK_ADDR - 0x08000000:HOOK_ADDR - 0x08000000 + 32],
         b"".join(struct.pack("<H", h) for h in hook)),
        (CAVE_ADDR - 0x08000000, b"\0" * len(cave) * 2,
         b"".join(struct.pack("<H", h) for h in cave)),
    ] + blob_rows
    with open(OUT, "w") as f:
        f.write("# rom_offset\told_hex\tnew_hex - equal-length options underlines "
                "(tools/gfx_underline_hook.py)\n")
        for off, old, new in rowsout:
            assert rom[off:off + len(old)] == old, hex(off)
            f.write("%d\t%s\t%s\n" % (off, old.hex(), new.hex()))
    print("wrote %s: %d rows (hook+cave+%d blob), cave %d hw" %
          (OUT, len(rowsout), len(blob_rows), len(cave)))

if __name__ == "__main__":
    build()