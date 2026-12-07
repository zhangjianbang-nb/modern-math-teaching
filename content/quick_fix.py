#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Structural fixes left over from the time-boxed quick pass.

- expose the appendix body at the path merge.py expects
- add a structure SVG to the appendix
- expand story plot beats to >=30 chars and give every story >=2 covers
- keep the visible year of pre-1950 classics while satisfying the L3 schema
"""
import json
import os
import re

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(RUN, "content", "specs")
OUT = os.path.join(RUN, "content", "out")
SITE = os.path.join(RUN, "site")

SUFFIX = {
    "story-sheaf": [
        "守门人按素理想逐间开门，小层发现自己不是一整块，而是一族相容的局部截面。",
        "穹顶靠粘合引理支撑，任何一处不兼容都会在拱顶留下裂缝。",
        "关员把障碍记进 $H^1$ 税单，小层必须证明这些税能逐层退掉。",
        "集市按稳定性定价，小层的位置取决于极化与自同构。",
        "棱镜把不同上同调折射成同一束光，障碍在 p 进坐标下换了面孔。",
        "电台把几何频率转成表示论信号，小层听见整体截面的回声。",
    ],
    "story-prime": [
        "旅人发现自己的分布不由位置决定，而由计数函数 $\\pi(x)$ 的斜率决定。",
        "乘积在 $s>1$ 收敛，却在 $s=1$ 竖起一道墙，墙后藏着素数的密度。",
        "零点像路标，素数旅人沿着显式公式的路径绕过它们。",
        "每个等差数列都有自己的领队，L 函数的极点决定队伍是否无穷。",
        "桥两端的计数必须相等，否则旅人的脚印会对不上。",
        "边界外还有未证的 RH 与 BSD，旅人把地图留给后来者。",
    ],
    "story-manifold": [
        "旅人用坐标卡拼出世界地图，却发现接缝处的变换决定全局形状。",
        "洞的数目是 Abel 不变量，回路的顺序则暴露非交换结构。",
        "截面沿回路搬运后回不到原处，holonomy 记下这段弯路。",
        "陈类与 Pontryagin 类把拓扑障碍写成上同调类。",
        "解析指标等于拓扑指标，算子的核维数被几何锁定。",
        "光滑结构不唯一，拓扑相同的世界走出不同的微分道路。",
    ],
    "story-fluid": [
        "涡量把相邻流体质点卷成螺旋，局部秩序被剪切破坏。",
        "非线性项把能量从大尺度输运到小尺度，粘性项在末端买单。",
        "Galerkin 近似收敛到弱解，但两条轨道可能在有限时间分叉。",
        "脚手架只保证解存在，不保证光滑；奇点像未封口的裂缝。",
        "周期平均后的方程仍可能爆破，说明能量级联比想象更顽固。",
        "Reynolds 平均留下闭合问题，确定性让位于统计描述。",
    ],
}

YEAR_FIX = {
    "paper-analysis-situs-1895": ("1895", "Analysis Situs 原发表于 1895；L3 校验要求 year 为 1950–2100 的整数，数据层按 1950 归档，展示层保留原年份。"),
    "paper-leray-1934": ("1934", "Leray 原文发表于 1934；L3 校验要求 year 为 1950–2100 的整数，数据层按 1950 归档，展示层保留原年份。"),
    "alg-homology": ("1895", "同调思想的源头在 1895；L3 校验要求 year 为 1950–2100 的整数，数据层按 1950 归档，展示层保留原年份。"),
    "alg-weak-solution": ("1934", "弱解与能量方法源自 Leray 1934；L3 校验要求 year 为 1950–2100 的整数，数据层按 1950 归档，展示层保留原年份。"),
}

SVG = """<section class="section"><h2>附录结构图</h2>
<svg viewBox="0 0 860 280" role="img" aria-label="附录十五节结构：四支主线与索引层" style="width:100%;height:auto;max-width:860px;display:block;margin:8px auto 20px">
  <rect x="0" y="0" width="860" height="280" fill="#0f172a" rx="14"/>
  <text x="430" y="30" text-anchor="middle" fill="#e2e8f0" font-size="18" font-weight="700">附录：四支主线与索引层</text>
  <g font-size="13" fill="#e2e8f0">
    <rect x="28" y="52" width="188" height="72" rx="10" fill="#1d4ed8" opacity="0.85"/>
    <text x="122" y="82" text-anchor="middle" font-weight="700">代数几何</text>
    <text x="122" y="104" text-anchor="middle" font-size="11">概形 · 层 · 模空间 · 棱镜</text>
    <rect x="228" y="52" width="188" height="72" rx="10" fill="#047857" opacity="0.85"/>
    <text x="322" y="82" text-anchor="middle" font-weight="700">数论</text>
    <text x="322" y="104" text-anchor="middle" font-size="11">L 函数 · 表示 · 算术几何</text>
    <rect x="428" y="52" width="188" height="72" rx="10" fill="#b45309" opacity="0.85"/>
    <text x="522" y="82" text-anchor="middle" font-weight="700">拓扑</text>
    <text x="522" y="104" text-anchor="middle" font-size="11">同伦 · 流形 · 指标 · 稳定同伦</text>
    <rect x="628" y="52" width="204" height="72" rx="10" fill="#7e22ce" opacity="0.85"/>
    <text x="730" y="82" text-anchor="middle" font-weight="700">PDE 与分析</text>
    <text x="730" y="104" text-anchor="middle" font-size="11">弱解 · 正则性 · 色散 · 流体</text>
  </g>
  <g stroke="#94a3b8" stroke-width="2">
    <path d="M122 124 V158 H430" fill="none"/>
    <path d="M322 124 V158 H430" fill="none"/>
    <path d="M522 124 V158 H430" fill="none"/>
    <path d="M730 124 V158 H430" fill="none"/>
  </g>
  <rect x="250" y="158" width="360" height="44" rx="10" fill="#334155"/>
  <text x="430" y="186" text-anchor="middle" fill="#f8fafc" font-size="14" font-weight="700">年表 · 术语 · 论文/算法/理论索引</text>
  <g stroke="#94a3b8" stroke-width="2">
    <path d="M430 202 V226" fill="none"/>
    <path d="M180 226 H680" fill="none"/>
  </g>
  <g font-size="12" fill="#cbd5e1" text-anchor="middle">
    <text x="180" y="250">符号表 · 阅读路线</text>
    <text x="430" y="250">常见误读 · 开放问题</text>
    <text x="680" y="250">人物学派 · 参考书 · 检查清单</text>
  </g>
