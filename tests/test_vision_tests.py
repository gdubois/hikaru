"""Unit tests for the vision gate core (no emulator): plan completeness,
manifest round-trip, check() catching each failure mode, and --record
validation. Synthetic trees in tmp_path; the real docs/vision manifest is
never touched."""
import hashlib
import json
import os
import sys

import pytest

import _boot  # noqa: F401  (the one reach: tools/ on sys.path)
import vision_manifest as vm  # noqa: E402
import vision_tests  # noqa: E402


def fake_tree(root, route_lines=None):
    """Minimal repo: build ROM, tools/routes/*.txt, tools/qa_tour.py SCREENS."""
    route_lines = route_lines or {"boot.txt": "900 -\n20 a\n", "town.txt": "100 -\n200 -\n"}
    for rel, content in route_lines.items():
        p = os.path.join(root, "tools", "routes", rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(content)
    open(os.path.join(root, "tools", "qa_tour.py"), "w").write(
        'SCREENS = {"boot": ("tools/routes/boot.txt", [150, 500])}\n')
    build = os.path.join(root, "build", "Hikaru no Go (English).gba")
    os.makedirs(os.path.dirname(build), exist_ok=True)
    open(build, "wb").write(b"ROMBYTES")
    return build


def good_manifest(root, build):
    rows = {}
    for key, route, frame, shot in vm.plan(root):
        p = os.path.join(root, shot)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(b"SHOT " + key.encode())
        rows[key] = dict(key=key, route=route, frame=str(frame), shot=shot,
                         shot_sha1=hashlib.sha1(b"SHOT " + key.encode()).hexdigest(),
                         verdict="pass", model="m", judged_at="2026-12-21T00:00:00Z",
                         known_open="")
    vm.dump(hashlib.sha1(open(build, "rb").read()).hexdigest(), rows,
            os.path.join(root, "docs", "vision", "manifest.tsv"), root=root)
    return rows


def test_plan_covers_every_route_file_and_all_tour_frames(tmp_path):
    fake_tree(str(tmp_path))
    planned = vm.plan(str(tmp_path))
    assert [r[0] for r in planned] == ["boot@150", "boot@500", "route:town@299"]
    assert planned[2][1] == "tools/routes/town.txt"


def test_manifest_roundtrip(tmp_path):
    build = fake_tree(str(tmp_path))
    rows = good_manifest(str(tmp_path), build)
    pin, back = vm.load(os.path.join(str(tmp_path), "docs", "vision", "manifest.tsv"))
    assert pin == hashlib.sha1(b"ROMBYTES").hexdigest()
    assert back == rows


def test_check_clean_tree(tmp_path):
    build = fake_tree(str(tmp_path))
    good_manifest(str(tmp_path), build)
    assert vm.check(str(tmp_path)) == []


@pytest.mark.parametrize("mutate,needle", [
    ("pin", "render pin"),
    ("verdict", "verdict"),
    ("known_open", "verdict"),
    ("missing_route", "no manifest row"),
    ("stale_row", "not in plan"),
    ("shot_missing", "shot missing"),
    ("shot_drift", "shot sha1 drifted"),
])
def test_check_catches(tmp_path, mutate, needle):
    root = str(tmp_path)
    build = fake_tree(root)
    rows = good_manifest(root, build)
    path = os.path.join(root, "docs", "vision", "manifest.tsv")
    digest = hashlib.sha1(b"ROMBYTES").hexdigest()
    if mutate == "pin":
        vm.dump("0" * 40, rows, path, root=root)
    elif mutate == "verdict":
        rows["boot@150"]["verdict"] = ""
        vm.dump(digest, rows, path, root=root)
    elif mutate == "known_open":
        rows["boot@150"].update(verdict="fail", known_open="")
        vm.dump(digest, rows, path, root=root)
    elif mutate == "missing_route":
        del rows["route:town@299"]
        vm.dump(digest, rows, path, root=root)
    elif mutate == "stale_row":
        rows["ghost@1"] = dict(rows["boot@150"], key="ghost@1")
        vm.dump(digest, rows, path, root=root)
    elif mutate == "shot_missing":
        os.remove(os.path.join(root, rows["boot@150"]["shot"]))
    elif mutate == "shot_drift":
        open(os.path.join(root, rows["boot@150"]["shot"]), "wb").write(b"OTHER")
    assert any(needle in p for p in vm.check(root)), vm.check(root)


def test_record_rejects_unknown_key_bad_verdict_and_stale_shot(tmp_path, monkeypatch):
    root = str(tmp_path)
    build = fake_tree(root)
    rows = good_manifest(root, build)
    monkeypatch.setattr(vm, "ROOT", root)
    monkeypatch.setattr(vm, "MANIFEST", os.path.join(root, "docs", "vision", "manifest.tsv"))
    monkeypatch.setattr(vm, "VERDICTS", os.path.join(root, "docs", "vision", "verdicts.json"))
    monkeypatch.setattr(vision_tests, "ROOT", root)
    vfile = os.path.join(root, "v.json")
    def record(data):
        json.dump(data, open(vfile, "w"))
        return vision_tests.do_record(vfile)
    assert record({"ghost@1": {"verdict": "pass", "model": "m"}}) == 1
    assert record({"boot@150": {"verdict": "meh", "model": "m"}}) == 1
    assert record({"boot@150": {"verdict": "fail", "model": "m"}}) == 1  # needs known_open
    open(os.path.join(root, rows["boot@150"]["shot"]), "wb").write(b"CHANGED")
    assert record({"boot@150": {"verdict": "pass", "model": "m"}}) == 1  # shot drifted
    assert record({"boot@150": {"verdict": "pass", "model": "m", "notes": "ok",
                                "answers": {"kana": "no"}}}) == 1  # still drifted
    open(os.path.join(root, rows["boot@150"]["shot"]), "wb").write(b"SHOT boot@150")
    assert record({"boot@150": {"verdict": "pass", "model": "m", "notes": "ok",
                                "answers": {"kana": "no"}}}) == 0
    _pin, back = vm.load()
    assert back["boot@150"]["verdict"] == "pass"
    assert json.load(open(vm.VERDICTS))["boot@150"]["answers"] == {"kana": "no"}
