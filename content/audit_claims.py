#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract high-risk factual sentences from each paper and ask Qwen4 to audit.

Focus: years, theorem attributions, dimensions, named constructions. The model
is asked to return ok/wrong/uncertain per sentence and a minimal correction.
This is a triage pass, not an automatic rewrite: results go to audit_claims.json
and flagged sentences are printed for human review.
"""
import concurrent.futures
import glob
import json
import os
import re
import sys
import urllib.request

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out")
SPEC = os.path.join(RUN, "content", "specs")
RESULT = os.path.join(RUN, "content", "audit_claims.json")
URL = "http://192.168.3.178:8080/v1/chat/completions"
KEY = "fWRItqdHSW1Pv2UPbZba4AxCb12kas"
MODEL = "qwen4"
PROVIDER = os.environ.get("GEN_PROVIDER", "")
if PROVIDER:
    sys.path.insert(0, os.path.join(RUN, "content"))
    import gen_body
    URL, KEY, MODEL = gen_body.load_provider(PROVIDER)
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

SYSTEM = ("你是数学史与数学事实审稿人，专长是代数几何、数论、拓扑与 PDE。"
          "你只输出 JSON 数组，不要解释性前后缀。判断时优先看人名、年份、定理归属、"
          "维数与假设条件；不确定就标 uncertain，绝不编造。")

YEAR = re.compile(r"(1[6-9]\d{2}|20\d{2})")
NAME = re.compile(r"[\u4e00-\u9fa5]{2,4}（\d{4}")
KEY = re.compile(r"定理|猜想|证明了|引入|构造|提出|获得|发表")


def visible(html):
    s = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip()


def sentences(html):
    t = visible(html)
    parts = re.split(r"(?<=[。！？])", t)
    return [p.strip() for p in parts if 18 <= len(p.strip()) <= 260]


def pick(html, limit=14):
    ss = sentences(html)
    scored = []
    for s in ss:
        score = 0
        if YEAR.search(s):
            score += 3
        if NAME.search(s):
            score += 3
        if KEY.search(s):
            score += 1
        if re.search(r"\d+\s*维|dim|维数", s):
            score += 1
        if score:
            scored.append((score, s))
    scored.sort(key=lambda x: -x[0])
    out, seen = [], set()
    for _, s in scored:
        if s in seen:
            continue
        seen.add(s)
        out.append(s)
        if len(out) >= limit:
            break
    return out


def call(prompt, max_tokens=1600):
    payload = {
        "model": MODEL,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": prompt}],
        "max_tokens": max_tokens, "temperature": 0.1, "top_p": 0.9,
    }
    if MODEL == "qwen4" or "DeepSeek" in MODEL:
        payload["chat_template_kwargs"] = {"enable_thinking": False}
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    with _OPENER.open(req, timeout=240) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"].strip()


def audit(s):
    pid = s["id"]
    d = os.path.join(OUT, "papers", pid)
    b1 = open(os.path.join(d, "body1.html"), encoding="utf-8").read()
    b2 = open(os.path.join(d, "body2.html"), encoding="utf-8").read()
    claims = pick(b1 + " " + b2)
    if not claims:
        return {"id": pid, "claims": []}
    numbered = "\n".join(f"{i}. {c}" for i, c in enumerate(claims))
    prompt = f"""论文：《{s['title']}》（{', '.join(s['authors'])}，{s['year']}，{s['venue']}）。
下面是从教学讲义中摘出的 {len(claims)} 个高风险事实句。请逐条判断事实是否正确：
{numbered}
只输出 JSON 数组，元素形如：
{{"i":0,"verdict":"ok|wrong|uncertain","fix":"若 wrong，给出最小修正句；否则空","why":"不超过 40 字"}}
不要输出数组以外的任何文字。"""
    try:
        text = call(prompt)
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
        a, b = text.find("["), text.rfind("]")
        arr = json.loads(text[a:b + 1], strict=False)
        return {"id": pid, "claims": claims, "verdicts": arr}
    except Exception as e:
        return {"id": pid, "claims": claims, "error": str(e)}


def main():
    specs = json.load(open(os.path.join(SPEC, "papers.json"), encoding="utf-8"))
    specs = [s for s in specs if os.path.exists(os.path.join(OUT, "papers", s["id"], "body1.html"))]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(audit, specs))
    json.dump(rows, open(RESULT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    nflag = 0
    for r in rows:
        if r.get("error"):
            print("ERR", r["id"], r["error"])
            continue
        flags = [(v, r["claims"][v["i"]]) for v in r.get("verdicts", [])
                 if isinstance(v, dict) and v.get("verdict") != "ok" and 0 <= v.get("i", -1) < len(r["claims"])]
        if flags:
            nflag += 1
            print("==", r["id"])
            for v, c in flags:
                print(" ", v.get("verdict"), "|", c[:120])
                if v.get("fix"):
                    print("   fix:", v["fix"][:160])
    print("papers with flags:", nflag, "/", len(rows))


if __name__ == "__main__":
    main()