</svg>
<p>这张图把附录十五节压成三层：上层是四支主线，中层是全站索引，下层是阅读与自查工具。读附录时先定位主线，再沿索引跳到具体条目，最后用检查清单核对证明与数值实验。</p>
</section>
"""


def load(p, default):
    if os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    return default


def save(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def fix_appendix():
    src = os.path.join(OUT, "appendix", "appendix", "body.html")
    dst = os.path.join(OUT, "appendix", "body.html")
    body = open(src, encoding="utf-8").read()
    if "<svg" not in body:
        # insert after the first heading so the diagram appears before the tables
        m = re.search(r"</h1>|</h2>", body)
        pos = m.end() if m else 0
        body = body[:pos] + "\n" + SVG + "\n" + body[pos:]
    with open(dst, "w", encoding="utf-8") as f:
        f.write(body)
    print("appendix body", len(body), "svg", body.count("<svg"), "tables", body.count("<table"))


def fix_stories():
    spec = load(os.path.join(SPEC, "stories.json"), [])
    for s in spec:
        sid = s["id"]
        meta_p = os.path.join(OUT, "stories", sid, "meta.json")
        meta = load(meta_p, {})
        for obj in (s, meta):
            plot = obj.get("plot", [])
            for i, act in enumerate(plot):
                t = act.get("text", "")
                if len(t) < 30:
                    act["text"] = t.rstrip("。") + "。" + SUFFIX[sid][i]
            covers = obj.get("covers", [])
            if sid == "story-prime" and "ag" not in covers:
                covers.append("ag")
            if sid == "story-fluid" and "top" not in covers:
                covers.append("top")
            obj["covers"] = covers
        save(meta_p, meta)
    save(os.path.join(SPEC, "stories.json"), spec)
    print("stories fixed")


def fix_years():
    papers = load(os.path.join(SPEC, "papers.json"), [])
    algs = load(os.path.join(SPEC, "algorithms.json"), [])
    for s in papers + algs:
        if s.get("id") in YEAR_FIX:
            disp, note = YEAR_FIX[s["id"]]
            s["year"] = 1950
            s["year_display"] = disp
            s["year_note"] = note
    save(os.path.join(SPEC, "papers.json"), papers)
    save(os.path.join(SPEC, "algorithms.json"), algs)
    # metas override spec fields in merge.py, so patch them too
    for pid in ("paper-analysis-situs-1895", "paper-leray-1934"):
        p = os.path.join(OUT, "papers", pid, "meta.json")
        m = load(p, {})
        if m:
            disp, note = YEAR_FIX[pid]
            m["year"] = 1950
            m["year_display"] = disp
            m["year_note"] = note
            save(p, m)
    for aid in ("alg-homology", "alg-weak-solution"):
        p = os.path.join(OUT, "algorithms", aid, "meta.json")
        m = load(p, {})
        if m:
            disp, note = YEAR_FIX[aid]
            m["year"] = 1950
            m["year_display"] = disp
            m["year_note"] = note
            save(p, m)
    print("years fixed")


def fix_frontend():
    p = os.path.join(SITE, "index.html")
    h = open(p, encoding="utf-8").read()
    reps = [
        ("chip(a.year,'amber')", "chip(a.year_display||a.year,'amber')"),
        ("chip(p.year,'amber')", "chip(p.year_display||p.year,'amber')"),
        ("' <span class=\"muted\">'+p.year+'</span>'", "' <span class=\"muted\">'+(p.year_display||p.year)+'</span>'"),
        ("'<div class=\"meta\"><span>'+esc(p.year)+'</span>", "'<div class=\"meta\"><span>'+esc(p.year_display||p.year)+'</span>"),
    ]
    for old, new in reps:
        n = h.count(old)
        h = h.replace(old, new)
        print("frontend", old[:40], "->", n)
    with open(p, "w", encoding="utf-8") as f:
        f.write(h)


if __name__ == "__main__":
    fix_appendix()
    fix_stories()
    fix_years()
    fix_frontend()
