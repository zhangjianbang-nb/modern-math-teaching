#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate content/out units against WRITING_GUIDE targets. Read-only."""
import json
import os
import re
import sys

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out")
SPEC = os.path.join(RUN, "content", "specs")

UNICODE_MATH = set("θΣ−∼⇒⟨⟩∑∫∂∇≤≥≠∞±×÷∈∉⊂⊃∪∩")


def visible(html):
    s = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def read(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def check_html(label, html, target, min_formulas, min_tables, placeholders):
    vis = visible(html)
    formulas = len(re.findall(r"\$\$.+?\$\$", html, flags=re.S))
    tables = len(re.findall(r"<table[^>]*>", html, flags=re.I))
    th = len(re.findall(r"<th[\s>]", html, flags=re.I)) + len(re.findall(r"<thead", html, flags=re.I))
    bad = [c for c in UNICODE_MATH if c in html]
    ph = {p: html.count(p) for p in placeholders}
    issues = []
    if len(vis) < target:
        issues.append(f"chars {len(vis)} < {target}")
    if formulas < min_formulas:
        issues.append(f"formulas {formulas} < {min_formulas}")
    if tables < min_tables:
        issues.append(f"tables {tables} < {min_tables}")
    if th < min_tables:
        issues.append(f"th/thead {th} < {min_tables}")
    if bad:
        issues.append("unicode-math " + "".join(bad))
    for p, n in ph.items():
        if n != 1:
            issues.append(f"placeholder {p} count={n}")
    return issues, len(vis), formulas, tables


def need(obj, key, n=1):
    v = obj.get(key)
    if isinstance(v, str):
        return len(v.strip()) >= n
    if isinstance(v, list):
        return len(v) >= n
    return v is not None


def main():
    problems = []
    specs = {k: json.load(open(os.path.join(SPEC, k + ".json"), encoding="utf-8"))
             for k in ["papers", "algorithms", "theory", "directions", "stories", "book", "assessments"]}
    total = 0
    # papers
    for s in specs["papers"]:
        d = os.path.join(OUT, "papers", s["id"])
        meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8")) if os.path.exists(os.path.join(d, "meta.json")) else {}
        b1, b2 = read(os.path.join(d, "body1.html")), read(os.path.join(d, "body2.html"))
        total += len(visible(b1 + b2))
        i1, c1, f1, t1 = check_html(s["id"] + ".p1", b1, 15000, 3, 3, ["<!--FIG:pipeline-->"])
        i2, c2, f2, t2 = check_html(s["id"] + ".p2", b2, 15000, 3, 3, ["<!--FIG:evidence-->"])
        for k in ["background", "problem", "core_idea", "architecture", "formula", "training", "walkthrough", "pseudocode", "impact", "summary"]:
            if not need(meta, k, 20):
                problems.append(f"{s['id']}: meta.{k} missing/short")
        if not isinstance(meta.get("experiments"), dict) or not meta["experiments"].get("datasets"):
            problems.append(f"{s['id']}: meta.experiments missing")
        problems += [f"{s['id']}: {x}" for x in i1 + i2]
    # algorithms
    for s in specs["algorithms"]:
        d = os.path.join(OUT, "algorithms", s["id"])
        meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8")) if os.path.exists(os.path.join(d, "meta.json")) else {}
        body = read(os.path.join(d, "body.html"))
        total += len(visible(body))
        iss, c, f, t = check_html(s["id"], body, 25000, 3, 4, ["<!--FIG:flow-->"])
        for k in ["problem", "idea", "how", "formula"]:
            if not need(meta, k, 20):
                problems.append(f"{s['id']}: meta.{k} missing/short")
        if len(meta.get("flow", [])) < 3:
            problems.append(f"{s['id']}: flow <3")
        problems += [f"{s['id']}: {x}" for x in iss]
    # theory
    for s in specs["theory"]:
        d = os.path.join(OUT, "theory", s["id"])
        meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8")) if os.path.exists(os.path.join(d, "meta.json")) else {}
        body = read(os.path.join(d, "body.html"))
        total += len(visible(body))
        iss, c, f, t = check_html(s["id"], body, 25000, 3, 4, ["<!--FIG:prereq-->"])
        for k in ["plain", "definition", "formula", "derivation", "example", "pseudocode"]:
            if not need(meta, k, 25):
                problems.append(f"{s['id']}: meta.{k} missing/short")
        problems += [f"{s['id']}: {x}" for x in iss]
    # directions
    for s in specs["directions"]:
        d = os.path.join(OUT, "directions", s["id"])
        body = read(os.path.join(d, "body.html"))
        total += len(visible(body))
        iss, c, f, t = check_html(s["id"], body, 40000, 0, 5, ["<!--FIG:map-->"])
        problems += [f"{s['id']}: {x}" for x in iss]
    # stories
    for s in specs["stories"]:
        d = os.path.join(OUT, "stories", s["id"])
        body = read(os.path.join(d, "body.html"))
        total += len(visible(body))
        iss, c, f, t = check_html(s["id"], body, 120000, 0, 6, ["<!--FIG:story-map-->"])
        problems += [f"{s['id']}: {x}" for x in iss]
    # book
    for s in specs["book"]:
        d = os.path.join(OUT, "book", s["id"])
        body = read(os.path.join(d, "body.html"))
        total += len(visible(body))
        iss, c, f, t = check_html(s["id"], body, 150000, 6, 8,
                                  ["<!--FIG:chapter-flow-->", "<!--FIG:chapter-map-->"])
        problems += [f"{s['id']}: {x}" for x in iss]
    # assessments
    for s in specs["assessments"]:
        d = os.path.join(OUT, "assessments", s["id"])
        meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8")) if os.path.exists(os.path.join(d, "meta.json")) else {}
        body = read(os.path.join(d, "body.html"))
        total += len(visible(body))
        iss, c, f, t = check_html(s["id"], body, 12000, 4, 4, [])
        for k in ["question", "answer", "explanation", "rubric"]:
            if not need(meta, k, 15):
                problems.append(f"{s['id']}: meta.{k} missing/short")
        problems += [f"{s['id']}: {x}" for x in iss]
    # appendix
    app = read(os.path.join(OUT, "appendix", "body.html"))
    total += len(visible(app))
    iss, c, f, t = check_html("appendix", app, 225000, 0, 30, ["<!--FIG:structure-->"])
    problems += [f"appendix: {x}" for x in iss]
    print(f"TOTAL visible chars = {total}")
    print(f"PROBLEMS = {len(problems)}")
    for p in problems:
        print(" -", p)


if __name__ == "__main__":
    main()
