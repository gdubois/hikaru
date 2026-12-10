"""Synthetic gate cases for the Resume pass-bullet cap in tools/splitstatus.py: the cap fires at
three pass bullets and passes at two. The real-file split gate lives in tests/test_statussplit.py."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import splitstatus  # noqa: E402


def resume_block(n):
    bullets = "".join("- **Pass %d (2026-12-09, this commit)**: detail\n" % p for p in range(122, 122 - n, -1))
    return "preamble\n\n## Resume here (after pass 122)\n\n" + bullets + "\n## Done\n\n- done\n"


def test_resume_cap_fires_at_three_pass_bullets():
    assert splitstatus.resume_cap_problems(resume_block(3)) == [
        "Resume holds 3 pass bullets; cap is 2 - older detail lives in docs/passes/"
    ]


def test_resume_cap_passes_at_two_pass_bullets():
    assert splitstatus.resume_cap_problems(resume_block(2)) == []
