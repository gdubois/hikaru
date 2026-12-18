#!/usr/bin/env python3
"""pass-174: beginner-page OAM slot 12-15 X pin (code-hook stage).

Defect (docs/passes/open-bugs.md OAM-pin addendum): the EN build writes the
ring-page fallback stride-10 X (x = 79+10*(slot-8) = 119/129/139/149) into
OAM slots 12-15 on the beginner page, instead of JP static 59/27/2/0. The
cause is the pass-168s C3 pitch-10 cave (bl at 0x08005E18, cave at
0x08072628): its stride-10 transform is legitimate for the ring page but
fires on the beginner page too, misplacing slot 13 (mu/NONE), slot 14 (hint)
and the slot-15 big-OFF window.

Pass-180 extension (pass-180b): the same ungated cave leak smears the freeplay
in-match panel (staging entries 6-11 tab row and 12-32 panel rows land on the
79+10*k ladder / get zeroed instead of the JP positions; the sliver above the
dialog bubble reads as a crushed speaker band). A scene-word gate cannot see
this: the halfword 0x02007D5E reads 0 on freeplay too (measured
work/qa/p180/probe). The gate is therefore per-entry, on the staging entry's
tilemap word (w1 at r4+4, already stored by the previous loop iteration):
freeplay's corrupted rows carry w1 in 0xEC0-0xED4 (panel) or 0x8010-0x8024
(tab row), ranges disjoint from every other scene's words (ring 0x778-0x8938,
name-entry 0x2C0-0x2DC/0x738-0x7D8, beginner 0xA864-0xA990). On a hit the
trampoline skips the cave and performs the site's original two stores
(str r0,[r4] / str r1,[r4,#4]), leaving the engine's own JP layout; every
other entry keeps the shipped cave behaviour (name-entry band ladder, the
name-entry key-object hide, the beginner pin).

Fix: a cave gate in free space replaces the `bl cave`. Relocated 2026-12-16
(Main+SSG arbitration, Main wave rule 1) from 0x08072674 to 0x08072790 so the
sibling ring gate (0x08072700) and this gate both fit the free run; the hook
site bl now lands on the dead pad 0x08072674 and ring_oam_hook.tsv row 1
(old bytes = that bl's new word) chains it on to 0x08072700, whose miss bls
0x08072790 here.
It calls the cave unchanged (ring behaviour preserved), then -- gated on the
beginner-page scene word (0x02007d5e == 4) AND the fallback fingerprint
(X position == 79+10*k, k = (r4-0x02005FD8)>>3 in [4,7]) -- rewrites the
staging entry's X halfword to JP's exact static halfwords
0x403b/0x801b/0xc002/0xc000 (positions 59/27/2/0), keeping Y and word1.

Emits patches/beg_oam_hook.tsv (3-column apply_tsv form). The stage must run
AFTER patches/nameentry_cap7_hook.tsv, which installs the `bl cave` (6cf006fc)
this stage retargets.
"""
import os, sys, struct
from keystone import *
from capstone import *

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(ROOT, ".."))

HOOK     = 0x08005E18          # site of the `bl cave` installed by cap7 row 25
HOOK_OLD = bytes.fromhex("6cf006fc")   # what nameentry_cap7_hook writes there
CAVE     = 0x08072628          # pass-168s C3 pitch-10 cave (unchanged)
TRAMP    = 0x08072790          # RSG gate, after SSG's ring blob (zero run to 0x72D7C)
DEADPAD  = 0x08072674          # old RSG entry: zero pad; ring row1 chains the site past it
SCENE    = 0x02007D5E          # scene word halfword: 0 ring/name-entry, 4 beg, 0x0302 freeplay
BASE_TBL = 0x02005FD8          # OAM staging table the cave indexes (k = (r4-BASE_TBL)>>3)
# JP static X halfwords for staging k=4..7 (OAM slots 12..15): positions 59/27/2/0
XJP = (0x403B, 0x801B, 0xC002, 0xC000)
# freeplay staging w1 ranges the cave must not touch (measured st_fp.wram.bin):
# panel rows 0xEC0-0xED4 (k12-32), tab row 0x8010-0x8024 (k6-11); span = +0x14.
FP_LO  = 0xEC0
FP_TAB = 0x8010
# speaker/portrait rows (w1 0xE1A0-0xE1E8) plus two singleton rows (0x3280, 0xB06C):
# the cave's pitch-10 ladder squashes these into the ~2px smear above the dialog
# bubble (fp_speaker.png); skip them with the site's original stores.
FP_SPK = 0xE1A0
FP_S2  = 0x3280
FP_S3  = 0xB06C

ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)

