"""rephasemerge folds authored rephrase slices (off \\t new_en) back into the
corpus TSVs by record offset. Each test catches a bug that would ship: a merge
that rewrites the wrong column or shifts tabs corrupts the corpus on regeneration;
one that touches byte-identical rows churns mtimes and diffs; one that silently
skips an offset unknown to every corpus ships a row that still overflows the
3-slot box; duplicate offsets across slices would fold the wrong wording.
"""
import os

import _boot  # noqa: F401
import rephasemerge


def _write(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(rows) + "\n")


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


CORPUS_ROWS = [
    "0x100\t54\tそーだ！\tOld wording.\t0x200",
    "0x200\t12\tべつに\tNothing.\t0x208",
]


def test_merge_rewrites_only_the_offset_column_and_leaves_siblings_intact(tmp_path):
    tsv = tmp_path / "script.tsv"
    _write(tsv, CORPUS_ROWS)
    slice_path = tmp_path / "slice.tsv"
    _write(slice_path, ["0x100\tNew wording at a word edge."])
    patches = rephasemerge.load_patches([str(slice_path)])
    changed, unmatched = rephasemerge.merge(str(tsv), patches, apply=True)
    assert changed == 1
    assert unmatched == []
    lines = _read(tsv).split("\n")
    assert lines[0] == "0x100\t54\tそーだ！\tNew wording at a word edge.\t0x200"
    assert lines[1] == CORPUS_ROWS[1]


def test_byte_identical_slice_row_is_left_alone(tmp_path):
    tsv = tmp_path / "script.tsv"
    _write(tsv, CORPUS_ROWS)
    slice_path = tmp_path / "slice.tsv"
    _write(slice_path, ["0x100\tOld wording."])
    patches = rephasemerge.load_patches([str(slice_path)])
    changed, _unmatched = rephasemerge.merge(str(tsv), patches, apply=True)
    assert changed == 0
    assert _read(tsv) == "\n".join(CORPUS_ROWS) + "\n"


def test_offset_unknown_to_every_corpus_is_a_hard_error(tmp_path):
    root = tmp_path
    text_dir = root / "text"
    text_dir.mkdir()
    _write(text_dir / "script.tsv", CORPUS_ROWS)
    slice_path = root / "slice.tsv"
    _write(slice_path, ["0x999\tShips nowhere."])
    try:
        rephasemerge.main(["rephasemerge.py", str(slice_path)], root=str(root))
    except SystemExit as exc:
        assert "0x999" in str(exc)
    else:
        raise AssertionError("unknown offset silently skipped")


def test_duplicate_offset_across_slices_is_a_hard_error(tmp_path):
    a = tmp_path / "a.tsv"
    b = tmp_path / "b.tsv"
    _write(a, ["0x100\tWording from A."])
    _write(b, ["0x100\tWording from B."])
    try:
        rephasemerge.load_patches([str(a), str(b)])
    except SystemExit as exc:
        assert "duplicated" in str(exc)
    else:
        raise AssertionError("duplicate offset silently folded")


def test_main_apply_folds_every_slice_into_the_right_corpus_file(tmp_path):
    root = tmp_path
    text_dir = root / "text"
    text_dir.mkdir()
    _write(text_dir / "script.tsv", CORPUS_ROWS)
    _write(text_dir / "untranslated.tsv", ["0x300\t9\tはいいいえ\tHuh?\t0x210"])
    sa = root / "a.tsv"
    sb = root / "b.tsv"
    _write(sa, ["0x100\tFolded from A."])
    _write(sb, ["0x300\tFolded from B."])
    assert rephasemerge.main(["rephasemerge.py", str(sa), str(sb), "--apply"],
                             root=str(root)) == 0
    assert "Folded from A." in _read(text_dir / "script.tsv")
    assert "Folded from B." in _read(text_dir / "untranslated.tsv")