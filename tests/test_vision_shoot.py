"""Slow vision shoot (marker: vision - run with `pytest -m vision`).

Cold-boots every route on the current English build and asserts the shoot
level only: every planned shot exists, its sha1 is recorded, and the render
pin names the build. The LLM verdict step is separate (tools/vision_tests.py
--todo / --record); the release gate runs vision_tests.py --check, which
demands verdicts too. Excluded from the default run by pytest.ini addopts.
"""
import os

import pytest

import vision_manifest as vm
import vision_tests

pytestmark = pytest.mark.vision


@pytest.mark.skipif(not os.path.exists(vm.BUILD), reason="no built ROM to shoot")
def test_shoot_all_routes():
    assert vision_tests.do_shoot(None) == 0
    pin, rows = vm.load()
    assert pin == vm.sha1(vm.BUILD)
    for key, _route, _frame, shot in vm.plan():
        path = os.path.join(vm.ROOT, shot)
        assert os.path.exists(path), "missing shot %s" % shot
        assert vm.sha1(path) == rows[key]["shot_sha1"], "shot sha1 not recorded: %s" % key
