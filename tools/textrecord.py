"""One record grammar for the repo's 5-column text TSVs.

text/script.tsv, text/untranslated.tsv, text/compliance.tsv (and the batch TSVs
derived from them) all carry rows of the shape

    offset<TAB>max_len<TAB>jp<TAB>en<TAB>ptrs

Five text tools each re-split that row with their own skip/split/width loop,
their own reading of the pointer column and their own handling of the control
tokens the strings carry (text2, audit, textreview, retrans_gap, compliance).
This module is the single grammar they adapt to: the column contract, the
pointer math (in-place fit vs repoint - the semantics text2.insert() applies to
a ROM and audit's chain simulation mirrors), and the control tokens - the ↓
line break, the Ⅰ/Ⅱ/Ⅲ speaker/colour characters and the literal @TOKEN@
placeholders that must never ship.

Row reading rides on the shared package's tsvread; this module adds the record
layer. Game-agnostic: pure text columns and ROM address arithmetic, no game
tables.
"""
import re

import numpy as np

import _boot  # noqa: F401
from tsvread import read_rows as _tsv_read_rows  # noqa: E402

COLS = 5
FREE = 0x7FC748  # floor: 0x7FC730 + 24 = last used record (岸本薫); ROM end is NUL from here
RELOC_FLOOR = 0x7FC78C  # first re-keyed record (pass 103). A row at or above this lives in
                        # the free zone; a fresh build's pointers still reference the
                        # pre-rekey slot, so an in-place write must repair them.


# --- rows ---------------------------------------------------------------------


def read_rows(path, ncols=COLS, drop_header=None):
    """[(lineno, fields)] data rows of a text TSV (comment and blank lines are
    skipped by tsvread). ncols=None accepts any width (batch TSVs are narrower
    than the 5-column grammar). drop_header skips rows whose first field equals
    the sentinel - textreview's "en_offset" header line."""
    rows = _tsv_read_rows(path, ncols=ncols)
    if drop_header is not None:
        rows = [(ln, f) for ln, f in rows if f[0] != drop_header]
    return rows


def read_records(path, ncols=COLS, drop_header=None):
    """Data rows as field lists only - the shape text2.read_tsv has returned."""
    return [fields for _ln, fields in read_rows(path, ncols=ncols, drop_header=drop_header)]


def parse_row(fields):
    """A 5-column row's fields -> (off, max_len, jp, en, ptrs): off and max_len
    as int, ptrs as a list of int pointer cells. ValueError on malformed cells."""
    off_s, max_s, jp, en, ptrs_s = fields
    return int(off_s, 16), int(max_s), jp, en, parse_ptrs(ptrs_s)


def format_row(off, max_len, jp, en, ptrs):
    """Serialise a record back to its TSV line (no newline) - exactly the shape
    text2.extract() writes: unpadded lowercase hex offset and pointers, decimal
    max_len, space-separated pointer list, empty en left as an empty column."""
    return "\t".join([hex(off), str(max_len), jp, en, " ".join(hex(p) for p in ptrs)])


# --- pointer math ---------------------------------------------------------------


def parse_ptrs(ptrs_s):
    """The ptrs column: space-separated 0x addresses -> [int]."""
    return [int(x, 16) for x in ptrs_s.split()]


def free_at(rom):
    """Where the next overflow string goes: one byte past the start of the
    trailing NUL run, so a string already sitting there keeps its terminator,
    and never below FREE. Build runs two insert stages against the same ROM,
    so the second chains past whatever the first stage put there - a fixed
    FREE would have the second write over the first."""
    a = np.frombuffer(rom, dtype=np.uint8)
    nz = np.flatnonzero(a)
    return max(int(nz[-1]) + 2, FREE) if nz.size else FREE


def en_bytes(en):
    """The en column's ROM bytes: cp932, never strict shift_jis (its 0x8740/41
    control pair and the Ⅰ/Ⅱ/Ⅲ speaker characters break it)."""
    return en.encode("cp932")


def fits_in_place(en, max_len):
    """True when en plus its NUL terminator fits the record's max_len span -
    the in-place-vs-repoint decision text2.insert() makes per row."""
    return len(en_bytes(en)) + 1 <= max_len


