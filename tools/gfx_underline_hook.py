#!/usr/bin/env python3
"""Build patches/gfx_options_underline.tsv: equal-length options underlines.

The bar length is bounded by BG1 tilemap cells written at runtime (pass 105), so the
fix is two-fold:
  * blob rows - extend the RENAME/END bar runs in the ROM row blobs the runtime DMAs
    into BG1 to col 7..25 = x56..207, the ERASE DATA length.
  * hook - the extended band cells need a band-only tile (rows 6-7 teal, rows 0-5
    blank), and END's bottom run crosses the grid tick at map row 13 col 14 (tile 37,
    visible x118-119 y104-110, proven by a blank-cell scratch diff). A 32-byte
    trampoline at the options tilemap writer's exit paints two sheet slots once per
    draw, gated on the options map already holding the patched band cell (0x508C):
      slot 140 = band-only tile,
      slot 141 = bottom tile + tick cols 6-7 rows 3-6 (composite, keeps the tick).
The relocated span copy lives in the free cave at 0x087FC790; far b/bl targets in the
span get build-r12 + bx/blx-r12 stubs (bl from the cave cannot reach 0x08004134).
Run: python3 -X utf8 tools/gfx_underline_hook.py   (reads rom/, writes patches/)

STATUS (pass 106) - NOT SHIPPED, DO NOT RUN AS-IS: the cave at 0x087FC790 is consumed by
the v0.3 text (it holds name-entry string bytes there now), and the hook premise is moot
(pass 102: the display path is DMA+PPU with no CPU blit to intercept; pass 105: the BG1
tilemap that sets bar length is runtime-written). Kept as the design record; repoint at a
verified free cave before running. See docs/re/underline-blit.md.
"""
import os, struct

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(TOOLS, "rom", "Hikaru no Go (Japan).gba")
OUT = os.path.join(TOOLS, "patches", "gfx_options_underline.tsv")
VRAM = os.path.join(TOOLS, "work", "gfx", "p106", "vram5300b.bin")

HOOK_ADDR = 0x08003802          # tilemap-writer exit span (16 hw)
CAVE_ADDR = 0x087FC790          # free-space cave (zero run to 0x08800000)
BAND_SLOT = 0x0600D1C0          # BG1 sheet tile 140 (past the record DMA)
TICK_SLOT = 0x0600D1E0          # BG1 sheet tile 141
GATE_ADDR = 0x0600E8CE          # BG1 map row 3 col 7 - patched band cell lives here
GATE_VAL = 0x508C               # 0x5000 | tile 140
RET_ADDR = 0x08003822           # span end = hook return
B_TGT = 0x080036F0              # span hw[4] branch target (outside span)
BL_TGT = 0x08004134             # span hw[5-6] call target (outside cave reach)
BAND_CELL = 0x508C              # 0x5000 | 140
TICK_CELL = 0x508D              # 0x5000 | 141
BOT_RENAME = 0x5082             # tile 130, bottom-only (a,8,9 rows 0-2)
BOT_END = 0x5011                # tile 17, bottom-only

