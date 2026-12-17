"""The one record grammar under the five text tools: parse/serialize round-trips
every shipped corpus row byte-for-byte, the pointer math makes the in-place-vs-
repoint decision text2.insert() and audit's chain simulation share, and the token
scan keeps the ↓ break and the Ⅰ/Ⅱ/Ⅲ speaker characters while flagging literal
@TOKEN@ placeholders.

Each test catches a bug that would ship: a serializer that rewrites hex case or
pointer joining corrupts the stage TSVs on regeneration; a wrong fit decision
cuts an overflow string mid-record or chains onto a rekeyed one; a token scan
that eats ↓ or ⅠⅡⅢ ships broken dialog; one that misses @NAME@ ships the
pass-176 placeholder leak.
"""
import os
import struct

import _boot  # noqa: F401
import textrecord

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = tuple("text/" + n for n in
               ("script.tsv", "untranslated.tsv", "compliance.tsv"))


# --- parse/serialize round-trip over every shipped row ---------------------------


def test_corpus_rows_round_trip_byte_identical():
    for name in CORPUS:
        rows = textrecord.read_rows(os.path.join(ROOT, name))
        assert rows, "%s: reader returned no rows" % name
        for lineno, fields in rows:
            off, max_len, jp, en, ptrs = textrecord.parse_row(fields)
            assert textrecord.format_row(off, max_len, jp, en, ptrs) == "\t".join(fields), \
                "%s line %d does not round-trip" % (name, lineno)


def test_format_row_matches_the_extract_writer_shape():
    """extract()'s row: unpadded lowercase hex, decimal max_len, empty en left
    as an empty column, every pointer kept in order."""
    assert textrecord.format_row(0x67024, 12, "評価", "", [0x143190, 0x143188]) == \
        "0x67024\t12\t評価\t\t0x143190 0x143188"


# --- pointer math: in-place fit vs repoint ---------------------------------------


def test_fit_decision_measures_cp932_bytes_plus_terminator():
    assert textrecord.fits_in_place("abcd", 5)      # 4 bytes + NUL == max_len: fits
    assert not textrecord.fits_in_place("abcd", 4)  # one over: repoint
    assert textrecord.fits_in_place("", 1)          # bare terminator
    # Ⅱ is one 2-byte cp932 cell (87 55), not utf-8's 3 bytes - measuring it
    # wrong mis-sizes the record (the pass 114 trap)
    assert textrecord.fits_in_place("Ⅱ", 3)
    assert not textrecord.fits_in_place("Ⅱ", 2)
    assert textrecord.en_bytes("Ⅱ") == b"\x87\x55"


def test_reloc_spans_cover_only_rekeyed_rows_and_sort():
    spans = textrecord.reloc_spans([(0x7FC790, 8), (0x1000, 4), (0x7FC78C, 16)])
    assert spans == [(0x7FC78C, 0x7FC79C), (0x7FC790, 0x7FC798)]


def test_chain_skips_reserved_spans_and_stops_at_their_edge():
    reserved = [(0x7FC78C, 0x7FC79C)]
    # a placement landing inside a rekeyed span is pushed to the span's end
    assert textrecord.next_free(0x7FC790, 4, reserved) == 0x7FC79C
    # starting exactly at the edge does not move
    assert textrecord.next_free(0x7FC79C, 4, reserved) == 0x7FC79C
    # nothing reserved: the frontier stays
    assert textrecord.next_free(0x800000, 4, []) == 0x800000


def test_idempotence_needs_every_pointer_on_the_string_and_dangling_is_reported():
    rom = bytearray(0x100)
    rom[0x20:0x26] = b"hello\0"
    struct.pack_into("<I", rom, 0x10, 0x08000020)
    struct.pack_into("<I", rom, 0x14, 0x08000020)
    assert textrecord.already_placed(rom, [0x10, 0x14], b"hello", 0x100)
    # a second pointer elsewhere, or a different string, is not idempotent
    assert not textrecord.already_placed(rom, [0x10, 0x18], b"hello", 0x100)
    assert not textrecord.already_placed(rom, [0x10], b"hellp", 0x100)
    assert textrecord.first_dangling(rom, [0x10, 0x14], 0x100) is None
    assert textrecord.first_dangling(rom, [0x10, 0x18], 0x100) == 0x18  # NUL cell
    struct.pack_into("<I", rom, 0x10, 0x09000020)  # outside the cart
    assert textrecord.first_dangling(rom, [0x10], 0x100) == 0x10


# --- control tokens ---------------------------------------------------------------


def test_break_token_survives_the_scan_and_collapse_normalizes_only_around_it():
    s = "I'm↓Shindou Hikaru. Nice to meet↓you!"
    assert textrecord.strip_tokens(s) == s  # the scan must not eat the break
    assert textrecord.collapse_breaks(s) == "I'm Shindou Hikaru. Nice to meet you!"
    assert textrecord.collapse_breaks("a ↓ b") == "a b"  # surrounding space folds too


def test_speaker_chars_survive_strip_and_measure_as_two_byte_cells():
    s = "ⅡHikaruⅠ's turn"
    assert textrecord.strip_tokens(s) == s  # Ⅰ/Ⅱ/Ⅲ are content, not markup
    assert textrecord.en_bytes("Ⅰ") == b"\x87\x54"
    assert textrecord.en_bytes("Ⅱ") == b"\x87\x55"
    assert textrecord.en_bytes("Ⅲ") == b"\x87\x56"


def test_literal_repo_token_is_a_leak_but_engine_tokens_are_not():
    assert textrecord.token_leaks("Hey @NAME@, ready?") == ["NAME"]
    assert textrecord.token_leaks("Press @BBUTTON@: @RED@Go@ENDCOLOR@") == []
    assert textrecord.token_names("A @NAME@ B @DPAD@ C") == ["NAME", "DPAD"]
    # tokens render as visible glyphs, never as whitespace (the stray-space trap)
    assert textrecord.strip_tokens("amazing, @NAME@!") == "amazing, NAME!"
    assert textrecord.strip_tokens("В") == "[ctrl:8442]"