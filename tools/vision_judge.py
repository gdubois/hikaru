#!/usr/bin/env python3
"""Automated LLM-vision pass over every vision-manifest shot.

The shoot/record halves live in vision_tests.py; this tool only bridges the
LLM step, which runs in the eval kernel (judge_batch is not a CLI):

    python3 -X utf8 tools/vision_tests.py --shoot                 # fresh shots
    python3 -X utf8 tools/vision_judge.py --prepare               # request file
    # eval kernel: judge_batch(states, QUESTIONS, images={key: [shot, ...]})
    #              write its results() to work/qa/vision/judge_results.json
    python3 -X utf8 tools/vision_judge.py --apply work/qa/vision/judge_results.json
    python3 -X utf8 tools/vision_tests.py --check

Verdict derivation (answers are "yes"/"no" strings, as in verdicts.json):
- garble=yes or token=yes or style=no -> fail
- kana=yes -> fail; known_open is carried only when the previous verdict for
  the key had identical answers and a known_open, or when style=art-kept
  (the ruling-8 title brush kanji). A fail with no known_open is NOT recorded:
  --apply reports it as unresolved so a human documents it. do_record is
  all-or-nothing, so recordable verdicts are recorded first, unresolved fails
  are left open and the exit code is 1.
"""
import argparse
import json
import os
import subprocess
import sys

import _boot  # noqa: F401
import vision_manifest as vm  # noqa: E402

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = vm.ROOT
REQ = os.path.join(ROOT, "work", "qa", "vision", "judge_request.json")
MODEL = "judge_batch-2026-12-22"

# Verbatim questions handed to judge_batch; answer ids match verdicts.json.
QUESTIONS = {
    "kana": {"type": "bool", "instructions":
             "Look at the attached game screenshot. Does it contain any Japanese "
             "kana or kanji characters, including in logos and brush-art titles?"},
    "garble": {"type": "bool", "instructions":
               "Look at the attached game screenshot. Is any visible text garbled, "
               "clipped, cut off at an edge, missing glyphs, or unreadable? "
               "Answer no if all legible text reads cleanly."},
    "token": {"type": "bool", "instructions":
              "Look at the attached game screenshot. Does any stray control token "
              "appear as literal text, such as @WORD@, @BBUTTON@, @ENDCOLOR@, "
              "or similar markup?"},
    "style": {"type": "choice", "instructions":
              "Look at the attached game screenshot and classify its text:",
              "criteria": {
                  "yes": "All visible text is clean English, legible, and in the "
                         "game's expected style. If the screen has no text, answer yes.",
                  "no": "Visible text is defective: wrong language, wrong case, "
                        "overlapping, clipped, or otherwise off-style.",
                  "art-kept": "Japanese text appears only as deliberate retained "
                              "art (e.g. the brush-kanji title logo) while all "
                              "functional text is English."}},
}


def do_prepare(all_rows=False):
    if not os.path.exists(vm.MANIFEST):
        sys.exit("no manifest: run vision_tests.py --shoot first")
    _pin, rows = vm.load()
    todo = {k: {"route": r["route"], "frame": r["frame"], "shot": r["shot"]}
            for k, r in rows.items() if all_rows or not r["verdict"]}
    if not todo:
        print("no todo rows: all shots already judged")
        return 0
    os.makedirs(os.path.dirname(REQ), exist_ok=True)
    with open(REQ, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"questions": QUESTIONS, "todo": todo}, fh, indent=2,
                  sort_keys=True)
        fh.write("\n")
    print("prepared %d shot(s) in %s" % (len(todo), REQ))
    return 0


def _answers(raw):
    """judge_batch results() -> {kana, garble, token, style} as yes/no strings."""
    out = {}
    for q in ("kana", "garble", "token"):
        out[q] = "yes" if raw[q]["bool"] > 0.5 else "no"
    out["style"] = raw["style"]["choice"]
    return out


def _verdict(answers, prev, prev_row):
    """-> (verdict, known_open). known_open '' on a fail means unresolved."""
    if answers["garble"] == "yes" or answers["token"] == "yes" \
            or answers["style"] == "no" or answers["kana"] == "yes":
        if prev and prev.get("answers") == answers and prev_row \
                and prev_row["verdict"] == "fail" and prev_row["known_open"].strip():
            return "fail", prev_row["known_open"]
        if answers["kana"] == "yes" and answers["style"] == "art-kept":
            return "fail", "Title brush kanji KEPT by ruling 8 (gfx.title.brushkanji, pass 37)"
        return "fail", ""
    return "pass", ""


def do_apply(path):
    data = json.load(open(path, encoding="utf-8"))
    _pin, rows = vm.load()
    prev = json.load(open(vm.VERDICTS, encoding="utf-8")) \
        if os.path.exists(vm.VERDICTS) else {}
    recordable, unresolved = {}, []
    for key, raw in sorted(data.items()):
        if key not in rows:
            unresolved.append("%s: not in manifest" % key)
            continue
        answers = _answers(raw)
        verdict, known_open = _verdict(answers, prev.get(key), rows[key])
        if verdict == "fail" and not known_open:
            unresolved.append("%s: FAIL %s (needs human known_open)" % (key, answers))
            continue
        recordable[key] = {"verdict": verdict, "model": MODEL,
                           "answers": answers, "known_open": known_open,
                           "notes": "judge_batch auto-pass"}
    if recordable:
        tmp = os.path.join(ROOT, "work", "qa", "vision", "verdicts_auto.json")
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(recordable, fh, indent=2, sort_keys=True)
        rc = subprocess.run([sys.executable, os.path.join(TOOLS, "vision_tests.py"),
                             "--record", tmp]).returncode
        if rc:
            return rc
    for line in unresolved:
        print("UNRESOLVED " + line, file=sys.stderr)
    print("applied %d verdict(s), %d unresolved" % (len(recordable), len(unresolved)))
    return 1 if unresolved else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--all", action="store_true", help="with --prepare: judge every row, not only unjudged")
    ap.add_argument("--apply", metavar="RESULTS_JSON")
    a = ap.parse_args()
    if a.prepare:
        return do_prepare(a.all)
    if a.apply:
        return do_apply(a.apply)
    ap.error("one of --prepare, --apply required")


if __name__ == "__main__":
    sys.exit(main())
