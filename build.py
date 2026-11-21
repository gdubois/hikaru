#!/usr/bin/env python3
"""Build the English patch: base JP ROM + upstream v0.3 text patch (+ graphics stages later).
Usage: python -X utf8 build.py"""
import hashlib, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
BASE = "rom/Hikaru no Go (Japan).gba"
OUT = "build/Hikaru no Go (English).gba"
TEXT_PATCH = "patches/hikago_v0.3_text.bps"

subprocess.run([sys.executable, "tools/check_rom.py"], check=True)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
if os.path.exists(OUT):
    os.remove(OUT)
subprocess.run([sys.executable, "tools/bps.py", "apply", BASE, TEXT_PATCH, OUT], check=True)

subprocess.run([sys.executable, "tools/text2.py", "insert", OUT, "text/untranslated.tsv", OUT], check=True)
subprocess.run([sys.executable, "tools/text2.py", "insert", OUT, "text/script.tsv", OUT], check=True)

sha = hashlib.sha1(open(OUT, "rb").read()).hexdigest()
print(f"{OUT}  sha1 {sha}")
