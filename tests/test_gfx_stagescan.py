"""Stage-span guards (tools/gfx_stagescan.py): no two shipped stage rows may claim
the same ROM bytes, and a changed run may straddle the seam of two adjacent records
(the pass-49 gotcha: 0x4EB854+0x80 / 0x4EB8D4+0x200 read as one canvas)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from gfx_stagescan import merge, outside, overlaps  # noqa: E402


def test_shipped_stages_do_not_collide():
    assert overlaps() == 0


def test_ordered_chain_is_legal_and_wrong_order_collides():
    # a hook retargeting the bl cave its parent stage installs: legal iff the hook
    # runs later AND its old hex equals the parent's new hex over the intersection
    chain = [("a.tsv", 0x10, "ff", "ee"), ("b.tsv", 0x10, "ee", "dd")]
    assert overlaps(rows=chain, order=["a.tsv", "b.tsv"]) == 0
    assert overlaps(rows=chain, order=["b.tsv", "a.tsv"]) == 1
    assert overlaps(rows=[("a.tsv", 0x10, "ff", "ee"), ("b.tsv", 0x10, "11", "dd")],
                    order=["a.tsv", "b.tsv"]) == 1
    assert overlaps(rows=[("a.tsv", 0x10, "ff", "ee"), ("a.tsv", 0x10, "ee", "dd")],
                    order=["a.tsv"]) == 1


def test_three_link_fold_chain_is_legal_in_order_and_breaks_on_wrong_order():
    chain = [("a.tsv", 0x10, "ff", "ee"), ("b.tsv", 0x10, "ee", "dd"),
             ("c.tsv", 0x10, "dd", "cc")]
    # cap7 -> beg -> ring at 0x5E18 is this shape: every adjacent link folds
    assert overlaps(rows=chain, order=["a.tsv", "b.tsv", "c.tsv"]) == 0
    assert overlaps(rows=chain, order=["c.tsv", "b.tsv", "a.tsv"]) == 2
    broken = [("a.tsv", 0x10, "ff", "ee"), ("b.tsv", 0x10, "11", "dd"),
              ("c.tsv", 0x10, "dd", "cc")]
    assert overlaps(rows=broken, order=["a.tsv", "b.tsv", "c.tsv"]) == 1


def test_adjacent_records_merge_into_one_span():
    assert merge([(0x4EB8D4, 0x4EBAD4), (0x4EB854, 0x4EB8D4)]) == [[0x4EB854, 0x4EBAD4]]
    assert merge([(20, 30), (0, 10)]) == [[0, 10], [20, 30]]
    assert merge([(0, 30), (10, 20)]) == [[0, 30]]


def seam_scratch():
    base = bytes(100)
    scratch = bytearray(base)
    scratch[8:14] = b"\xff" * 6  # straddles the seam at 10
    return base, bytes(scratch)


def test_run_straddling_a_seam_counts_as_inside():
    base, scratch = seam_scratch()
    assert outside(base, scratch, merge([(0, 10), (10, 20)])) == (1, [])
    # unmerged containment would report it: same run, two separate spans checked alone
    assert outside(base, scratch, [(0, 10), (10, 20)]) == (1, [(8, 6)])


def test_run_outside_every_span_is_reported():
    base, scratch = seam_scratch()
    painted = bytearray(scratch)  # the seam run plus one byte nobody declared
    painted[50] = 1
    runs, bad = outside(base, bytes(painted), merge([(0, 10), (10, 20)]))
    assert runs == 2 and bad == [(50, 1)]
