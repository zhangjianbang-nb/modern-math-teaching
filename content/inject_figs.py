#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inject inline SVG figures into site/data/*.json at FIG placeholders.

Idempotent: removes previous <!--VIS:...--> blocks before re-injecting.
"""
import json
import os
import re

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RUN, "site", "data")
FONT = 14
LINE = 19


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def cw(ch):
    return FONT if ord(ch) > 0x2E7F else FONT * 0.55


def wrap(text, width):
    lines, cur, w = [], "", 0.0
    for ch in str(text):
        c = cw(ch)
        if w + c > width and cur:
            lines.append(cur)
            cur, w = ch, c
        else:
            cur += ch
            w += c
    if cur:
        lines.append(cur)
    return lines or [""]


def text_block(x, y, lines, anchor="middle", weight="normal", size=FONT, fill="#1f2937"):
    out = []
    for i, ln in enumerate(lines):
        out.append(f'<text x="{x:.1f}" y="{y + i*LINE:.1f}" text-anchor="{anchor}" '
                   f'font-family="system-ui,-apple-system,PingFang SC,sans-serif" '
                   f'font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(ln)}</text>')
    return "\n".join(out)


def box(x, y, w, lines, fill="#eef2ff", stroke="#4f46e5", rx=8):
    h = len(lines) * LINE + 14
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>\n'
            + text_block(x + w / 2, y + 16, lines)), h


def arrow(x1, y1, x2, y2, mid, color="#64748b"):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="1.6" marker-end="url(#ar{mid})"/>')


def svg_open(h, mid):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {h}" role="img">\n'
            f'<defs><marker id="ar{mid}" viewBox="0 0 10 10" refX="9" refY="5" '
            f'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M 0 0 L 10 5 L 0 10 z" fill="#64748b"/></marker></defs>\n'
            f'<rect x="0" y="0" width="760" height="{h}" fill="#fbfcff"/>')


def svg_close():
    return "</svg>"


def fig(svg, caption):
    return ('<figure class="figure diagram">\n' + svg + '\n<figcaption>' + esc(caption)
            + '</figcaption>\n</figure>')


def flow_v(title, steps, subs, caption, mid):
    n = len(steps)
    h = 40 + n * 84 + 20
    parts = [svg_open(h, mid)]
    parts.append(text_block(380, 24, [title], weight="600", size=15, fill="#312e81"))
    y = 38
    for i, (st, sub) in enumerate(zip(steps, subs)):
        lines = wrap(f"{i+1}. {st}", 560)
        b, bh = box(100, y, 560, lines)
        parts.append(b)
        if sub:
            parts.append(text_block(380, y + bh + 15, wrap(sub, 520), size=12, fill="#475569"))
        if i < n - 1:
            parts.append(arrow(380, y + bh + (24 if sub else 6), 380, y + 84 - 4, mid))
        y += 84
    parts.append(svg_close())
    return fig("\n".join(parts), caption)


def evidence(title, datasets, baselines, results, limits, caption, mid):
    cols = [("验证对象 / 数据", datasets, "#e0f2fe", "#0284c7"),
            ("对照 / 基线", baselines, "#fef3c7", "#b45309"),
            ("结果 / 证据", [results], "#dcfce7", "#15803d"),
            ("边界 / 失效", [limits], "#fee2e2", "#b91c1c")]
    n = max(len(c[1]) for c in cols)
    h = 70 + n * 46 + 30
    parts = [svg_open(h, mid)]
    parts.append(text_block(380, 24, [title], weight="600", size=15, fill="#312e81"))
    w = 172
    for i, (label, items, fill, stroke) in enumerate(cols):
        x = 12 + i * 186
        parts.append(text_block(x + w / 2, 52, [label], weight="600", size=12, fill=stroke))
        y = 62
        for it in items:
            lines = wrap(it, w - 18)
            b, bh = box(x, y, w, lines, fill, stroke)
            parts.append(b)
            y += bh + 6
    parts.append(svg_close())
    return fig("\n".join(parts), caption)


def chain_h(title, items, caption, mid):
    n = len(items)
    w = (760 - 20 - (n - 1) * 22) / n
    h = 110
    parts = [svg_open(h, mid)]
    parts.append(text_block(380, 24, [title], weight="600", size=15, fill="#312e81"))
    for i, it in enumerate(items):
        x = 10 + i * (w + 22)
        lines = wrap(it, w - 14)
        b, bh = box(x, 40, w, lines, "#eef2ff", "#4f46e5")
        parts.append(b)
        if i < n - 1:
            parts.append(arrow(x + w, 40 + bh / 2, x + w + 18, 40 + bh / 2, mid))
    parts.append(svg_close())
    return fig("\n".join(parts), caption)


def prereq(title, prereqs, current, caption, mid):
    n = max(1, len(prereqs))
    h = 60 + 80 + 30
    parts = [svg_open(h, mid)]
    parts.append(text_block(380, 24, [title], weight="600", size=15, fill="#312e81"))
    if prereqs:
        w = (760 - 20 - (n - 1) * 20) / n
        for i, p in enumerate(prereqs):
            x = 10 + i * (w + 20)
            lines = wrap(p, w - 14)
            b, bh = box(x, 42, w, lines, "#fef3c7", "#b45309")
            parts.append(b)
            parts.append(arrow(x + w / 2, 42 + bh, 380, 118, mid))
    else:
        parts.append(text_block(380, 70, ["入口卡：无先修"], size=12, fill="#64748b"))
        parts.append(arrow(380, 82, 380, 118, mid))
    lines = wrap(current, 600)
    b, bh = box(80, 120, 600, lines, "#eef2ff", "#4f46e5")
    parts.append(b)
    parts.append(svg_close())
    return fig("\n".join(parts), caption)


def direction_map(title, question, techs, papers, caption, mid):
    n = max(len(techs), len(papers))
    h = 70 + n * 54 + 20
    parts = [svg_open(h, mid)]
    parts.append(text_block(380, 24, [title], weight="600", size=15, fill="#312e81"))
    qlines = wrap(question, 180)
    b, bh = box(10, 50, 190, qlines, "#fef3c7", "#b45309")
    parts.append(b)
    parts.append(text_block(105, 50 + bh + 14, ["核心问题"], size=11, fill="#b45309"))
    for i in range(n):
        y = 48 + i * 54
        if i < len(techs):
            lines = wrap(techs[i], 200)
            b, bh = box(240, y, 220, lines, "#e0f2fe", "#0284c7")
            parts.append(b)
            parts.append(arrow(200, y + bh / 2, 236, y + bh / 2, mid))
        if i < len(papers):
            lines = wrap(papers[i], 220)
            b, bh = box(520, y, 230, lines, "#dcfce7", "#15803d")
            parts.append(b)
            parts.append(arrow(460, y + bh / 2, 516, y + bh / 2, mid))
    parts.append(svg_close())
    return fig("\n".join(parts), caption)


def story_map(title, acts, caption, mid):
    n = len(acts)
    h = 60 + n * 66 + 20
    parts = [svg_open(h, mid)]
    parts.append(text_block(380, 24, [title], weight="600", size=15, fill="#312e81"))
    y = 40
    for i, a in enumerate(acts):
        lines = wrap(a, 600)
        b, bh = box(80, y, 600, lines, "#f5f3ff" if i % 2 == 0 else "#eef2ff", "#7c3aed")
        parts.append(b)
        parts.append(text_block(42, y + 18, [f"{i+1}"], weight="700", size=16, fill="#7c3aed"))
        if i < n - 1:
            parts.append(arrow(380, y + bh + 2, 380, y + 64, mid))
        y += 66
    parts.append(svg_close())
    return fig("\n".join(parts), caption)


def book_map(title, parts, caption, mid):
    n = len(parts)
    w = (760 - 20 - (n - 1) * 18) / n
    h = 140
    parts_svg = [svg_open(h, mid)]
    parts_svg.append(text_block(380, 24, [title], weight="600", size=15, fill="#312e81"))
    for i, p in enumerate(parts):
        x = 10 + i * (w + 18)
        lines = wrap(p, w - 14)
        b, bh = box(x, 44, w, lines, "#eef2ff", "#4f46e5")
        parts_svg.append(b)
        if i < n - 1:
            parts_svg.append(arrow(x + w, 44 + bh / 2, x + w + 14, 44 + bh / 2, mid))
    parts_svg.append(svg_close())
    return fig("\n".join(parts_svg), caption)


def appendix_structure(title, sections, caption, mid):
    cols, rows = 3, 5
    h = 60 + rows * 56 + 20
    parts = [svg_open(h, mid)]
    parts.append(text_block(380, 24, [title], weight="600", size=15, fill="#312e81"))
    for i, s in enumerate(sections[:15]):
        c, r = i % cols, i // cols
        x, y = 12 + c * 248, 44 + r * 56
        lines = wrap(f"{i+1}. {s}", 220)
        b, bh = box(x, y, 236, lines, "#f8fafc", "#94a3b8")
        parts.append(b)
    parts.append(svg_close())
    return fig("\n".join(parts), caption)


def replace_placeholder(html, placeholder, figure, uid):
    block = f"<!--VIS:{uid}:start-->\n{figure}\n<!--VIS:{uid}:end-->"
    if placeholder in html:
        return html.replace(placeholder, block, 1)
    return html + "\n" + block


def clean_old(html):
    return re.sub(r"<!--VIS:[^:]+:start-->.*?<!--VIS:[^:]+:end-->", "", html, flags=re.S)


def inject_papers(papers):
    for i, p in enumerate(papers):
        html = clean_old(p.get("long_html", ""))
        cap = f"图 1 · 方法流水线：依据 papers.json 的 pipeline 字段绘制，非论文原图。"
        svg = flow_v("方法流水线", p.get("pipeline", []),
                     [""] * len(p.get("pipeline", [])), cap, i * 2 + 1)
        html = replace_placeholder(html, "<!--FIG:pipeline-->", svg, p["id"] + "-pipe")
        ex = p.get("experiments", {})
        cap2 = f"图 2 · 证据链：依据 papers.json 的 experiments 字段绘制，非论文原图。"
        svg2 = evidence("证据链：对象 → 对照 → 结果 → 边界",
                        ex.get("datasets", []), ex.get("baselines", []),
                        ex.get("results", ""), ex.get("limits", ""), cap2, i * 2 + 2)
        html = replace_placeholder(html, "<!--FIG:evidence-->", svg2, p["id"] + "-ev")
        p["long_html"] = html


def inject_algorithms(rows):
    for i, a in enumerate(rows):
        html = clean_old(a.get("long_html", ""))
        cap = f"图 1 · 执行流程：依据 algorithms.json 的 flow 字段绘制，非论文原图。"
        svg = flow_v("执行流程", a.get("flow", []), [""] * len(a.get("flow", [])), cap, 1000 + i)
        a["long_html"] = replace_placeholder(html, "<!--FIG:flow-->", svg, a["id"] + "-flow")


def inject_theory(rows, by_id):
    for i, t in enumerate(rows):
        html = clean_old(t.get("long_html", ""))
        names = [by_id.get(x, {}).get("title", x) for x in t.get("prereq", [])]
        cap = f"图 1 · 先修关系：依据 theory.json 的 prereq 字段绘制，非论文原图。"
        svg = prereq("先修关系", names, t.get("title", ""), cap, 2000 + i)
        t["long_html"] = replace_placeholder(html, "<!--FIG:prereq-->", svg, t["id"] + "-pre")


def inject_directions(rows, paper_by_id):
    for i, d in enumerate(rows):
        html = clean_old(d.get("long_html", ""))
        techs = d.get("core_tech", [])
        papers = [paper_by_id.get(x, {}).get("title_zh", x) for x in d.get("key_papers", [])]
        cap = f"图 1 · 问题→技术→论文：依据 directions.json 与 papers.json 绘制，非论文原图。"
        svg = direction_map(d.get("name", ""), d.get("question", ""), techs, papers, cap, 3000 + i)
        d["long_html"] = replace_placeholder(html, "<!--FIG:map-->", svg, d["id"] + "-map")


def inject_stories(rows):
    for i, s in enumerate(rows):
        html = clean_old(s.get("long_html", ""))
        acts = [p.get("act", "") + "：" + p.get("text", "") for p in s.get("plot", [])]
        cap = f"图 1 · 故事地图：依据 stories.json 的 plot 字段绘制，非论文原图。"
        svg = story_map(s.get("title", ""), acts, cap, 4000 + i)
        s["long_html"] = replace_placeholder(html, "<!--FIG:story-map-->", svg, s["id"] + "-map")


def inject_book(book):
    for i, sec in enumerate(book.get("sections", [])):
        html = clean_old(sec.get("html", ""))
        cap = f"图 1 · 本章流程：依据 book.json 的 flow 字段绘制，非论文原图。"
        svg = flow_v("本章流程", ["问题", "机制", "论文串讲", "边界与未来"],
                     [""] * 4, cap, 5000 + i * 2)
        html = replace_placeholder(html, "<!--FIG:chapter-flow-->", svg, sec["id"] + "-flow")
        cap2 = f"图 2 · 本章结构：依据 book.json 的 parts 字段绘制，非论文原图。"
        svg2 = book_map("本章四部分", ["历史与问题", "核心机制", "论文/算法串讲", "争议与未来"],
                        cap2, 5000 + i * 2 + 1)
        html = replace_placeholder(html, "<!--FIG:chapter-map-->", svg2, sec["id"] + "-map")
        sec["html"] = html


def inject_appendix(app):
    html = clean_old(app.get("long_html", ""))
    cap = "图 1 · 附录结构：依据 appendix 的 15 节目录绘制，非论文原图。"
    sections = ["年表", "术语", "论文索引", "算法索引", "理论索引", "符号表", "阅读路线",
                "常见误读", "开放问题", "人物学派", "参考书", "写作规范", "证明检查",
                "数值实验", "全站导航"]
    svg = appendix_structure("附录结构", sections, cap, 6000)
    app["long_html"] = replace_placeholder(html, "<!--FIG:structure-->", svg, "appendix-structure")


def main():
    files = {}
    for k in ["papers", "algorithms", "theory", "directions", "stories", "assessments",
              "book", "appendix"]:
        p = os.path.join(DATA, k + ".json")
        if os.path.exists(p):
            files[k] = json.load(open(p, encoding="utf-8"))
    paper_by_id = {p["id"]: p for p in files.get("papers", [])}
    theory_by_id = {t["id"]: t for t in files.get("theory", [])}
    if "papers" in files:
        inject_papers(files["papers"])
    if "algorithms" in files:
        inject_algorithms(files["algorithms"])
    if "theory" in files:
        inject_theory(files["theory"], theory_by_id)
    if "directions" in files:
        inject_directions(files["directions"], paper_by_id)
    if "stories" in files:
        inject_stories(files["stories"])
    if "book" in files:
        inject_book(files["book"])
    if "appendix" in files:
        inject_appendix(files["appendix"])
    for k, v in files.items():
        with open(os.path.join(DATA, k + ".json"), "w", encoding="utf-8") as f:
            json.dump(v, f, ensure_ascii=False, indent=1)
    print("figures injected:", {k: len(v) if isinstance(v, list) else "obj" for k, v in files.items()})


if __name__ == "__main__":
    main()
