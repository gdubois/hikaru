#!/usr/bin/env python3
"""Fold rephrase slices (off \\t new_en) back into the corpus TSVs.

The unfit-row batches are authored in disjoint work/u3/rephrase_*.tsv files so two
agents never touch text/*.tsv; this merges them by record offset. A row whose new
en is byte-identical to the shipped one is left alone (no rewrite, no mtime churn).
Unknown offsets and duplicate offsets are hard errors: a silent skip would ship a
row that still overflows the 3-slot box.
"""
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))

from tsvread import read_rows  # noqa: E402

ROOT = os.path.dirname(TOOLS)


def load_patches(paths):
    """{off: (src, new_en)}; duplicate offsets across files are an error."""
    out = {}
    for path in paths:
        for lineno, cols in read_rows(path, 2):
            off, en = cols[0], cols[1]
            if off in out:
                raise SystemExit("%s line %d: offset %s duplicated (also in %s)"
                                 % (path, lineno, off, out[off][0]))
            out[off] = (path, en)
    return out


def merge(tsv, patches, apply=False):
    """Rewrite en by offset; offsets absent from this file are left alone."""
    rows = read_rows(tsv, 5)
    by_off = {cols[0]: ln for ln, cols in rows}
    lines = open(tsv, encoding="utf-8").read().split("\n")
    changed = 0
    for ln, cols in rows:
        hit = patches.get(cols[0])
        if not hit or hit[1] == cols[3]:
            continue
        cols = list(cols)
        cols[3] = hit[1]
        lines[ln - 1] = "\t".join(cols)
        changed += 1
    if apply and changed:
        open(tsv, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    unmatched = sorted(off for off in patches if off not in by_off)
    return changed, unmatched


def main(argv, root=None):
    root = root or ROOT
    apply = "--apply" in argv
    slices = [a for a in argv[1:] if not a.startswith("--")]
    if not slices:
        raise SystemExit("usage: rephasemerge.py [--apply] work/u3/rephrase_*.tsv")
    patches = load_patches(slices)
    total = 0
    known = set()
    for rel in ("text/script.tsv", "text/untranslated.tsv", "text/compliance.tsv"):
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            continue
        known.update(cols[0] for _ln, cols in read_rows(path, 5))
    orphan = sorted(off for off in patches if off not in known)
    if orphan:
        raise SystemExit("offsets in no corpus: %s" % orphan)
    for rel in ("text/script.tsv", "text/untranslated.tsv", "text/compliance.tsv"):
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            continue
        changed, _miss = merge(path, patches, apply=apply)
        if changed:
            print("%s: %d rows folded" % (rel, changed))
        total += changed
    print("%d rows %s" % (total, "folded" if apply else "foldable"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))