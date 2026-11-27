"""Bulk compliance gate for the copy rules (tools/shared/TRANSLATION-RULES.md
2 and 3; decisions.md 33): Japanese name order and glossary Avoid spellings,
checked against the shipped v0.3 strings and our own text stages.

  python3 tools/compliance.py            exit 1 on any violation

The v0.3 string corpus is docs/re/hikago/hikago.xml (untracked local input,
see docs/re/upstream.md; the scan of it is skipped when it is absent). A
violation is dismissed only when one of our three text TSVs overrides that
pointer with clean copy; the TSVs' own en columns are scanned directly.
Pairs and Avoid words follow glossary.md - keep them in sync with it.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XML = os.path.join(ROOT, "docs", "re", "hikago", "hikago.xml")
TEXT_TSVS = ("text/untranslated.tsv", "text/script.tsv", "text/compliance.tsv")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import text2  # noqa: E402

# (family, given) JP-order pairs from glossary.md Characters
ORDER_PAIRS = [("Shindou", "Hikaru"), ("Shindou", "Heihachi"),
               ("Fujisaki", "Akari"), ("Touya", "Akira"), ("Touya", "Kouyou"),
               ("Tsutsui", "Kimihiro"), ("Mitani", "Yuuki")]
AVOID = ["Toya", "Shindoh", "Tsitsui", "Kaiou", "Sa-i"]


def norm(h):
    return h[2:] if h.startswith("0x") else h


def overridden_ptrs():
    """pointers (hex, no 0x) whose string one of our stages rewrites"""
    out = set()
    for tsv in TEXT_TSVS:
        for _off_s, _m, _jp, en, ptrs_s in text2.read_tsv(os.path.join(ROOT, tsv)):
            if en.strip():
                out.update(norm(p) for p in ptrs_s.split())
    return out


def violations():
    probs = []
    # our stages' en columns, scanned directly
    for tsv in TEXT_TSVS:
        for ln, (_o, _m, _jp, en, _p) in enumerate(text2.read_tsv(os.path.join(ROOT, tsv)), 1):
            for fam, giv in ORDER_PAIRS:
                if re.search(rf"\b{fam} {giv}\b", en):
                    probs.append(f"{tsv}:{ln}: JP name order: {fam} {giv} in {en[:60]!r}")
            for w in AVOID:
                if re.search(rf"\b{w}\b", en):
                    probs.append(f"{tsv}:{ln}: Avoid spelling {w} in {en[:60]!r}")
    if not os.path.exists(XML):
        print("compliance: v0.3 corpus skip (docs/re/hikago/hikago.xml absent)")
        return probs
    import html
    els = re.findall(r'<text pointer="([0-9a-f]+)">((?:[^<]|&[a-z]+;)*)</text>',
                     open(XML, encoding="utf-8-sig").read())
    ours = overridden_ptrs()
    for ptr, raw in els:
        if ptr in ours:
            continue
        s = html.unescape(raw)
        for fam, giv in ORDER_PAIRS:
            if re.search(rf"\b{fam} {giv}\b", s):
                probs.append(f"v0.3 ships JP name order at ptr {ptr}: {fam} {giv} in {s[:60]!r}")
                break
        else:
            for w in AVOID:
                if re.search(rf"\b{w}\b", s):
                    probs.append(f"v0.3 ships Avoid spelling {w} at ptr {ptr}: {s[:60]!r}")
                    break
    return probs


if __name__ == "__main__":
    probs = violations()
    for p in probs:
        print(p)
    print(f"compliance: {len(probs)} violation(s)")
    sys.exit(1 if probs else 0)
