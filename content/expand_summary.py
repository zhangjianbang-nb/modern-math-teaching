#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Expand summary.json sections to >=800 visible chars each using Qwen4."""
import json
import os
import sys
import urllib.request
import concurrent.futures

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(RUN, "content", "out", "pages", "summary.json")
URL = "http://192.168.3.178:8080/v1/chat/completions"
KEY = "fWRItqdHSW1Pv2UPbZba4AxCb12kas"

SYSTEM = ("你是现代数学教学站的资深作者。写中文说明文，概念准确，有具体人名、年份、定理名，"
          "不空泛。只输出正文，不要标题，不要 Markdown，不要解释。公式用 $$...$$。")


def call(prompt, max_tokens=2200):
    body = json.dumps({"model": "qwen4", "messages": [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": prompt}],
        "max_tokens": max_tokens, "temperature": 0.5,
        "chat_template_kwargs": {"enable_thinking": False}}).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"].strip()


def one(sec):
    title, body = sec["title"], sec.get("body", "")
    prompt = f"""请把下面这一节扩写到 900–1100 个汉字。保留原有事实与判断，补充具体人名、年份、定理名、代表工作，
不要重复同义句，不要写“综上所述”之类空话。只输出正文。
标题：{title}
原文：{body}"""
    text = call(prompt)
    return title, text


def main():
    d = json.load(open(PATH, encoding="utf-8"))
    secs = d.get("sections", [])
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        for title, text in ex.map(one, secs):
            for s in secs:
                if s["title"] == title:
                    s["body"] = text
            print(title, len(text), flush=True)
    json.dump(d, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
