#!/usr/bin/env python3
"""textreview.py - mechanical cohesion/coherence/rule scan over the shipped corpus.

Reads text/script.tsv (the one-row-per-string corpus: en_offset, max_len, jp, en,
ptr locations) plus text/untranslated.tsv and text/compliance.tsv, and reports the
rule violations and terminology drift that a grep cannot see: W/B where the glossary
wants White/Black, one term spelled two ways in the same corpus, sentence-case and
punctuation families that disagree, stray tokens and double spaces. Judgment calls
("does this dialog read right") are not this tool's job; the report is the input to
that read, not a substitute for it.

--check gates only the BINDING families (wb, nameorder, person, stray, token,
variants) and only unwaived findings: reviewed-and-deliberate strings are waived in
text/waivers.tsv (family, lineno, reason); the sentence/punct/case families are
judgement calls and are reported, never gated.

    python3 -X utf8 tools/textreview.py            # report to stdout
    python3 -X utf8 tools/textreview.py --check    # exit 1 on any unwaived binding finding
"""
from __future__ import annotations

import argparse
import bisect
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

PERSON = re.compile(r"\b(?:this|that)\s+(?:person|guy|man|woman|fellow|individual)\b", re.I)

FAMILIES = {
    "komi": re.compile(r"\bkomi\b", re.I),
    "handicap": re.compile(r"\bhandicap\b", re.I),
    "beginner": re.compile(r"\bbeginner\b", re.I),
}

BINDING = {"wb", "nameorder", "person", "stray", "token", "variants"}


def load_waivers(path):
    """(family, lineno) -> reason; lineno 0 waives every finding of the family."""
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            fam, lineno, reason = line.split("\t", 2)
            out[(fam, int(lineno))] = reason
    return out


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
    # tokens are visible glyphs (the name, a button icon), not whitespace:
    # substituting a space invented double spaces around @NAME@ in dialog rows
    return TOKEN.sub(lambda m: m.group(1), s)


def scan(en_rows):
    """Return {check: [(lineno, string, note)]}."""
    found = {k: [] for k in ("wb", "nameorder", "person", "variants", "case", "sentence",
                             "punct", "stray", "token")}
    for lineno, en, cols in en_rows:
        plain = strip_tokens(en)
        if re.search(r"(?<![A-Za-z/])[BW](?![A-Za-z/])", plain) or re.search(r"[BW]\d", plain):
            found["wb"].append((lineno, en, "W/B token - glossary wants White/Black"))
        split = re.sub(r"\s*↓\s*", " ", plain)
        if NAMEORDER.search(split):
            found["nameorder"].append((lineno, en, "surname-first full name - rules want given name first"))
        if PERSON.search(plain):
            found["person"].append((lineno, en, "person demonstrative - rules 18/19 want you/name"))
        if "  " in plain or re.search(r" [,.;:!?]", plain):
            found["stray"].append((lineno, en, "double space or space before punctuation"))
        bad = TOKEN.findall(en)
        toks = set(TOKEN.findall(en)) - {"NAME", "NEWLINE", "RED", "YELLOW", "ENDCOLOR"}
        if toks and not set(toks) <= {"DPAD", "ABUTTON", "BBUTTON", "LBUTTON",
                                      "RBUTTON", "SELECTBUTTON", "STARTBUTTON", "STARTICON"}:
            found["token"].append((lineno, en, "mixed button/color tokens: %s" % sorted(toks)))
        if "NAME" in TOKEN.findall(en):
            # pass 176: "@NAME@" was our own placeholder, never an engine token -
            # the printer ships it verbatim, so a literal one is a user-visible leak.
            found["token"].append((lineno, en, "shipped @NAME@ placeholder - pass 176 engine token bytes"))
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

WB = re.compile(r"(?<![A-Za-z/])[BW](?![A-Za-z/])")


