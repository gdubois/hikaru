"""textreview.py: the scan must fire on real rule breaks and stay quiet on the
look-alikes - a scanner that cries wolf over "A/B/C" gets ignored, and an ignored
scanner gates nothing."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import textreview as TR  # noqa: E402

HEADER = "en_offset\tmax_len\tjp\ten\tptr"


def rows_of(pairs):
    # rows_of index i lands on corpus lineno i+2 (line 1 is the header)
    return [(i + 2, en, [off, str(len(en) * 2), "", en, "0x0"])
            for i, (off, en) in enumerate(pairs)]


def test_wb_fires_on_stone_shorthand_not_on_options():
    rows = rows_of([("0x100", "B's turn. How to capture W?"),
                    ("0x110", "Choose from A/B/C"),
                    ("0x120", "White captures one black stone.")])
    found = TR.scan(rows)
    assert {n for n, _, _ in found["wb"]} == {2}


def test_caps_class_lowercase_dialog_and_term_drift():
    rows = rows_of([("0x100", "GAME OVER"),
                    ("0x110", "please give some komi."),
                    ("0x120", "I hate Komi rules here."),
                    ("0x130", "Komi is fine at the start of a line")])
    found = TR.scan(rows)
    assert any(n == 2 for n, _, _ in found["case"])       # GAME OVER caps class
    assert any(n == 3 for n, _, _ in found["sentence"])   # lowercase dialog
    assert not any(n == 5 for n, _, _ in found["sentence"])
    fams = [note for n, _, note in found["variants"]]
    assert any("komi" in f for f in fams)                 # komi vs Komi mid-sentence


def test_nameorder_fires_surname_first_only_and_glyphs_tokenize():
    rows = rows_of([("0x100", "I'm Shindou Hikaru."),
                    ("0x110", "you met Touya↓Akira?"),
                    ("0x120", "Hikaru Shindou waves."),
                    ("0x130", "В select Г confirm")])
    found = TR.scan(rows)
    assert any(n == 2 for n, _, _ in found["nameorder"])
    assert any(n == 3 for n, _, _ in found["nameorder"])   # split by the newline token
    assert not any(n == 4 for n, _, _ in found["nameorder"])
    assert TR.strip_tokens("В select Г").startswith("[ctrl:8442]")

def test_cli_check_exit_and_patterns(tmp_path):
    corpus = tmp_path / "text"
    corpus.mkdir()
    (corpus / "script.tsv").write_text(
        HEADER + "\n" + "0x100\t20\tB\u0081AB\tB's turn. How to capture W?\t0x1\n",
        encoding="utf-8")
    r = subprocess.run([sys.executable, "-X", "utf8",
                        os.path.join(ROOT, "tools", "textreview.py"),
                        "--corpus", str(corpus), "--check", "--patterns"],
                       capture_output=True, text=True)
    assert r.returncode == 1
    assert "wb patterns" in r.stdout and "x1" in r.stdout

def test_person_demonstrative_fires_on_this_person_not_on_plain_nouns():
    rows = rows_of([("0x100", "Hikaru! This person... can see me?!"),
                    ("0x110", "Is that person joining the club?"),
                    ("0x120", "the person at the door waves."),
                    ("0x130", "A man enters the room.")])
    found = TR.scan(rows)
    assert {n for n, _, _ in found["person"]} == {2, 3}

def test_check_ignores_report_only_families(tmp_path):
    # sentence/punct/case are judgement calls: reported, never gated
    corpus = tmp_path / "text"
    corpus.mkdir()
    (corpus / "script.tsv").write_text(
        HEADER + "\n0x100\t40\tx\tplease give some komi now, friend.\t0x1\n",
        encoding="utf-8")
    r = subprocess.run([sys.executable, "-X", "utf8",
                        os.path.join(ROOT, "tools", "textreview.py"),
                        "--corpus", str(corpus), "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 0


def test_token_markup_does_not_invent_stray_spaces():
    # @NAME@ and friends are visible glyphs: stripping them to a space made
    # "amazing, @NAME@!" read as "amazing,  !" and fire stray on clean dialog
    rows = rows_of([("0x100", "Hikaru \"You're amazing, @NAME@!"),
                    ("0x110", "Press @BBUTTON@: Return to title."),
                    ("0x120", "a  b real double space")])
    found = TR.scan(rows)
    assert {n for n, _, _ in found["stray"]} == {4}


def test_literal_name_placeholder_is_a_leak():
    rows = [(1, "Hey @NAME@, ready to play?", [])]
    found = TR.scan(rows)
    assert any("@NAME@" in note for _ln, _en, note in found["token"])


def test_waiver_clears_a_binding_finding(tmp_path):
    corpus = tmp_path / "text"
    corpus.mkdir()
    (corpus / "script.tsv").write_text(
        HEADER + "\n0x100\t20\tB\u0081AB\tB's turn. How to capture W?\t0x1\n",
        encoding="utf-8")
    (corpus / "waivers.tsv").write_text("wb\t2\tdiagram point label\n",
                                        encoding="utf-8")
    r = subprocess.run([sys.executable, "-X", "utf8",
                        os.path.join(ROOT, "tools", "textreview.py"),
                        "--corpus", str(corpus), "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 0
    assert "[waived:" in r.stdout


def test_shipped_corpus_passes_binding_check():
    """The gate runs the shipped corpus: unwaived binding findings fail it."""
    assert TR.main(["--check"]) == 0