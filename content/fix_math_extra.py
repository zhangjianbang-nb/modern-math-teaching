#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extra KaTeX fixes for macros Qwen4 emits that KaTeX does not support.

Idempotent. Safe to run repeatedly after gen_body / repair passes.
"""
import glob
import os
import re

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out")

REPL = [
    # KaTeX has no \colim; \varinjlim is the supported spelling
    (r"\\colim(?![A-Za-z])", r"\\varinjlim"),
    # \bb is not a KaTeX macro
    (r"\\bb\{", r"\\mathbb{"),
    # \Square is not a KaTeX macro (lowercase \square is)
    (r"\\Square(?![A-Za-z])", r"\\square"),
    # \et shorthand for étale
    (r"\\et(?![A-Za-z])", r"\\text{ét}"),
    # double superscript in the Selmer/Taylor-Wiles exact sequence
    (r"H\^1_\{\\mathrm\{Sel\}\}\^\{TW\}", r"H^{1,TW}_{\\mathrm{Sel}}"),
    # Tate-Shafarevich group: KaTeX has no \Sha
    (r"\\Sha\b", r"\\text{Ш}"),
    # typo macro seen in generated text
    (r"\\subsetimes\b", r"\\subset"),
    # doubled superscript
    (r"\\mathbb\{R\}P\^\^2", r"\\mathbb{R}P^2"),
    # double subscripts
    (r"E_n_\*", r"E_{n,*}"),
    (r"S\^m_\\rho_\\delta", r"S^m_{\\rho,\\delta}"),
    (r"E_2\^\{s,w,t\}_\{\\mathrm\{MANSS\}\}", r"E_{2,\\mathrm{MANSS}}^{s,w,t}"),
    # missing backslashes before matrix environments
    (r"(?<!\\)begin\{pmatrix\}", r"\\begin{pmatrix}"),
    (r"(?<!\\)end\{pmatrix\}", r"\\end{pmatrix}"),
    (r"(?<!\\)begin\{bmatrix\}", r"\\begin{bmatrix}"),
    (r"(?<!\\)end\{bmatrix\}", r"\\end{bmatrix}"),
]

CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def main():
    nfiles = nrepl = 0
    for p in sorted(glob.glob(os.path.join(OUT, "**", "body*.html"), recursive=True)):
        s = open(p, encoding="utf-8").read()
        orig = s
        s = CTRL.sub("", s)
        for pat, rep in REPL:
            s, n = re.subn(pat, rep, s)
            nrepl += n
        if s != orig:
            open(p, "w", encoding="utf-8").write(s)
            nfiles += 1
    print(f"files changed: {nfiles}, replacements: {nrepl}")


if __name__ == "__main__":
    main()
