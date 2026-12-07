#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exit 0 only when all 47 paper units have both body files above 15k visible chars."""
import json
import os
import re
import sys

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(RUN, "content", "specs", "papers.json")
OUT = os.path.join(RUN, "content", "out", "papers")
TAG = re.compile(r"<[^>]+>")
CODE = re.compile(r"<(script|style)[\s\S]*?</\1>", re.I)


def visible(html):
    t = CODE.sub(" ", html)
    t = TAG.sub("", t)
    return len(re.sub(r"\s+", " ", t).strip())


specs = json.load(open(SPEC, encoding="utf-8"))
done = 0
missing = []
for s in specs:
    d = os.path.join(OUT, s["id"])
    ok = True
    for f in ("body1.html", "body2.html"):
        p = os.path.join(d, f)
        if not os.path.exists(p) or visible(open(p, encoding="utf-8").read()) < 15000:
            ok = False
    if ok:
        done += 1
    else:
        missing.append(s["id"])
print(f"{done}/{len(specs)} papers complete")
if missing:
    print("missing:", ", ".join(missing[:8]))
sys.exit(0 if done == len(specs) else 1)
