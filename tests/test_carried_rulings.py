"""Carried rulings that shipped late: the pin is that the corpus rows stay put.

Pass 170's carried ruling retranslated the にぎる pair post-merge ("I'll take
it." / "Let me take it."); the fold never applied it and HEAD shipped "nigiri"
until the 2026-12-16 wave-2 fix. These rows pin the ruling against a repeat.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import text2  # noqa: E402

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "text", "script.tsv")

RULING_ROWS = {
    0x7FB17C: 'ⅢKishimotoⅠ "I\'ll take it.',
    0x7FB194: 'ⅢMeijinⅠ "Let me take it.',
}


def test_nigiri_pair_ships_the_pass_170_retranslation():
    en_by_off = {int(off, 16): en for off, _max, _jp, en, _ptrs in text2.read_tsv(SCRIPT)}
    for off, want in RULING_ROWS.items():
        assert en_by_off[off] == want
        assert "nigiri" not in en_by_off[off]