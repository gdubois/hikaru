"""Bulk dialogue-compliance lint over text/script.tsv (pass 207 sweep).

Classes from tools/shared/TRANSLATION-RULES.md:
  7  honorifics (-san/-kun/-chan/-sama/-sensei) dropped
  8  typography: no full-width / unlisted non-ASCII punctuation in EN cells
  9  no ALL-CAPS dialogue bodies (caps only where the source shouts)
  19/20/21 person reference: no bare lead family names in dialogue, no
     "this person/that person/this guy" demonstratives
Pinned rows: the three given-name fixes of the sweep (0x314d34, 0x7ff5d2,
0x7ff626).
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, "text", "script.tsv")

# Glyphs the record grammar and speaker tags consume: roman-numeral speaker
# glyphs, the line-break arrow, the player-name token, plus the Cyrillic name
# letters shipped with v0.3. Anything else non-ASCII (full-width punctuation,
# kana, stray glyphs) is a leak.
ALLOWED_NONASCII = frozenset("ⅠⅡⅢ①↓") | frozenset("ЁГДЖЙК")

HONORIFIC = re.compile(
    r"(?i)\b(?:san|kun|chan|sama|sensei)\b|\b[A-Za-z]+-(?:san|kun|chan|sama|sensei)\b"
)
DEMONSTRATIVE_PERSON = re.compile(r"(?i)\b(?:this|that)\s+(?:person|guy)\b")
# Lead family names are legal only inside the Western-order full name
# (given name first), e.g. "Akira Touya", "Heihachi Shindou".
LEAD_FAMILY = {
    "Touya": ("Akira", "Kouyou"),
    "Shindou": ("Heihachi",),
    "Fujisaki": ("Akari",),
}
SPEAKER_TAG = re.compile(r"^(?:Ⅲ[^\sⅠ]*Ⅰ\s*)?[A-Za-z][A-Za-z .]*?(?=\")")

PINNED = {
    "0x314d34": 'ⅢAkariⅠ "Kimihiro taught↓me that the opening↓stones are important.',
    "0x7ff5d2": "ⅢAkariⅠ \"The one who solved↓the poster problem? I know,↓it's Yuuki in class 3.",
    "0x7ff626": "ⅢAkariⅠ \"Huh? Aren't you↓Akira?",
}
PINNED_ABSENT = ("Tsutsui taught", "it's Mitani in class", "Aren't you↓Touya")


def _rows():
    with open(TSV, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            yield n, line.split("\t")


def _dialogue_body(en):
    """EN cell minus speaker tag, wrapping quotes and line-break arrows."""
    body = SPEAKER_TAG.sub("", en)
    body = body.strip('"')
    return body.replace("↓", " ")


def test_no_honorifics_in_en_cells():
    hits = [n for n, f in _rows() if HONORIFIC.search(f[3])]
    assert not hits, f"honorifics in EN at rows {hits}"


def test_no_unlisted_nonascii_in_en_cells():
    hits = []
    for n, f in _rows():
        for c in f[3]:
            if ord(c) > 127 and c not in ALLOWED_NONASCII:
                hits.append((n, c))
    assert not hits, f"unlisted non-ASCII in EN at {hits}"


def test_no_demonstrative_person_reference():
    hits = [n for n, f in _rows() if DEMONSTRATIVE_PERSON.search(f[3])]
    assert not hits, f"'this/that person|guy' in EN at rows {hits}"


def test_no_allcaps_dialogue_bodies():
    hits = []
    for n, f in _rows():
        en = f[3]
        if '"' not in en:
            continue
        words = [w for w in _dialogue_body(en).split() if any(c.isalpha() for c in w)]
        if len(words) >= 2 and all(w.isupper() for w in words):
            hits.append(n)
    assert not hits, f"ALL-CAPS dialogue bodies at rows {hits}"


def test_no_bare_lead_family_name_in_dialogue():
    hits = []
    for n, f in _rows():
        en = f[3]
        if '"' not in en:
            continue
        for family, givens in LEAD_FAMILY.items():
            for m in re.finditer(rf"\b{family}\b", en):
                before = en[: m.start()]
                if not any(before.endswith(g + " ") for g in givens):
                    hits.append(n)
                    break
    assert not hits, f"bare lead family name in dialogue at rows {hits}"


def test_pinned_rule19_given_name_fixes():
    seen = {}
    for _n, f in _rows():
        seen[f[0]] = f[3]
    for off, en in PINNED.items():
        assert seen.get(off) == en, f"{off}: expected {en!r}, got {seen.get(off)!r}"
    column = [f[3] for _n, f in _rows()]
    for bad in PINNED_ABSENT:
        assert not any(bad in en for en in column), f"stale string {bad!r} still present"