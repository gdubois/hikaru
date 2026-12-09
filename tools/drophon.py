#!/usr/bin/env python3
"""Strip honorific suffixes from the English column of the text TSVs.

User ruling 2026-12-08 (decisions.md 3, TRANSLATION-RULES rule 7): no -san/-kun/-chan/
-sama/-sensei/-senpai in shipped English. Rewrites column 4 (en) only - column 3 records
the pre-patch string and is never touched - and prints every changed row so the sweep is
auditable. Usage: python3 -X utf8 tools/drophon.py text/script.tsv [...]
"""
import re
import sys

PAT = re.compile(r"\b([A-Za-z]+)-(san|kun|chan|sama|sensei|senpai)\b")


def strip_row(line):
    cols = line.rstrip("\n").split("\t")
    if len(cols) < 5 or cols[0].startswith("#"):
        return line, False
    new = PAT.sub(r"\1", cols[3])
    if new == cols[3]:
        return line, False
    return "\t".join(cols[:3] + [new] + cols[4:]) + "\n", True


def main(paths):
    for path in paths:
        rows = open(path, encoding="utf-8").readlines()
        out, changed = [], 0
        for row in rows:
            new, hit = strip_row(row)
            out.append(new)
            if hit:
                changed += 1
                print(f"{path}: {row.rstrip()}  =>  {new.rstrip()}")
        if changed:
            open(path, "w", encoding="utf-8").writelines(out)
        print(f"{path}: {changed} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
