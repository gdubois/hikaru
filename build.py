#!/usr/bin/env python3
"""Build the English patch: base JP ROM + upstream v0.3 text patch (+ graphics stages later).
Usage: python -X utf8 build.py [--scratch PATH]
--scratch redirects the output so a trial run never writes build/, the QA
battery's provenance directory."""
import hashlib, os, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "rom/Hikaru no Go (Japan).gba"
DEFAULT_OUT = os.path.join("build", "Hikaru no Go (English).gba")
TEXT_PATCH = "patches/hikago_v0.3_text.bps"

GFX_STAGES = ("patches/gfx_labels.tsv", "patches/gfx_platedrop.tsv",
              "patches/gfx_tabs.tsv", "patches/gfx_barwords.tsv",
              "patches/gfx_bubbles.tsv", "patches/gfx_marquee.tsv",
              "patches/gfx_matchlabels.tsv", "patches/gfx_plate.tsv",
              "patches/gfx_link_dialog.tsv", "patches/gfx_rankup.tsv",
              "patches/gfx_rankdown.tsv", "patches/gfx_begpage.tsv",
              "patches/gfx_panel.tsv", "patches/gfx_linkmsg.tsv",
              "patches/gfx_linksetup.tsv", "patches/gfx_linkstartable.tsv",
              "patches/gfx_linksaved1.tsv", "patches/gfx_linksaved2.tsv",
              "patches/gfx_linksaved3.tsv", "patches/gfx_linkconn.tsv",
              "patches/gfx_linkfriend.tsv", "patches/nameentry_az.tsv",
              "patches/nameentry_keys.tsv", "patches/gfx_plategrid.tsv",
              "patches/gfx_gridlines.tsv", "patches/gfx_okcenter.tsv",
              "patches/gfx_kifu.tsv", "patches/gfx_crossretouch.tsv",
              "patches/gfx_options_underline_hook.tsv",               "patches/gfx_dlgnames.tsv",
              "patches/gfx_options_pass142.tsv",
              "patches/nameentry_reorder_hook.tsv",
              "patches/nameentry_cap7_hook.tsv",
              "patches/beg_oam_hook.tsv",
              "patches/ring_oam_hook.tsv",
              "patches/nameentry_ascii_hook.tsv",
              )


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

    # Drawn-label stages: tile-byte swaps in the post-text ROM.
    # Regenerate with tools/gfx_labels.py, tools/gfx_labelpaint.py and tools/gfx_platedrop.py
    # (docs/re/graphics.md);
    # offsets are post-patch, so the drift assert below catches base-ROM changes.
    # The one stage list: tools/audit.py reads this tuple out of this file, so a new pass
    # adds one line here and nowhere else.
    rom = bytearray(open(out, "rb").read())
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

    for stage in GFX_STAGES:
        apply_tsv(stage)
    # Every byte the gfx stages changed must sit inside a declared run: this catches a
    # row whose offset is wrong but whose old bytes happen to match somewhere else.
    diff = np.flatnonzero((np.frombuffer(text_only, np.uint8) != np.frombuffer(rom, np.uint8))
                          & (np.frombuffer(allowed, np.uint8) == 0))
    assert not diff.size, "gfx write outside declared runs at 0x%X" % diff[0]
    open(out, "wb").write(rom)

    sha = hashlib.sha1(open(out, "rb").read()).hexdigest()
    # The image's identity, so QA runs can prove which build they shot and reject an image that
    # build.py never produced (a hand-poked or half-rebuilt one).
    open(out + ".sha1", "w").write(sha + "\n")
    print(f"{out}  sha1 {sha}")
    return sha


if __name__ == "__main__":
    main(sys.argv[1:])
