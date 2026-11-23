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