def blen(s):
    """ROM byte length of an EN string (cp932 pool; ASCII is the common case)."""
    try:
        return len(s.encode("cp932"))
    except UnicodeEncodeError:
        return len(s.encode("utf-8"))


def fit_report(en_rows, script_offs):
    """Can a W/B -> White/Black reword stay in its row's field, or must it relocate?

    disp slack = max_len - bytes: the engine's read cap, so a longer string is cut.
    gap slack = next script.tsv offset - bytes - 1: the overwrite margin, so a longer
    string corrupts the neighbour. A row fits in place only with that much slack for
    every +4-byte substitution it needs (W->White, B->Black). Rows from the other
    two tables have no pool neighbours here: gap unknown, disp alone decides.
    """
    offs = sorted(script_offs)
    fits = total = 0
    print("== fit: W/B -> White/Black in place (+4 bytes per token)")
    for lineno, en, cols in en_rows:
        n = len(WB.findall(strip_tokens(en)))
        if not n:
            continue
        total += 1
        off = int(cols[0], 16)
        bl = blen(en)
        disp = int(cols[1]) - bl
        i = bisect.bisect_right(offs, off)
        gap = offs[i] - off - bl - 1 if i < len(offs) else None
        ok = disp >= 4 * n and (gap is None or gap >= 4 * n)
        fits += ok
        print("  %-3s line %-5s off=0x%05x ml=%-3d bl=%-3d n=%d disp=%-4d gap=%-4s %s"
              % ("FIT" if ok else "NO ", lineno, off, int(cols[1]), bl, n, disp,
                 gap if gap is not None else "-", en[:48]))
    print("fit: %d of %d wb rows fit in place; the rest need a relocation proof"
          % (fits, total))
    return fits, total



def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true",
                    help="exit 1 on any unwaived binding-rule finding")
    ap.add_argument("--corpus", default=os.path.join(ROOT, "text"))
    ap.add_argument("--patterns", action="store_true",
                    help="dump distinct W/B templates with counts")
    ap.add_argument("--fit", action="store_true",
                    help="per wb row: can the White/Black reword fit in place?")
    a = ap.parse_args(argv)
    merged = {}
    script_offs = []
    for name in ("script.tsv", "untranslated.tsv", "compliance.tsv"):
        for lineno, en, cols in rows(os.path.join(a.corpus, name)):
            merged[cols[0]] = (lineno, en, cols)  # later stage overrides the earlier
            if name == "script.tsv":
                script_offs.append(int(cols[0], 16))
    en_rows = list(merged.values())
    found = scan(en_rows)
    waivers = load_waivers(os.path.join(a.corpus, "waivers.tsv"))
    waived = []
    for key, items in found.items():
        keep = []
        for item in items:
            reason = waivers.get((key, item[0])) or waivers.get((key, 0))
            if reason:
                waived.append((key, item[0], item[1], reason))
            else:
                keep.append(item)
        found[key] = keep
    if a.patterns:
        groups = {}
        for lineno, en, note in found["wb"]:
            tmpl = re.sub(r"\d+", "N", re.sub(r"\s+", " ", en))
            groups.setdefault(tmpl, [0, lineno])[0] += 1
        print("== wb patterns (%d distinct)" % len(groups))
        for tmpl, (n, lineno) in sorted(groups.items(), key=lambda kv: -kv[1][0]):
            print("  x%-4d line %-5d %s" % (n, lineno, tmpl))
    if a.fit:
        fit_report(en_rows, script_offs)
        return 0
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
    if waived:
        print("== waived (%d)" % len(waived))
        for key, lineno, en, reason in waived:
            print("  %s:%s  %s  [waived: %s]" % (key, lineno, en[:60], reason))
    binding = sum(len(v) for k, v in found.items() if k in BINDING)
    print("corpus %d strings, %d findings, %d waived, %d binding unwaived"
          % (len(en_rows), total, len(waived), binding))
    return 1 if a.check and binding else 0


if __name__ == "__main__":
    sys.exit(main())