# ---- Thumb encoders ---------------------------------------------------------
def movs(rd, imm):  return 0x2000 | (rd << 8) | imm
def lsls8(rd):      return 0x0200 | (rd << 3) | rd
def orrs(rd, rm):   return 0x4340 | (rm << 3) | rd
def strh(off, rb, rn): return 0x8000 | ((off >> 1) << 6) | (rn << 3) | rb
def ldrh(rt, rn):   return 0x8800 | (rn << 3) | rt
def cmp_rr(rn, rm): return 0x4280 | (rn << 3) | rm
def bx(rm):         return 0x4700 | (rm << 3)
def blx(rm):        return 0x4780 | (rm << 3)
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
    """0xLoLo pattern in rd (3 hw)."""
    lo = hwval & 0xFF
    return [movs(rd, lo), movs(scratch, lo), orrs(rd, scratch)]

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
    cave += build_half(1, GATE_VAL, 2)                  # r1 = 0x508C
    cave += [cmp_rr(1, 3), 0xD000 | 0]                  # bne -> pop (imm fixed below)
    bne_idx = len(cave) - 1
    cave += build_addr(0, BAND_SLOT, 2)                 # r0 = band slot
    cave += [movs(1, 0)]
    for k in range(12): cave += [strh(k * 2, 1, 0)]     # rows 0-5 blank
    cave += build_half(1, 0xAAAA, 2)
    for k in range(4): cave += [strh(24 + k * 2, 1, 0)] # rows 6-7 = teal
    cave += build_addr(0, TICK_SLOT, 2)                 # r0 = composite slot
    cave += build_half(1, 0xAAAA, 2)
    for k in range(4): cave += [strh(k * 2, 1, 0)]              # row 0 teal
    cave += build_half(1, 0x8888, 2)
    for k in range(4): cave += [strh(8 + k * 2, 1, 0)]          # row 1 blue
    cave += build_half(1, 0x9999, 2)
    for k in range(4): cave += [strh(16 + k * 2, 1, 0)]         # row 2 purple
    cave += build_half(1, 0xFCFC, 2)
    for off in (24, 32, 40, 48): cave += [strh(off, 1, 0)]      # rows 3-6 tick cols
    cave += [movs(1, 0)]
    for k in range(4): cave += [strh(56 + k * 2, 1, 0)] # row 7 blank
    pop_idx = len(cave)
    cave += [POP2, LIST]
    cave += [0xBF00]                                    # align pad
    rel_start = len(cave)
    orig = list(struct.unpack("<16H", rom[HOOK_ADDR - 0x08000000:
                                           HOOK_ADDR - 0x08000000 + 32]))
    rel = []
    for i, hw in enumerate(orig):
        if i == 3:
            rel += [0xDA00 | 1]                         # bge -> relocated bl stub
        elif i == 4:
            rel += build_addr(12, B_TGT + 1, 2) + [bx(12)]
        elif i == 5:
            rel += build_addr(12, BL_TGT + 1, 2) + [blx(12)]
        elif i == 6:
            pass
        else:
            rel += [hw]
    cave += rel
    cave[rel_start + 3] = 0xDA00 | ((rel_start + 6) - (rel_start + 3) - 1)
    cave += build_addr(0, RET_ADDR + 1, 2) + [bx(0)]
    cave[bne_idx] = 0xD000 | (pop_idx - bne_idx - 1)

    # ---- blob rows: extend bar runs to col 7..25 ----
    vram = open(VRAM, "rb").read()
    rules = {  # row: (col, cell) overwrites on top of the found 19-cell run
        3:  [(7, BAND_CELL)] + [(c, BAND_CELL) for c in range(16, 26)],
        4:  [(7, BOT_RENAME)] + [(c, BOT_RENAME) for c in range(16, 26)],
        12: [(7, BAND_CELL)] + [(c, BAND_CELL) for c in range(12, 26)],
        13: [(7, BOT_END), (12, BOT_END), (13, BOT_END), (14, TICK_CELL)]
            + [(c, BOT_END) for c in range(15, 26)],
    }
    blob_rows = []
    for row, over in rules.items():
        run = struct.unpack_from("<19H", vram, 0xE800 + row * 64 + 14)
        pat = struct.pack("<19H", *run)
        k = rom.find(pat)
        while k != -1:
            old = rom[k:k + 38]
            new = bytearray(old)
            for c, cell in over:
                new[(c - 7) * 2:(c - 7) * 2 + 2] = struct.pack("<H", cell)
            blob_rows.append((k, bytes(old), bytes(new)))
            k = rom.find(pat, k + 1)

    rowsout = [
        (HOOK_ADDR - 0x08000000,
         rom[HOOK_ADDR - 0x08000000:HOOK_ADDR - 0x08000000 + 32],
         b"".join(struct.pack("<H", h) for h in hook)),
        (CAVE_ADDR - 0x08000000, b"\0" * len(cave) * 2,
         b"".join(struct.pack("<H", h) for h in cave)),
    ] + blob_rows
    with open(OUT, "w") as f:
        f.write("# rom_offset old_hex new_hex - equal-length options underlines "
                "(tools/gfx_underline_hook.py)\n")
        for off, old, new in rowsout:
            assert rom[off:off + len(old)] == old, hex(off)
            f.write("%d %s %s\n" % (off, old.hex(), new.hex()))
    print("wrote %s: %d rows (hook+cave+%d blob), cave %d hw" %
          (OUT, len(rowsout), len(blob_rows), len(cave)))

if __name__ == "__main__":
    build()