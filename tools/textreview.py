#!/usr/bin/env python3
"""textreview.py - mechanical cohesion/coherence/rule scan over the shipped corpus.

Reads text/script.tsv (the one-row-per-string corpus: en_offset, max_len, jp, en,
ptr locations) plus text/untranslated.tsv and text/compliance.tsv, and reports the
rule violations and terminology drift that a grep cannot see: W/B where the glossary
wants White/Black, one term spelled two ways in the same corpus, sentence-case and
punctuation families that disagree, stray tokens and double spaces. Judgment calls
("does this dialog read right") are not this tool's job; the report is the input to
that read, not a substitute for it.

    python3 -X utf8 tools/textreview.py            # report to stdout
    python3 -X utf8 tools/textreview.py --check    # exit 1 on any finding
"""
from __future__ import annotations

import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = re.compile(r"@(NAME|NEWLINE|DPAD|ABUTTON|BBUTTON|LBUTTON|RBUTTON|"
                   r"SELECTBUTTON|STARTBUTTON|STARTICON|RED|YELLOW|ENDCOLOR)@")

# Shift-JIS puts button-icon glyphs (docs/re/text.md: 0x8442 = @DPAD@ and neighbours)
# in the Cyrillic zone, so a naive decode shows them as В/Г/Д; render them as tokens.
GLYPHS = {"В": "[ctrl:8442]", "Г": "[ctrl:8443]", "Д": "[ctrl:844d]"}

# decisions.md 33: given name first; a surname-leading full name is a rule break.
NAMEORDER = re.compile(r"\b(Shindou|Touya|Fujisaki)\s+(Hikaru|Akira|Akari)\b")

FAMILIES = {
    "komi": re.compile(r"\bkomi\b", re.I),
    "handicap": re.compile(r"\bhandicap\b", re.I),
    "beginner": re.compile(r"\bbeginner\b", re.I),
}


def rows(path):
    """(lineno, en) for every row of a TSV whose en column is the 4th field."""
    out = []
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for i, line in enumerate(fh, 1):
            cols = line.rstrip("\n").split("\t")
            if len(cols) >= 4 and cols[0] != "en_offset":
                out.append((i, cols[3], cols))
    return out


def strip_tokens(s):
    for code, token in GLYPHS.items():
        s = s.replace(code, token)
    return TOKEN.sub(" ", s)


def scan(en_rows):
    """Return {check: [(lineno, string, note)]}."""
    found = {k: [] for k in ("wb", "nameorder", "variants", "case", "sentence",
                             "punct", "stray", "token")}
    for lineno, en, cols in en_rows:
        plain = strip_tokens(en)
        if re.search(r"(?<![A-Za-z/])[BW](?![A-Za-z/])", plain) or re.search(r"[BW]\d", plain):
            found["wb"].append((lineno, en, "W/B token - glossary wants White/Black"))
        split = re.sub(r"\s*↓\s*", " ", plain)
        if NAMEORDER.search(split):
            found["nameorder"].append((lineno, en, "surname-first full name - rules want given name first"))
        if "  " in plain or re.search(r" [,.;:!?]", plain):
            found["stray"].append((lineno, en, "double space or space before punctuation"))
        bad = TOKEN.findall(en)
        toks = set(TOKEN.findall(en)) - {"NAME", "NEWLINE", "RED", "YELLOW", "ENDCOLOR"}
        if toks and not set(toks) <= {"DPAD", "ABUTTON", "BBUTTON", "LBUTTON",
                                      "RBUTTON", "SELECTBUTTON", "STARTBUTTON", "STARTICON"}:
            found["token"].append((lineno, en, "mixed button/color tokens: %s" % sorted(toks)))
        words = re.findall(r"[A-Za-z]{4,}", plain)
        if words and all(w.isupper() for w in words):
            found["case"].append((lineno, en, "ALL-CAPS class - consistent with other caps UI?"))
        dialog = len(plain) > 40 or plain.rstrip().endswith((".", "!", "?"))
        if dialog:
            if plain.strip() and plain.strip()[0].islower():
                found["sentence"].append((lineno, en, "dialog starts lowercase (check continuation)"))
            if (not plain.rstrip().endswith((".", "!", "?", "…", ",", ":", "-"))
                    and not plain.rstrip().endswith("@")):
                found["punct"].append((lineno, en, "dialog sentence without terminal punctuation"))
    for name, pat in FAMILIES.items():
        seen = {}
        for lineno, en, _ in en_rows:
            s = strip_tokens(en)
            for m in pat.finditer(s):
                if m.start() == 0:
                    continue  # sentence-initial capital is not drift
                seen.setdefault(m.group(0), []).append(lineno)
        if len(seen) > 1:
            detail = ", ".join("%r x%d" % (k, len(v)) for k, v in sorted(seen.items()))
            found["variants"].append((0, name, "spelled %s ways: %s" % (len(seen), detail)))
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="exit 1 on any finding")
    ap.add_argument("--corpus", default=os.path.join(ROOT, "text"))
    ap.add_argument("--patterns", action="store_true",
                    help="dump distinct W/B templates with counts")
    a = ap.parse_args(argv)
    merged = {}
    for name in ("script.tsv", "untranslated.tsv", "compliance.tsv"):
        for lineno, en, cols in rows(os.path.join(a.corpus, name)):
            merged[cols[0]] = (lineno, en, cols)  # later stage overrides the earlier
    en_rows = list(merged.values())
    found = scan(en_rows)
    if a.patterns:
        groups = {}
        for lineno, en, note in found["wb"]:
            tmpl = re.sub(r"\d+", "N", re.sub(r"\s+", " ", en))
            groups.setdefault(tmpl, [0, lineno])[0] += 1
        print("== wb patterns (%d distinct)" % len(groups))
        for tmpl, (n, lineno) in sorted(groups.items(), key=lambda kv: -kv[1][0]):
            print("  x%-4d line %-5d %s" % (n, lineno, tmpl))
    total = 0
    for key, items in found.items():
        if not items:
            continue
        total += len(items)
        print("== %s (%d)" % (key, len(items)))
        for lineno, en, note in items[:40]:
            print("  %s:%s  %s" % (lineno, en[:70], note))
        if len(items) > 40:
            print("  ... %d more" % (len(items) - 40))
    print("corpus %d strings, %d findings" % (len(en_rows), total))
    return 1 if a.check and total else 0


if __name__ == "__main__":
    sys.exit(main())