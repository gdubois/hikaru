#!/usr/bin/env python3
"""Vision gate: every tour screen gets a real LLM verdict on its EN shot, and the
verdicts are pinned to the bytes they were taken on.

A battery row proves a screen changed; only a human (or a vision model) can say the
change is correct. This tool makes "we vision-checked it" a checkable claim:

    python3 tools/vision_gate.py record            # pin current EN shots, verdict PENDING
    python3 tools/vision_gate.py verdicts V.json   # merge vision-model verdicts in
    python3 tools/vision_gate.py check --rom BUILD # the gate (pytest calls this too)

The manifest (`work/qa/vision/manifest.tsv`) carries, per screen: the shot sha1, the
verdict, the model that judged it, and when. The first manifest line pins the sha256
of every render input (text/*.tsv + patches/*.tsv): edit a string or a gfx stage and
the pin goes stale, so `check` fails until the shots are re-taken and re-judged - a
verdict can never survive a change it was not taken on.

The verdict JSON (`verdicts`) maps screen name -> {"answers": {...}, "model": str,
"notes": str}. Required answers, all of them plain yes/no strings:

    kana    no Japanese kana/kanji in UI text on the shot   -> "no"
    token   no literal placeholder token (@NAME@, %s, ...)  -> "no"
    garble  no squashed/overlapping/clipped text glyphs     -> "no"
    style   all legible UI text is English                  -> "yes"

`check` also runs the deterministic text predicates (tokens, kana in the en column)
independently of any model verdict, so a regression fails even before a judge runs.
"""
import argparse
import glob
import hashlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
SHOTS = os.path.join(ROOT, "work", "qa", "shots")
MANIFEST = os.path.join(ROOT, "work", "qa", "vision", "manifest.tsv")
OPENBUGS = os.path.join(ROOT, "docs", "passes", "open-bugs.md")
TEXT_TSVS = ("text/script.tsv", "text/compliance.tsv", "text/untranslated.tsv")

REQUIRED_ANSWERS = {"kana": "no", "token": "no", "garble": "no", "style": "yes"}
# Tokens the engine does NOT substitute: shipping one puts the literal on screen
# (the @NAME@ class, pass 176). %s/%d are engine-native format strings - jp keeps
# them and the printer fills them - so they are only a bug when en invented them.
TOKENS = ("@NAME@", "{0}", "{1}")
FMT_TOKENS = ("%s", "%d")
KANA_RANGES = ((0x3040, 0x309F), (0x30A0, 0x30FF))  # hiragana, katakana


def tour_screens():
    """(name, route, shots) for every tour screen. qa_tour imports mgba_run, whose
    boot seam re-execs the process under the LD_PRELOAD shim (mgba_env.ensure_env):
    on a Windows host that exec is not catchable, so the platform is checked first
    and the failure is a RuntimeError the caller can turn into a skip."""
    if os.name == "nt":
        raise RuntimeError("vision gate needs the mGBA bindings (run under WSL)")
    from qa_tour import tour
    return list(tour(None))


