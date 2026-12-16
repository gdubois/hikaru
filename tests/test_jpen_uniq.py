"""jpen_uniq gate (decisions 48/49): a duplicate JP string must ship one EN
surface; divergent groups survive only on the whitelisted display slots."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import jpen_uniq as JU  # noqa: E402


def test_divergent_duplicate_without_whitelist_is_drift():
    div = JU.divergent({"komi": [(0x1000, "komi"), (0x2000, "Komi")]})
    assert len(div) == 1
    assert div[0][2] is False


def test_whitelisted_split_is_sanctioned_not_drift():
    div = JU.divergent({"黒": [(0x7fc7cf, "Black"), (0x7fc78c, " Black")]})
    assert len(div) == 1
    assert div[0][2] is True


def test_unified_duplicates_are_not_flagged():
    assert JU.divergent({"急所": [(0x1000, "key point"), (0x2000, "key point")]}) == []


def test_shipped_corpus_has_no_unsanctioned_drift():
    drift = [jp for jp, _rows, ok in JU.divergent(JU.groups()) if not ok]
    assert drift == []
