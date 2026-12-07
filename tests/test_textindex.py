"""docs/text-index.tsv is the one catalogue of every text target in the patch; it must
stay in step with the shipped gfx stages, and docs/text-index.md must be its current view."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import textindex  # noqa: E402


def test_index_agrees_with_the_stages():
    assert textindex.check() == []


def test_markdown_view_is_current():
    with open(textindex.MD, encoding="utf-8") as f:
        committed = f.read()
    assert committed == textindex.md(), "regenerate: python3 tools/textindex.py --md"


def test_probes_can_record_findings(tmp_path):
    """--found updates a row in place, keeps the column count, and rolls back a write
    that would leave the catalogue disagreeing with the shipped stages."""
    src = tmp_path / "index.tsv"
    with open(textindex.TSV, encoding="utf-8") as f:
        original = f.read()
    src.write_text(original, encoding="utf-8")
    textindex.found("gfx.hud.tsumoji", {"palette": "7", "notes": "probed again"},
                    path=str(src))
    head, rows = textindex.load(str(src))
    row = [r for r in rows if r["id"] == "gfx.hud.tsumoji"][0]
    assert row["palette"] == "7" and row["notes"] == "probed again"
    assert all(len(r) == len(head) for r in rows)
    assert textindex.check(str(src)) == []
    kept = src.read_text(encoding="utf-8")
    try:
        textindex.found("gfx.hud.tsumoji", {"ranges": "0x4FEC74+0x200"}, path=str(src))
    except SystemExit:
        pass
    else:
        raise AssertionError("a range overlapping another row's was accepted")
    assert src.read_text(encoding="utf-8") == kept
    assert textindex.check(str(src)) == []


def test_hook_stages_need_no_catalogue_row(tmp_path, monkeypatch):
    """A *_hook.tsv stage writes code (trampolines, call-site diversions), not text
    targets: the coverage gate exempts it, while any other uncovered stage still fails."""
    patches = tmp_path / "patches"
    patches.mkdir()
    (patches / "art.tsv").write_text("# rom_offset\told_hex\tnew_hex\n256\t00\t11\n",
                                     encoding="utf-8")
    (patches / "code_hook.tsv").write_text("# rom_offset\told_hex\tnew_hex\n512\t00\t11\n",
                                           encoding="utf-8")
    cat = tmp_path / "index.tsv"
    cat.write_text("# id\tscreen\tkind\tencoding\tjp\ten\tpalette\tbox\tstage\tranges\t"
                   "status\tnotes\ngfx.hook.test\ts\tk\te\tp\te\t0\t0\tpatches/art.tsv\t"
                   "0x100+0x10\tpainted\t\n", encoding="utf-8")
    monkeypatch.setattr(textindex, "ROOT", str(tmp_path))
    assert textindex.check(str(cat)) == []
    (patches / "art2.tsv").write_text("# rom_offset\told_hex\tnew_hex\n768\t00\t11\n",
                                      encoding="utf-8")
    bad = textindex.check(str(cat))
    assert len(bad) == 1 and "art2.tsv" in bad[0]