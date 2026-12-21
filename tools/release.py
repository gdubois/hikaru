#!/usr/bin/env python3
"""Release driver: the whole gate chain and the publish, in one command.

    python3 -X utf8 tools/release.py v0.7.8 [--notes F] [--dry-run] [--yes]

Chain, stopping at the first failure:
  1. tools/check.py                       (tests + lints)
  2. tools/smoke.py                       (cold boot reaches a live frame)
  3. tools/vision_tests.py --check        (LLM vision verdicts on every route,
                                           pinned to this build - no bypass;
                                           re-shoot + re-read after any rebuild)
  4. bps.py make base build dist/...bps   (self-verifying patch)
  5. re-apply the bps to the base and compare sha1 with the build
  6. notes gate: the release notes must name the build sha1 (stale notes
     shipped once - pass 122 - so the gate reads the sha1 out of the file)
  7. gh release create <tag> ... --notes-file   - ONLY with --yes; publishing
     is the user's decision, the chain never reaches it on its own.

--dry-run prints the command plan and stops before step 1.
"""
import argparse
import hashlib
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
BUILD = os.path.join(ROOT, "build", "Hikaru no Go (English).gba")
BPS = os.path.join(ROOT, "tools", "shared", "tools", "bps.py")


def sha1(path):
    with open(path, "rb") as fh:
        return hashlib.sha1(fh.read()).hexdigest()


def notes_gate(build_sha, notes_path):
    """True when the notes exist and name the build sha1."""
    if not os.path.exists(notes_path):
        return False
    with open(notes_path, encoding="utf-8") as fh:
        return build_sha in fh.read()


def run(cmd, **kw):
    print("+ " + " ".join(cmd))
    subprocess.run(cmd, check=True, **kw)


def plan(version, notes, dist_dir):
    bps = os.path.join(dist_dir, "hikago_en_gfx_addendum_%s.bps" % version)
    return [
        [sys.executable, "-X", "utf8", os.path.join(ROOT, "tools", "check.py")],
        [sys.executable, "-X", "utf8", os.path.join(ROOT, "tools", "smoke.py")],
        [sys.executable, "-X", "utf8", os.path.join(ROOT, "tools", "vision_tests.py"), "--check"],
        [sys.executable, "-X", "utf8", BPS, "make", BASE, BUILD, bps],
    ], bps


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("version", help="release tag, e.g. v0.7.8")
    ap.add_argument("--notes", default=None,
                    help="release notes file (default dist/notes-<version>.md)")
    ap.add_argument("--dry-run", action="store_true",
                    help="print the gate chain and stop")
    ap.add_argument("--yes", action="store_true",
                    help="publish with gh after the gates pass (needs the user's say-so)")
    a = ap.parse_args(argv)
    notes = a.notes or os.path.join(ROOT, "dist", "notes-%s.md" % a.version)
    dist = os.path.join(ROOT, "dist")
    chain, bps = plan(a.version, notes, dist)
    if a.dry_run:
        for cmd in chain:
            print("+ " + " ".join(cmd))
        print("+ gh release create %s %s --notes-file %s" % (a.version, bps, notes))
        return 0
    for cmd in chain:
        run(cmd, cwd=ROOT)
    build_sha = sha1(BUILD)
    # step 4: the published patch must reproduce the build byte for byte
    tmp = bps + ".verify"
    run([sys.executable, "-X", "utf8", BPS, "apply", BASE, bps, tmp], cwd=ROOT)
    if sha1(tmp) != build_sha:
        print("release: re-applied patch does not match the build", file=sys.stderr)
        return 1
    os.remove(tmp)
    if not notes_gate(build_sha, notes):
        print("release: %s does not name the build sha1 %s" % (notes, build_sha),
              file=sys.stderr)
        return 1
    gh = ["gh", "release", "create", a.version, bps, notes,
          "--notes-file", notes, "--title", "%s" % a.version]
    if not a.yes:
        print("release: gates green; publishing is the user's call. Run with --yes to:\n+ "
              + " ".join(gh))
        return 0
    run(gh, cwd=ROOT)
    return 0


if __name__ == "__main__":
    sys.exit(main())