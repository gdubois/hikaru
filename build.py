#!/usr/bin/env python3
"""Build the English patch: base JP ROM + upstream v0.3 text patch (+ graphics stages later).
Usage: python -X utf8 build.py [--scratch PATH]
--scratch redirects the output so a trial run never writes build/, the QA
battery's provenance directory."""
import hashlib, importlib.util, os, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "rom/Hikaru no Go (Japan).gba"
DEFAULT_OUT = os.path.join("build", "Hikaru no Go (English).gba")
TEXT_PATCH = "patches/hikago_v0.3_text.bps"


def _load_stages():
    """tools/stages.py loaded by path: the registry lives with the tools, and a
    root script has no sys.path reach into tools/ (the single reach is
    tools/_boot.py, and build.py must not hand-roll one -
    tests/test_boot_convention.py)."""
    spec = importlib.util.spec_from_file_location(
        "stages", os.path.join(ROOT, "tools", "stages.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


stages = _load_stages()


def resolve_out(argv):
    """--scratch PATH (or --scratch=PATH) redirects the build output; without it the
    default is build/, and a scratch run must never write there."""
    for i, a in enumerate(argv):
        if a == "--scratch":
            if i + 1 >= len(argv):
                raise SystemExit("build.py: --scratch needs a PATH argument")
            return argv[i + 1]
        if a.startswith("--scratch="):
            return a[len("--scratch="):]
    return DEFAULT_OUT


def apply_gfx_stages(rom, stage_list):
    """Apply stage TSVs in stage_list (repo-relative paths) to ROM (bytearray)
    in order, in place.

    Regenerate a stage with the painter tool named in tools/stages.py; offsets
    are post-text-patch, so the drift assert catches base-ROM changes.
    Gates: every row asserts old/new lengths are equal and its old hex still
    matches the ROM at its offset; after the loop, every byte the stages
    changed must sit inside a declared run - a row whose offset is wrong but
    whose old bytes happen to match somewhere else fails here."""
    text_only = bytes(rom)   # pre-gfx image, for the write-range gate
    allowed = bytearray(len(rom))

    def apply_tsv(path):
        for row in open(path, encoding="utf-8"):
            if not row.strip() or row.startswith("#"):
                continue
            off, old, new = row.rstrip("\n").split("\t")
            off, old, new = int(off), bytes.fromhex(old), bytes.fromhex(new)
            assert len(new) == len(old), f"gfx row would change ROM size at {off:#x}"
            assert rom[off:off + len(old)] == old, f"gfx label drift at {off:#x}"
            rom[off:off + len(new)] = new
            allowed[off:off + len(new)] = b"\1" * len(new)

    for stage in stage_list:
        apply_tsv(stage)
    diff = np.flatnonzero((np.frombuffer(text_only, np.uint8) != np.frombuffer(rom, np.uint8))
                          & (np.frombuffer(allowed, np.uint8) == 0))
    assert not diff.size, "gfx write outside declared runs at 0x%X" % diff[0]


def main(argv):
    os.chdir(ROOT)
    out = resolve_out(argv)
    subprocess.run([sys.executable, "tools/check_rom.py"], check=True)

    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    subprocess.run([sys.executable, "tools/shared/tools/bps.py", "apply", BASE, TEXT_PATCH, out], check=True)

    subprocess.run([sys.executable, "tools/text2.py", "extend", out, "0x1000000"], check=True)
    subprocess.run([sys.executable, "tools/text2.py", "insert", out, "text/untranslated.tsv", out,
                    "--reserve=text/script.tsv,text/compliance.tsv"], check=True)
    subprocess.run([sys.executable, "tools/text2.py", "insert", out, "text/script.tsv", out, "--pool=0x800000",
                    "--reserve=text/untranslated.tsv,text/compliance.tsv"], check=True)
    subprocess.run([sys.executable, "tools/text2.py", "insert", out, "text/compliance.tsv", out,
                    "--reserve=text/untranslated.tsv,text/script.tsv"], check=True)

    # Drawn-label stages: tile-byte swaps in the post-text ROM. The stage list is
    # tools/stages.py (one fact, one place - a new pass adds one row there); the
    # apply loop and its gates are apply_gfx_stages above, so a parity test can
    # drive any list through it.
    rom = bytearray(open(out, "rb").read())
    apply_gfx_stages(rom, stages.stage_paths())
    open(out, "wb").write(rom)

    sha = hashlib.sha1(open(out, "rb").read()).hexdigest()
    # The image's identity, so QA runs can prove which build they shot and reject an image that
    # build.py never produced (a hand-poked or half-rebuilt one).
    open(out + ".sha1", "w").write(sha + "\n")
    print(f"{out}  sha1 {sha}")
    return sha


if __name__ == "__main__":
    main(sys.argv[1:])
