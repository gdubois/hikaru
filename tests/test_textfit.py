"""textreview --fit: a W/B reword (+4 bytes per token) fits in place only inside the
row's max_len field and inside the gap to the next script.tsv string."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import textreview


def test_fit_uses_field_and_gap(tmp_path, capsys):
    corpus = tmp_path / "corpus"
    corpus.mkdir()
    # off ml jp en ptr: row 1 has room, row 2 is tight, row 3 is the pool's last row
    (corpus / "script.tsv").write_text(
        "en_offset\tmax_len\tjp\ten\tptr\n"
        "0x100\t20\t\u3042\tW wins\t0x200\n"
        "0x110\t8\t\u3042\tB moves\t0x208\n"
        "0x130\t12\t\u3042\tW\t0x210\n", encoding="utf-8")
    rc = textreview.main(["--fit", "--corpus", str(corpus)])
    out = capsys.readouterr().out
    assert rc == 0
    rows = {l.split("off=")[1].split()[0]: l for l in out.splitlines() if "off=0x" in l}
    assert rows["0x00100"].strip().startswith("FIT")   # 14-byte field slack, 9-byte gap
    assert rows["0x00110"].strip().startswith("NO")    # 1-byte field slack
    assert rows["0x00130"].strip().startswith("FIT")   # last row: field slack carries it
    assert "fit: 2 of 3 wb rows fit in place" in out