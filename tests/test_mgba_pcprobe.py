"""PC-tracer probe contract (pass 144): route key names must become the same bitmask
the mGBA runner uses, a typo'd key must not silently trace nothing, and a malformed
route line must fail loudly - a probe that spins the wrong keys reports a freeze that
is not there."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import mgba_pcprobe as mp  # pure helpers only; bindings load lazily in main()


class _Core:
    KEY_A = 0
    KEY_START = 5
    KEY_R = 8


def test_mask_matches_runner_bit_indices():
    assert mp.mask(_Core, "a") == 1 << 0
    assert mp.mask(_Core, "start") == 1 << 5
    assert mp.mask(_Core, "a|start") == (1 << 0) | (1 << 5)


def test_mask_ignores_dash_but_rejects_typos():
    assert mp.mask(_Core, "-") == 0
    with pytest.raises(SystemExit):
        mp.mask(_Core, "zzz")


def test_parse_route_splits_spans_and_skips_blanks(tmp_path):
    route = tmp_path / "r.txt"
    route.write_text("# boot: comment\n900 a\n\n300 -\n20 b|c extra-ignored\n")
    assert mp.parse_route(str(route)) == [(900, "a"), (300, "-"), (20, "b|c")]


def test_parse_route_rejects_non_numeric_span(tmp_path):
    route = tmp_path / "bad.txt"
    route.write_text("nine hundred a\n")
    with pytest.raises(ValueError):
        mp.parse_route(str(route))