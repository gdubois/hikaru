"""test_cave_map.py: the repo cave registry (docs/re/caves.tsv) validated against every
code-hook stage build.py applies, in apply order.

User ruling 2026-12-17: "make sure all the changes you make flag which area of the cave is
being used so there is no overlap". The gate is cavemap.validate over the registry and the
*_hook.tsv stages of build.GFX_STAGES: a write to unregistered free space, a region overlap,
a reserved-cave write or a shared region applied out of its declared chain order fails here.
Art stages are out of scope (tile memory, not caves; test_stage_shape.py gates those).

The registry offsets are the hook stages' own spans measured by `cavemap.py attribute`, not
guesses - so a stage that grows into a neighbour byte fails instead of silently colliding.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "tools", "shared", "tools"))
from cavemap import parse_registry, parse_stage, validate  # noqa: E402
from audit import gfx_stages  # noqa: E402  (parses build.py's tuple; does not run the build)

ROOT = os.path.dirname(HERE)
REGISTRY = os.path.join(ROOT, "docs", "re", "caves.tsv")


def hook_stages():
    """[(stage stem, [(off, end)])] of every *_hook.tsv stage, in apply order."""
    out = []
    for stage in gfx_stages():
        if not stage.endswith("_hook.tsv"):
            continue
        stem = os.path.splitext(os.path.basename(stage))[0]
        out.append((stem, parse_stage(os.path.join(ROOT, stage))))
    return out


def test_registry_covers_every_hook_stage_write():
    findings = validate(parse_registry(REGISTRY), hook_stages())
    assert findings == [], "\n".join(findings)


def test_unregistered_write_is_flagged(tmp_path):
    stray = tmp_path / "stray_hook.tsv"
    stray.write_text("6291456\t00\t11\n", encoding="utf-8")  # 0x600000: outside every region
    stages = hook_stages() + [("stray_hook", parse_stage(str(stray)))]
    findings = validate(parse_registry(REGISTRY), stages)
    assert any("stray_hook writes 0x600000..0x600001 outside every registered region" in f
               for f in findings)