# Placeholder pc-relative loads (#0); imm8 patched once the layout is fixed.
# Gate order: freeplay skip ranges first (the site's original stores must run
# with r0/r1 untouched), then the beginner pin, then the pop. The skip sink
# lives AFTER the pin body: a sink placed right after the push makes every
# entry fall into it and the compares/cave below it dead code (pass-185 U1:
# name band never reached the pitch-10 cave, 5-cell wall on 7-char input).
SRC = """
push {r0, r1, r2, r3, r4, r5, lr}
ldr r5, [r4, #4]
ldr r3, [pc, #0]
subs r2, r5, r3
cmp r2, #0x14
blo skip
ldr r3, [pc, #0]
subs r2, r5, r3
cmp r2, #0x14
blo skip
ldr r3, [pc, #0]
subs r2, r5, r3
cmp r2, #0x49
blo skip
ldr r3, [pc, #0]
subs r2, r5, r3
cmp r2, #1
blo skip
ldr r3, [pc, #0]
subs r2, r5, r3
cmp r2, #1
blo skip
bl __CAVE__
pin:
ldr r0, [pc, #0]
ldrh r0, [r0]
cmp r0, #4
bne done
ldr r1, [pc, #0]
subs r2, r4, r1
lsrs r2, r2, #3
cmp r2, #4
blo done
cmp r2, #7
bhi done
ldr r3, [r4]
lsrs r3, r3, #16
lsls r3, r3, #22
lsrs r3, r3, #22
mov r0, r2
lsls r0, r0, #3
lsls r1, r2, #1
adds r0, r0, r1
adds r0, r0, #79
cmp r3, r0
bne done
ldr r1, [pc, #0]
subs r2, r2, #4
lsls r2, r2, #1
adds r2, r1, r2
ldrh r0, [r2]
ldr r3, [r4]
lsls r3, r3, #16
lsrs r3, r3, #16
lsls r0, r0, #16
orrs r0, r0, r3
str r0, [r4]
b done
skip:
str r0, [r4]
str r1, [r4, #4]
done:
pop {r0, r1, r2, r3, r4, r5, pc}
""".replace("__CAVE__", f"{CAVE:#x}")

code = bytearray(ks.asm(SRC, addr=TRAMP)[0])

# --- locate the placeholder pc-relative loads (in source order) ---
ldr_offsets = []
for i in md.disasm(bytes(code), TRAMP):
    if i.mnemonic == "ldr" and "pc" in i.op_str:
        ldr_offsets.append(i.address - TRAMP)
assert len(ldr_offsets) == 8, f"expected 8 pc-relative ldr, got {len(ldr_offsets)}"

# --- layout: code, pad-to-4, XLOOKUP table (4 halfwords), pool (5 words) ---
n = len(code)
pad = (-n) % 4
table_off = n + pad
scene_off = table_off + 8
tbl_off   = scene_off + 4
look_off  = tbl_off + 4
fp_lo_off = look_off + 4
fp_tab_off = fp_lo_off + 4
fp_spk_off = fp_tab_off + 4
fp_s2_off = fp_spk_off + 4
fp_s3_off = fp_s2_off + 4
total = fp_s3_off + 4
assert total <= 0x72D7C - (TRAMP - 0x08000000), "trampoline overruns the free run"

def patch_ldr(code, ldr_off, word_off, rt):
    """Rewrite the ldr [pc,#imm8] halfword at ldr_off to point at word_off."""
    aligned_pc = (ldr_off + 4) & ~3
    delta = word_off - aligned_pc
    assert delta >= 0 and delta % 4 == 0 and delta // 4 <= 255, \
        f"pool imm8 out of range: ldr@{ldr_off} word@{word_off} delta={delta}"
    imm8 = delta // 4
    half = 0x4800 | (rt << 8) | imm8
    code[ldr_off:ldr_off + 2] = struct.pack("<H", half)

patch_ldr(code, ldr_offsets[0], fp_lo_off,  3)   # ldr r3 -> FP_LO (panel skip range)
patch_ldr(code, ldr_offsets[1], fp_tab_off, 3)   # ldr r3 -> FP_TAB (tab skip range)
patch_ldr(code, ldr_offsets[2], fp_spk_off, 3)   # ldr r3 -> FP_SPK (speaker rows)
patch_ldr(code, ldr_offsets[3], fp_s2_off,  3)   # ldr r3 -> FP_S2 (singleton row)
patch_ldr(code, ldr_offsets[4], fp_s3_off,  3)   # ldr r3 -> FP_S3 (singleton row)
patch_ldr(code, ldr_offsets[5], scene_off, 0)
patch_ldr(code, ldr_offsets[6], tbl_off,   1)
patch_ldr(code, ldr_offsets[7], look_off,  1)

blob = bytearray(code) + bytearray(pad)
blob += struct.pack("<4H", *XJP)                 # XLOOKUP table
blob += struct.pack("<IIIIIIII",
                    SCENE, BASE_TBL, TRAMP + table_off, FP_LO, FP_TAB,
                    FP_SPK, FP_S2, FP_S3)
