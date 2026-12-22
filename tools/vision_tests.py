#!/usr/bin/env python3
"""LLM vision regression driver: cold-boot every route, one shot per planned
frame, and pin each shot to an LLM verdict in docs/vision/manifest.tsv.

    python3 tools/vision_tests.py --shoot          # every route (parallel)
    python3 tools/vision_tests.py --shoot crt_record@9500,route:townmap@..
    python3 tools/vision_tests.py --todo           # keys still needing a vision read
    python3 tools/vision_tests.py --record verdicts.json   # merge LLM verdicts
    python3 tools/vision_tests.py --check          # gate check (also a pytest)

Workflow: --shoot writes work/qa/vision/** and clears verdicts whose shot
changed; an LLM reads each --todo shot with vision and writes a JSON of
{key: {"verdict": "pass"|"fail", "model": ..., "notes": ...,
"known_open": ..., "answers": {"kana":..,"token":..,"garble":..,"style":..}}};
--record validates shot hashes and stamps the manifest + verdicts.json.
The gate (tests/test_vision_manifest.py) fails on any uncovered route, stale
pin, missing/changed shot, or missing verdict - a rebuild re-opens every row.
"""
import argparse
import concurrent.futures
import datetime
import json
import os
import subprocess
import sys

import _boot  # noqa: F401
import vision_manifest as vm  # noqa: E402
from session import shot_path  # noqa: E402

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = vm.ROOT
EN = vm.BUILD


def shoot_group(route, frames, tmp, run=subprocess.run, sav=None):
    """One cold mgba_run for ROUTE, all FRAMES in a comma --shot; returns {f: path}.

    SAV (qa_tour.SAVS) is a seeded SRAM image: copied into TMP first, because
    mgba_run writes the save back and parallel route jobs must never share it.
    """
    import shutil
    env = dict(os.environ, LD_PRELOAD=os.path.join(TOOLS, "mgba-build", "mgba-shim.so"))
    cmd = [sys.executable, os.path.join(TOOLS, "mgba_run.py"), EN,
           "--route", route, "--frames", str(max(frames) + 1),
           "--shot", ",".join(str(f) for f in sorted(frames)),
           "--shot-out", tmp]
    if sav:
        job_sav = os.path.join(tmp, "seed.sav")
        shutil.copyfile(sav, job_sav)
        cmd += ["--sav", job_sav]
    run(cmd, check=True, env=env, stdout=subprocess.DEVNULL)
    return {f: shot_path(EN, f, tmp) for f in frames}


def do_shoot(keys, run=subprocess.run):
    planned = vm.plan()
    if keys:
        want = set(keys)
        planned = [r for r in planned if r[0] in want]
        missing = want - {r[0] for r in planned}
        if missing:
            sys.exit("unknown vision key(s): %s" % ", ".join(sorted(missing)))
    from qa_tour import SAVS  # noqa: PLC0415 (deferred: qa_tour reaches mgba_run)
    pin, rows = (vm.load() if os.path.exists(vm.MANIFEST) else (None, {}))
    groups, order = {}, []
    for key, route, frame, shot in planned:
        if route not in groups:
            groups[route], order = [], order + [route]
        groups[route].append((key, frame, shot))
    failures = []
    def job(route):
        tmp = os.path.join(ROOT, "work", "qa", "vision", ".tmp_%s" % os.path.basename(route)[:-4])
        os.makedirs(tmp, exist_ok=True)
        made = shoot_group(route, [f for _, f, _ in groups[route]], tmp, run,
                           sav=SAVS.get([k for k, _, _ in groups[route]][0].split("@")[0]))
        out = []
        for key, frame, shot in groups[route]:
            dest = os.path.join(ROOT, shot)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            os.replace(made[frame], dest)
            out.append((key, shot))
        return out
    with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 4)) as ex:
        for fut in concurrent.futures.as_completed([ex.submit(job, r) for r in order]):
            try:
                for key, shot in fut.result():
                    digest = vm.sha1(os.path.join(ROOT, shot))
                    row = rows.setdefault(key, dict(key=key, route="", frame="", shot=shot,
                                                   shot_sha1="", verdict="", model="",
                                                   judged_at="", known_open=""))
                    row.update(route=[r[1] for r in planned if r[0] == key][0],
                               frame=str([r[2] for r in planned if r[0] == key][0]),
                               shot=shot)
                    if digest != row["shot_sha1"]:
                        row.update(shot_sha1=digest, verdict="", model="",
                                   judged_at="", known_open="")
            except Exception as exc:  # one route failing must not sink the rest
                failures.append("%s: %s" % (route, exc))
    vm.dump(vm.sha1(EN), rows)
    for line in failures:
        print("SHOOT FAILED " + line, file=sys.stderr)
    print("shot %d row(s); manifest %s (pin %s)" % (len(planned), vm.MANIFEST, vm.sha1(EN)[:12]))
    return 1 if failures else 0


def do_todo():
    if not os.path.exists(vm.MANIFEST):
        print("no manifest: run --shoot first", file=sys.stderr)
        return 1
    _pin, rows = vm.load()
    todo = [(k, r["shot"]) for k, r in rows.items() if not r["verdict"]]
    for key, shot in todo:
        print("%s\t%s" % (key, shot))
    print("# %d of %d rows need a vision read" % (len(todo), len(rows)), file=sys.stderr)
    return 0


def do_record(path):
    data = json.load(open(path, encoding="utf-8"))
    pin, rows = vm.load()
    detail = {}
    if os.path.exists(vm.VERDICTS):
        detail = json.load(open(vm.VERDICTS, encoding="utf-8"))
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    bad = []
    for key, v in data.items():
        row = rows.get(key)
        if row is None:
            bad.append("%s: not in manifest" % key)
            continue
        shot = os.path.join(ROOT, row["shot"])
        if not os.path.exists(shot) or vm.sha1(shot) != row["shot_sha1"]:
            bad.append("%s: shot missing/changed, re-shoot first" % key)
            continue
        if v.get("verdict") not in ("pass", "fail"):
            bad.append("%s: verdict must be pass|fail" % key)
            continue
        if v["verdict"] == "fail" and not v.get("known_open"):
            bad.append("%s: fail needs known_open" % key)
            continue
        row.update(verdict=v["verdict"], model=v.get("model", ""),
                   judged_at=stamp, known_open=v.get("known_open", ""))
        detail[key] = {k: v[k] for k in ("answers", "notes") if k in v}
        detail[key]["model"] = v.get("model", "")
    if bad:
        for line in bad:
            print("RECORD REJECTED " + line, file=sys.stderr)
        return 1
    vm.dump(pin, rows)
    os.makedirs(os.path.dirname(vm.VERDICTS), exist_ok=True)
    with open(vm.VERDICTS, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(detail, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print("recorded %d verdict(s)" % len(data))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shoot", nargs="*", metavar="KEY", help="shoot all keys, or only these")
    ap.add_argument("--todo", action="store_true")
    ap.add_argument("--record", metavar="JSON")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.shoot is not None:
        return do_shoot(a.shoot or None)
    if a.todo:
        return do_todo()
    if a.record:
        return do_record(a.record)
    if a.check:
        problems = vm.check()
        for p in problems:
            print("VISION GATE: " + p)
        print("vision gate: %s" % ("clean" if not problems else "%d problem(s)" % len(problems)))
        return 1 if problems else 0
    ap.error("one of --shoot, --todo, --record, --check required")


if __name__ == "__main__":
    sys.exit(main())
