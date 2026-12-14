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


def release_block(n):
    bullets = "".join("- **Released 2026-12-0%d** as GitHub `v0.7.%d`:\n" % (i, i) for i in range(1, n + 1))
    return "preamble\n\n## Resume here (after pass 122)\n\n" + bullets + "\n## Done\n\n- done\n"


def line_block(n):
    bullets = "".join("- **Note %d**: detail\n" % i for i in range(n))
    return "preamble\n\n## Resume here (after pass 122)\n\n" + bullets + "\n## Done\n\n- done\n"


def test_resume_release_cap_fires_at_two_release_bullets():
    assert splitstatus.resume_cap_problems(release_block(2)) == [
        "Resume holds 2 release bullets; cap is 1 - older releases live in dist/notes-*.md"
    ]


def test_resume_line_cap_fires_past_120_lines():
    assert splitstatus.resume_cap_problems(line_block(100)) == []
    problems = splitstatus.resume_cap_problems(line_block(121))
    assert len(problems) == 1 and "lines; cap is 120" in problems[0]
