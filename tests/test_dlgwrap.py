"""Dialog-wrap regression gate (pass 186, U3).

The splitter hard-wraps at 28 cells with no word awareness, so any en line whose
hard cut lands inside a word ships a word split across two box lines (the user's
door crop: "Plea/se", "@BBUTTON@:" orphaned). Two shipped-corpus gates and two
mechanics tests:

* every corpus row must already be word-edge clean (bad_cuts == 0) - a future
  retranslation that introduces a mid-word cut fails here;
* no ASCII @TOKEN@ may survive in an en column - the engine carries no token
  parser (no table in the JP ROM; the door box proved @BBUTTON@ renders literal),
  so a token in en is a literal leak on screen.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "shared", "tools"))

import dlgwrap
import tokfix
from tsvread import read_rows

CORPUS = ("text/script.tsv", "text/untranslated.tsv", "text/compliance.tsv")


def _rows():
    for rel in CORPUS:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        for lineno, cols in read_rows(path, 5):
            yield rel, lineno, cols


def test_corpus_lines_wrap_at_word_edges():
    bad = []
    for rel, lineno, cols in _rows():
        if int(cols[0], 16) in dlgwrap.SKIP_OFFSETS:
            continue
        nseg = len(cols[3].split(dlgwrap.BREAK))
        cuts = dlgwrap.bad_cuts(cols[3])
        if cuts or nseg > dlgwrap.SLOTS:
            bad.append("%s:%d segs=%d cuts=%s %s" % (rel, lineno, nseg, cuts, cols[3][:60]))
    assert not bad, "mid-word hard cuts or slot overflow: %s" % bad


def test_corpus_has_no_literal_token_leaks():
    leaks = []
    for rel, lineno, cols in _rows():
        hits = tokfix.TOKEN_RE.findall(cols[3])
        if hits:
            leaks.append("%s:%d %s %s" % (rel, lineno, hits, cols[3][:60]))
    assert not leaks, "ASCII tokens render literal (no engine parser): %s" % leaks


def test_refit_moves_cut_to_word_edge():
    # 35 cells, hard cut at 28 lands inside "delta": refit must break after the space
    line = "alpha beta gamma epsilon delta zeta"
    text, fits = dlgwrap.refit(line)
    assert fits
    assert dlgwrap.bad_cuts(text) == []
    parts = text.split(dlgwrap.BREAK)
    assert len(parts) == 2
    assert parts[0].endswith(" ")


def test_refit_reports_unfit_when_slot_overflow():
    # a 540-cell line needs twenty slots; the box has three
    line = " ".join(["word"] * 90)
    _text, fits = dlgwrap.refit(line)
    assert not fits


def test_refit_reports_unfit_when_word_exceeds_slot():
    # one unbreakable 30-cell word cannot be moved off the cut
    _text, fits = dlgwrap.refit("x" * 30)
    assert not fits