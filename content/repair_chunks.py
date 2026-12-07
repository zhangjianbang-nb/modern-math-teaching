#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate chunk files that ended up empty/short (failed HTTP retries).

Only touches chunk files smaller than 100 bytes, then reassembles the unit body
from all chunk files. Idempotent and parallel.

Usage:
  python3 content/repair_chunks.py                  # all kinds
  python3 content/repair_chunks.py appendix theory stories
"""
import concurrent.futures
import json
import os
import sys

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RUN, "content"))
import gen_body  # noqa: E402

SPEC = os.path.join(RUN, "content", "specs")
OUT = os.path.join(RUN, "content", "out")


def load_specs(kind):
    if kind == "appendix":
        return [{"id": "appendix", "title": "附录：年表、术语、索引与阅读路线",
                 "note": "15 节：现代数学年表、四支术语表、47 篇论文索引、16 个算法索引、"
                         "15 张理论卡索引、符号表、阅读路线、常见误读、开放问题、人物与学派、"
                         "参考书、写作规范、证明检查清单、数值实验清单、全站导航。"}]
    return json.load(open(os.path.join(SPEC, kind + ".json"), encoding="utf-8"))


def main():
    argv = sys.argv[1:]
    provider = ""
    if "--provider" in argv:
        i = argv.index("--provider")
        provider = argv[i + 1]
        del argv[i:i + 2]
    if provider:
        gen_body.URL, gen_body.KEY, gen_body.MODEL = gen_body.load_provider(provider)
        print(f"provider={provider} model={gen_body.MODEL}", flush=True)
    kinds = argv or ["papers", "algorithms", "theory", "directions",
                     "stories", "book", "assessments", "appendix"]
    tasks = []
    affected = []
    for kind in kinds:
        try:
            specs = load_specs(kind)
        except Exception:
            continue
        for s in specs:
            d = os.path.join(OUT, kind, s["id"])
            cdir = os.path.join(d, "chunks")
            if not os.path.isdir(cdir):
                continue
            unit_tasks = gen_body.unit_tasks(kind, s, {})
            small = []
            for title, idx, part, target, name in unit_tasks:
                cp = os.path.join(cdir, name + ".html")
                if os.path.exists(cp) and os.path.getsize(cp) < 100:
                    small.append((title, idx, part, target, name, cp))
            if not small:
                continue
            meta = gen_body.ensure_meta(kind, s)
            affected.append((kind, s))
            for title, idx, part, target, name, cp in small:
                tasks.append((kind, s, meta, title, idx, part, target, name, cp))
            print(f"== {kind}/{s['id']}: {len(small)} empty chunks", flush=True)

    print(f"total empty chunks: {len(tasks)}", flush=True)

    def work(t):
        kind, s, meta, title, idx, part, target, name, cp = t
        html, st, tok = gen_body.gen_chunk(kind, s, meta, title, idx, part, target, "")
        open(cp, "w", encoding="utf-8").write(html)
        print(f"   {kind}/{s['id']} {name} {st['chars']}字 f{st['formulas']} t{st['tables']}", flush=True)
        return st["chars"]

    total = 0
    workers = int(os.environ.get("REPAIR_WORKERS", "4"))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        for n in ex.map(work, tasks):
            total += n

    for kind, s in affected:
        d = os.path.join(OUT, kind, s["id"])
        cdir = os.path.join(d, "chunks")
        chunks = {}
        for title, idx, part, target, name in gen_body.unit_tasks(kind, s, {}):
            cp = os.path.join(cdir, name + ".html")
            chunks[name] = open(cp, encoding="utf-8").read() if os.path.exists(cp) else ""
        # keep any top-up blocks already written by gen_body
        for extra in ("zz_top", "zz_body1", "zz_body2"):
            cp = os.path.join(cdir, extra + ".html")
            if os.path.exists(cp):
                chunks[extra] = open(cp, encoding="utf-8").read()
        gen_body.assemble(kind, s, chunks)
        print(f"   reassembled {kind}/{s['id']}", flush=True)
    print("regenerated chars:", total)


if __name__ == "__main__":
    main()
