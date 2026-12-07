#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Post-process all body HTML: replace Unicode math chars outside math with LaTeX."""
import os
import re
import sys

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out")

REPL = {
    "θ": r"\theta", "Σ": r"\Sigma", "−": "-", "∼": r"\sim", "⇒": r"\Rightarrow",
    "⟨": r"\langle", "⟩": r"\rangle", "∑": r"\sum", "∫": r"\int", "∂": r"\partial",
    "∇": r"\nabla", "≤": r"\le", "≥": r"\ge", "≠": r"\ne", "∞": r"\infty",
    "±": r"\pm", "×": r"\times", "÷": r"\div", "∈": r"\in", "∉": r"\notin",
    "⊂": r"\subset", "⊃": r"\supset", "∪": r"\cup", "∩": r"\cap",
    "→": r"\to", "←": r"\leftarrow", "↔": r"\leftrightarrow", "⇔": r"\Leftrightarrow",
    "≅": r"\cong", "⊗": r"\otimes", "⊕": r"\oplus", "∅": r"\varnothing",
    "ℂ": r"\mathbb{C}", "ℤ": r"\mathbb{Z}", "ℚ": r"\mathbb{Q}",
    "ℝ": r"\mathbb{R}", "ℕ": r"\mathbb{N}",
    "π": r"\pi", "φ": r"\varphi", "λ": r"\lambda", "μ": r"\mu",
    "α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta",
    "ε": r"\varepsilon", "ω": r"\omega",
}


def sanitize(text):
    parts = re.split(r"(\$\$.*?\$\$|\$[^$\n]*\$)", text, flags=re.S)
    changed = 0
    for i in range(0, len(parts), 2):
        seg = parts[i]
        for ch, rep in REPL.items():
            if ch in seg:
                changed += seg.count(ch)
                seg = seg.replace(ch, "$" + rep + "$")
        parts[i] = seg
    return "".join(parts), changed


def main():
    total = 0
    for root, _, files in os.walk(OUT):
        for fn in files:
            if not (fn.startswith("body") and fn.endswith(".html")):
                continue
            p = os.path.join(root, fn)
            text = open(p, encoding="utf-8").read()
            new, n = sanitize(text)
            if n:
                open(p, "w", encoding="utf-8").write(new)
                total += n
                print(p, "replaced", n)
    print("total replaced", total)


if __name__ == "__main__":
    main()
