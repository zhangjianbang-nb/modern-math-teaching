#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compact audit of content/out against per-unit floors."""
import json
import os
import re
import sys

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out")
SPEC = os.path.join(RUN, "content", "specs")

FLOORS = {
    "papers": 30000, "algorithms": 25000, "theory": 25000, "directions": 40000,
    "stories": 120000, "book": 150000, "assessments": 12000, "appendix": 225000,
}


def vis(html):
    s = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", "", s)
    return len(re.sub(r"\s+", " ", s).strip())


def stats(html):
    return (vis(html), len(re.findall(r"\$\$.+?\$\$", html, flags=re.S)),
            len(re.findall(r"<table[^>]*>", html, flags=re.I)))


def body(kind, uid):
    d = os.path.join(OUT, kind, uid)
    if kind == "papers":
        return "".join(open(os.path.join(d, f), encoding="utf-8").read()
                       for f in ("body1.html", "body2.html")
                       if os.path.exists(os.path.join(d, f)))
    p = os.path.join(d, "body.html")
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def main():
    total = 0
    for kind, floor in FLOORS.items():
        if kind == "appendix":
            specs = [{"id": "appendix"}]
        else:
            specs = json.load(open(os.path.join(SPEC, kind + ".json"), encoding="utf-8"))
        ok = 0
        chars = 0
        shorts = []
        for s in specs:
            h = body(kind, s["id"])
            c, f, t = stats(h)
            chars += c
            if c >= floor:
                ok += 1
            else:
                shorts.append(f"{s['id']}:{c}")
        total += chars
        print(f"{kind:12s} {ok}/{len(specs)} OK  chars={chars}  floors={floor}")
        if shorts:
            print("   short:", ", ".join(shorts[:12]))
    print("TOTAL visible chars =", total)


if __name__ == "__main__":
    main()
