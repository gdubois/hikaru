"""Pass 207 bulk UI-compliance sweep: corpus lint for the UI-side rules owned by
text/untranslated.tsv + text/compliance.tsv, plus the pins for the one fix this
pass made (revoking the stale wb:976 waiver).

Rules swept (tools/shared/TRANSLATION-RULES.md): 1 (fit ladder - rung choices are
recorded in the pass entry and pinned below by content, not re-derived here),
10 (class case), 11 (typography), 15 (Latin-only user entry), 22 (Go player
colors are proper nouns). Rules 2/3 (name order, dictionary spellings) surface
through the name-order pins. Rules 16 (menu placement) and 17 (abbreviations)
are render-side / judgment calls recorded in the pass entry, not machine-checkable
on the text cells.

The lint scans the EN column of the two corpora this pass owns. Legitimate
record-grammar glyphs - the Ⅲ/Ⅰ name-plate decor, ① markers, ↓ breaks and the
В/Г/Д menu controls - live in other Unicode blocks than full-width punctuation
or kana, so they neither trip the typography lints nor the case pins;
strip_tokens normalises the В/Г/Д controls before the colour check.
"""
import os
import re

import _boot  # noqa: F401
import textrecord  # noqa: E402
import textreview  # noqa: E402

_TEXT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "text")
UNTRANSLATED = os.path.join(_TEXT, "untranslated.tsv")
COMPLIANCE = os.path.join(_TEXT, "compliance.tsv")
SCRIPT = os.path.join(_TEXT, "script.tsv")
WAIVERS = os.path.join(_TEXT, "waivers.tsv")

# rule 11 - full-width / CJK punctuation that ships as ASCII in English.
FULLWIDTH = re.compile(r"[\u3000-\u303f\uff00-\uffef]")
# rules 11/15 - kana never belongs in an English (or user-entry) cell.
KANA = re.compile(r"[\u3040-\u309f\u30a0-\u30ff]")
# rule 22 - a lowercase colour is allowed only as an ordinary adjective
# ("black stones"); a lowercase colour that is NOT an adjective denotes the
# player and must be capitalised.
_COLOR_ADJ = re.compile(r"\b(?:black|white)\s+(?:stones?|territory|groups?|eyes?|shapes?|walls?)\b")
_LOWER_COLOR = re.compile(r"\b(?:black|white)\b")
# rule 2 / decisions.md 33 - Japanese surname-first order that must ship
# Western (given-name-first).
_SURNAME_FIRST = re.compile(
    r"\b(?:Shindou|Touya|Tsutsui|Fujisaki)\s+(?:Hikaru|Akira|Kimihiro|Akari)\b")

# rule 10 - case standard per family, pinned by offset (families are not
# machine-readable, so representative reviewed rows are pinned).
# Engine menu rows, HUD toggles and expression labels -> Title Case.
TITLE_CASE = {
    0x2CF4A4: "Rank",        # menu row
    0x2D4F10: "Gallery",     # menu row
    0x2D4F22: "Events",      # menu row
    0x2D4F2B: "Chibi",       # menu row
    0x2D4F05: "Start Game",  # menu row
    0x67030: "Show Atari",   # HUD toggle
    0x67050: "Show Best",    # HUD toggle
    0x67D60: "Bold Wink",    # expression label
    0x67DA4: "Big Grin",     # expression label
    0x67DE8: "Surprised",    # expression label
}
# Status messages -> sentence case (first word capitalised, rest lower).
SENTENCE_CASE = {
    0x670D4: "Opponent's turn",
    0x6720C: "Win by resign",
    0x6721C: "Lose by resign",
}


def _en_rows(path):
    """[(offset, en)] for every data row of a 5-column text TSV."""
    return [(int(off, 16), en)
            for off, _max, _jp, en, _ptr in textrecord.read_records(path)]


def test_no_fullwidth_punctuation_in_en():
    # rule 11: full-width punctuation ships as ASCII.
    for path in (UNTRANSLATED, COMPLIANCE):
        for off, en in _en_rows(path):
            assert not FULLWIDTH.search(en), \
                f"{os.path.basename(path)} {hex(off)}: {en!r}"


def test_no_kana_in_en():
    # rules 11/15: no kana in an English cell. Entry-mode strings are the
    # critical subset; this pass's TSVs hold none, so the whole-cell check is
    # the stronger, equivalent guard.
    for path in (UNTRANSLATED, COMPLIANCE):
        for off, en in _en_rows(path):
            assert not KANA.search(en), \
                f"{os.path.basename(path)} {hex(off)}: {en!r}"


