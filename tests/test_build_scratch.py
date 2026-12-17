"""--scratch must redirect the build output and never clobber build/.

build/ is the QA battery's provenance directory: qa_shots.py refuses rows for an
image build.py did not make, so a scratch run that wrote build/ (or clobbered the
released image) would either destroy the build under test or let the battery
accept an image nobody QA'd. These tests pin the redirect at the seam and, where
the base ROM is present, end to end."""
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import _boot # noqa: F401,E402
import build  # noqa: E402

DEFAULT = os.path.join("build", "Hikaru no Go (English).gba")


def test_default_out_is_build():
    assert build.resolve_out([]) == DEFAULT
    assert build.resolve_out(["--other", "x"]) == DEFAULT


def test_scratch_flag_redirects():
    assert build.resolve_out(["--scratch", "work/x.gba"]) == "work/x.gba"
    assert build.resolve_out(["--scratch=work/y.gba"]) == "work/y.gba"
    assert build.resolve_out(["--scratch", "work/x.gba"]) != DEFAULT


def test_bare_scratch_errors_instead_of_clobbering_build():
    # a trailing --scratch with no path must not fall through to the default:
    # that is the clobber-the-battery-provenance bug the redirect exists to stop.
    with pytest.raises(SystemExit):
        build.resolve_out(["--scratch"])


@pytest.mark.skipif(
    not (os.path.exists(os.path.join(ROOT, build.BASE))
         and os.path.exists(os.path.join(ROOT, DEFAULT + ".sha1"))),
    reason="base ROM or prior build absent",
)
def test_scratch_run_leaves_build_untouched(tmp_path):
    sha_before = open(os.path.join(ROOT, DEFAULT + ".sha1")).read()
    scratch = tmp_path / "scratch.gba"
    r = subprocess.run(
        [sys.executable, "-X", "utf8", os.path.join(ROOT, "build.py"),
         "--scratch", str(scratch)],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert r.returncode == 0, r.stderr
    assert scratch.exists(), "scratch run produced no output"
    assert open(os.path.join(ROOT, DEFAULT + ".sha1")).read() == sha_before
    assert not (tmp_path / "build").exists()
