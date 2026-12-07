"""The repo's own git view must be sane: 2026-12-07 a leaked test env (GIT_DIR plus a
stray core.worktree) silently redirected git onto a pytest tmpdir - junk "x" commits on
main and a whole-tree "deleted" status - before anyone noticed."""
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _git(*args):
    return subprocess.run(["git"] + list(args), capture_output=True, text=True, cwd=ROOT)


def test_repo_git_view_is_not_redirected():
    top = _git("rev-parse", "--show-toplevel")
    assert top.returncode == 0, top.stderr
    assert os.path.realpath(top.stdout.strip()) == os.path.realpath(ROOT), top.stdout
    wt = _git("config", "--get", "core.worktree")
    assert wt.returncode != 0, "core.worktree is set to %r" % wt.stdout.strip()