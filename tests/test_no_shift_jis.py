"""The shift_jis codec cannot encode the cp932-extension characters the text pools
use (the Ⅱ/Ⅲ/Ⅰ colour tokens, the 0x8740/41 control pairs): a tool that measures or
writes text in shift_jis mis-measures, crashes, or skips rows (pass 114: scriptmap,
tbl_validate, textreview and this repo's test all carried the literal). cp932 is the
correct codec everywhere in tools/; this gate keeps the wrong one out."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAT = re.compile(rb"\"shift_jis\"|'shift_jis'")


def test_no_shift_jis_literals_under_tools():
    bad = []
    for dirpath, dirs, files in os.walk(os.path.join(ROOT, "tools")):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for fn in files:
            if fn.endswith(".py"):
                p = os.path.join(dirpath, fn)
                if PAT.search(open(p, "rb").read()):
                    bad.append(os.path.relpath(p, ROOT))
    assert not bad, "shift_jis literal in: %s" % ", ".join(bad)
