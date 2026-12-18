"""Pins for the two U7/U8 en rows (open-bugs 2026-12-18): the door box row
0x282550 and the match-start intro row 0x3148ad must keep their forced-break
controls (the ↓ glyph in script.tsv, drawn by the writer as nothing) exactly
at word edges, and the intro row must keep the engine name token before the
line text.

Consumer-visible bugs this catches: a retranslation that moves a control
mid-word makes the writer draw the following run crushed or overlap the
previous word (the U7 door-L1 garble shape: 'gahe is ending.'), or joins the
cyan name and the white line text with no boundary (the U8 intro-L1 shape:
'iAkarright, I'll do my'). Reading the shipped TSV means a bad edit to
either row fails here, on CPU, before any emulator run.

Proven cell shape (pass-187 on-screen reads): the control sits after the
space that ended the word, i.e. '...word ↓word...'; the writer breaks AT
the control, trailing spaces are not drawn.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "text", "script.tsv")
BREAK = "↓"  # forced-break control as it appears in script.tsv en cells
NAME_TOKEN = "Ⅲ"  # cp932 87 56 lead glyph of the engine name token (pass 176)


def _rows():
    want = {"0x282550": None, "0x3148ad": None}
    for ln in open(SCRIPT, encoding="utf-8"):
        cols = ln.rstrip("\n").split("\t")
        if cols[0] in want and want[cols[0]] is None:
            want[cols[0]] = cols
    for k, v in want.items():
        assert v is not None, "row %s missing from script.tsv" % k
    return want


def test_door_row_breaks_sit_at_word_edges():
    en = _rows()["0x282550"][3]
    segs = en.split(BREAK)
    assert len(segs) == 3, "door box must draw three lines, got %r" % en
    assert segs[0].rstrip() == "The game is ending."
    assert segs[1].strip() == "Please turn off the power."
    assert segs[2].strip() == "Press B: Return to title"
    assert "  " not in en, "double space in door line %r" % en
    for i, ch in enumerate(en):
        if ch == BREAK:
            assert en[i - 1] == " ", "control not preceded by its word space"
            assert en[i - 2].isalpha() or en[i - 2] == ".", \
                "control not at a word edge: %r" % en
            assert en[i + 1].isupper(), "following run must start a word"


def test_intro_row_token_and_break_shape():
    en = _rows()["0x3148ad"][3]
    assert en.startswith(NAME_TOKEN), "engine name token lead missing: %r" % en
    segs = en.split(BREAK)
    assert len(segs) == 2, "intro must draw two lines, got %r" % en
    head, tail = segs
    # single space between the token block and the opening quote
    assert ' "' in head and '" ' not in head, "name/line boundary lost: %r" % head
    assert head.rstrip().endswith("my"), "break left the word edge: %r" % head
    assert tail.strip() == "best!", "break tail wrong: %r" % tail
    i = en.index(BREAK)
    assert en[i - 1] == " " and en[i - 2].isalpha(), \
        "control not at a word edge: %r" % en
    assert en[i + 1].islower(), "following run must start a word"