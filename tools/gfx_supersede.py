#!/usr/bin/env python3
"""gfx_supersede.py - fold a repaint stage's overlaps into the stage it supersedes.

When a later stage writes bytes an earlier committed stage already writes, the
two stages overlap: the collision gate forbids it and the neither-side gate
sees the earlier row's art dead in the built ROM. This tool folds every
overlapping later row into the earlier file at byte level: the earlier row's
new side becomes its new side with the later bytes applied on top, and the
later row leaves the later file (it no longer owns those bytes). The chain is
asserted first - each later row's old side must equal the earlier row's new
side where they overlap - so a stage built on a stale image exits without
touching either file.

  tools/gfx_supersede.py --superseded patches/gfx_labels.tsv \
      --superseding patches/gfx_options_pass142.tsv

Pipeline note: a painter that regenerates rows against a built image (old side
= built bytes) must be followed by this tool when the painted tiles belong to
an earlier stage's family, otherwise the old side drifts again.
"""
import argparse
import sys


def load(path):
    head, rows = [], []
    for line in open(path, encoding="utf-8"):
        if not line.strip():
            continue
        if line.startswith("#"):
            head.append(line.rstrip("\n"))
            continue
        off, old, new = line.rstrip("\n").split("\t")[:3]
        rows.append([int(off), old, new])
    return head, rows


def save(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for line in head:
            f.write(line + "\n")
        for off, old, new in rows:
            f.write("%d\t%s\t%s\n" % (off, old, new))


def supersede(superseded_path, superseding_path):
    """Fold every overlapping row of `superseding_path` into `superseded_path`."""
    shead, srows = load(superseded_path)
    phead, prows = load(superseding_path)
    # merged window bytes per superseded row index
    merged = {}
    drop = set()
    for pi, (poff, pold, pnew) in enumerate(prows):
        pnew_b = bytes.fromhex(pnew)
        touched = False
        for si, (off, old, new) in enumerate(srows):
            bend = off + len(new) // 2
            if poff + len(pnew_b) <= off or poff >= bend:
                continue
            touched = True
            merged.setdefault(si, bytearray(bytes.fromhex(new)))
            # chain: the later row's old side must be what the earlier row leaves
            lo, hi = max(poff, off), min(poff + len(pnew_b), bend)
            if pold[(lo - poff) * 2:(hi - poff) * 2] != new[(lo - off) * 2:(hi - off) * 2]:
                sys.exit("chain broken at %#x: superseding old %s != superseded new %s"
                         % (poff, pold[(lo - poff) * 2:(hi - poff) * 2],
                            new[(lo - off) * 2:(hi - off) * 2]))
            merged[si][(lo - off):(hi - off)] = pnew_b[(lo - poff):(hi - poff)]
        if touched:
            drop.add(pi)
    for i, (off, old, new) in enumerate(srows):
        if i not in merged:
            continue  # untouched rows keep their bytes verbatim
        if len(merged[i]) != len(new) // 2:
            sys.exit("merge changed row width at %#x" % off)
        srows[i][2] = merged[i].hex()
    new_prows = [r for i, r in enumerate(prows) if i not in drop]
    save(superseded_path, shead, srows)
    save(superseding_path, phead, new_prows)
    return [prows[i][0] for i in sorted(drop)]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--superseded", required=True)
    ap.add_argument("--superseding", required=True)
    a = ap.parse_args()
    folded = supersede(a.superseded, a.superseding)
    print("folded %d rows into %s: %s" % (len(folded), a.superseded,
                                          ", ".join(hex(o) for o in folded[:8])))


if __name__ == "__main__":
    main()