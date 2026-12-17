"""Carried rulings that shipped late: the pin is that the corpus rows stay put.

Pass 170's P5 ruling retranslated the にぎる pair post-merge ("I'll take it." /
"Let me take it."); decision 52 (user ruling 2026-12-17) supersedes it: nigiri
is a recognised Go term and the family ships the nominalised form
("do the nigiri") on every verb row, the pair included.
"""
import os

import _boot # noqa: F401
import text2  # noqa: E402

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "text", "script.tsv")

RULING_ROWS = {
    0x7FB17C: 'ⅢKishimotoⅠ "I\'ll do the↓nigiri.',
    0x7FB194: 'ⅢMeijinⅠ "Let me do the↓nigiri.',
}

# every にぎる verb row in the family (open-bugs U5): the term ships on all of them
VERB_ROWS = (
    0x2CBE63, 0x2CBE7C, 0x2CBE93, 0x2CBEAA, 0x2CBEC1, 0x2CBED8,
    0x2CBF0C, 0x2CBF23, 0x2D9C37,
)


def test_nigiri_pair_ships_the_decision_52_term_form():
    en_by_off = {int(off, 16): en for off, _max, _jp, en, _ptrs in text2.read_tsv(SCRIPT)}
    for off, want in RULING_ROWS.items():
        assert en_by_off[off] == want
    for off in VERB_ROWS:
        assert "nigiri" in en_by_off[off], hex(off)
        assert "take it" not in en_by_off[off], hex(off)