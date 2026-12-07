#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fill missing/short meta fields for generated units, without touching good fields.

Runs after gen_body.py and before merge.py. Each unit with gaps gets one Qwen4
call that returns only the missing fields as JSON; existing fields are preserved.
"""
import concurrent.futures
import json
import os
import re
import sys
import time
import urllib.request

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out")
SPEC = os.path.join(RUN, "content", "specs")
URL = "http://192.168.3.178:8080/v1/chat/completions"
KEY = "fWRItqdHSW1Pv2UPbZba4AxCb12kas"
MODEL = "qwen4"
PROVIDER = os.environ.get("GEN_PROVIDER", "")
if PROVIDER:
    sys.path.insert(0, os.path.join(RUN, "content"))
    import gen_body
    URL, KEY, MODEL = gen_body.load_provider(PROVIDER)
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

SYSTEM = ("你是数学教学站的审稿人。只输出 JSON 对象，不要解释。补写的字段必须具体、"
          "带年份/人名/定理名，不编造数值；不确定的细节用限定语，不写空话。")

STR = {
    "papers": {"background": 30, "problem": 20, "core_idea": 20, "architecture": 20,
               "training": 20, "walkthrough": 40, "pseudocode": 10, "impact": 20,
               "summary": 50, "formula": 4},
    "algorithms": {"problem": 20, "idea": 20, "how": 30, "formula": 4},
    "theory": {"plain": 40, "definition": 25, "formula": 4, "derivation": 25,
               "example": 40, "pseudocode": 10},
    "assessments": {"question": 15, "answer": 15, "explanation": 25, "rubric": 8},
}
LST = {
    "papers": {"pipeline": 3, "innovation": 2, "limitations": 2},
    "algorithms": {"flow": 3, "pros": 2, "cons": 2, "papers": 1},
    "theory": {"variables": 1, "limits": 2, "papers": 1},
    "assessments": {"key_points": 2, "common_errors": 1},
}
EXP = {"papers": {"datasets": 1, "baselines": 1, "results": 10, "limits": 10}}


def call(prompt, max_tokens=3000):
    payload = {
        "model": MODEL,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": prompt}],
        "max_tokens": max_tokens, "temperature": 0.45, "top_p": 0.9,
    }
    if MODEL == "qwen4" or "DeepSeek" in MODEL:
        payload["chat_template_kwargs"] = {"enable_thinking": False}
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    with _OPENER.open(req, timeout=300) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"].strip()


def extract_json(text):
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    a, b = t.find("{"), t.rfind("}")
    if a < 0 or b <= a:
        raise ValueError("no json")
    raw = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", t[a:b + 1])
    return json.loads(raw, strict=False)


def gaps(kind, meta):
    out = []
    for k, n in STR.get(kind, {}).items():
        v = meta.get(k)
        if k == "pseudocode" and isinstance(v, list) and len(v) >= 3:
            continue  # merge.py joins list steps into a string
        if not isinstance(v, str) or len(v.strip()) < n:
            out.append(k)
    for k, n in LST.get(kind, {}).items():
        v = meta.get(k)
        if not isinstance(v, list) or len(v) < n:
            out.append(k)
    if kind == "papers":
        ex = meta.get("experiments") if isinstance(meta.get("experiments"), dict) else {}
        for k, n in EXP["papers"].items():
            v = ex.get(k)
            if k in ("datasets", "baselines"):
                if not isinstance(v, list) or len(v) < n:
                    out.append("experiments." + k)
            elif not isinstance(v, str) or len(v.strip()) < n:
                out.append("experiments." + k)
    return out


def facts(kind, spec, meta):
    base = f"单元：{spec.get('title') or spec.get('name') or spec.get('topic') or spec.get('id')}\n"
    keys = ["background", "problem", "core_idea", "architecture", "summary", "formula",
            "plain", "definition", "derivation", "example", "how", "idea", "question",
            "answer", "explanation", "topic"]
    rows = [f"{k}：{json.dumps(meta[k], ensure_ascii=False)[:1200]}"
            for k in keys if k in meta]
    return base + "\n".join(rows)


def repair(kind, spec):
    d = os.path.join(OUT, kind, spec["id"])
    mp = os.path.join(d, "meta.json")
    if not os.path.exists(mp):
        return None
    try:
        meta = json.load(open(mp, encoding="utf-8"))
    except Exception:
        return None
    miss = gaps(kind, meta)
    if not miss:
        return None
    schema = {
        "papers": '{"background":"...","problem":"...","core_idea":"...","architecture":"...",'
                  '"training":"...","walkthrough":"...","pseudocode":"5-12 行字符串",'
                  '"impact":"...","summary":"...","formula":"$$...$$",'
                  '"pipeline":["5-7 步"],"innovation":["3 条"],"limitations":["3 条"],'
                  '"experiments":{"datasets":["..."],"baselines":["..."],"results":"...","limits":"..."}}',
        "algorithms": '{"problem":"...","idea":"...","how":"...","formula":"$$...$$",'
                      '"flow":["5 步"],"pros":["2 条"],"cons":["2 条"],"papers":["paper-id"]}',
        "theory": '{"plain":"...","definition":"...","formula":"$$...$$","derivation":"...",'
                  '"example":"...","pseudocode":"5-12 行字符串","variables":[{"sym":"...","meaning":"..."}],'
                  '"limits":["3 条"],"papers":["paper-id"]}',
        "assessments": '{"question":"...","answer":"...","explanation":"...",'
                       '"key_points":["3 条"],"common_errors":["2 条"],"rubric":"满分 10：..."}',
    }[kind]
    prompt = f"""下面单元已有 meta 的现状。请只补写这些字段：{', '.join(miss)}。
{facts(kind, spec, meta)}
要求：补写内容必须与已有内容一致，不重复原句；公式用 $$...$$；列表项要具体。
只输出 JSON 对象，可只含被要求补写的字段，形状参考：
{schema}"""
    for _ in range(2):
        try:
            add = extract_json(call(prompt))
            for k, v in add.items():
                if k.startswith("experiments.") and isinstance(v, (str, list)):
                    ex = meta.setdefault("experiments", {})
                    ex[k.split(".", 1)[1]] = v
                elif v not in (None, "", []):
                    meta[k] = v
            if not gaps(kind, meta):
                json.dump(meta, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
                return spec["id"]
            prompt += "\n上一版仍有字段不足；请补齐 " + ", ".join(gaps(kind, meta))
        except Exception as e:
            print("ERR", kind, spec["id"], e, flush=True)
            time.sleep(1)
    return None


def main():
    jobs = []
    for kind in ("papers", "algorithms", "theory", "assessments"):
        specs = json.load(open(os.path.join(SPEC, kind + ".json"), encoding="utf-8"))
        for s in specs:
            if os.path.exists(os.path.join(OUT, kind, s["id"], "meta.json")):
                jobs.append((kind, s))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        fixed = [x for x in ex.map(lambda j: repair(*j), jobs) if x]
    print("repaired:", fixed)
    left = []
    for kind, s in jobs:
        mp = os.path.join(OUT, kind, s["id"], "meta.json")
        if os.path.exists(mp):
            m = json.load(open(mp, encoding="utf-8"))
            g = gaps(kind, m)
            if g:
                left.append((kind, s["id"], g))
    print("still short:", left)


if __name__ == "__main__":
    main()
