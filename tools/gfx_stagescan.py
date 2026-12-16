#!/usr/bin/env python3
"""gfx_stagescan.py - two byte-exact checks on the painted tile-art stages.

`overlaps`  no two hex rows in any patches/*.tsv declare ROM spans that collide,
            except an ordered fold chain: stages applied after A in build.py's
            GFX_STAGES may overwrite the bytes of an earlier stage iff each
            consecutive pair folds (B's old hex equals A's new hex over their
            intersection). Chains are transitive - cap7 -> beg -> ring all fold
            over the same word is legal when every adjacent link folds (the drift
            assert re-checks this at build time; the scan catches a wrong order or
            a broken link without a build).
`diff BASE SCRATCH`
            every byte the scratch changes against the JP base must fall inside one
            declared row - the proof that a painter touched its cells and nothing else
            (stronger than eyeballing a read-back sheet).

    python3 tools/gfx_stagescan.py overlaps
    python3 tools/gfx_stagescan.py diff "rom/Hikaru no Go (Japan).gba" work/gfx/p49/scratch.gba
"""
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def stage_rows():
    """(file, offset, old_hex, new_hex) for every hex-payload row in every stage."""
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, "patches", "*.tsv"))):
        for ln in open(path, encoding="utf-8"):
            if ln.startswith("#") or not ln.strip():
                continue
            f = ln.rstrip("\n").split("\t")
            if len(f) < 3:
                continue
            try:
                out.append((os.path.basename(path), int(f[0]), f[1], f[2]))
            except ValueError:  # not a hex payload row
                continue
    return out


def stage_order():
    """GFX_STAGES application order, ast-read from build.py (the one stage list)."""
    import ast
    src = open(os.path.join(ROOT, "build.py"), encoding="utf-8").read()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "GFX_STAGES":
            return [ast.literal_eval(e).replace("patches/", "").replace("\\", "/").split("/")[-1]
                    for e in node.value.elts]
    raise SystemExit("build.py defines no GFX_STAGES tuple")


def overlaps(rows=None, order=None):
    src_rows = rows if rows is not None else stage_rows()
    spans = sorted(((o, o + len(bytes.fromhex(new)), p, old, new)
                    for p, o, old, new in src_rows), key=lambda s: (s[0], s[1]))
    order = order or stage_order()
    idx = {p: i for i, p in enumerate(order)}
    clusters = []
    for s in spans:
        if clusters and s[0] < clusters[-1][1]:
            clusters[-1][0].append(s)
            clusters[-1][1] = max(clusters[-1][1], s[1])
        else:
            clusters.append([[s], s[1]])
    bad = 0
    for members, _end in clusters:
        if len(members) < 2:
            continue
        members.sort(key=lambda s: (idx[s[2]], s[0], s[1]))
        for (a0, a1, pa, ao, an), (b0, b1, pb, bo, bn) in zip(members, members[1:]):
            if b0 >= a1:
                continue
            lo, hi = max(a0, b0), min(a1, b1)
            n = (hi - lo) * 2
            anew = an[(lo - a0) * 2:][:n]
            bold = bo[(lo - b0) * 2:][:n]
            if not (idx[pa] < idx[pb] and bold == anew):
                print("OVERLAP %s:%06X-%06X  vs  %s:%06X-%06X" % (pa, a0, a1, pb, b0, b1))
                bad += 1
    print("%d stage rows, %d collisions" % (len(spans), bad))
    return bad


def merge(spans):
    """Sort and coalesce (start, end) spans.

    Adjacent rows are often one canvas painted in two records, so a changed run may
    straddle their seam: containment has to be against the merged union, not one row.
    """
    out = []
    for o, e in sorted(spans):
        if out and o <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([o, e])
    return out


def outside(base, scratch, merged):
    """(offset, length) for each changed run of SCRATCH vs BASE not inside MERGED."""
    runs, bad, i = 0, [], 0
    while i < len(base):
        if base[i] == scratch[i]:
            i += 1
            continue
        j = i
        while j < len(base) and base[j] != scratch[j]:
            j += 1
        runs += 1
        if not any(o <= i and j <= e for o, e in merged):
            bad.append((i, j - i))
        i = j
    return runs, bad


def diff(base_path, scratch_path):
    base, scratch = open(base_path, "rb").read(), open(scratch_path, "rb").read()
    if len(base) != len(scratch):
        raise SystemExit("different sizes: %d vs %d" % (len(base), len(scratch)))
    merged = merge((o, o + len(bytes.fromhex(new))) for p, o, old, new in stage_rows())
    runs, outside_runs = outside(base, scratch, merged)
    changed = sum(1 for a, b in zip(base, scratch) if a != b)
    print("%d changed runs (%d bytes); %d fall outside a declared stage row"
          % (runs, changed, len(outside_runs)))
    for off, n in outside_runs[:20]:
        print("  outside: %06X+0x%X" % (off, n))
    return len(outside_runs)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "overlaps"
    sys.exit(1 if (overlaps() if cmd == "overlaps" else diff(sys.argv[2], sys.argv[3])) else 0)
