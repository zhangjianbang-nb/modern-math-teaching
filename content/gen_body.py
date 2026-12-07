#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bulk body generator for the modern-math teaching site.

Calls the 4090 Qwen4 OpenAI-compatible endpoint directly, writes chunk files
under content/out/<kind>/<id>/chunks/, then assembles body.html files.

Usage:
  python3 content/gen_body.py --kinds papers --only paper-tohoku-1957
  python3 content/gen_body.py --kinds papers,algorithms,theory,directions
  python3 content/gen_body.py --status
"""
import argparse
import concurrent.futures
import json
import os
import re
import sys
import time
import urllib.request

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(RUN, "content", "specs")
OUT = os.path.join(RUN, "content", "out")
URL = "http://192.168.3.178:8080/v1/chat/completions"
KEY = "fWRItqdHSW1Pv2UPbZba4AxCb12kas"
MODEL = "qwen4"
# --quick: one short section per assessment, short chunks everywhere, no
# top-up rounds. Used for the time-boxed finish requested by the user.
QUICK = False
QUICK_TARGET = 1600

SYSTEM = (
    "你是现代数学教学站的资深作者，写中文数学讲义。概念准确、公式可渲染、有具体定理与数字、"
    "有失效条件。只输出 HTML 片段，不要 Markdown 代码围栏，不要解释。公式一律用 $$...$$ 或 $...$，"
    "禁止 Unicode 数学符号（θ Σ − ∼ ⇒ ⟨⟩ ∑ ∫ ∂ ∇ ≤ ≥ ≠ ∞ ± × ÷ ∈ ∉ ⊂ ⊃ ∪ ∩）。"
    "不得编造论文中不存在的数值或定理；不确定时写“论文未给出统一数值”或“预印本主张”。"
)

UNICODE_MATH = set("θΣ−∼⇒⟨⟩∑∫∂∇≤≥≠∞±×÷∈∉⊂⊃∪∩")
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

PAPER_SECTIONS = [
    "一、问题史与上一代方法的瓶颈",
    "二、核心思想与架构：把什么换成了什么",
    "三、主公式、变量与推导",
    "四、带数字的走查",
    "五、证据链、与前序工作的差异",
    "六、创新、局限、影响与三问自测",
]
PAPER_COVER = [
    "覆盖：历史背景与学派前史、上一代方法具体卡在哪、论文要解决的问题、为什么此时必须换语言。",
    "覆盖：核心思想的一句话版本、把什么对象换成了什么、整体架构与模块、输入输出、5-7 步 pipeline、每个模块的失败模式。",
    "覆盖：主公式逐符号解释、变量表（符号/含义/取值/维度）、公式的推导脉络、边界条件、公式在什么条件下失效。",
    "覆盖：一个具体小例子，给数字，一步步算中间结果；至少一张数值表；算完与论文定理对照；指出最容易错的一步。",
    "覆盖：哪个定理/结果真正支撑核心主张、证据链的每一环、与前序工作的逐项差异表、哪些是继承、哪些是改写。",
    "覆盖：至少 3 条创新、至少 3 条局限、至少 3 条失效条件、技术影响与后续工作、三问自测（机制/数字/边界）、一句话总结。",
]

ALG_SECTIONS = [
    "问题与边界",
    "核心机制与主公式",
    "执行流程与数字走查",
    "复杂度、正确性与相邻算法对照",
    "失效条件、调参与三问自测",
]
ALG_COVER = [
    "覆盖：算法要解决的具体问题、输入输出、适用边界、不适用情形、与相邻问题的分界。",
    "覆盖：核心机制、主公式逐符号解释、变量表、为什么这样设计、关键不变量。",
    "覆盖：5-7 步执行流程、每步输入输出与失败模式、一个带数字的小例子逐步算。",
    "覆盖：时间复杂度/空间复杂度、正确性论证、稳定性与数值误差、与至少两个相邻算法的对照表。",
    "覆盖：至少 3 条失效条件、调参建议、常见误用、三问自测（机制/数字/边界）。",
]

THEORY_SECTIONS = [
    "直觉与严格定义",
    "公式、变量与推导",
    "数字例子与相邻概念对照",
    "失效条件与常见误用",
    "三问自测与论文连接",
]
THEORY_COVER = [
    "覆盖：人话版直觉、严格定义、定义中的每个条件为什么必要、与相邻概念的分界。",
    "覆盖：主公式逐符号解释、变量表、推导/构造脉络、关键引理、公式的适用条件。",
    "覆盖：一个带数字的例子逐步算、至少一张对照表（本概念 vs 相邻概念）、例子与论文的对应。",
    "覆盖：至少 3 条失效条件、常见误用与反例、在什么空间/范畴/假设下会坏。",
    "覆盖：三问自测（机制/数字/边界）、与本方向论文/算法的连接、一句话总结。",
]

DIR_SECTIONS = [
    "这个方向在问什么",
    "核心工具箱",
    "关键论文串讲（上）",
    "关键论文串讲（下）",
    "2021–2026 前沿",
    "与其他方向的桥",
    "学习路线与开放问题",
    "三问自测",
]
DIR_COVER = [
    "覆盖：方向的核心问题史、为什么重要、从经典到现代的问题演化。",
    "覆盖：核心技术工具箱，至少 4 项技术，每项写解决什么/代价/失败模式，配对照表。",
    "覆盖：按 order 串讲前半关键论文，每篇 600-900 字，点到年份、定理、影响。",
    "覆盖：按 order 串讲后半关键论文，每篇 600-900 字，点到年份、定理、影响。",
    "覆盖：2021-2026 前沿突破、代表团队、年份、仍未解决的问题。",
    "覆盖：与其他三支的桥、共享工具、翻译词典、合作案例。",
    "覆盖：学习路线（先读什么再读什么）、开放问题与争议、入门避坑。",
    "覆盖：三问自测（机制/数字/边界）、一句话总结。",
]

ASSESS_SECTIONS = [
    "题目、标准答案与背景",
    "逐步解析与公式推导",
    "评分点、常见错误与变式",
]
ASSESS_COVER = [
    "覆盖：完整题干、背景、标准答案、涉及的核心定义与定理。",
    "覆盖：逐步解析、至少 2 个公式、一张推导/对照表、每个中间结论的理由。",
    "覆盖：评分点与分值、至少 2 个常见错误及扣分理由、两个变式与延伸。",
]

APPENDIX_SECTIONS = [
    "现代数学年表", "四支术语表", "47 篇论文索引", "16 个算法索引",
    "15 张理论卡索引", "符号表", "阅读路线", "常见误读", "开放问题清单",
    "人物与学派", "教科书与参考书", "数学写作规范", "证明检查清单",
    "数值实验清单", "全站导航",
]
STORY_BEATS = ["任务与场景", "瓶颈与代价", "转折", "收束与类比边界"]
BOOK_SUBS = ["历史与问题", "核心机制", "关键人物与学派", "论文串讲", "算法与计算", "争议与边界", "未来与自测"]

KIND_CFG = {
    "papers": {"body": ["body1.html", "body2.html"], "per_chunk": 4000, "min_chars": 15000},
    "algorithms": {"body": ["body.html"], "per_chunk": 4000, "min_chars": 25000},
    "theory": {"body": ["body.html"], "per_chunk": 4000, "min_chars": 25000},
    "directions": {"body": ["body.html"], "per_chunk": 4000, "min_chars": 40000},
    "stories": {"body": ["body.html"], "per_chunk": 4000, "min_chars": 120000},
    "book": {"body": ["body.html"], "per_chunk": 4000, "min_chars": 150000},
    "assessments": {"body": ["body.html"], "per_chunk": 4000, "min_chars": 12000},
    "appendix": {"body": ["body.html"], "per_chunk": 3800, "min_chars": 225000},
}


def visible(html):
    s = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def count_stats(html):
    return {
        "chars": len(visible(html)),
        "formulas": len(re.findall(r"\$\$.+?\$\$", html, flags=re.S)),
        "tables": len(re.findall(r"<table[^>]*>", html, flags=re.I)),
        "thead": len(re.findall(r"<thead", html, flags=re.I)),
        "bad": [c for c in UNICODE_MATH if c in html],
    }


def sanitize_math(text):
    """Replace Unicode math chars outside $...$ / $$...$$ blocks with LaTeX."""
    parts = re.split(r"(\$\$.*?\$\$|\$[^$\n]*\$)", text, flags=re.S)
    for i in range(0, len(parts), 2):
        seg = parts[i]
        for ch, rep in REPL.items():
            if ch in seg:
                seg = seg.replace(ch, "$" + rep + "$")
        parts[i] = seg
    return "".join(parts)


def clean_html(text):
    t = re.sub(r"<!--FIG:[a-z-]+-->", "", text).strip()
    t = re.sub(r"^```(?:html)?\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    a = t.find("<h3")
    if a < 0:
        a = t.find("<h4")
    if a > 0:
        t = t[a:]
    return sanitize_math(t).strip()


def looks_complete(html):
    if html.count("<table") != html.count("</table"):
        return False
    if html.count("<div") != html.count("</div"):
        return False
    txt = visible(html).rstrip()
    return bool(txt) and txt[-1] in "。！？.!?）)”\""


_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def load_provider(pid):
    """Load baseUrl/model/apiKey for a provider from zcode's provider config."""
    p = os.path.expanduser("~/.zcode/v2/provider_config.json")
    d = json.load(open(p, encoding="utf-8"))
    rules = d["config"]["providerConfigRules"]["providerRules"]
    r = next(x for x in rules if x["providerId"] == pid)
    models = d["config"]["modelConfigRules"]["providerModelRules"]
    mid = next(x["modelId"] for x in models if x["providerId"] == pid)
    url = r["config"]["api"]["baseUrl"].rstrip("/") + "/chat/completions"
    return url, r["config"]["access"]["apiKey"], mid


def call(prompt, max_tokens, temperature=0.55, timeout=420):
    payload = {
        "model": MODEL,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "top_p": 0.95,
    }
    if MODEL == "qwen4" or "DeepSeek" in MODEL:
        payload["chat_template_kwargs"] = {"enable_thinking": False}
    body = json.dumps(payload).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    # macOS urllib uses system proxy settings and ignores no_proxy CIDR entries,
    # so LAN requests were being routed through mihomo (502 Bad Gateway).
    with _OPENER.open(req, timeout=timeout) as r:
        d = json.loads(r.read())
    return d["choices"][0]["message"]["content"], d.get("usage", {}).get("completion_tokens", 0)


def extract_json(text):
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    a, b = t.find("{"), t.rfind("}")
    if a < 0 or b <= a:
        raise ValueError("no json object")
    raw = t[a:b + 1]
    # Qwen occasionally emits raw control characters inside JSON strings.
    raw = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", raw)
    return json.loads(raw, strict=False)


def need_len(obj, key, n):
    v = obj.get(key)
    return isinstance(v, str) and len(v.strip()) >= n


# ---------------------------------------------------------------- meta generation

PAPER_SCHEMA = """{
 "id": "...", "title": "...", "title_zh": "...", "authors": ["..."], "year": 1955, "venue": "...",
 "type": "foundational|classic|recent|latest", "direction": "ag|nt|top|pa",
 "links": {"paper": "https://..."}, "verified": true,
 "verification": "Crossref DOI / arXiv 摘要页核验 2026-12-05；本讲义据摘要、引言与标准教科书表述重述，未逐行核对原文证明",
 "read_level": "page_verified",
 "background": ">=120 字", "problem": ">=80 字", "core_idea": ">=100 字", "architecture": ">=100 字",
 "modules": ["3 个以上"], "pipeline": ["5-7 步，每步 8-20 字"], "formula": "$$...$$ 主公式",
 "variables": [{"sym": "...", "meaning": "..."}], "training": ">=80 字",
 "hyperparams": [{"name": "...", "value": "...", "role": "..."}],
 "walkthrough": ">=150 字带数字走查", "pseudocode": "5-12 行",
 "experiments": {"datasets": ["1 个以上"], "baselines": ["1 个以上"], "results": ">=80 字",
                 "ablations": ">=60 字", "limits": ">=60 字"},
 "innovation": ["3 条以上"], "strengths": ["2 条以上"], "limitations": ["3 条以上"],
 "future_work": ["2 条以上"], "impact": ">=100 字", "successors": ["..."],
 "summary": ">=120 字", "prereq": ["..."], "order": 101, "diff_from_prev": ">=80 字",
 "self_check": ["3 问以上"], "figures": []
}"""

ALG_SCHEMA = """{
 "id": "...", "name": "...", "name_en": "...", "year": 1955, "direction": "ag|nt|top|pa",
 "tier": "classic|recent", "problem": ">=80 字", "idea": ">=80 字", "how": ">=150 字",
 "flow": ["5 步以上"], "formula": "$$...$$", "variables": [{"sym": "...", "meaning": "..."}],
 "pros": ["2 条以上"], "cons": ["2 条以上"], "papers": ["..."], "successors": ["..."]
}"""

THEORY_SCHEMA = """{
 "id": "...", "title": "...", "direction": "ag|nt|top|pa", "prereq": ["..."],
 "plain": ">=100 字", "definition": ">=100 字", "formula": "$$...$$",
 "variables": [{"sym": "...", "meaning": "..."}], "derivation": ">=150 字",
 "example": ">=150 字带数字", "pseudocode": "5-12 行", "limits": ["3 条以上"],
 "system_note": "可选", "papers": ["..."]
}"""

ASSESS_SCHEMA = """{
 "id": "...", "level": 1, "module": "paper|theory|algo|story", "ref": "...",
 "question": ">=30 字", "answer": ">=30 字", "explanation": ">=60 字",
 "key_points": ["3 条以上"], "common_errors": ["2 条以上"], "rubric": "满分 10：..."
}"""


def meta_prompt(kind, s):
    if kind == "papers":
        return f"""请为下面这篇论文写 meta.json 的全部内容。论文元数据已经核验，不要改动 id/title/authors/year/venue/type/direction/links/order/prereq/successors。
论文：{s['title']}（{s['title_zh']}），{', '.join(s['authors'])}，{s['year']}，{s['venue']}。
类型：{s['type']}；方向：{s['direction']}；角色：{s['role']}。
Pipeline 给 5-7 步；主公式给论文的核心公式。数学论文没有 benchmark，experiments 按“验证对象/经典结果/定理证据/边界”写；不得编造数值。
字段与长度要求：{PAPER_SCHEMA}
只输出 JSON。"""
    if kind == "algorithms":
        return f"""请为下面算法写 meta.json。id/name/name_en/year/direction/tier/papers/successors 已给定，不要改。
算法：{s['name']}（{s['name_en']}），{s['year']}，方向 {s['direction']}，层级 {s['tier']}。
角色：{s['role']}；流程：{json.dumps(s['flow'], ensure_ascii=False)}；主公式参考：{s['formula']}
字段与长度要求：{ALG_SCHEMA}
只输出 JSON。"""
    if kind == "theory":
        return f"""请为下面理论卡写 meta.json。id/title/direction/prereq/papers 已给定，不要改。
理论卡：{s['title']}，方向 {s['direction']}，先修 {s['prereq']}。
角色：{s['role']}；主公式参考：{s['formula']}
字段与长度要求：{THEORY_SCHEMA}
只输出 JSON。"""
    if kind == "assessments":
        return f"""请为下面考核题写 meta.json。id/level/module/ref/direction 已给定，不要改。
题目主题：{s['topic']}；层级 {s['level']}；模块 {s['module']}；引用 {s['ref']}。
字段与长度要求：{ASSESS_SCHEMA}
只输出 JSON。"""
    raise ValueError(kind)


def ensure_meta(kind, s):
    d = os.path.join(OUT, kind, s["id"])
    os.makedirs(d, exist_ok=True)
    mp = os.path.join(d, "meta.json")
    if os.path.exists(mp) and os.path.getsize(mp) > 300:
        try:
            obj = json.load(open(mp, encoding="utf-8"))
            if kind == "papers" and not (need_len(obj, "summary", 60) and need_len(obj, "background", 40)):
                raise ValueError("short")
            if kind == "algorithms" and not (need_len(obj, "how", 60) and need_len(obj, "idea", 40)):
                raise ValueError("short")
            if kind == "theory" and not (need_len(obj, "derivation", 60) and need_len(obj, "definition", 40)):
                raise ValueError("short")
            if kind == "assessments" and not (need_len(obj, "explanation", 40) and need_len(obj, "question", 15)):
                raise ValueError("short")
            return obj
        except Exception:
            pass
    if kind in ("directions", "stories", "book", "appendix"):
        obj = dict(s)
        obj.pop("kind", None)
        obj.pop("target_chars", None)
        json.dump(obj, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return obj
    last = None
    for attempt in range(3):
        try:
            text, _ = call(meta_prompt(kind, s), max_tokens=5000, temperature=0.45 if attempt else 0.55)
            obj = extract_json(text)
            # keep authoritative metadata
            for k in ("id", "title", "title_zh", "authors", "year", "venue", "type", "direction",
                      "links", "verified", "verification", "read_level", "order", "prereq", "successors"):
                if k in s:
                    obj[k] = s[k]
            if kind == "papers":
                obj["links"] = {"paper": s["link"]}
                obj["verification"] = s["verification"] + "；本讲义据摘要、引言与标准教科书表述重述，未逐行核对原文证明"
                obj["read_level"] = "page_verified"
                if not obj.get("successors"):
                    obj["successors"] = s.get("successors", [])
                if not obj.get("prereq"):
                    obj["prereq"] = s.get("prereq", [])
            if kind == "algorithms":
                for k in ("id", "name", "name_en", "year", "direction", "tier", "papers", "successors"):
                    if k in s:
                        obj[k] = s[k]
            if kind == "theory":
                for k in ("id", "title", "direction", "prereq", "papers"):
                    if k in s:
                        obj[k] = s[k]
            if kind == "assessments":
                for k in ("id", "level", "module", "ref"):
                    if k in s:
                        obj[k] = s[k]
            json.dump(obj, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            return obj
        except Exception as e:
            last = e
            time.sleep(1)
    print(f"META_FAIL {kind}/{s['id']} {last}", flush=True)
    return {}


# ---------------------------------------------------------------- facts blocks

def facts(kind, s, meta):
    if kind == "papers":
        return f"""论文：{s['title']}（{s['title_zh']}），{', '.join(s['authors'])}，{s['year']}，{s['venue']}。
方向：{s['direction']}；类型：{s['type']}；角色：{s['role']}。
背景：{meta.get('background','')}
问题：{meta.get('problem','')}
核心思想：{meta.get('core_idea','')}
架构：{meta.get('architecture','')}
Pipeline：{json.dumps(meta.get('pipeline',[]), ensure_ascii=False)}
主公式：{meta.get('formula','')}
变量：{json.dumps(meta.get('variables',[]), ensure_ascii=False)}
走查：{meta.get('walkthrough','')}
证据：{json.dumps(meta.get('experiments',{}), ensure_ascii=False)}
创新：{json.dumps(meta.get('innovation',[]), ensure_ascii=False)}
局限：{json.dumps(meta.get('limitations',[]), ensure_ascii=False)}
影响：{meta.get('impact','')}
一句话总结：{meta.get('summary','')}
前序：{s.get('prereq',[])}；后继：{s.get('successors',[])}"""
    if kind == "algorithms":
        return f"""算法：{s['name']}（{s['name_en']}），{s['year']}，方向 {s['direction']}，层级 {s['tier']}。
角色：{s['role']}
问题：{meta.get('problem','')}
思想：{meta.get('idea','')}
做法：{meta.get('how','')}
流程：{json.dumps(meta.get('flow',s.get('flow',[])), ensure_ascii=False)}
主公式：{meta.get('formula',s.get('formula',''))}
变量：{json.dumps(meta.get('variables',[]), ensure_ascii=False)}
优点：{json.dumps(meta.get('pros',s.get('pros',[])), ensure_ascii=False)}
缺点：{json.dumps(meta.get('cons',s.get('cons',[])), ensure_ascii=False)}
论文：{s.get('papers',[])}；后继：{s.get('successors',[])}"""
    if kind == "theory":
        return f"""理论卡：{s['title']}，方向 {s['direction']}，先修 {s['prereq']}。
角色：{s['role']}
人话：{meta.get('plain','')}
定义：{meta.get('definition','')}
主公式：{meta.get('formula',s.get('formula',''))}
变量：{json.dumps(meta.get('variables',[]), ensure_ascii=False)}
推导：{meta.get('derivation','')}
例子：{meta.get('example','')}
伪代码：{meta.get('pseudocode','')}
边界：{json.dumps(meta.get('limits',[]), ensure_ascii=False)}
论文：{s.get('papers',[])}"""
    if kind == "directions":
        return f"""方向：{s['name']}（{s['name_en']}）。
核心问题：{s['question']}
为什么重要：{s['why']}
核心技术：{json.dumps(s['core_tech'], ensure_ascii=False)}
代表团队：{json.dumps(s['teams'], ensure_ascii=False)}
关键论文：{json.dumps(s['key_papers'], ensure_ascii=False)}
近年趋势：{s['recent']}
挑战：{json.dumps(s['challenges'], ensure_ascii=False)}
相关方向：{s.get('related',[])}"""
    if kind == "stories":
        return f"""故事：{s['title']}；方向 {s['direction']}。
场景：{s['scene']}
角色：{json.dumps(s['roles'], ensure_ascii=False)}
剧情：{json.dumps(s['plot'], ensure_ascii=False)}
映射：{json.dumps(s['mapping'], ensure_ascii=False)}
边界：{json.dumps(s['boundaries'], ensure_ascii=False)}
覆盖：{s.get('covers',[])}"""
    if kind == "book":
        return f"""全书章节：{s['label']} {s['title']}（{s['en']}）。
主线：{json.dumps(s['flow'], ensure_ascii=False)}
四部分：{json.dumps(s['parts'], ensure_ascii=False)}"""
    if kind == "assessments":
        return f"""考核题：{s['topic']}；层级 {s['level']}；模块 {s['module']}；引用 {s['ref']}。"""
    if kind == "appendix":
        return f"""附录：{s.get('title','附录')}；{s.get('note','')}"""
    return ""


def ref_facts(module, ref):
    if not ref:
        return ""
    kind = {"paper": "papers", "theory": "theory", "algo": "algorithms", "story": "stories"}.get(module)
    if not kind:
        return ""
    mp = os.path.join(OUT, kind, ref, "meta.json")
    if not os.path.exists(mp):
        return ""
    try:
        m = json.load(open(mp, encoding="utf-8"))
    except Exception:
        return ""
    keys = ["summary", "plain", "idea", "how", "formula", "core_idea", "problem", "scene", "plot"]
    return "\n".join(f"{k}：{json.dumps(m[k], ensure_ascii=False)}" for k in keys if k in m)[:6000]


# ---------------------------------------------------------------- chunk prompts

def chunk_prompt(kind, s, meta, title, idx, total, target, prev_tail=""):
    f = facts(kind, s, meta)
    if kind == "papers":
        formula_req = "至少 2 个 $$...$$ 公式" if idx not in (3,) else "至少 3 个 $$...$$ 公式"
        table_req = "至少 1 张带 <thead> 的表"
        extra = ""
        extra = ""
        return f"""正在写论文精读《{s['title']}》的第 {idx+1}/6 节。
{f}
{PAPER_COVER[idx]}
本节标题：{title}。请写 {target}–{target+600} 个可见汉字（不少于 {target}，不超过 {target+600}）（HTML 标签不算）。
要求：{formula_req}；{table_req}；表头用 <th>，表外套 <div class="table-wrap">。
写法：先讲机制，再给定理/数字，再给失效条件；必须出现具体对象、具体条件、具体结论，不许空话。
只输出 HTML 片段，从 <h3>{title}</h3> 开始；不要 <html>/<body>，不要 Markdown。
结尾必须是完整段落，以句号收束，不要写到一半被截断。"""
    if kind == "algorithms":
        extra = ""
        return f"""正在写算法卡《{s['name']}》的第 {idx+1}/5 节。
{f}
{ALG_COVER[idx]}
本节标题：{title}。请写 {target}–{target+600} 个可见汉字（不少于 {target}，不超过 {target+600}）。
要求：至少 2 个 $$...$$ 公式；至少 1 张带 <thead> 的表；给出输入/输出/失败模式或复杂度对照。
写法：机制 -> 具体步骤 -> 数字走查 -> 失效条件。不许空话。
只输出 HTML 片段，从 <h3>{title}</h3> 开始。
{extra}"""
    if kind == "theory":
        extra = ""
        return f"""正在写理论卡《{s['title']}》的第 {idx+1}/5 节。
{f}
{THEORY_COVER[idx]}
本节标题：{title}。请写 {target}–{target+600} 个可见汉字（不少于 {target}，不超过 {target+600}）。
要求：至少 2 个 $$...$$ 公式；至少 1 张带 <thead> 的表；定义、例子、边界都要具体。
写法：直觉 -> 严格表述 -> 推导 -> 数字例子 -> 失效条件。
只输出 HTML 片段，从 <h3>{title}</h3> 开始。
{extra}"""
    if kind == "directions":
        extra = ""
        return f"""正在写方向地图《{s['name']}》的第 {idx+1}/8 节。
{f}
{DIR_COVER[idx]}
本节标题：{title}。请写 {target}–{target+600} 个可见汉字（不少于 {target}，不超过 {target+600}）。
要求：至少 1 个 $$...$$ 公式；至少 2 张带 <thead> 的表；必须点到具体论文、具体团队、具体年份。
写法：问题 -> 技术 -> 证据 -> 未解决。不许空话。
只输出 HTML 片段，从 <h3>{title}</h3> 开始。
{extra}"""
    if kind == "stories":
        act = s["plot"][idx]["act"] if idx < len(s["plot"]) else f"第{idx+1}幕"
        return f"""正在写数学故事《{s['title']}》的{act}（第 {idx+1}/6 幕），本幕第 {total} 段。
{f}
本幕剧情：{s['plot'][idx]['text'] if idx < len(s['plot']) else ''}
本段节拍：{title}。请写 {target}–{target+600} 个可见汉字（不少于 {target}，不超过 {target+600}）。
要求：像小说，有对话、动作、具体数字、代价与转折；至少 1 个 $$...$$ 公式（把故事里的量写成数学）；至少 1 张带 <thead> 的表（人物/资源/时间账）。
上一段结尾：{prev_tail[-500:] if prev_tail else '（本幕开头）'}
只输出 HTML 片段，从 <h4>{title}</h4> 开始；不要总结全文，只写这一段。
"""""
    if kind == "book":
        part = s["parts"][idx] if idx < len(s["parts"]) else f"第{idx+1}部分"
        return f"""正在写全书《{s['label']} {s['title']}》的第 {idx+1}/4 部分：{part}，本部分第 {total} 段。
{f}
本段主题：{title}。请写 {target}–{target+600} 个可见汉字（不少于 {target}，不超过 {target+600}）。
要求：至少 1 个 $$...$$ 公式；至少 2 张带 <thead> 的表；把历史、机制、论文、争议连起来，给具体年份与定理。
上一段结尾：{prev_tail[-400:] if prev_tail else '（本部分开头）'}
只输出 HTML 片段，从 <h3>{part} · {title}</h3> 开始。
"""""
    if kind == "assessments":
        rf = ref_facts(s["module"], s["ref"])
        return f"""正在写考核题《{s['topic']}》的第 {idx+1}/3 节。
{f}
引用材料：{rf}
{ASSESS_COVER[idx]}
本节标题：{title}。请写 {target}–{target+600} 个可见汉字（不少于 {target}，不超过 {target+600}）。
要求：至少 2 个 $$...$$ 公式；至少 2 张带 <thead> 的表；答案要能直接评分。
只输出 HTML 片段，从 <h3>{title}</h3> 开始。"""
    if kind == "appendix":
        return f"""正在写教学站附录的第 {idx+1}/15 节：{title}，本节第 {total} 段。
{f}
本段主题：{title} 的第 {total}/3 部分（第 1 部分写定义与起源，第 2 部分写核心条目与对照表，第 3 部分写边界、争议与现代发展）。请写 {target}–{target+600} 个可见汉字（不少于 {target}，不超过 {target+600}）。
要求：至少 2 张带 <thead> 的表；条目要具体（年份、人名、论文名、术语），不要空泛。
只输出 HTML 片段，从 <h3>{title}</h3> 开始。
"""""
    raise ValueError(kind)


def top_up_prompt(kind, s, meta, title, target):
    f = facts(kind, s, meta)
    name = s.get("title") or s.get("name") or s.get("topic") or s.get("id")
    return f"""正在为教学站单元《{name}》补写一节：{title}。
{f}
请写至少 {target} 个可见汉字，补足机制、数字与失效条件，不要重复前文已经说过的内容。
要求：至少 2 个 $$...$$ 公式；至少 1 张带 <thead> 的表；必须出现具体对象、具体条件、具体结论。
只输出 HTML 片段，从 <h3>{title}</h3> 开始；不要 <html>/<body>，不要 Markdown；结尾以句号收束。"""


def gen_chunk(kind, s, meta, title, idx, total, target, prev_tail=""):
    prompt = (top_up_prompt(kind, s, meta, title, target) if idx >= 90
              else chunk_prompt(kind, s, meta, title, idx, total, target, prev_tail))
    need_f = 2 if kind in ("papers", "algorithms", "theory", "assessments", "appendix") else 1
    need_t = 2 if kind in ("assessments", "directions", "book", "appendix") else 1
    if QUICK:
        need_f, need_t = 1, 1
    best = ""
    budget = int((target + 600) * 1.15) + 800
    if QUICK:
        budget = min(budget, 2600)
    attempts = 2 if QUICK else 5
    for attempt in range(attempts):
        try:
            text, tok = call(prompt, max_tokens=budget,
                             temperature=0.55 if attempt == 0 else 0.5, timeout=900)
            html = clean_html(text)
            st = count_stats(html)
            if st["chars"] > count_stats(best)["chars"]:
                best = html
            if QUICK:
                ok = (st["chars"] >= target * 0.55 and st["formulas"] >= need_f
                      and st["tables"] >= need_t and st["thead"] >= need_t
                      and not st["bad"] and looks_complete(html))
            else:
                ok = (st["chars"] >= target * 0.80 and st["formulas"] >= need_f
                      and st["tables"] >= need_t and st["thead"] >= need_t and not st["bad"]
                      and looks_complete(html))
            if ok:
                return html, st, tok
            if not looks_complete(html):
                prompt = prompt + f"\n上一版在末尾被截断（表格或段落没有闭合）。请把全文控制在 {target} 字左右，确保所有标签闭合、以句号收尾。"
                budget = min(9000, int(budget * 1.35))
            else:
                prompt = prompt + f"\n上一版只有 {st['chars']} 字、{st['formulas']} 个公式、{st['tables']} 张表，未达标。请扩写到至少 {target} 字，并补齐公式和表。"
        except Exception as e:
            print(f"CHUNK_ERR {kind}/{s['id']} s{idx+1}.{total} {e}", flush=True)
            time.sleep(2)
    return best, count_stats(best), 0


# ---------------------------------------------------------------- unit processing

def unit_tasks(kind, s, meta):
    """Return list of (title, section_index, part_index, target, chunk_name)."""
    cfg = KIND_CFG[kind]
    pc = cfg["per_chunk"]
    tasks = []
    if kind == "papers":
        for i, title in enumerate(PAPER_SECTIONS):
            tasks.append((title, i, 1, pc, f"s{i+1:02d}"))
    elif kind == "algorithms":
        for i, title in enumerate(ALG_SECTIONS):
            tasks.append((title, i, 1, pc, f"s{i+1:02d}"))
    elif kind == "theory":
        for i, title in enumerate(THEORY_SECTIONS):
            tasks.append((title, i, 1, pc, f"s{i+1:02d}"))
    elif kind == "directions":
        for i, title in enumerate(DIR_SECTIONS):
            tasks.append((title, i, 1, pc, f"s{i+1:02d}"))
    elif kind == "stories":
        for act in range(6):
            for b in range(4):
                tasks.append((STORY_BEATS[b], act, b + 1, pc, f"a{act+1:02d}b{b+1:02d}"))
    elif kind == "book":
        for part in range(4):
            for b in range(7):
                tasks.append((BOOK_SUBS[b], part, b + 1, pc, f"p{part+1:02d}s{b+1:02d}"))
    elif kind == "assessments":
        for i, title in enumerate(ASSESS_SECTIONS):
            tasks.append((title, i, 1, pc, f"s{i+1:02d}"))
    elif kind == "appendix":
        for i, title in enumerate(APPENDIX_SECTIONS):
            for b in range(3):
                tasks.append((title, i, b + 1, pc, f"s{i+1:02d}_{b+1}"))
    return tasks


def assemble(kind, s, chunks):
    d = os.path.join(OUT, kind, s["id"])
    cfg = KIND_CFG[kind]
    def block(n):
        return chunks.get(n, "")
    if kind == "papers":
        b1 = "\n".join([block(f"s{i:02d}") for i in range(1, 4)] + ["<!--FIG:pipeline-->", block("zz_body1")])
        b2 = "\n".join([block(f"s{i:02d}") for i in range(4, 7)] + ["<!--FIG:evidence-->", block("zz_body2")])
        open(os.path.join(d, "body1.html"), "w", encoding="utf-8").write(b1)
        open(os.path.join(d, "body2.html"), "w", encoding="utf-8").write(b2)
    else:
        order = [t[4] for t in unit_tasks(kind, s, {})]
        ph = {"algorithms": ("s03", "<!--FIG:flow-->"), "theory": ("s04", "<!--FIG:prereq-->"),
              "directions": ("s02", "<!--FIG:map-->"), "stories": ("a03b01", "<!--FIG:story-map-->"),
              "appendix": ("s01_1", "<!--FIG:structure-->")}.get(kind)
        parts = []
        for n in order:
            if n in chunks:
                parts.append(chunks[n])
            if ph and n == ph[0]:
                parts.append(ph[1])
            if kind == "book" and n in ("p02s01", "p04s01"):
                parts.append("<!--FIG:chapter-flow-->" if n == "p02s01" else "<!--FIG:chapter-map-->")
        parts.append(block("zz_top"))
        open(os.path.join(d, "body.html"), "w", encoding="utf-8").write("\n".join(parts))


def process_unit(kind, s, force=False):
    d = os.path.join(OUT, kind, s["id"])
    os.makedirs(d, exist_ok=True)
    cfg = KIND_CFG[kind]
    if not force:
        if kind == "papers":
            if all(os.path.exists(os.path.join(d, f)) and count_stats(open(os.path.join(d, f), encoding="utf-8").read())["chars"] >= cfg["min_chars"] for f in cfg["body"]):
                return f"SKIP {kind}/{s['id']}"
        else:
            bp = os.path.join(d, "body.html")
            if os.path.exists(bp) and count_stats(open(bp, encoding="utf-8").read())["chars"] >= cfg["min_chars"]:
                return f"SKIP {kind}/{s['id']}"
    meta = ensure_meta(kind, s)
    tasks = unit_tasks(kind, s, meta)
    if QUICK:
        if kind == "assessments":
            tasks = tasks[:1]
        tasks = [(t[0], t[1], t[2], min(t[3], QUICK_TARGET), t[4]) for t in tasks]
    cdir = os.path.join(d, "chunks")
    os.makedirs(cdir, exist_ok=True)
    chunks = {}
    prev_tail = ""
    total_chars = 0
    for title, idx, part, target, name in tasks:
        cp = os.path.join(cdir, name + ".html")
        if os.path.exists(cp) and os.path.getsize(cp) > 100:
            html = open(cp, encoding="utf-8").read()
            st = count_stats(html)
        else:
            html, st, tok = gen_chunk(kind, s, meta, title, idx, part, target, prev_tail)
            open(cp, "w", encoding="utf-8").write(html)
        chunks[name] = html
        prev_tail = html[-900:]
        total_chars += st["chars"]
        print(f"  {kind}/{s['id']} {name} {st['chars']}字 f{st['formulas']} t{st['tables']}", flush=True)
    # top-up until the per-unit floor is met; capped per round so a single
    # request never exceeds the slot context window (large needs previously
    # produced oversized max_tokens and failed with 502).
    TOPUP_CAP = 4200
    if QUICK:
        pass
    elif kind == "papers":
        for half, names in (("zz_body1", [f"s{i:02d}" for i in range(1, 4)]),
                            ("zz_body2", [f"s{i:02d}" for i in range(4, 7)])):
            base = sum(count_stats(chunks[n])["chars"] for n in names)
            fails = 0
            for _ in range(30):
                cc = base + count_stats(chunks.get(half, ""))["chars"]
                if cc >= cfg["min_chars"]:
                    break
                need = min(TOPUP_CAP, max(1200, (cfg["min_chars"] - cc) // 2))
                html, st, tok = gen_chunk(kind, s, meta, "补充：机制对照、数字走查与失效条件", 99, 1, need, prev_tail)
                chunks[half] = (chunks.get(half, "") + "\n" + html).strip()
                total_chars += st["chars"]
                fails = fails + 1 if st["chars"] == 0 else 0
                print(f"  TOPUP {kind}/{s['id']} {half} {st['chars']}", flush=True)
                if fails >= 6:
                    break
    else:
        fails = 0
        for _ in range(80):
            if total_chars >= cfg["min_chars"]:
                break
            need = min(TOPUP_CAP, max(1200, (cfg["min_chars"] - total_chars) // 2))
            html, st, tok = gen_chunk(kind, s, meta, "补充：机制对照、数字走查与失效条件", 99, 1, need, prev_tail)
            chunks["zz_top"] = (chunks.get("zz_top", "") + "\n" + html).strip()
            total_chars += st["chars"]
            fails = fails + 1 if st["chars"] == 0 else 0
            print(f"  TOPUP {kind}/{s['id']} {st['chars']}", flush=True)
            if fails >= 6:
                break
    assemble(kind, s, chunks)
    return f"DONE {kind}/{s['id']} {total_chars}"


def load_specs(kind):
    return json.load(open(os.path.join(SPEC, kind + ".json"), encoding="utf-8"))


def status():
    for kind in ["papers", "algorithms", "theory", "directions", "stories", "book", "assessments", "appendix"]:
        try:
            specs = load_specs(kind) if kind != "appendix" else [{"id": "appendix"}]
        except Exception:
            continue
        done = 0
        chars = 0
        for s in specs:
            d = os.path.join(OUT, kind, s["id"])
            cfg = KIND_CFG[kind]
            if kind == "papers":
                ok = all(os.path.exists(os.path.join(d, f)) and count_stats(open(os.path.join(d, f), encoding="utf-8").read())["chars"] >= cfg["min_chars"] for f in cfg["body"])
                chars += sum(count_stats(open(os.path.join(d, f), encoding="utf-8").read())["chars"] for f in cfg["body"] if os.path.exists(os.path.join(d, f)))
            else:
                bp = os.path.join(d, "body.html")
                ok = os.path.exists(bp) and count_stats(open(bp, encoding="utf-8").read())["chars"] >= cfg["min_chars"]
                chars += count_stats(open(bp, encoding="utf-8").read())["chars"] if os.path.exists(bp) else 0
            done += 1 if ok else 0
        print(f"{kind}: {done}/{len(specs)} done, {chars} chars")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kinds", default="papers,algorithms,theory,directions,stories,book,assessments,appendix")
    ap.add_argument("--only", default="")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--provider", default="",
                    help="zcode providerId, e.g. dsv41z (uses its baseUrl/model/key)")
    ap.add_argument("--quick", action="store_true",
                    help="time-boxed pass: 1600-char chunks, 1 assessment section, no top-up")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()
    if args.status:
        status()
        return
    if args.quick:
        global QUICK
        QUICK = True
    if args.provider:
        global URL, KEY, MODEL
        URL, KEY, MODEL = load_provider(args.provider)
        print(f"provider={args.provider} model={MODEL} url={URL}", flush=True)
    kinds = [k.strip() for k in args.kinds.split(",") if k.strip()]
    units = []
    for kind in kinds:
        if kind == "appendix":
            specs = [{"id": "appendix", "title": "附录：年表、术语、索引与阅读路线",
                      "note": "15 节：现代数学年表、四支术语表、47 篇论文索引、16 个算法索引、15 张理论卡索引、符号表、阅读路线、常见误读、开放问题、人物与学派、参考书、写作规范、证明检查清单、数值实验清单、全站导航。"}]
        else:
            specs = load_specs(kind)
        for s in specs:
            if args.only and s["id"] != args.only:
                continue
            units.append((kind, s))
    print(f"units: {len(units)}", flush=True)
    t0 = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(process_unit, k, s, args.force) for k, s in units]
        for i, f in enumerate(concurrent.futures.as_completed(futs), 1):
            try:
                print(f"[{i}/{len(units)}] {f.result()}", flush=True)
            except Exception as e:
                print(f"[{i}/{len(units)}] FAIL {e}", flush=True)
    print(f"elapsed {round((time.time()-t0)/60,1)} min", flush=True)


if __name__ == "__main__":
    main()
