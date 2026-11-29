#!/usr/bin/env python3
"""Game-1 driver for the shared kana ink hunt (tools/shared/tools/kana_ink.py):
builds this cart's template map, then runs shot mode over the drawn-text battery
and rom mode over the kana-carrying art ranges. Nothing here is generic - every
address is AKJE's (the `Hikaru no Go (Japan)` base cart).

  python3 -X utf8 tools/kanahunt.py                  # everything
  python3 -X utf8 tools/kanahunt.py --only shot      # one mode
  python3 -X utf8 tools/kanahunt.py --rows           # every hit row, not the runs

Template sets
  A  the name-entry kana keyboard panel, SJIS-labelled. Three BE-SJIS u16 rows at
     0x06811C (alnum), 0x0681F0 (katakana), 0x0682C4 (hiragana) index 90 cells with
     `code = row*15 + col` (docs/re/name-entry.md: `0x081AD4C` reads
     `char = BE16(table[mode] + 2*code)`; the keypad rows are BE-SJIS pairs in
     0x0806811C-0x0806839C). Key faces are the 15 x 14 blocks at (16c+1, 46+16r) with dark
     separators on x = 16c and y = 12+16r, so glyph ink runs y = 47+16r..58+16r and
     x = 16c+2..16c+14. The six windows that cover a key are (16c, 40/48/56+16r) and
     (16c+8, same rows); the top band holds one ink row, so --classes (default 4) is what
     keeps it from matching everywhere.
     Only the HIRAGANA panel is in the battery (work/qa/shots/name_entry_jp.png), so only
     its row is a template set; katakana would need a katakana-mode shot (route
     p68_a3.txt reaches it, none shipped). A template is a fragment of a ~12 x 12 glyph:
     exact matching only, by design.
  B  the kana-carrying JP art records: the seven scene payloads docs/re/chrome.md read
     tile-exact (the tatami scroll, the club-room banner/blackboard, the room control,
     four town scenes - verbatim 8 bpp HG-04 payloads), the three name-entry keyboard
     label records (0x3E3324 hiragana, 0x3E6274 katakana, 0x3E9044 A-Z), and the
     chunky-4bpp rank-bubble blocks gfx_rankup/gfx_rankdown repaint. Labelled with the
     carrier header, because an art payload is a per-carrier fragment pool with no SJIS
     table. Any hit outside the template ranges is the same glyph shape living in
     *other* art; the driver prints which shipped gfx stage (if any) repaints that span
     and which HG-04 container holds it.
  C  rom-side survivor scan: for every art span our own shipped gfx stages paint
     (patches/gfx_*.tsv + patches/nameentry_az.tsv, run offsets from each TSV), the
     templates are the JP bytes of that same span, so a hit is a JP tile the patch
     left byte-intact - i.e. ink that survived our repaint.

What the keyboard records really store (measured 2026-11-29): HG-04, bpp 4, 128 entries,
8192 payload bytes - 64-byte entries = 16 x 8 px, one label block per hiragana kana (the
21-column 336 x 336 panel is 15 x 6 of those blocks, and the pass-76 A-Z tiles live in
the third record's entries). kana_ink's 32-byte tile window therefore reads the *top
16 x 4 half* of a label block, so its keys are half-glyph shapes: good enough to find
the same half-shapes elsewhere (that is what set B reports for these records), and the
reason the sweep is reported per container rather than read as clean glyph hits.
A full 16 x 8 block comparison is not expressible in kana_ink's 8 x 8 tile model.

shortcut: set C merges stage runs with a gap of <= 0x200 and reads every span as
chunky 4bpp tiles, because a shape key of unchanged bytes matches itself under any
decode; a span that is really 8bpp still detects survivors. A shape match alone is only
class-layout identity, so a survivor must also be byte-equal, and the map is read from the
stage TSVs at run time, so it cannot drift.
"""
import argparse
import glob
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
JP = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
EN = os.path.join(ROOT, "build", "Hikaru no Go (English).gba")
OUT = os.path.join(ROOT, "work", "gfx", "g1hunt")
PANEL = os.path.relpath(os.path.join(ROOT, "work", "qa", "shots", "name_entry_jp.png"), ROOT)

# kana_ink.py is in the tools/shared submodule; the pointer this clone has (174fb37)
# predates it, so fall back to the sibling game repo that already carries 82d08d4.
KANA_INK = next(p for p in (os.path.join(TOOLS, "shared", "tools", "kana_ink.py"),
                            os.path.join(ROOT, os.pardir, "hikaru2", "tools", "shared", "tools",
                                         "kana_ink.py"))
                if os.path.exists(p))

