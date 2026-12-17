"""docs/status.md holds only the standing state; the pass log lives one-file-per-entry in
docs/passes/ and is listed in status.md. Same assertion as `tools/splitstatus.py --check`: a pass
file that goes missing, or a log section that creeps back into status.md, fails here."""
import _boot # noqa: F401
import splitstatus  # noqa: E402


def test_the_pass_log_split_is_complete():
    assert splitstatus.check() == []
