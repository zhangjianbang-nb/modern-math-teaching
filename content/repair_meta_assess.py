#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fill meta.json for assessment units whose body exists but meta is missing.

Only the six units left over from the quick pass need this; ensure_meta uses the
same schema and thinking-off call path as gen_body.py.
"""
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

IDS = [
    "q-prisms-2022-07",
    "q-ns-nonunique-2019-42",
    "q-padic-duffin-2021-43",
    "q-homotopy-families-2024-44",
    "q-4manifold-counterexamples-2022-45",
    "q-theory-kstability-01",
]


def main():
    specs = {s["id"]: s for s in json.load(open(os.path.join(SPEC, "assessments.json"), encoding="utf-8"))}
    for qid in IDS:
        s = specs[qid]
        print("REGEN", qid, flush=True)
        obj = gen_body.ensure_meta("assessments", s)
        print("  ->", bool(obj), len(obj.get("explanation", "")) if obj else 0, flush=True)


if __name__ == "__main__":
    main()