def reloc_spans(rows):
    """Sorted (off, off+max_len) spans of the re-keyed rows (off >=
    RELOC_FLOOR). rows: (off, max_len) int pairs - one stage's own rows or a
    sibling stage's: the free-area chain must skip re-keyed spans of every
    stage."""
    return sorted((off, off + max_len) for off, max_len in rows if off >= RELOC_FLOOR)


def already_placed(rom, ptrs, data, limit):
    """Idempotence: every pointer already lands exactly on data + its NUL, so
    an earlier build repointed this row and re-inserting is a no-op."""
    span = len(data) + 1
    for p in ptrs:
        c = int.from_bytes(rom[p:p + 4], "little") - 0x08000000
        if not (0 <= c < limit) or rom[c:c + span] != data + b"\0":
            return False
    return True


def first_dangling(rom, ptrs, limit):
    """The first pointer that does not reference a string inside the cart, or
    None. Pointers carry a row's full history (the original slot, a
    relocation copy, a region-gap copy, an earlier pool copy); a pointer
    outside the ROM is the TSV's ptrs column being wrong."""
    for p in ptrs:
        c = int.from_bytes(rom[p:p + 4], "little") - 0x08000000
        if not (0 <= c < limit):
            return p
    return None


def next_free(free, span, reserved):
    """Chain placement: the first address at or past `free` where a
    `span`-byte string collides with none of the reserved re-keyed spans."""
    moved = True
    while moved:
        moved = False
        for a, b in reserved:
            if free < b and a < free + span:
                free, moved = b, True
    return free


# --- control tokens --------------------------------------------------------------

BREAK = "↓"          # engine line-break token: ships inside the en column, never stripped
SPEAKER_OPEN = "Ⅰ"   # U+2160, cp932 87 54: closes a speaker/colour run
SPEAKER_YELLOW = "Ⅱ"  # U+2161, cp932 87 55: opens a yellow run
SPEAKER_RED = "Ⅲ"     # U+2162, cp932 87 56: opens a red run

TOKEN_RE = re.compile(r"@(NAME|NEWLINE|DPAD|ABUTTON|BBUTTON|LBUTTON|RBUTTON|"
                      r"SELECTBUTTON|STARTBUTTON|STARTICON|RED|YELLOW|ENDCOLOR)@")

# Shift-JIS places the button-icon glyphs (docs/re/text.md: 0x8442 = @DPAD@ and
# neighbours) in the Cyrillic zone, so a naive decode shows them as В/Г/Д.
GLYPH_TOKENS = {"В": "[ctrl:8442]", "Г": "[ctrl:8443]", "Д": "[ctrl:844d]"}

# Engine-native @TOKEN@ names: the printer consumes them. Everything else in
# the vocabulary is this repo's own placeholder - "@NAME@" was our
# placeholder, never an engine token (pass 176): the printer ships it
# verbatim, so a literal one inside a shipped string is a user-visible leak.
ENGINE_TOKENS = frozenset({"NEWLINE", "DPAD", "ABUTTON", "BBUTTON", "LBUTTON",
                           "RBUTTON", "SELECTBUTTON", "STARTBUTTON", "STARTICON",
                           "RED", "YELLOW", "ENDCOLOR"})


def strip_tokens(s):
    """Render glyph tokens and collapse @TOKEN@ markup to its bare name.
    Tokens are visible glyphs (the name, a button icon), not whitespace:
    substituting a space invented double spaces around @NAME@ in dialog
    rows."""
    for code, token in GLYPH_TOKENS.items():
        s = s.replace(code, token)
    return TOKEN_RE.sub(lambda m: m.group(1), s)


def collapse_breaks(s):
    """The ↓ line break (with its surrounding whitespace) as a single space -
    the normalisation the name-order check runs on."""
    return re.sub(r"\s*↓\s*", " ", s)


def token_names(s):
    """Every @TOKEN@ placeholder name in s, in order."""
    return TOKEN_RE.findall(s)


def token_leaks(s):
    """Literal @TOKEN@ names in s that are not engine tokens - the repo's own
    placeholders ship verbatim through the printer (pass 176), so a literal
    one is a leak."""
    return [n for n in TOKEN_RE.findall(s) if n not in ENGINE_TOKENS]
