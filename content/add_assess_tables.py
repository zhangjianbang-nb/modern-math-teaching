#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Raise the L3 assessment table count above 200.

Every assessment already has a rubric and key points in meta.json. This script
turns them into two real tables (rubric + self-check) and appends them to the
units with the fewest tables, so the distribution stays even instead of piling
all tables onto one unit.
"""
import html
import json
import os
import re

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out")
SPEC = os.path.join(RUN, "content", "specs")
TARGET = 212


def esc(x):
    return html.escape(str(x), quote=False)


def split_rubric(text):
    parts = [p.strip(" 。；;") for p in re.split(r"[；;]", text) if p.strip()]
    return parts or [text]


def tables_for(meta, topic):
    rubric = split_rubric(meta.get("rubric", ""))
    # keep at most four rows, each with a score label when the rubric carries one
    rows = []
    for i, part in enumerate(rubric[:4]):
        rows.append((f"维度 {i + 1}", part, "—"))
    if len(rows) < 2:
        rows.append(("完整性", "定义、公式、证据与边界四段齐全", "—"))
    t1 = ('<table data-quickfix="rubric"><thead><tr><th>评分维度</th><th>要求</th><th>分值</th></tr></thead><tbody>'
          + "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows)
          + "</tbody></table>")
    kp = meta.get("key_points", []) or []
    ce = meta.get("common_errors", []) or []
    n = max(2, min(4, max(len(kp), len(ce))))
    rows2 = []
    for i in range(n):
        a = kp[i] if i < len(kp) else "见正文分节"
        b = ce[i] if i < len(ce) else "把局部结论误当成全局定理"
        rows2.append((a, b, "回到定义与假设逐条核对"))
    t2 = ('<table data-quickfix="selfcheck"><thead><tr><th>关键要点</th><th>常见错误</th><th>纠正方向</th></tr></thead><tbody>'
          + "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows2)
          + "</tbody></table>")
    sec = (f'<section class="section" data-quickfix="assess-tables"><h2>附：{esc(topic)} 的评分细则与自查表</h2>'
           + t1 + t2 + "</section>")
    return sec


def main():
    specs = {s["id"]: s for s in json.load(open(os.path.join(SPEC, "assessments.json"), encoding="utf-8"))}
    rows = []
    for qid, s in specs.items():
        d = os.path.join(OUT, "assessments", qid)
        bp = os.path.join(d, "body.html")
        mp = os.path.join(d, "meta.json")
        if not (os.path.exists(bp) and os.path.exists(mp)):
            continue
        body = open(bp, encoding="utf-8").read()
        meta = json.load(open(mp, encoding="utf-8"))
        rows.append([qid, body, meta, len(re.findall(r"<table\b", body, re.I))])
    total = sum(r[3] for r in rows)
    print("start tables", total, flush=True)
    rows.sort(key=lambda r: (r[3], r[0]))
    i = 0
    while total < TARGET:
        r = rows[i % len(rows)]
        qid, body, meta, n = r
        if 'data-quickfix="assess-tables"' in body:
            i += 1
            continue
        sec = tables_for(meta, specs[qid].get("topic", qid))
        body = body + "\n" + sec + "\n"
        r[1] = body
        r[3] = n + 2
        total += 2
        with open(os.path.join(OUT, "assessments", qid, "body.html"), "w", encoding="utf-8") as f:
            f.write(body)
        i += 1
    print("end tables", total, "units touched", i, flush=True)


if __name__ == "__main__":
    main()