# Key grid read off work/qa/shots/name_entry_jp.png pixel by pixel: the key faces are the
# 15 x 14 blocks at (16c+1, 46+16r), with dark separators on x = 16c and y = 12+16r; glyph
# ink runs y = 47+16r .. 58+16r, x = 16c+2 .. 16c+14. So the screen 8 px bands that cover a
# glyph are y = 40/48/56 + 16r and x = 0/8 + 16c.
GRID = (0, 45, 16, 16, 15, 6)                       # cell origin x,y; pitch x,y; cols, rows
HIRA_TABLE = 0x0682C4                               # the panel mode the shot shows
SCENES = (                                           # HG-04 headers, 8bpp verbatim payloads
    (0x592860, "tatami room hanging scroll"),
    (0x5B1350, "club room banner 将棋部 + blackboard"),
    (0x5C5630, "Hikaru's room (no lettering: control)"),
    (0x5CD380, "town scene 1 signs"),
    (0x5D6750, "town scene 2 signs"),
    (0x5DFC60, "town scene 3 signs"),
    (0x5E90B0, "town scene 4 signs"),
)
PANEL_ART = (                                       # HG-04, bpp 4, 64 B entries (16 x 8 px)
    (0x3E3324, "hiragana keyboard grid (unreachable in the EN build)"),
    (0x3E6274, "katakana keyboard grid (unreachable in the EN build)"),
    (0x3E9044, "A-Z keyboard row (the live name-entry grid, docs/re/name-entry.md:86)"),
)
RANKS = (                                           # raw chunky 4bpp, whole 32 B tiles
    (0x4FFB04, 20 * 32, "rank-up bubble cap (gfx_rankup)"),
    (0x4FFF04, 64 * 32, "rank-up bubble body (gfx_rankup)"),
    (0x500724, 0x11C * 32, "rank-down bubble (gfx_rankdown)"),
)
STAGES = tuple(sorted(glob.glob(os.path.join(ROOT, "patches", "gfx_*.tsv")))) + \
    (os.path.join(ROOT, "patches", "nameentry_az.tsv"),)


def hg04(rom, off):
    """(payload, tile bytes, count) of the HG-04 container whose header sits at `off`."""
    assert rom[off:off + 4] == b"HG\x04\x00", hex(off)
    n = struct.unpack_from("<H", rom, off + 4)[0]
    length = struct.unpack_from("<I", rom, off + 10)[0]
    return off + 16, length // n, n


def containers(blob):
    """[(header, end)] of every sane HG-04 container, address order - the layout the
    SCENES and PANEL_ART headers verify (count at +4, payload at header + 16, byte length
    at +10). A magic that lands inside pixel data fails the entry-size sanity check and is
    skipped, so this is a triage index, not a parser."""
    out, pos = [], 0
    while True:
        i = blob.find(b"HG\x04\x00", pos)
        if i < 0:
            return out
        pos = i + 4
        n = struct.unpack_from("<H", blob, i + 4)[0]
        ln = struct.unpack_from("<I", blob, i + 10)[0]
        if n and ln and ln // n in (16, 32, 64, 128, 256) and i + 16 + ln < len(blob):
            out.append((i, i + 16 + ln))


def panel_rows():
    """Set A: SJIS-labelled 8 px screen windows over the JP hiragana keyboard panel.
    Six windows per key cover the glyph box (three 8-row bands x two 8-column bands); the
    top band holds one ink row, so --classes is what keeps it from matching everywhere."""
    ox, oy, px, py, cols, rows = GRID
    rom = open(JP, "rb").read()
    out = []
    for r in range(rows):
        for c in range(cols):
            v = struct.unpack_from(">H", rom, HIRA_TABLE + 2 * (r * cols + c))[0]
            if v in (0, 0x8140):                    # empty cell
                continue
            x, y = ox + px * c, oy + py * r
            for dy in (-5, 3, 11):
                for dx in (0, 8):
                    out.append(f"{v:04X}\tshot\t{PANEL}:{x + dx},{y + dy}")
    return out


