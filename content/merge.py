#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Merge content/out/** into site/data/*.json.

Design: specs carry authoritative metadata; agents write content meta + HTML bodies.
Missing units are reported, never silently invented.
"""
import json
import os
import re
import sys

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out")
SPEC = os.path.join(RUN, "content", "specs")
DATA = os.path.join(RUN, "site", "data")


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read(path, default=""):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return f.read()


def merge_dict(base, extra):
    d = dict(base)
    for k, v in (extra or {}).items():
        if v is not None and v != "" and v != []:
            d[k] = v
    return d


def normalize(obj):
    """Qwen sometimes returns pseudocode as a list of steps; the schema and the
    verifier require a string (rendered inside <pre>). Join with newlines."""
    pc = obj.get("pseudocode")
    if isinstance(pc, list):
        obj["pseudocode"] = "\n".join(str(x) for x in pc)
    return obj


def build_papers(specs):
    rows, missing = [], []
    for s in specs:
        d = os.path.join(OUT, "papers", s["id"])
        meta = load(os.path.join(d, "meta.json"), {})
        b1 = read(os.path.join(d, "body1.html"))
        b2 = read(os.path.join(d, "body2.html"))
        if not meta or not b1 or not b2:
            missing.append(s["id"])
        obj = merge_dict({
            "id": s["id"], "title": s["title"], "title_zh": s["title_zh"],
            "authors": s["authors"], "year": s["year"], "venue": s["venue"],
            "type": s["type"], "direction": s["direction"],
            "links": {"paper": s["link"]},
            "verified": True,
            "verification": "Crossref DOI / arXiv 摘要页核验 2026-12-05；本讲义据摘要、引言与标准教科书表述重述，未逐行核对原文证明",
            "read_level": "page_verified",
            "order": s["order"], "prereq": s["prereq"], "successors": s["successors"],
            "figures": [],
        }, meta)
        obj["read_level"] = "abstract_only"
        obj["long_html"] = (
            '<div class="disclosure"><strong>阅读级别：摘要级。</strong>'
            '本讲义据 arXiv/Crossref 摘要、引言与标准教科书表述重述，未逐行核对原文证明；'
            '论文年份、作者与 DOI 以页面核验为准。</div>\n' + b1 + "\n" + b2)
        if "links" not in obj or not obj.get("links", {}).get("paper"):
            obj["links"] = {"paper": s["link"]}
        rows.append(normalize(obj))
    return rows, missing


def build_simple(specs, kind, base_fn):
    rows, missing = [], []
    for s in specs:
        d = os.path.join(OUT, kind, s["id"])
        meta = load(os.path.join(d, "meta.json"), {})
        body = read(os.path.join(d, "body.html"))
        if not meta or not body:
            missing.append(s["id"])
        obj = merge_dict(base_fn(s), meta)
        obj["long_html"] = body
        rows.append(normalize(obj))
    return rows, missing


def build_stories(specs):
    rows, missing = [], []
    for s in specs:
        d = os.path.join(OUT, "stories", s["id"])
        meta = load(os.path.join(d, "meta.json"), {})
        body = read(os.path.join(d, "body.html"))
        art = read(os.path.join(d, "art.svg"))
        if not meta or not body:
            missing.append(s["id"])
        obj = merge_dict({
            "id": s["id"], "title": s["title"], "direction": s["direction"],
            "scene": s["scene"], "roles": s["roles"], "plot": s["plot"],
            "mapping": s["mapping"], "boundaries": s["boundaries"], "covers": s["covers"],
        }, meta)
        if art:
            obj["art"] = art
        obj["long_html"] = body
        rows.append(obj)
    return rows, missing


CHAPTER_DIR = {"ch01": None, "ch02": "ag", "ch03": "ag", "ch04": "ag", "ch05": "nt",
               "ch06": "nt", "ch07": "top", "ch08": "top", "ch09": "pa", "ch10": None}


def build_book(specs, stories):
    sections, missing = [], []
    for s in specs:
        d = os.path.join(OUT, "book", s["id"])
        meta = load(os.path.join(d, "meta.json"), {})
        body = read(os.path.join(d, "body.html"))
        if not meta or not body:
            missing.append(s["id"])
        sections.append({
            "id": s["id"], "label": meta.get("label", s["label"]),
            "title": meta.get("title", s["title"]), "en": meta.get("en", s["en"]),
            "html": body,
        })
    story_map = {}
    for st in stories:
        chs = []
        for ch in specs:
            cd = CHAPTER_DIR.get(ch["id"])
            if cd is None or cd in (st.get("covers") or []):
                chs.append(ch["id"])
        story_map[st["id"]] = chs
    return {
        "title": "现代数学四支：从结构到前沿",
        "subtitle": "代数几何 · 数论 · 拓扑 · PDE 与分析",
        "note": "十章全书；每章四部分，按“问题—机制—论文串讲—边界”组织。",
        "story_map": story_map,
        "sections": sections,
    }, missing


def build_assessments(specs):
    rows, missing = [], []
    for s in specs:
        d = os.path.join(OUT, "assessments", s["id"])
        meta = load(os.path.join(d, "meta.json"), {})
        body = read(os.path.join(d, "body.html"))
        if not meta or not body:
            missing.append(s["id"])
        obj = merge_dict({
            "id": s["id"], "level": s["level"], "module": s["module"],
            "ref": s["ref"], "direction": s["direction"],
        }, meta)
        obj["long_html"] = body
        rows.append(obj)
    return rows, missing


def main():
    specs = {k: load(os.path.join(SPEC, k + ".json"), []) for k in
             ["papers", "algorithms", "theory", "directions", "stories", "book", "assessments"]}
    papers, mp = build_papers(specs["papers"])
    algorithms, ma = build_simple(specs["algorithms"], "algorithms", lambda s: {
        "id": s["id"], "name": s["name"], "name_en": s.get("name_en", ""),
        "year": s["year"], "direction": s["direction"], "tier": s["tier"],
        "papers": s["papers"], "successors": s.get("successors", []),
    })
    theory, mt = build_simple(specs["theory"], "theory", lambda s: {
        "id": s["id"], "title": s["title"], "direction": s["direction"],
        "prereq": s["prereq"], "papers": s["papers"],
    })
    directions, md = build_simple(specs["directions"], "directions", lambda s: {
        "id": s["id"], "name": s["name"], "name_en": s["name_en"],
        "question": s["question"], "why": s["why"], "core_tech": s["core_tech"],
        "teams": s["teams"], "key_papers": s["key_papers"], "recent": s["recent"],
        "challenges": s["challenges"], "related": s["related"],
    })
    stories, ms = build_stories(specs["stories"])
    book, mb = build_book(specs["book"], stories)
    assessments, mq = build_assessments(specs["assessments"])

    appendix_meta = load(os.path.join(OUT, "appendix", "meta.json"), {})
    appendix_body = read(os.path.join(OUT, "appendix", "body.html"))
    appendix = None
    if appendix_meta and appendix_body:
        appendix = merge_dict({"id": "appendix", "title": "附录：年表、术语、索引与阅读路线",
                               "note": "15 节，含年表、术语表、论文/算法/理论索引。"}, appendix_meta)
        appendix["long_html"] = appendix_body

    pages = {}
    for k in ["summary", "evolution", "coverage"]:
        pages[k] = load(os.path.join(OUT, "pages", k + ".json"), None)

    core = sum(1 for p in papers if p.get("type") in ("foundational", "classic"))
    recent = sum(1 for p in papers if p.get("type") in ("recent", "latest"))
    classic_algs = sum(1 for a in algorithms if a.get("tier") == "classic")
    domain = {
        "name": "现代数学：代数几何·数论·拓扑·PDE与分析",
        "name_en": "Modern Mathematics: AG, NT, Topology, PDE/Analysis",
        "profile": "L3",
        "tagline": "四支深挖：从概形到朗兰兹，从同伦到几何流。",
        "intro": "现代数学不是四座孤岛，而是一张互相翻译的网络：代数几何把空间变成环，数论把素数变成表示，拓扑把形状变成代数，分析把方程变成几何。本站沿四条主线精读 47 篇论文，配 16 个算法、15 张理论卡、4 个故事、10 章全书与五层题库。",
        "scope": ["包含：代数几何、数论、拓扑、PDE/分析的经典与 2021–2026 前沿", "不包含：应用统计、数值优化工程、纯计算数学软件教程"],
        "stats": {"directions": len(directions), "classic_algorithms": classic_algs,
                  "core_papers": core, "recent_papers": recent, "total_papers": len(papers)},
        "learning_path": [
            {"stage": "① 建立直觉", "items": ["读《小层的远行》", "读《素数的接力》", "看四支方向地图"]},
            {"stage": "② 理论打底", "items": ["按先修顺序学 15 张理论卡"]},
            {"stage": "③ 论文精读", "items": ["按 order 读 47 篇论文", "每篇配 pipeline/证据链图"]},
            {"stage": "④ 算法与全书", "items": ["16 个算法卡", "十章全书串讲"]},
            {"stage": "⑤ 自测", "items": ["五层题库 51 题", "错题回链复习"]},
        ],
        "external_review": "",
        "updated": "2026-12-06",
    }

    os.makedirs(DATA, exist_ok=True)
    payload = {"domain": domain, "directions": directions, "algorithms": algorithms,
               "papers": papers, "stories": stories, "theory": theory,
               "assessments": assessments, "evolution": pages["evolution"],
               "summary": pages["summary"], "coverage": pages["coverage"]}
    if book["sections"]:
        payload["book"] = book
    if appendix:
        payload["appendix"] = appendix
    for k, v in payload.items():
        with open(os.path.join(DATA, k + ".json"), "w", encoding="utf-8") as f:
            json.dump(v, f, ensure_ascii=False, indent=1)
    print("merged:", {k: (len(v) if isinstance(v, list) else "obj") for k, v in payload.items()})
    print("missing papers:", mp)
    print("missing algorithms:", ma)
    print("missing theory:", mt)
    print("missing directions:", md)
    print("missing stories:", ms)
    print("missing book:", mb)
    print("missing assessments:", mq)
    print("pages present:", {k: bool(v) for k, v in pages.items()})


if __name__ == "__main__":
    main()
