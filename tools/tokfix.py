#!/usr/bin/env python3
"""Rewrite ASCII @TOKEN@ leaks in corpus en columns into engine-renderable text.

The engine carries no ASCII token parser: no table anywhere in the JP ROM, and the
door box (0x282550) proved @BBUTTON@ renders as literal ink. Two classes:

* color spans - engine-native: the JP text itself wraps colored terms in the
  87 55/87 56 .. 87 54 byte pairs, which cp932 round-trips as Ⅱ U+2161 / Ⅲ U+2162
  open and Ⅰ U+2160 close (pass 114). So @RED@x@ENDCOLOR@ becomes ⅡxⅠ and
  @YELLOW@x@ENDCOLOR@ becomes ⅢxⅠ: same ink, zero cells, no leak.
* button tokens - no engine glyph exists in dialog text, so each affected row is
  rewritten by hand (BUTTON_REWRITES below, keyed by record offset) to plain words
  a text-only printer can draw.

--report lists every remaining ASCII token; --apply rewrites the TSVs in place
(en column only; the wrap pass owns the break layout afterwards).
"""
import os
import re
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))

from tsvread import read_rows  # noqa: E402

ROOT = os.path.dirname(TOOLS)
CORPUS = ("text/script.tsv", "text/untranslated.tsv", "text/compliance.tsv")

TOKEN_RE = re.compile(r"@([A-Z]+)@")
COLOR_MAP = {"@RED@": "Ⅱ", "@ENDCOLOR@": "Ⅰ", "@YELLOW@": "Ⅲ"}

# Button-token rows: record offset -> replacement en (hand-authored, meaning kept).
BUTTON_REWRITES = {
    0x68D5C: "Select Problem with the D-pad / Confirm with A",
    0x68D80: "Review Mode - A: Play, B: Undo, Start: End",
    0x282550: "The game is ending. ↓Please turn off the power. ↓Press B: Return to title",
    0x2CCDC5: "Who are you playing today? ↓Select with D-pad left/right, and confirm with A.",
    0x2CCE71: "I wonder who to play next? ↓Select with D-pad left/right, and confirm with A.",
    0x2FAC3C: "Sai \"Both functions can be cancelled partway through by pressing B.",
    0x2FB064: "When you press Select a menu appears, so first let's look over the explanations.",
    0x2FA91C: "Hikaru \"Then it's Ⅲ①Ⅰ's turn. Move the cursor with the D-pad and play with A.",
}


def detoken(en):
    for tok, ch in COLOR_MAP.items():
        en = en.replace(tok, ch)
    return en


def fix_row(cols):
    off = int(cols[0], 16)
    if off in BUTTON_REWRITES:
        en = BUTTON_REWRITES[off]
    else:
        en = detoken(cols[3])
    return en != cols[3], en


def rewrite_en(path, byline):
    """Replace the en field of the given 1-based data lines; bytes elsewhere kept."""
    lines = open(path, encoding="utf-8").read().split("\n")
    for i, line in enumerate(lines, 1):
        if i in byline and not line.startswith("#") and line.strip():
            cols = line.split("\t")
            cols[3] = byline[i]
            lines[i - 1] = "\t".join(cols)
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines))


def main(argv):
    apply = "--apply" in argv
    total = 0
    for rel in CORPUS:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        rows = read_rows(path, 5)
        changed = []
        for lineno, cols in rows:
            hit, en = fix_row(cols)
            if not hit:
                continue
            total += 1
            changed.append((lineno, cols, en))
            print("%s:%d %s\n  was %s\n  now %s" % (rel, lineno, cols[0], cols[3], en))
        if apply and changed:
            rewrite_en(path, {ln: en for ln, _cols, en in changed})
    print("%d rows %s" % (total, "rewritten" if apply else "carry ASCII tokens"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))