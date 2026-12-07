#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Count visible chars / formulas / tables / figures / placeholders for content HTML."""
import os
import re
import sys


def visible(html):
    s = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def main(paths):
    for p in paths:
        if not os.path.exists(p):
            print(f"{p}\tMISSING")
            continue
        html = open(p, encoding="utf-8").read()
        vis = visible(html)
        formulas = len(re.findall(r"\$\$.+?\$\$", html, flags=re.S))
        tables = len(re.findall(r"<table[^>]*>", html, flags=re.I))
        theads = len(re.findall(r"<thead", html, flags=re.I))
        ths = len(re.findall(r"<th[\s>]", html, flags=re.I))
        svgs = len(re.findall(r"<svg", html, flags=re.I))
        figs = len(re.findall(r"<figcaption", html, flags=re.I))
        phs = re.findall(r"<!--FIG:[a-z-]+-->", html)
        print(f"{p}\tchars={len(vis)}\tformulas={formulas}\ttables={tables}"
              f"\tthead={theads}\tth={ths}\tsvg={svgs}\tfigcap={figs}\tplaceholders={phs}")


if __name__ == "__main__":
    main(sys.argv[1:])
