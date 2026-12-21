#!/usr/bin/env python3
"""Vision-manifest core: plan, parse, validate (pure stdlib, no emulator import).

Every route in tools/routes/ owes an LLM vision verdict on a cold-boot shot of
the English build, pinned to the build sha1 that produced the shot. The gate
(tests/test_vision_manifest.py) fails when a route is uncovered, the pin is
stale, a shot is missing/changed, or a row has no verdict. Shooting and
recording live in tools/vision_tests.py; this module only reads files, so the
gate runs without the mGBA shim.

Manifest (docs/vision/manifest.tsv, tab-separated):

    #render	<build sha1>
    #key	route	frame	shot	shot_sha1	verdict	model	judged_at	known_open
    boot@150	tools/routes/boot.txt	150	work/qa/vision/boot/f000150.png	<sha1>	pass	model	2026-12-21T..Z

Keys: tour screens are `<screen>@<frame>` (all frames of qa_tour.SCREENS);
every other route file is `route:<stem>@<frame>` at its terminal frame
(sum of route spans - 1). A `fail` verdict is only gate-clean with a
non-empty known_open (documented open bug, as in the old work/qa manifest).
"""
import ast
import hashlib
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build", "Hikaru no Go (English).gba")
MANIFEST = os.path.join(ROOT, "docs", "vision", "manifest.tsv")
VERDICTS = os.path.join(ROOT, "docs", "vision", "verdicts.json")
QA_TOUR = os.path.join(ROOT, "tools", "qa_tour.py")
ROUTES = os.path.join(ROOT, "tools", "routes")
HEADER = "#key\troute\tframe\tshot\tshot_sha1\tverdict\tmodel\tjudged_at\tknown_open"


def sha1(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def screens(root=ROOT):
    """qa_tour.SCREENS as an ordered dict, read by AST (no shim import)."""
    tree = ast.parse(open(os.path.join(root, "tools", "qa_tour.py"), encoding="utf-8").read())
    for node in tree.body:
        target = node.targets[0] if isinstance(node, ast.Assign) else getattr(node, "target", None)
        if getattr(target, "id", "") == "SCREENS":
            return ast.literal_eval(node.value)
    raise ValueError("SCREENS not found in %s" % QA_TOUR)


def route_spans(path):
    """Total frames of a route file: sum of the first column of <frames> <keys>."""
    total = 0
    for line in open(path, encoding="utf-8"):
        parts = line.split()
        if len(parts) >= 2 and not line.startswith("#"):
            total += int(parts[0])
    return total


def plan(root=ROOT):
    """[(key, route_rel, frame, shot_rel)] for every vision row, in stable order."""
    rows = []
    for name, (route, frames) in screens(root).items():
        for f in frames:
            rows.append(("%s@%d" % (name, f), route, f,
                         "work/qa/vision/%s/f%06d.png" % (name, f)))
    tour_routes = {os.path.basename(r)[:-4] for r, _ in screens(root).values()}
    for fn in sorted(os.listdir(os.path.join(root, "tools", "routes"))):
        if not fn.endswith(".txt"):
            continue
        stem = fn[:-4]
        if stem in tour_routes:
            continue
        route = "tools/routes/%s.txt" % stem
        frame = route_spans(os.path.join(root, route)) - 1
        rows.append(("route:%s@%d" % (stem, frame), route, frame,
                     "work/qa/vision/route-%s/f%06d.png" % (stem, frame)))
    return rows


def load(path=None):
    """(pin, {key: row-dict}) from a manifest file; row dicts keep every column."""
    path = path or MANIFEST
    pin, rows = None, {}
    for line in open(path, encoding="utf-8"):
        if line.startswith("#render\t"):
            pin = line.rstrip("\n").split("\t", 1)[1]
        elif line.startswith("#") or not line.strip():
            continue
        else:
            parts = line.rstrip("\n").split("\t")
            parts += [""] * (9 - len(parts))
            rows[parts[0]] = dict(zip(
                ["key", "route", "frame", "shot", "shot_sha1",
                 "verdict", "model", "judged_at", "known_open"], parts))
    return pin, rows


def dump(pin, rows, path=None, root=ROOT):
    """Write the manifest, rows in plan order, pin first."""
    path = path or MANIFEST
    order = {k: i for i, (k, *_rest) in enumerate(plan(root))}
    lines = ["#render\t%s" % pin, HEADER]
    for key in sorted(rows, key=lambda k: order.get(k, len(order))):
        r = rows[key]
        lines.append("\t".join([r["key"], r["route"], r["frame"], r["shot"],
                                r["shot_sha1"], r["verdict"], r["model"],
                                r["judged_at"], r["known_open"]]))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def check(root=ROOT):
    """Problems with the vision gate; [] means every route is vision-verified
    on the current build. Requires the build ROM (the caller skips without it)."""
    build = os.path.join(root, "build", "Hikaru no Go (English).gba")
    if not os.path.exists(build):
        return ["build ROM missing: %s" % build]
    manifest = os.path.join(root, "docs", "vision", "manifest.tsv")
    if not os.path.exists(manifest):
        return ["vision manifest missing: %s" % manifest]
    pin, rows = load(manifest)
    problems = []
    if pin != sha1(build):
        problems.append("render pin %s != build sha1 %s: re-shoot and re-verify"
                        % (pin, sha1(build)))
    planned = {k: (route, str(frame), shot) for k, route, frame, shot in plan(root)}
    for key, want in planned.items():
        row = rows.get(key)
        if row is None:
            problems.append("%s: no manifest row" % key)
            continue
        if (row["route"], row["frame"], row["shot"]) != want:
            problems.append("%s: row %s != plan %s" % (key, want, (row["route"], row["frame"], row["shot"])))
        shot_path = os.path.join(root, row["shot"])
        if not os.path.exists(shot_path):
            problems.append("%s: shot missing: %s" % (key, row["shot"]))
        elif sha1(shot_path) != row["shot_sha1"]:
            problems.append("%s: shot sha1 drifted: re-read the new shot" % key)
        if row["verdict"] == "pass":
            pass
        elif row["verdict"] == "fail" and row["known_open"].strip():
            pass
        else:
            problems.append("%s: verdict %r (fail needs known_open)" % (key, row["verdict"] or "missing"))
    for key in rows:
        if key not in planned:
            problems.append("%s: manifest row not in plan" % key)
    return problems
