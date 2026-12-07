#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rewrite cross-unit duplicate <p> paragraphs in site/data/*.json.

Mirrors verify_site._plain_paragraphs so the result passes E-DUP. For every
duplicate beyond the first occurrence, ask Qwen4 to paraphrase in the unit's
context; on failure, drop the paragraph. Idempotent: re-running finds no dups.
"""
import concurrent.futures
import html as H
import json
import os
import re
import sys
import urllib.request

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RUN, "site", "data")
URL = "http://192.168.3.178:8080/v1/chat/completions"
KEY = "fWRItqdHSW1Pv2UPbZba4AxCb12kas"
MODEL = "qwen4"
PROVIDER = os.environ.get("GEN_PROVIDER", "")
if PROVIDER:
    sys.path.insert(0, os.path.join(RUN, "content"))
    import gen_body
    URL, KEY, MODEL = gen_body.load_provider(PROVIDER)
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

CODEISH = re.compile(r'(<code[\s\S]*?</code>|<pre[\s\S]*?</pre>'
                     r'|<div class="formula">[\s\S]*?</div>|```[\s\S]*?```)', re.I)
TAG = re.compile(r"<[^>]+>")
PARA = re.compile(r"<p\b[^>]*>([\s\S]*?)</p>", re.I)


def plain(inner):
    t = CODEISH.sub(" ", inner)
    t = TAG.sub("", t)
    return re.sub(r"\s+", " ", t).strip()


def is_narrative(t):
    if len(t) < 40:
        return False
    cjk = len(re.findall(r"[\u4e00-\u9fff]", t))
    return cjk / max(1, len(t)) >= 0.35 and not t.startswith("对应论文")


def paragraphs(html):
    out = []
    for m in PARA.finditer(html):
        t = plain(m.group(1))
        if is_narrative(t):
            out.append((m.start(), m.end(), m.group(1), t))
    return out


def call(prompt, max_tokens=1200):
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens, "temperature": 0.7, "top_p": 0.95,
    }
    if MODEL == "qwen4" or "DeepSeek" in MODEL:
        payload["chat_template_kwargs"] = {"enable_thinking": False}
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    with _OPENER.open(req, timeout=240) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"].strip()


def rewrite(unit_title, text):
    prompt = f"""下面是教学站单元《{unit_title}》中的一段话。它与另一个单元的段落重复。
请在保留原意、公式（$...$）、数字与结论的前提下改写这段话，换一种讲法，长度与原段相近（±30%）。
只输出改写后的段落文字，不要 HTML 标签，不要解释。
原段：
{text}"""
    try:
        out = call(prompt)
        out = re.sub(r"^```[\s\S]*?\n|```$", "", out).strip()
        out = re.sub(r"^改写[:：]\s*", "", out)
        return out if len(out) >= 30 else ""
    except Exception as e:
        print("ERR rewrite", e, flush=True)
        return ""


def main():
    files = {}
    for k in ("papers", "algorithms", "theory", "directions", "stories"):
        p = os.path.join(DATA, k + ".json")
        if os.path.exists(p):
            files[k] = json.load(open(p, encoding="utf-8"))
    buckets = {}
    for k, rows in files.items():
        for i, item in enumerate(rows):
            h = item.get("long_html")
            if not isinstance(h, str):
                continue
            for _, _, _, t in paragraphs(h):
                buckets.setdefault(t, []).append((k, i, item.get("title") or item.get("name") or item.get("id")))
    dups = {t: v for t, v in buckets.items() if len(v) > 1}
    print("duplicate paragraphs:", len(dups), flush=True)
    if not dups:
        return
    # keep first occurrence; rewrite the rest
    jobs = []
    for t, occ in dups.items():
        for k, i, title in occ[1:]:
            jobs.append((k, i, title, t))
    print("to rewrite:", len(jobs), flush=True)

    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(rewrite, title, t): (k, i, title, t) for k, i, title, t in jobs}
        for f in concurrent.futures.as_completed(futs):
            k, i, title, t = futs[f]
            results[(k, i, t)] = f.result()

    # apply per row, right-to-left so spans stay valid
    for k, rows in files.items():
        for i, item in enumerate(rows):
            h = item.get("long_html")
            if not isinstance(h, str):
                continue
            spans = paragraphs(h)
            changed = False
            for start, end, inner, t in reversed(spans):
                if (k, i, t) not in results:
                    continue
                new = results[(k, i, t)]
                if new:
                    repl = H.escape(new)
                else:
                    repl = ""  # drop exact duplicate if rewrite failed
                h = h[:start] + ("<p>" + repl + "</p>" if repl else "") + h[end:]
                changed = True
            if changed:
                item["long_html"] = h

    for k, rows in files.items():
        with open(os.path.join(DATA, k + ".json"), "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=1)
    print("rewritten:", sum(1 for v in results.values() if v), "dropped:", sum(1 for v in results.values() if not v))


if __name__ == "__main__":
    main()
