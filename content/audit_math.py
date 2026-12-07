#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit the three most visible formulas of each paper with Qwen4.

For every paper: meta.formula (shown on the card/detail header) plus the first
$$...$$ block in body1 and body2. Ask for a verdict and a corrected formula.
Writes content/audit_math.json; does NOT edit content automatically.
"""
import concurrent.futures
import json
import os
import re
import sys
import urllib.request

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out")
SPEC = os.path.join(RUN, "content", "specs")
RESULT = os.path.join(RUN, "content", "audit_math.json")
URL = "http://192.168.3.178:8080/v1/chat/completions"
KEY = "fWRItqdHSW1Pv2UPbZba4AxCb12kas"
MODEL = "qwen4"
PROVIDER = os.environ.get("GEN_PROVIDER", "")
if PROVIDER:
    sys.path.insert(0, os.path.join(RUN, "content"))
    import gen_body
    URL, KEY, MODEL = gen_body.load_provider(PROVIDER)
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

SYSTEM = ("你是数学论文审稿人，专长是代数几何、数论、拓扑与 PDE。"
          "你只输出 JSON，不要解释性前后缀。判断公式时优先看符号、量词、假设条件与结论方向；"
          "不确定就标 uncertain，绝不编造。")


def call(prompt, max_tokens=1200):
    payload = {
        "model": MODEL,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": prompt}],
        "max_tokens": max_tokens, "temperature": 0.2, "top_p": 0.9,
    }
    if MODEL == "qwen4" or "DeepSeek" in MODEL:
        payload["chat_template_kwargs"] = {"enable_thinking": False}
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    with _OPENER.open(req, timeout=180) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"].strip()


def first_display(html):
    m = re.search(r"\$\$[\s\S]{4,}?\$\$", html)
    return m.group(0) if m else ""


def audit(s):
    pid = s["id"]
    d = os.path.join(OUT, "papers", pid)
    mp = os.path.join(d, "meta.json")
    if not os.path.exists(mp):
        return {"id": pid, "error": "no meta"}
    meta = json.load(open(mp, encoding="utf-8"))
    b1 = open(os.path.join(d, "body1.html"), encoding="utf-8").read() if os.path.exists(os.path.join(d, "body1.html")) else ""
    b2 = open(os.path.join(d, "body2.html"), encoding="utf-8").read() if os.path.exists(os.path.join(d, "body2.html")) else ""
    prompt = f"""论文：《{s['title']}》（{', '.join(s['authors'])}，{s['year']}，{s['venue']}）。
教学站写了三处公式，请逐条判断它们是否属于该论文、数学表述是否正确：
A. meta 主公式：
{meta.get('formula','')}
B. 正文第一处 display 公式：
{first_display(b1)}
C. 正文第二处 display 公式：
{first_display(b2)}
只输出 JSON 对象：
{{"A":{{"verdict":"ok|wrong|uncertain","corrected":"$$...$$ 或空","reason":"..."}},
  "B":{{...}}, "C":{{...}}}}
corrected 只在 verdict=wrong 时给；不确定就 uncertain。"""
    try:
        text = call(prompt)
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
        a, b = text.find("{"), text.rfind("}")
        if a < 0 or b <= a:
            raise ValueError("no json object")
        raw = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text[a:b + 1])
        obj = json.loads(raw, strict=False)
        obj["id"] = pid
        return obj
    except Exception as e:
        return {"id": pid, "error": str(e)}


def main():
    specs = json.load(open(os.path.join(SPEC, "papers.json"), encoding="utf-8"))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(audit, specs))
    json.dump(rows, open(RESULT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    bad = 0
    for r in rows:
        if r.get("error"):
            print("ERR", r["id"], r["error"])
            continue
        flags = [(k, r[k].get("verdict")) for k in "ABC" if isinstance(r.get(k), dict) and r[k].get("verdict") != "ok"]
        if flags:
            bad += 1
            print(r["id"], flags)
            for k, _ in flags:
                print("  ", k, r[k].get("corrected", "")[:160], "|", r[k].get("reason", "")[:100])
    print("papers with non-ok formulas:", bad, "/", len(rows))


if __name__ == "__main__":
    main()