def stage_spans():
    """Set C: {name: merged spans} from the shipped gfx stages' run tables."""
    spans = {}
    for path in STAGES:
        runs = []
        for line in open(path, encoding="utf-8"):
            if line.startswith("#") or not line.strip():
                continue
            f = line.rstrip("\n").split("\t")
            if len(f) < 3:
                continue
            off, n = int(f[0]), len(f[2]) // 2
            runs.append((off, off + n))
        merged = []
        for lo, hi in sorted(runs):
            if merged and lo - merged[-1][1] <= 0x200:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
        spans[os.path.basename(path)] = [tuple(m) for m in merged]
    return spans


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=("shot", "rom"))
    ap.add_argument("--classes", type=int, default=4, help="shot: 4 skips 3-class chrome")
    ap.add_argument("--rom-classes", type=int, default=3)
    ap.add_argument("--shots", nargs="*")
    ap.add_argument("--roms", nargs="*", help="rom-mode whole-ROM targets (default: JP + EN)")
    ap.add_argument("--rows", action="store_true", help="print every hit row, not the runs")
    a = ap.parse_args()

    jp = open(JP, "rb").read()
    os.makedirs(OUT, exist_ok=True)
    spans = stage_spans()

    mapA, mapK, mapS, mapC = panel_rows(), [], [], []
    for off, _what in SCENES:                       # 8bpp payloads, 64 B tiles
        payload, tile, n = hg04(jp, off)
        mapS += [f"0x{off:06X}\trom\t0x{payload + tile * i:06x}" for i in range(n)]
    for off, _what in PANEL_ART:                    # 4bpp 16x8 entries -> two 32 B halves
        payload, _entry, n = hg04(jp, off)
        mapK += [f"0x{off:06X}\trom\t0x{payload + 32 * i:06x}" for i in range(2 * n)]
    for off, size, _what in RANKS:                  # raw 4bpp 8x8 tiles
        mapK += [f"0x{off:06X}\trom\t0x{off + 32 * i:06x}" for i in range(size // 32)]
    for name, ss in spans.items():
        for lo, hi in ss:
            mapC += [f"{name}\trom\t0x{t:06x}" for t in range(lo, hi - 31, 32)]

    maps = {"mapA.tsv": mapA, "mapK.tsv": mapK, "mapS.tsv": mapS, "mapC.tsv": mapC}
    tmpl = {}
    for name, rows in maps.items():
        tmpl[name] = {int(r.split("\t")[2], 0) for r in rows if r.split("\t")[1] == "rom"}
        open(os.path.join(OUT, name), "w", encoding="utf-8").write("\n".join(rows) + "\n")
    print(f"maps in {OUT}: " + ", ".join(f"{n} {len(r)}" for n, r in maps.items())
          + f" rows; mapA is {len(mapA)} SJIS-labelled panel-kana windows")
    print("stage spans: " + "; ".join(
        f"{name} " + ",".join(f"{hex(lo)}-{hex(hi)}" for lo, hi in ss)
        for name, ss in spans.items()))

    shots = a.shots
    if shots is None:
        shots = sorted(f"work/qa/shots/{f}"
                       for f in os.listdir(os.path.join(ROOT, "work/qa/shots"))
                       if f.endswith("_en.png"))

    sys.path.insert(0, os.path.dirname(KANA_INK))       # reuse the shipped detector
    import kana_ink

    def keys_of(mapname, rom, fmt, classes):
        keys = {}
        for code, key in kana_ink.load_map(os.path.join(OUT, mapname), rom, fmt,
                                          kana_ink.TILE_BYTES[fmt], classes, [OUT]):
            if key is not None:
                keys.setdefault(key, set()).add(code)
        return keys

    def scan_rom(keys, blob, fmt, stride, lo, hi, classes):
        tile = kana_ink.TILE_BYTES[fmt]
        for off in range(lo, (hi or len(blob)) - tile + 1, stride):
            key = kana_ink.shape(kana_ink.tile_pixels(blob[off:off + tile], fmt), classes)
            if key in keys:
                yield off, "/".join(sorted(keys[key]))

    def scan_shot(keys, png, classes):
        for (x, y), cell in sorted(kana_ink.png_cells(png).items()):
            key = kana_ink.shape(cell, classes)
            if key in keys:
                yield f"{x},{y}", "/".join(sorted(keys[key]))

    def compressed(pairs):
        """[(where, codes)] -> one line per code: count plus first..last of its hits."""
        by = {}
        for where, code in pairs:
            first, last, n = by.get(code, (where, where, 0))
            by[code] = (first, where, n + 1)
        return [f"{code}: {n} hits {first} .. {last}" for code, (first, last, n)
                in sorted(by.items(), key=lambda kv: -kv[1][2])]

    shot_hits = {}                                  # gate: the EN shots must be kana-free
    if a.only != "rom":
        for mapname, fmt, label in (
                ("mapA.tsv", "raw8", "A: SJIS-labelled panel-kana windows"),
                ("mapK.tsv", "chunky4", "B: keyboard / rank-bubble shapes"),
                ("mapS.tsv", "raw8", "B: scene-payload shapes"),
                ("mapC.tsv", "chunky4", "C: JP bytes of every repainted span")):
            keys = keys_of(mapname, jp, fmt, a.classes)
            print(f"\n## shot mode, {label}: {len(keys)} keys x {len(shots) + 1} shots")
            for png in shots + [PANEL]:
                hits = list(scan_shot(keys, os.path.join(ROOT, png), a.classes))
                if mapname == "mapA.tsv" and png != PANEL:
                    # gate on the SJIS-labelled windows only: the shape pools (mapK/S/C)
                    # collide with ordinary Latin and chrome tiles, so they stay triage tools
                    shot_hits[png] = shot_hits.get(png, 0) + len(hits)
                print(f"shot {png}: {len(hits)} hits"
                      + ("  <- the JP panel the map came from (control)" if png == PANEL else ""))
                for line in compressed(hits) if not a.rows else [
                        f"{w} {c}" for w, c in hits]:
                    print("  " + line)
        # one machine-readable row per shot; `qa_shots.py` pins these counts, because the EN
        # name-entry keyboard legitimately collides with kana fragments and a blanket zero
        # gate cannot say that - a *changed* count can.
        for png, n in sorted(shot_hits.items()):
            print("kana\t%s\t%d" % (png, n))

    allspans = [(lo, hi, n) for n, ss in spans.items() for lo, hi in ss]

    def band(off):
        """which shipped gfx stage's span covers this offset ('unpatched' = art the
        patch never writes, so a glyph shape here is JP art that is still live)."""
        return next((n for lo, hi, n in allspans if lo <= off < hi), "unpatched")

    recs = containers(jp)

    def container(off):
        return next((h for h, e in reversed(recs) if h <= off < e), None)

    if a.only != "shot":
        en = open(EN, "rb").read()
        print("\n## rom mode, set B: whole-ROM sweep with the scene + keyboard + rank tiles")
        for mapname, fmt, stride in (("mapS.tsv", "raw8", 64), ("mapK.tsv", "chunky4", 32)):
            keys = keys_of(mapname, jp, fmt, a.rom_classes)
            for res in sorted({o % stride for o in tmpl[mapname]}):
                for path in (a.roms or [JP, EN]):
                    blob = jp if path == JP else en
                    hits = list(scan_rom(keys, blob, fmt, stride, res, None, a.rom_classes))
                    dup = [(off, code) for off, code in hits if off not in tmpl[mapname]]
                    print(f"rom {os.path.basename(path):32s} --fmt {fmt:8s} --lo {hex(res):5s} "
                          f"{len(hits):5d} hits, {len(dup):4d} outside every template range, "
                          f"{sum(1 for off, _ in dup if band(off) == 'unpatched')} in unpatched art")
                    for line in compressed([(f"0x{off:06x}", f"{code} @{band(off)}")
                                            for off, code in dup]):
                        print("  " + line)
                    where = {}
                    for off, _code in dup:
                        key = hex(container(off)) if container(off) else "no container"
                        where[key] = where.get(key, 0) + 1
                    print("  by HG-04 container: " + ", ".join(
                        f"{k} {v}" for k, v in sorted(where.items(), key=lambda kv: -kv[1])[:10]))
        print("\n## rom mode, set C: survivor sweep of the spans the shipped gfx stages repaint")
        keysC = keys_of("mapC.tsv", jp, "chunky4", a.rom_classes)
        for name, ss in spans.items():
            hits = [(off, code) for lo, hi in ss for off, code in
                    scan_rom(keysC, en, "chunky4", 32, lo, hi, a.rom_classes)
                    if jp[off:off + 32] == en[off:off + 32]]      # shape match + byte match
            tiles = sum((hi - lo) // 32 for lo, hi in ss)
            print(f"{name}: {len(hits)}/{tiles} tiles still byte-identical in the EN cart")
            open(os.path.join(OUT, f"survivors.{name}.hex"), "w").write(
                "".join(f"0x{off:x}\n" for off, _ in hits))
            for line in compressed([(f"0x{off:06x}", code) for off, code in hits]):
                print("  " + line)


if __name__ == "__main__":
    main()
