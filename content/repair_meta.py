#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate meta.json for units whose body exists but meta is missing/short.

Run after gen_body.py finishes. Uses gen_body.ensure_meta so the schema and
authoritative metadata handling stay identical.
"""
import glob
import json
import os
import sys

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RUN, "content"))
import gen_body  # noqa: E402

SPEC = os.path.join(RUN, "content", "specs")
OUT = os.path.join(RUN, "content", "out")

PROVIDER = os.environ.get("GEN_PROVIDER", "")
if PROVIDER:
    gen_body.URL, gen_body.KEY, gen_body.MODEL = gen_body.load_provider(PROVIDER)


def main():
    specs = json.load(open(os.path.join(SPEC, "papers.json"), encoding="utf-8"))
    fixed = []
    for s in specs:
        d = os.path.join(OUT, "papers", s["id"])
        mp = os.path.join(d, "meta.json")
        body_ok = os.path.exists(os.path.join(d, "body1.html")) and os.path.exists(os.path.join(d, "body2.html"))
        if not body_ok:
            continue
        if os.path.exists(mp) and os.path.getsize(mp) > 300:
            continue
        print("REGEN", s["id"], flush=True)
        obj = gen_body.ensure_meta("papers", s)
        if obj:
            fixed.append(s["id"])
    print("fixed:", fixed)


if __name__ == "__main__":
    main()