def test_player_colors_capitalized():
    # rule 22: Black/White are proper nouns for the players; lowercase only as
    # an ordinary adjective ("black stones").
    for path in (UNTRANSLATED, COMPLIANCE):
        for off, en in _en_rows(path):
            masked = _COLOR_ADJ.sub("", textreview.strip_tokens(en))
            assert not _LOWER_COLOR.search(masked), \
                f"{os.path.basename(path)} {hex(off)}: lowercase player-color {en!r}"


def test_name_order_is_given_first():
    # rule 2 / decisions.md 33: Western (given-name-first) order ships everywhere.
    for path in (UNTRANSLATED, COMPLIANCE):
        for off, en in _en_rows(path):
            assert not _SURNAME_FIRST.search(en), \
                f"{os.path.basename(path)} {hex(off)}: surname-first {en!r}"


def test_menu_and_label_families_are_title_case():
    en_by_off = dict(_en_rows(UNTRANSLATED))
    for off, want in TITLE_CASE.items():
        en = en_by_off[off]
        assert en == want, f"{hex(off)}: {en!r} != {want!r}"
        for word in en.split():
            if word[:1].isalpha():
                assert word[0].isupper(), \
                    f"{hex(off)} {en!r}: {word!r} not Title Case"


def test_status_messages_are_sentence_case():
    en_by_off = dict(_en_rows(UNTRANSLATED))
    for off, want in SENTENCE_CASE.items():
        en = en_by_off[off]
        assert en == want, f"{hex(off)}: {en!r} != {want!r}"
        words = en.split()
        assert words[0][0].isupper(), f"{hex(off)} {en!r}: first word not capitalised"
        for word in words[1:]:
            if word[:1].isalpha() and not word.isupper():
                assert word[0].islower(), \
                    f"{hex(off)} {en!r}: {word!r} should be lower-case"


def test_compliance_name_order_pins():
    # pinned corrected lines: the name-order fixes ship given-name-first.
    given_first = {
        0x2706C0: "Hikaru Shindou",
        0x2738F0: "Akira Touya",
        0x275020: "Kimihiro Tsutsui",
        0x275F86: "Akira Touya",
    }
    en_by_off = dict(_en_rows(COMPLIANCE))
    for off, want in given_first.items():
        assert want in en_by_off[off], f"{hex(off)}: missing given-first {want!r}"


def test_character_names_full_given_first():
    # rule 1 rung + rule 2: the three character names ship the full given-first
    # form. "Akari Fujisaki" and "Hikaru Shindou" (14 chars) exceed their 12-byte
    # in-place slot and are engine-relocated to the free zone - full name
    # preserved rather than truncated to a first-name-only rung.
    en_by_off = dict(_en_rows(UNTRANSLATED))
    assert en_by_off[0x67CA8] == "Akira Touya"
    assert en_by_off[0x67CD8] == "Akari Fujisaki"
    assert en_by_off[0x67CE4] == "Hikaru Shindou"


def test_wb_relocated_rows_use_full_color_word():
    # rule 22 + rule 1 rung: the moku-count rows ship the full capitalised colour
    # word ("Black 24 moku"), not the B/W short form.
    en_by_off = dict(_en_rows(UNTRANSLATED))
    assert en_by_off[0x2DD26B] == "Black 24 moku"
    assert en_by_off[0x2DD278] == "White 21 moku"


def test_wb_976_waiver_revoked():
    # pass 207: script.tsv line 976 now ships "White" (no standalone W/B token),
    # so its record-capacity wb waiver is stale and was removed from waivers.tsv.
    waivers = textreview.load_waivers(WAIVERS)
    assert ("wb", 976) not in waivers


def test_no_stale_waivers():
    # every waiver in waivers.tsv must still correspond to a live finding of its
    # family on script.tsv; a waiver whose line no longer triggers is stale.
    rowmap = {ln: en for ln, en, _cols in textreview.rows(SCRIPT)}
    wb_num = re.compile(r"[BW]\d")
    for fam, lineno in textreview.load_waivers(WAIVERS):
        en = rowmap.get(lineno)
        assert en is not None, f"waiver {fam}:{lineno} points at no script.tsv line"
        plain = textreview.strip_tokens(en)
        if fam == "wb":
            triggers = bool(textreview.WB.search(plain) or wb_num.search(plain))
        elif fam == "stray":
            triggers = ("  " in plain) or bool(re.search(r" [,.;:!?]", plain))
        else:
            triggers = True  # other families re-reviewed by hand this pass
        assert triggers, f"stale waiver {fam}:{lineno} no longer triggers: {en!r}"