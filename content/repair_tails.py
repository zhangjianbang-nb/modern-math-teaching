#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Repair bodies whose visible text ends mid-sentence.

Generation occasionally hits max_tokens; gen_chunk keeps the best partial output.
This pass asks the model to continue from the cut point for 150-350 chars and
close the paragraph with terminal punctuation. Run AFTER all generation and
BEFORE merge.py (assemble would overwrite the repair).
"""
import concurrent.futures
import glob
import json
import os
import re
import urllib.request

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RUN, "content", "out")
URL = "http://192.168.3.178:8080/v1/chat/completions"
KEY = "fWRItqdHSW1Pv2UPbZba4AxCb12kas"
MODEL = "qwen4"

SYSTEM = ("你是现代数学教学站的资深作者。你只做一件事：把被截断的段落补完，"
          "保持原有术语、符号与语气，最后以句号收束。只输出续写正文，不要标题、"
          "不要解释、不要 Markdown 代码围栏。")

TERM = "。！？.!?）)”\""


def visible(html):
    s = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip()


def call(prompt, max_tokens=900):
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": prompt}],
        "max_tokens": max_tokens, "temperature": 0.4, "top_p": 0.95,
        "chat_template_kwargs": {"enable_thinking": False},
    }).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    with urllib.request.urlopen(req, timeout=240) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"].strip()


def clean_cont(text):
    t = re.sub(r"^```(?:html)?\s*", "", text.strip())
    t = re.sub(r"\s*```$", "", t)
    # drop any heading the model added
    t = re.sub(r"<h[1-4][^>]*>[\s\S]*?</h[1-4]>", "", t, count=1)
    t = re.sub(r"<!--FIG:[a-z-]+-->", "", t)
    return t.strip()


def repair(path):
    html = open(path, encoding="utf-8").read()
    txt = visible(html)
    if not txt or txt[-1] in TERM:
        return path, 0, "ok"
    tail = txt[-1400:]
    prompt = f"""下面这段数学讲义在末尾被截断了（断点在最后一句中间）。请从断点处续写 180–320 个汉字，
补完这句话，并把这一节收束到一个自然段；最后必须以句号结尾。如果断点处有未闭合的 $ 或 $$，
请先补上对应的闭合定界符，再继续写正文。不要重复已有内容，不要新起标题，
不要总结全文。只输出续写正文（可以含公式，公式用 $$...$$）。
节选末尾：
{tail}"""
    best = ""
    for _ in range(2):
        try:
            cont = clean_cont(call(prompt))
            if not cont:
                continue
            if len(visible(cont)) > len(visible(best)):
                best = cont
            if visible(cont) and visible(cont)[-1] in TERM:
                break
        except Exception as e:
            print("ERR", path, e, flush=True)
    if not best:
        return path, 0, "failed"
    # keep block structure: append after the last closing block if the tail is a paragraph
    if re.search(r"</p>\s*$", html):
        html = html.rstrip() + "\n<p>" + best + "</p>\n"
    elif re.search(r"</div>\s*$", html):
        html = html.rstrip() + "\n<p>" + best + "</p>\n"
    else:
        html = html.rstrip() + "\n" + best + "\n"
    open(path, "w", encoding="utf-8").write(html)
    return path, len(visible(best)), "repaired"


def main():
    paths = sorted(glob.glob(os.path.join(OUT, "**", "body*.html"), recursive=True))
    todo = []
    for p in paths:
        t = visible(open(p, encoding="utf-8").read())
        if t and t[-1] not in TERM:
            todo.append(p)
    print("bodies", len(paths), "to repair", len(todo), flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for p, n, st in ex.map(repair, todo):
            print(st, n, os.path.relpath(p, OUT), flush=True)


if __name__ == "__main__":
    main()
