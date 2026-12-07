#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fix systematic display-math artifacts in generated bodies.

Qwen4 often emits `...$$$$` (closing $$ plus a stray opening $$) before a
paragraph. KaTeX then treats the following prose as display math. Collapse any
run of 4+ dollars that is followed by whitespace + an HTML tag to a single `$$`.
Also close an odd trailing `$$` / `$` left by max-token truncation.
"""
import glob
import os
import re

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out")


def fix(html):
    before = html
    # closing $$ + stray opening $$ before a block tag
    html = re.sub(r"\${4,}(?=\s*<)", "$$", html)
    # same at end of file
    html = re.sub(r"\${4,}\s*$", "$$", html)
    return html, html != before


def balance(html):
    """Close an odd delimiter only when the *tail* ends inside math."""
    tail = re.sub(r"<[^>]+>", "", html[-2000:])
    # remove complete display blocks from the tail before counting inline dollars
    tail_no_display = re.sub(r"\$\$[\s\S]{1,6000}?\$\$", " ", tail)
    if tail_no_display.count("$") % 2:
        return html.rstrip() + "$\n", True
    if tail.count("$$") % 2:
        return html.rstrip() + "\n$$\n", True
    return html, False


def main():
    nfix = nbal = 0
    for p in sorted(glob.glob(os.path.join(OUT, "**", "body*.html"), recursive=True)):
        html = open(p, encoding="utf-8").read()
        html, c1 = fix(html)
        html, c2 = balance(html)
        if c1 or c2:
            open(p, "w", encoding="utf-8").write(html)
            nfix += c1
            nbal += c2
            print(os.path.relpath(p, OUT), "collapse" if c1 else "", "balance" if c2 else "")
    print("files fixed:", nfix, "balanced:", nbal)


if __name__ == "__main__":
    main()
