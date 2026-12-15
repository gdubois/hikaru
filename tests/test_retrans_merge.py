"""The fold must replace exactly the en column of addressed corpus rows and leave
addr/len/jp/ptr byte-identical - a tool that shifts columns or silently skips an
addr ships v0.3 English next to retranslated lines, or corrupts the ptr the insert
stage repoints through. Gap folds must append a well-formed 5-column row whose
ptr is the xml slot, so an overflowed gap string repoints instead of dying."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import retrans_merge  # noqa: E402

CORPUS = "0x100\t6\tあ\tApple\t0x900\n0x200\t4\tい\tIchigo\t0x904\n"
BATCH = "0x200\tStrawberry\n"
GAP_BATCH = "0x300\tか\tKana\t0x908\n"
GAP_OUT = "0x300\tKana retranslated\n"


def setup(tmp_path):
    corpus = tmp_path / "script.tsv"
    corpus.write_text(CORPUS, encoding="utf-8")
    batch = tmp_path / "b01.tsv"
    batch.write_text(BATCH, encoding="utf-8")
    gap_batch = tmp_path / "b11_full.tsv"
    gap_batch.write_text(GAP_BATCH, encoding="utf-8")
    gap_out = tmp_path / "b11.tsv"
    gap_out.write_text(GAP_OUT, encoding="utf-8")
    return corpus, batch, gap_batch, gap_out


def test_fold_replaces_en_column_only(tmp_path):
    corpus, batch, _, _ = setup(tmp_path)
    assert retrans_merge.main(["--corpus", str(corpus), str(batch)]) == 0
    lines = corpus.read_text(encoding="utf-8").split("\n")
    assert lines[0] == "0x100\t6\tあ\tApple\t0x900"           # untouched row
    assert lines[1] == "0x200\t4\tい\tStrawberry\t0x904"     # en replaced, rest intact
    assert corpus.read_text(encoding="utf-8").endswith("\n")  # trailing newline kept


def test_fold_missing_addr_is_hard_error(tmp_path):
    corpus, batch, _, _ = setup(tmp_path)
    (tmp_path / "b02.tsv").write_text("0x999\tGhost\n", encoding="utf-8")
    try:
        retrans_merge.main(["--corpus", str(corpus), str(batch), str(tmp_path / "b02.tsv")])
        raise AssertionError("missing addr must abort, not ship stale en")
    except SystemExit:
        pass
    assert corpus.read_text(encoding="utf-8") == CORPUS  # nothing written on failure


def test_fold_duplicate_addr_across_batches_is_hard_error(tmp_path):
    corpus, batch, _, _ = setup(tmp_path)
    (tmp_path / "b02.tsv").write_text("0x200\tClash\n", encoding="utf-8")
    try:
        retrans_merge.main(["--corpus", str(corpus), str(batch), str(tmp_path / "b02.tsv")])
        raise AssertionError("one addr in two batches must abort")
    except SystemExit:
        pass


def test_gap_fold_appends_slot_ptr_row(tmp_path):
    corpus, _, gap_batch, gap_out = setup(tmp_path)
    retrans_merge.main(["--corpus", str(corpus), "--gap", str(gap_batch), str(gap_out)])
    lines = corpus.read_text(encoding="utf-8").split("\n")
    # か = 2 bytes cp932; ptr column = the xml slot so overflow repoints
    assert lines[2] == "0x300\t2\tか\tKana retranslated\t0x908"
    assert lines[0].startswith("0x100\t6\tあ\tApple")


def test_dry_run_writes_nothing(tmp_path):
    corpus, batch, _, _ = setup(tmp_path)
    retrans_merge.main(["--corpus", str(corpus), str(batch), "--dry-run"])
    assert corpus.read_text(encoding="utf-8") == CORPUS