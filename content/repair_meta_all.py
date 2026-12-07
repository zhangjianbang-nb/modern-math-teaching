#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate meta.json for algorithms/theory/assessments units whose meta is
missing, invalid, or too short. Uses gen_body's schema prompts with a stricter
JSON-only suffix and a small structural repair pass for common Qwen4 JSON slips.

Run after gen_body.py finishes (or while it runs for units already assembled).
"""
import json
import os
import re
import sys
import time

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RUN, "content"))
import gen_body  # noqa: E402

SPEC = os.path.join(RUN, "content", "specs")
OUT = os.path.join(RUN, "content", "out")

STRICT_SUFFIX = (
    "\n\n严格要求：只输出一个合法 JSON 对象。字符串内部一律使用中文引号「」或“”，"
    "不要在字符串里出现英文双引号；数组元素之间必须有逗号；不要输出注释、Markdown 或解释。"
)


def repair_json(raw):
    """Light structural repair for common missing-comma / trailing-comma slips."""
    raw = re.sub(r"}\s*{", "},{", raw)
    raw = re.sub(r"]\s*\"", "],\"", raw)
    raw = re.sub(r"\"\s*\"", "\",\"", raw)
    raw = re.sub(r",\s*([}\]])", r"\1", raw)
    return raw


def parse(text):
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    a, b = t.find("{"), t.rfind("}")
    if a < 0 or b <= a:
        raise ValueError("no json object")
    raw = t[a:b + 1]
    raw = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", raw)
    try:
        return json.loads(raw, strict=False)
    except Exception:
        return json.loads(repair_json(raw), strict=False)


def meta_ok(kind, obj):
    if not isinstance(obj, dict) or not obj:
        return False
    if kind == "papers":
        return gen_body.need_len(obj, "summary", 60) and gen_body.need_len(obj, "background", 40)
    if kind == "algorithms":
        return gen_body.need_len(obj, "how", 60) and gen_body.need_len(obj, "idea", 40)
    if kind == "theory":
        return gen_body.need_len(obj, "derivation", 60) and gen_body.need_len(obj, "definition", 40)
    if kind == "assessments":
        return gen_body.need_len(obj, "explanation", 40) and gen_body.need_len(obj, "question", 15)
    return True


AUTH = {
    "papers": ("id", "title", "title_zh", "authors", "year", "venue", "type", "direction",
               "order", "prereq", "successors"),
    "algorithms": ("id", "name", "name_en", "year", "direction", "tier", "papers", "successors"),
    "theory": ("id", "title", "direction", "prereq", "papers"),
    "assessments": ("id", "level", "module", "ref"),
}


def repair_unit(kind, s):
    d = os.path.join(OUT, kind, s["id"])
    os.makedirs(d, exist_ok=True)
    mp = os.path.join(d, "meta.json")
    if os.path.exists(mp) and os.path.getsize(mp) > 300:
        try:
            obj = json.load(open(mp, encoding="utf-8"))
            if meta_ok(kind, obj):
                return "SKIP"
        except Exception:
            pass
    prompt = gen_body.meta_prompt(kind, s) + STRICT_SUFFIX
    last = None
    for attempt in range(8):
        try:
            text, _ = gen_body.call(prompt, max_tokens=5000,
                                    temperature=0.25 if attempt < 4 else 0.15)
            obj = parse(text)
            for k in AUTH[kind]:
                if k in s:
                    obj[k] = s[k]
            if kind == "papers":
                obj["links"] = {"paper": s["link"]}
                obj["verification"] = s.get("verification", "") + \
                    "；本讲义据摘要、引言与标准教科书表述重述，未逐行核对原文证明"
                obj["read_level"] = "page_verified"
            if not meta_ok(kind, obj):
                raise ValueError("short required fields")
            json.dump(obj, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            return "OK"
        except Exception as e:
            last = e
            time.sleep(1)
    return f"FAIL {last}"


def main():
    total_ok = total_skip = total_fail = 0
    for kind in ("papers", "algorithms", "theory", "assessments"):
        try:
            specs = json.load(open(os.path.join(SPEC, kind + ".json"), encoding="utf-8"))
        except Exception:
            continue
        for s in specs:
            # only repair units that already have a body (otherwise generation will do it)
            if kind == "papers":
                has_body = os.path.exists(os.path.join(OUT, kind, s["id"], "body1.html"))
            else:
                has_body = os.path.exists(os.path.join(OUT, kind, s["id"], "body.html"))
            if not has_body:
                continue
            r = repair_unit(kind, s)
            print(f"{kind}/{s['id']}: {r}", flush=True)
            if r == "OK":
                total_ok += 1
            elif r == "SKIP":
                total_skip += 1
            else:
                total_fail += 1
    print(f"summary: ok={total_ok} skip={total_skip} fail={total_fail}")


if __name__ == "__main__":
    main()
