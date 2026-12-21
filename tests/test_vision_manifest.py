"""Gate: every route in tools/routes/ has an LLM vision verdict on a shot of
the current English build. Fails on an uncovered route, stale render pin,
missing/changed shot, or a verdict-less row - a rebuild re-opens every row
until --shoot + a vision re-read. Skipped only when no build ROM exists
(nothing to pin against; the same guard test_stages.py uses)."""
import os

import pytest

import vision_manifest as vm

pytestmark = pytest.mark.skipif(not os.path.exists(vm.BUILD),
                                reason="no built ROM to pin vision verdicts against")


def test_vision_manifest_clean():
    problems = vm.check()
    assert problems == [], "\n".join(problems)