def sha1_file(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def render_inputs_sha():
    """sha256 over every table that decides what the screens render."""
    paths = [os.path.join(ROOT, t) for t in TEXT_TSVS]
    paths += [os.path.join(ROOT, "patches", p)
              for p in sorted(os.listdir(os.path.join(ROOT, "patches")))
              if p.endswith(".tsv")]
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(os.path.basename(p).encode())
        h.update(open(p, "rb").read())
    return h.hexdigest()


def rendered_len(segment):
    """Character count of one rendered line: color markup is zero-width engine
    control, speaker markup ⅢXⅠ renders as X, the name token Ⅲ①Ⅰ renders as up to
    an 8-char name."""
    import re
    seg = re.sub("@[A-Z]+@", "", segment)
    seg = re.sub("Ⅲ([^Ⅰ]*)Ⅰ",
                 lambda m: "X" * 8 if m.group(1) == "①" else m.group(1), seg)
    return len(seg.replace("@NAME@", "X" * 8))


def audit_texts(paths, root=ROOT):
    """Deterministic predicates over the en column (col 4, positional).
    Returns a list of human-readable failures; empty means clean."""
    bad = []
    for rel in paths:
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            bad.append("%s missing" % rel)
            continue
        for n, ln in enumerate(open(p, encoding="utf-8").read().splitlines(), 1):
            if not ln or ln.startswith("#"):
                continue
            cols = ln.split("\t")
            if len(cols) < 4:
                bad.append("%s:%d has %d columns" % (rel, n, len(cols)))
                continue
            en, jp = cols[3], cols[2]
            for tok in TOKENS:
                if tok in en:
                    bad.append("%s:%d literal token %s in en" % (rel, n, tok))
            for tok in FMT_TOKENS:
                if tok in en and tok not in jp:
                    bad.append("%s:%d format token %s in en but not jp" % (rel, n, tok))
            for ch in en:
                if any(lo <= ord(ch) <= hi for lo, hi in KANA_RANGES):
                    bad.append("%s:%d kana %r in en" % (rel, n, ch))
                    break
    return bad


def verdict_from_answers(answers):
    """pass iff every required answer matches its required value."""
    return "pass" if all(answers.get(k) == v for k, v in REQUIRED_ANSWERS.items()) else "fail"


def parse_known_open(v):
    """Validate a verdict's optional known_open block, return the bug ref or ''.

    An exception is for a screen whose garble is a documented open bug (engine
    layout, not shippable art): it must name an entry that exists verbatim in
    docs/passes/open-bugs.md and say why in a note. No escape hatch for
    unreviewed garble - a ref that is not in the ledger is a merge error.
    """
    ko = v.get("known_open")
    if not ko:
        return ""
    if not isinstance(ko, dict):
        raise ValueError("known_open must be an object with bug and note")
    bug = str(ko.get("bug", "")).strip()
    note = str(ko.get("note", "")).strip()
    if not bug:
        raise ValueError("known_open.bug must name the open-bugs entry")
    if not note:
        raise ValueError("known_open.note must say why the screen ships garbled")
    if bug not in open(OPENBUGS, encoding="utf-8").read():
        raise ValueError("known_open.bug %r is not an open-bugs.md entry" % bug)
    return bug


def row_bug(r):
    """The known_open bug ref carried by a manifest row, '' when none."""
    return r[7] if len(r) > 7 else ""


def read_manifest():
    if not os.path.exists(MANIFEST):
        return None, []
    lines = open(MANIFEST, encoding="utf-8").read().splitlines()
    render = None
    rows = []
    for ln in lines:
        if ln.startswith("#render\t"):
            render = ln.split("\t")[1]
        elif ln.startswith("#") or not ln.strip():
            continue
        else:
            fields = ln.split("\t")
            if fields[0] == "screen":  # header row
                continue
            rows.append(fields)
    return render, rows


def write_manifest(render, rows):
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    with open(MANIFEST, "w", encoding="utf-8") as f:
        f.write("#render\t%s\n" % render)
        f.write("screen\troute\tshot\tshot_sha1\tverdict\tmodel\tjudged_at\tknown_open\n")
        for r in rows:
            f.write("\t".join(r) + "\n")


def cmd_record(_args):
    render = render_inputs_sha()
    rows = []
    for name, route, _shots in tour_screens():
        shot = os.path.join(SHOTS, name + "_en.png")
        if not os.path.exists(shot):
            sys.exit("%s: no EN shot - run tools/qa_shots.py %s first" % (name, name))
        rows.append([name, route, os.path.relpath(shot, ROOT), sha1_file(shot),
                     "PENDING", "", ""])
    write_manifest(render, rows)
    print("recorded %d screens, render pin %s" % (len(rows), render[:12]))


def cmd_verdicts(args):
    render, rows = read_manifest()
    if render is None:
        sys.exit("no manifest - run record first")
    if render != render_inputs_sha():
        sys.exit("manifest render pin is stale vs the tree - re-shoot and re-record")
    verdicts = json.load(open(args.json, encoding="utf-8"))
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    hit = set()
    for r in rows:
        v = verdicts.get(r[0])
        if not v:
            continue
        hit.add(r[0])
        try:
            bug = parse_known_open(v)
        except ValueError as e:
            sys.exit("verdicts: %s: %s" % (r[0], e))
        while len(r) < 8:
            r.append("")
        r[4] = verdict_from_answers(v.get("answers", {}))
        r[5] = v.get("model", "")
        r[6] = now
        r[7] = bug
    missing = sorted(set(x[0] for x in rows) - hit)
    write_manifest(render, rows)
    print("merged %d verdicts" % len(hit))
    if missing:
        print("screens without a verdict: %s" % ", ".join(missing))
    return 0 if not missing else 1


def cmd_check(args):
    fails = []
    fails += ["text: " + b for b in audit_texts(TEXT_TSVS)]
    try:
        openbugs = open(OPENBUGS, encoding="utf-8").read()
    except OSError:
        openbugs = ""
    render, rows = read_manifest()
    try:
        screens = [n for n, _r, _s in tour_screens()]
    except RuntimeError:
        screens = None  # no mGBA host: enforce pins/verdicts, skip coverage
    have_shots = bool(glob.glob(os.path.join(SHOTS, "*_en.png")))
    if render is None and not have_shots:
        print("vision: SKIP (no shots, no manifest - fresh clone)")
    else:
        if render is None:
            fails.append("vision: no manifest at %s" % MANIFEST)
        else:
            if render != render_inputs_sha():
                fails.append("vision: render pin stale - verdicts were taken on "
                             "different tables; re-shoot and re-judge")
            seen = set(r[0] for r in rows)
            want = screens or []
            for n in want:
                if n not in seen:
                    fails.append("vision: screen %s has no manifest row" % n)
            for r in rows:
                shot = os.path.join(ROOT, r[2])
                if not os.path.exists(shot):
                    fails.append("vision: %s shot file missing" % r[0])
                elif sha1_file(shot) != r[3]:
                    fails.append("vision: %s shot changed since record" % r[0])
                if r[4] == "PENDING":
                    fails.append("vision: %s has no verdict yet" % r[0])
                elif r[4] != "pass":
                    bug = row_bug(r)
                    if bug and bug in openbugs:
                        print("WARN vision: %s excepted open bug %s" % (r[0], bug))
                    elif bug:
                        fails.append("vision: %s excepts bug ref %r which is not in "
                                     "open-bugs.md" % (r[0], bug))
                    else:
                        fails.append("vision: %s verdict %s (model %s)" % (r[0], r[4], r[5]))
                elif row_bug(r):
                    fails.append("vision: %s carries known_open %r but its verdict is "
                                 "pass - drop the exception" % (r[0], row_bug(r)))
    if args.rom:
        if not os.path.exists(args.rom):
            fails.append("rom: %s missing" % args.rom)
    for f in fails:
        print("FAIL %s" % f)
    if fails:
        return 1
    print("vision gate: pass (%d screens judged)" % len(rows) if rows else "vision gate: pass")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("record").set_defaults(fn=cmd_record)
    v = sub.add_parser("verdicts")
    v.add_argument("json")
    v.set_defaults(fn=cmd_verdicts)
    c = sub.add_parser("check")
    c.add_argument("--rom")
    c.set_defaults(fn=cmd_check)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
