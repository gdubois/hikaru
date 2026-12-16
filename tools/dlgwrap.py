#!/usr/bin/env python3
"""Simulate the dialog splitter's hard wrap and move forced breaks to word edges.

The splitter (0x08027000-0x080271d6, pass-177 pins) copies source cells into 28-cell
slots (`cmp r0, #0x1b; ble`) and wraps at slot+28 with no word awareness; three slots
per box (`cmp r3, #2`). An English line whose 28-cell window ends inside a word
renders a mid-word line feed ("I'l|l introduce", the hyphenation.ss0 report). The
string-side dodge: place the forced-break control (U+2193, the marker the Japanese
rows carry) at the last space before each hard cut so every line ends on a word edge.
The engine treats the marker as a break and counts it as zero cells.

Cell accounting (what the splitter counts):
  - ASCII / half-width chars: 1 cell; full-width (cp932 2-byte) chars: 2 cells
  - speaker markers (U+2160-2162) and color tokens (@RED@/@ENDCOLOR@): 0 cells
  - U+2193: 0 cells, ends the line
  - button tokens (@BBUTTON@ etc): counted literally - the splitter does not consume
    them (pass-177 EWRAM slots keep the raw '@'); charging ASCII width is the bound

Modes:
  report (default)  one row per offending cell: line, addr, bad cuts, fit
  --apply           rewrite each TSV en column in place (max_len recomputed as
                    len(cp932(en))), then re-simulate; exit non-zero while dirty

Exit 0 only when the corpus is clean. tests/test_dlgwrap.py runs the simulation over
the shipped TSVs, so a regression in any corpus row fails check.py.
"""
from __future__ import annotations

import argparse
import os
import re
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))
from tsvread import read_rows  # noqa: E402

CAPACITY = 28          # cells per slot: cmp #0x1b, pass-177 pin
SLOTS = 3              # line counter capped at 2, pass-177 pin
BREAK = "↓"
# Menu-UI rows (0x68d5c/0x68d80): no routed screen shows them and the menu
# writer's ↓ semantics are unproven - keep them single-line plain text.
SKIP_OFFSETS = {0x68D5C, 0x68D80}

SPEAKER_CHARS = set("ⅠⅡⅢ")
COLOR_TOKENS = ("@RED@", "@ENDCOLOR@")


def cell_map(text):
    """[(byte_index, char, width)] of the cells the splitter counts."""
    out = []
    i = 0
    n = len(text)
    while i < n:
        tok = next((t for t in COLOR_TOKENS if text.startswith(t, i)), None)
        if tok:
            i += len(tok)
            continue
        ch = text[i]
        if ch == BREAK or ch in SPEAKER_CHARS:
            i += 1
            continue
        out.append((i, ch, 2 if ord(ch) > 0xFF else 1))
        i += 1
    return out


def hard_cuts(cmap):
    """Cell indices where the 28-cell hard wrap falls (start index of the next line)."""
    cuts = []
    acc = 0
    for ci, (_bi, _ch, w) in enumerate(cmap):
        if acc + w > CAPACITY:
            cuts.append(ci)
            acc = 0
        acc += w
    return cuts


def cut_is_word_edge(cmap, ci):
    """True when the cut at cell index ci lands on a space on either side."""
    if ci <= 0 or ci >= len(cmap):
        return True
    return cmap[ci - 1][1] == " " or cmap[ci][1] == " "


def bad_cuts(text):
    """Cut indices (per ↓-segment) where the hard wrap splits a word."""
    bad = []
    for seg in text.split(BREAK):
        cmap = cell_map(seg)
        bad += [ci for ci in hard_cuts(cmap) if not cut_is_word_edge(cmap, ci)]
    return bad


def _fix_part(part):
    """(part, ok): one break-free line; breaks inserted at word edges, recursive."""
    cmap = cell_map(part)
    bad = [ci for ci in hard_cuts(cmap) if not cut_is_word_edge(cmap, ci)]
    if not bad:
        return part, True
    ci = bad[0]
    sp = max((s for s in range(ci) if cmap[s][1] == " "), default=None)
    if sp is None:
        return part, False # word longer than the slot: unbreakable
    at = cmap[sp][0] + 1 # after the space byte
    head, ok_head = _fix_part(part[:at])
    tail, ok_tail = _fix_part(part[at:])
    if not (ok_head and ok_tail):
        return part, False
    return head + BREAK + tail, True


def refit_line(line):
    """(line, fits): each forced-break segment refit independently, wrap resets."""
    out = []
    for part in line.split(BREAK):
        new_part, ok = _fix_part(part)
        if not ok:
            return line, False
        out.append(new_part)
    return BREAK.join(out), True


def refit(text):
    """(new_text, fits): per-↓-segment refit; fits=False when lines exceed SLOTS."""
    out = []
    for seg in text.split(BREAK):
        new_seg, fits = refit_line(seg)
        if not fits:
            return text, False
        out.append(new_seg)
    joined = BREAK.join(out)
    return joined, len(joined.split(BREAK)) <= SLOTS


def row_state(en):
    """(bad_cut_count, fits) for one en string."""
    return len(bad_cuts(en)), len(en.split(BREAK)) <= SLOTS


def apply_tsv(path):
    """Rewrite dirty rows in place; returns (rows_fixed, still_bad)."""
    raw = open(path, encoding="utf-8").read()
    lines = raw.split("\n")
    fixed = 0
    bad = 0
    for lineno, f in read_rows(path, 5):
        off, _max, _jp, en, _ptr = f
        if int(off, 16) in SKIP_OFFSETS:
            continue
        if not bad_cuts(en) and len(en.split(BREAK)) <= SLOTS:
            continue
        new_en, fits = refit(en)
        if new_en != en:
            f[3] = new_en
            f[1] = str(len(new_en.encode("cp932", "replace")))
            lines[lineno - 1] = "\t".join(f)
            fixed += 1
        if not fits or bad_cuts(new_en):
            bad += 1
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    return fixed, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tsvs", nargs="*")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    root = os.path.dirname(TOOLS)
    paths = a.tsvs or [os.path.join(root, "text", n)
                       for n in ("script.tsv", "untranslated.tsv", "compliance.tsv")]
    total_bad = 0
    for path in paths:
        if not os.path.exists(path):
            continue
        if a.apply:
            fixed, bad = apply_tsv(path)
            print("%s: %d rows refit, %d still offending" % (os.path.basename(path), fixed, bad))
            total_bad += bad
            continue
        rows = read_rows(path, 5)
        dirty = []
        for lineno, f in rows:
            off, _max, _jp, en, _ptr = f
            if int(off, 16) in SKIP_OFFSETS:
                continue
            nbad, fits = row_state(en)
            if nbad or not fits:
                dirty.append((lineno, off, nbad, fits, en))
        total_bad += sum(n for _l, _o, n, _f, _e in dirty)
        print("%s: %d offending rows" % (os.path.basename(path), len(dirty)))
        for lineno, off, nbad, fits, en in dirty[:40]:
            print("  line %d %s bad=%d fits=%s %s" % (lineno, off, nbad, fits, en[:70]))
    print("total offending cells: %d" % total_bad)
    return 1 if total_bad else 0


if __name__ == "__main__":
    raise SystemExit(main())