assert len(blob) == total

# --- hook-site bl: dead pad 0x08072674; ring row1 (old 6cf02cfc = this new word)
# --- chains the site on to the 0x08072700 ring gate after this stage.
bl = bytes(ks.asm(f"bl {DEADPAD:#x}", addr=HOOK)[0])
assert len(bl) == 4, f"bl not 32-bit: {bl.hex(' ')}"
for i in md.disasm(bl, HOOK):
    # capstone print format for a THUMB bl target varies by version
    # ("#0x…" vs "0x…"): compare numerically, not by string.
    assert i.mnemonic == "bl" and int(i.op_str.lstrip("#"), 0) == DEADPAD, \
        f"bl target wrong: {i.op_str}"

# --- disassembly dump for the record ---
print(f"trampoline @ {TRAMP:#x} ({len(blob)} bytes) -> patches/beg_oam_hook.tsv")
for i in md.disasm(bytes(blob), TRAMP):
    note = ""
    if i.address - TRAMP == table_off: note = "  ; XLOOKUP"
    print(f"  {i.address:08x}  {i.bytes.hex(' '):<16} {i.mnemonic} {i.op_str}{note}")
print(f"pool: SCENE@+{scene_off:#x}={SCENE:#x}  TBL@+{tbl_off:#x}={BASE_TBL:#x}  "
      f"LOOK@+{look_off:#x}={TRAMP+table_off:#x}  FP_LO@+{fp_lo_off:#x}={FP_LO:#x}  "
      f"FP_TAB@+{fp_tab_off:#x}={FP_TAB:#x}")
print(f"hook {HOOK:#x}: {HOOK_OLD.hex(' ')} -> {bl.hex(' ')} (bl {DEADPAD:#x}, dead pad)")

# --- emit the hook-stage TSV ---
old_free = "00" * len(blob)
tsv_path = os.path.join(REPO, "patches", "beg_oam_hook.tsv")
rows = [
    "# pass-174 beginner-page OAM slot 12-15 X pin + pass-180 freeplay panel skip,",
    "# code-hook stage, relocated 2026-12-16 (Main+SSG arbitration, Main rule 1): entry",
    "# 0x08072790. Row 1 retargets the pass-168s C3 `bl cave` (0x08005E18) to dead pad",
    "# 0x08072674; ring_oam_hook.tsv row 1 (old 6cf02cfc = this row's new word) then",
    "# chains the site to 0x08072700, whose miss bls 0x08072790 into this gate. ORDER:",
    "# nameentry_cap7_hook -> beg_oam_hook (this file) -> ring_oam_hook. Per-entry gate",
    "# on the staging tilemap word (w1 at r4+4): freeplay rows w1 0xEC0-0xED4,",
    "# 0x8010-0x8024, 0xE1A0-0xE1E8 and singletons 0x3280/0xB06C skip the cave and get",
    "# the site's original two stores (restores the in-match panel/tab layout and the",
    "# speaker band); every other entry keeps the shipped cave behaviour. Beginner page:",
    "# scene word 0x02007D5E == 4 and stride-10 fingerprint (X == 79+10*k, k in [4,7])",
    "# -> OAM slots 12-15 X rewritten to JP static 0x403b/0x801b/0xc002/0xc000.",
    "# Miss path: bl 0x08072628 (original cave body), exactly as the pre-rewrite",
    "# trampoline. Blob 164 bytes at 0x08072790..0x08072834, verified zero on the",
    "# pre-gfx base; 0x08072674..0x080726F8 is zero there too, so no padding rows ship.",
    "# 3-column apply_tsv form: DECIMAL rom_offset, old_hex, new_hex. Old hook bytes read",
    "# off the nameentry_cap7_hook output; old trampoline bytes are the zero free run.",
    "# pass-185: skip sink assembled AFTER the pin body. With the sink right after the",
    "# push, every entry fell into it and the five freeplay compares plus the bl cave",
    "# below were dead code, so the name-entry band never reached the pitch-10 ladder",
    "# (ledger U1, 5-cell wall on 7-char input); reachability is pinned by",
    "# tests/test_gfx_beg_oam_hook.py::test_gate_entry_reaches_compares_and_cave.",
    f"{HOOK-0x08000000}\t{HOOK_OLD.hex()}\t{bl.hex()}",
    f"{TRAMP-0x08000000}\t{old_free}\t{bytes(blob).hex()}",
]
with open(tsv_path, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(rows) + "\n")
print(f"wrote {tsv_path}")
print(f"  row1 off={HOOK-0x08000000} old={HOOK_OLD.hex()} new={bl.hex()}")
print(f"  row2 off={TRAMP-0x08000000} len={len(blob)} (zeros -> trampoline)")
