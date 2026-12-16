"""JP->EN uniqueness sweep over the shipped corpus (decisions 48/49).

A duplicate JP string must ship one EN surface. A group whose EN differs is
drift and must unify, except the sanctioned display slots - concat spacing,
score suffix, label case, record-capacity tsumego, plate fitting ladder,
name rungs, prompt-vs-menu - whose addresses decisions.md 48/49 whitelist.
A divergent group is tolerated only while it carries at least one
whitelisted address; a group with none is drift.

Usage: python3 -X utf8 tools/jpen_uniq.py [--check]
  default  dump divergent groups (unwhitelisted drift first)
  --check  exit 1 on any divergent group without a whitelisted address
"""
import argparse
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import text2  # noqa: E402

CORPUS = ("text/untranslated.tsv", "text/script.tsv", "text/compliance.tsv")

# decisions.md 48 (eleven) + 49 (tsumego slots, plate ladder, name rungs,
# prompt-vs-menu): sanctioned display splits, not drift.
WHITELIST = frozenset((
    0x7fc78c, 0x7fc7c1, 0x7fc7cf, 0x7fc793, 0x7fc7c8, 0x7fc7d5,
    0x671f4, 0x67a64, 0x67258, 0x67a7c, 0x67b7c,
    0x7fdfa5, 0x7fe182, 0x7fdfe4, 0x7fe023, 0x7fe085, 0x7fe143, 0x2c0d57,
    0x6705c, 0x2fc798, 0x67070, 0x7ffcf5, 0x6707c, 0x67a10, 0x2fc747,
    0x67b64, 0x7fc71d, 0x684d8, 0x7fc6f8,
    0x679c8, 0x2cd0a9, 0x67ca8, 0x679ec, 0x7fb147, 0x679f8, 0x2cd083,
    0x67cd8, 0x67a04, 0x2cd078, 0x67ce4, 0x7fb151, 0x7fc730,
    0x2e4dcd, 0x2e60bd,
))


def groups(paths=CORPUS):
    """{jp: [(off, en), ...]} for every JP string carried by two or more rows."""
    g = {}
    for rel in paths:
        for off_s, _max_s, jp, en, _ptrs in text2.read_tsv(os.path.join(TOOLS, "..", rel)):
            if not jp.strip():
                continue  # empty JP column: independent rows, not a duplicate group
            g.setdefault(jp, []).append((int(off_s, 16), en))
    return {jp: rows for jp, rows in g.items() if len(rows) > 1}


def divergent(groups_):
    """[(jp, rows, sanctioned)] for every group whose EN surfaces differ."""
    out = []
    for jp, rows in groups_.items():
        if len({en for _off, en in rows}) < 2:
            continue
        out.append((jp, rows, any(off in WHITELIST for off, _en in rows)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    div = divergent(groups())
    drift = [d for d in div if not d[2]]
    for jp, rows, sanctioned in sorted(div, key=lambda d: d[2]):
        print("%s %s" % ("ok  " if sanctioned else "DRIFT", jp))
        for off, en in rows:
            print("        0x%06x %r" % (off, en))
    if args.check and drift:
        print("jpen_uniq: %d divergent group(s) without a whitelisted address" % len(drift))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
