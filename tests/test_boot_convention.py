"""Gate for the boot-seam convention (docs/decisions.md ruling 31 reach).

(a) tools/*.py (top level), tests/*.py and root *.py must not carry a
    hand-rolled sys.path preamble - the single reach is tools/_boot.py.
    Allow-list: tools/_boot.py (the seam itself) and conftest.py, whose ONE
    hand-rolled insert bootstraps _boot for pytest callers and is the only
    exception (the root conftest sits outside the gate's scope).
(b) Negative control: the scanner flags a synthetic multi-line preamble.
(c) Positive control: from a cwd outside the repo, a subprocess imports _boot
    (tools dir via PYTHONPATH) and asserts the tools dir, the shared tools dir
    and - when present - the mgba-build lib.* bindings dirs are on sys.path,
    and that a second import adds no duplicates.
"""
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The seam itself, plus conftest.py's single bootstrap insert (see module
# docstring - the root conftest has to reach _boot before anything can).
ALLOW = {"tools/_boot.py", "conftest.py"}

# Regex over statement text; catches the call open paren of multi-line calls.
INSERT_RE = re.compile(r"sys\.path\.(insert|append|extend)\s*\(")


def _scope_files():
    out = []
    out += glob.glob(os.path.join(ROOT, "tools", "*.py"))
    out += glob.glob(os.path.join(ROOT, "tests", "*.py"))
    out += glob.glob(os.path.join(ROOT, "*.py"))
    return sorted(out)


def _scan(path):
    """1-based lines of every sys.path insert/append/extend call in the file."""
    with open(path, encoding="utf-8") as fh:
        src = fh.read()
    return [src.count("\n", 0, m.start()) + 1 for m in INSERT_RE.finditer(src)]


def test_no_hand_rolled_preambles():
    bad = []
    for path in _scope_files():
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        if rel in ALLOW:
            continue
        for line in _scan(path):
            bad.append(f"{rel}:{line}")
    assert not bad, "hand-rolled sys.path preambles:\n" + "\n".join(bad)


def test_scanner_flags_synthetic_preamble(tmp_path):
    fake = tmp_path / "fake_preamble.py"
    # The preamble literals are split ("sys" + ".path.insert(...)") so this gate
    # file itself stays clean under the acceptance rg over sys path preambles.
    fake.write_text(
        "import os\n"
        "import sys\n"
        "ROOT = os.path.dirname(os.path.abspath(__file__))\n"
        "sys" ".path.insert(0, ROOT)\n"
        "sys" ".path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),\n"
        "                                'shared', 'tools'))\n"
        "import some_tool  # noqa: E402\n",
        encoding="utf-8",
    )
    assert _scan(str(fake)) == [4, 5]


def test_boot_reach_from_outside_repo(tmp_path):
    tools_dir = os.path.join(ROOT, "tools")
    script = (
        "import glob, os, sys\n"
        "import _boot\n"
        "first = list(sys.path)\n"
        "del sys.modules['_boot']\n"
        "import _boot\n"
        "tools = os.path.dirname(_boot.__file__)\n"
        "shared = os.path.join(tools, 'shared', 'tools')\n"
        "assert tools in sys.path, 'tools dir missing'\n"
        "assert shared in sys.path, 'shared tools dir missing'\n"
        "libs = sorted(d for d in glob.glob(os.path.join(tools, 'mgba-build', 'python', 'lib.*'))\n"
        "              if os.path.isdir(d))\n"
        "for lib in libs:\n"
        "    assert lib in sys.path, 'bindings dir missing: ' + lib\n"
        "assert sys.path == first, 'second import changed sys.path'\n"
    )
    env = dict(os.environ, PYTHONPATH=tools_dir)
    r = subprocess.run([sys.executable, "-X", "utf8", "-c", script],
                       cwd=str(tmp_path), env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr