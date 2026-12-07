#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate meta.json for all units using the fast 4090 Qwen4 endpoint."""
import json
import os
import re
import sys
import time
import urllib.request
import concurrent.futures

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(RUN, "content", "specs")
OUT = os.path.join(RUN, "content", "out")
URL = "http://192.168.3.178:8080/v1/chat/completions"
KEY = "fWRItqdHSW1Pv2UPbZba4AxCb12kas"
MODEL = "qwen4"

SYSTEM = ("你是现代数学教学站的资深作者。你写中文数学讲义，概念准确、公式可渲染、有具体定理/数字、"
          "有失效条件。只输出一个合法 JSON 对象，不要 Markdown 代码围栏，不要解释。所有字符串用中文。"
          "公式用 $$...$$（KaTeX），禁止 Unicode 数学符号。不得编造论文中不存在的数值或定理；"
          "不确定时写“论文未给出统一数值”或“预印本主张”。")

PAPER_SCHEMA = """{
 "id": "...", "title": "...", "title_zh": "...", "authors": ["..."], "year": 1955, "venue": "...",
 "type": "foundational|classic|recent|latest", "direction": "ag|nt|top|pa",
 "links": {"paper": "https://..."}, "verified": true,
 "verification": "Crossref DOI / arXiv 摘要页核验 2026-12-05；本讲义据摘要、引言与标准教科书表述重述，未逐行核对原文证明",
 "read_level": "page_verified",
 "background": "≥80 字", "problem": "≥60 字", "core_idea": "≥70 字", "architecture": "≥70 字",
 "modules": ["≥3 个"], "pipeline": ["≥5 步"], "formula": "$$...$$ 主公式",
 "variables": [{"sym": "...", "meaning": "..."}], "training": "≥60 字",
 "hyperparams": [{"name": "...", "value": "...", "role": "..."}],
 "walkthrough": "≥120 字带数字走查", "pseudocode": "5–12 行",
 "experiments": {"datasets": ["≥1"], "baselines": ["≥1"], "results": "≥60 字",
                 "ablations": "≥50 字", "limits": "≥50 字"},
 "innovation": ["≥3 条"], "strengths": ["≥2 条"], "limitations": ["≥3 条"],
 "future_work": ["≥2 条"], "impact": "≥70 字", "successors": ["..."],
 "summary": "≥90 字", "prereq": ["..."], "order": 101, "diff_from_prev": "≥100 字",
 "self_check": ["≥3 问"], "figures": []
}"""

ALG_SCHEMA = """{
 "id": "...", "name": "...", "name_en": "...", "year": 1955, "direction": "ag|nt|top|pa",
 "tier": "classic|recent", "problem": "≥60 字", "idea": "≥60 字", "how": "≥100 字",
 "flow": ["≥5 步"], "formula": "$$...$$", "variables": [{"sym": "...", "meaning": "..."}],
 "pros": ["≥2"], "cons": ["≥2"], "papers": ["..."], "successors": ["..."]
}"""

THEORY_SCHEMA = """{
 "id": "...", "title": "...", "direction": "ag|nt|top|pa", "prereq": ["..."],
 "plain": "≥70 字", "definition": "≥70 字", "formula": "$$...$$",
 "variables": [{"sym": "...", "meaning": "..."}], "derivation": "≥100 字",
 "example": "≥100 字带数字", "pseudocode": "5–12 行", "limits": ["≥3"],
 "system_note": "可选", "papers": ["..."]
}"""

DIR_SCHEMA = """{
 "id": "...", "name": "...", "name_en": "...", "question": "≥60 字", "why": "≥70 字",
 "core_tech": ["≥4"], "teams": ["≥2"], "key_papers": ["..."], "recent": "≥70 字",
 "challenges": ["≥3"], "related": ["..."]
}"""

STORY_SCHEMA = """{
 "id": "...", "title": "...", "scene": "≥100 字",
 "roles": [{"role": "...", "maps_to": "...", "duty": "..."}],
 "plot": [{"act": "第一幕：...", "text": "≥70 字"}],
 "mapping": [{"concept": "...", "entity": "..."}],
 "boundaries": ["≥2 条"], "covers": ["≥2"]
}"""

ASSESS_SCHEMA = """{
 "id": "...", "level": 1, "module": "paper|theory|algo|story", "ref": "...",
 "question": "≥25 字", "answer": "≥25 字", "explanation": "≥50 字",
 "key_points": ["≥3"], "common_errors": ["≥2"], "rubric": "满分 10：..."
}"""


def call(prompt, max_tokens=12000, temperature=0.6):
    body = json.dumps({"model": MODEL, "messages": [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": prompt}],
        "max_tokens": max_tokens, "temperature": temperature, "top_p": 0.95}).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    with urllib.request.urlopen(req, timeout=600) as r:
        d = json.loads(r.read())
    return d["choices"][0]["message"]["content"]


def extract_json(text):
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    a, b = t.find("{"), t.rfind("}")
    if a < 0 or b <= a:
        raise ValueError("no json object")
    return json.loads(t[a:b + 1])


def paper_prompt(s):
    return f"""请为下面这篇论文写 meta.json 的全部内容。论文元数据已经核验，不要改动 id/title/authors/year/venue/type/direction/links/order/prereq/successors。
论文：{s['title']}（{s['title_zh']}），{', '.join(s['authors'])}，{s['year']}，{s['venue']}。
类型：{s['type']}；方向：{s['direction']}；角色：{s['role']}。
Pipeline：请根据论文方法给出 5–7 步（每步 8–20 字）。
主公式：请给出论文的核心公式（$$...$$）。
要求：数学论文没有 benchmark，experiments 按“验证对象/经典结果/定理证据/边界”写；不得编造数值。
字段与长度要求：{PAPER_SCHEMA}
只输出 JSON。"""


def alg_prompt(s):
    return f"""请为下面算法写 meta.json。元数据 id/name/name_en/year/direction/tier/papers/successors 已给定，不要改。
算法：{s['name']}（{s['name_en']}），{s['year']}，方向 {s['direction']}，层级 {s['tier']}。
角色：{s['role']}；流程：{json.dumps(s['flow'], ensure_ascii=False)}；主公式参考：{s['formula']}
字段与长度要求：{ALG_SCHEMA}
只输出 JSON。"""


def theory_prompt(s):
    return f"""请为下面理论卡写 meta.json。id/title/direction/prereq/papers 已给定，不要改。
理论卡：{s['title']}，方向 {s['direction']}，先修 {s['prereq']}。
角色：{s['role']}；主公式参考：{s['formula']}
字段与长度要求：{THEORY_SCHEMA}
只输出 JSON。"""


def dir_prompt(s):
    return f"""请为下面方向写 meta.json。id/name/name_en/key_papers/related 已给定，不要改。
方向：{s['name']}（{s['name_en']}）。
核心问题：{s['question']}；为什么重要：{s['why']}；核心技术：{s['core_tech']}；团队：{s['teams']}；近年趋势：{s['recent']}；挑战：{s['challenges']}
字段与长度要求：{DIR_SCHEMA}
只输出 JSON。"""


def story_prompt(s):
    return f"""请为下面故事写 meta.json。id/title/direction/covers 已给定，不要改。
故事：{s['title']}；场景：{s['scene']}
角色：{json.dumps(s['roles'], ensure_ascii=False)}
剧情：{json.dumps(s['plot'], ensure_ascii=False)}
映射：{json.dumps(s['mapping'], ensure_ascii=False)}
边界：{json.dumps(s['boundaries'], ensure_ascii=False)}
字段与长度要求：{STORY_SCHEMA}
只输出 JSON。"""


def assess_prompt(s):
    return f"""请为下面考核题写 meta.json。id/level/module/ref/direction 已给定，不要改。
题目主题：{s['topic']}；层级 {s['level']}；模块 {s['module']}；引用 {s['ref']}。
字段与长度要求：{ASSESS_SCHEMA}
只输出 JSON。"""


def task_for(kind, s):
    d = os.path.join(OUT, kind, s["id"])
    os.makedirs(d, exist_ok=True)
    mp = os.path.join(d, "meta.json")
    if os.path.exists(mp) and os.path.getsize(mp) > 500:
        return None
    prompts = {"papers": paper_prompt, "algorithms": alg_prompt, "theory": theory_prompt,
               "directions": dir_prompt, "stories": story_prompt, "assessments": assess_prompt}
    return kind, s["id"], mp, prompts[kind](s)


def worker(task):
    kind, uid, mp, prompt = task
    for attempt in range(3):
        try:
            text = call(prompt, max_tokens=6000, temperature=0.5 if attempt else 0.6)
            obj = extract_json(text)
            with open(mp, "w", encoding="utf-8") as f:
                json.dump(obj, f, ensure_ascii=False, indent=1)
            return f"OK {kind}/{uid} {len(text)}"
        except Exception as e:
            time.sleep(2)
            if attempt == 2:
                return f"FAIL {kind}/{uid} {e}"
    return f"FAIL {kind}/{uid}"


def main():
    specs = {k: json.load(open(os.path.join(SPEC, k + ".json"), encoding="utf-8"))
             for k in ["papers", "algorithms", "theory", "directions", "stories", "assessments"]}
    tasks = []
    for kind, rows in specs.items():
        for s in rows:
            t = task_for(kind, s)
            if t:
                tasks.append(t)
    print(f"tasks: {len(tasks)}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for i, r in enumerate(ex.map(worker, tasks), 1):
            print(f"[{i}/{len(tasks)}] {r}", flush=True)
            if i % 10 == 0:
                print("...progress", flush=True)


if __name__ == "__main__":
    main()
