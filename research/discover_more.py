#!/usr/bin/env python3
"""Broader arXiv discovery for 2021+ landmark candidates."""
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "modern-math-teaching/1.0"}
NS = {"a": "http://www.w3.org/2005/Atom"}
QUERIES = [
    'all:"Kervaire invariant"',
    'all:"telescope conjecture"',
    'all:"Andre-Oort"',
    'all:"P=W conjecture"',
    'all:"Kakeya"',
    'all:"Kerr" AND all:"stability"',
    'all:"Navier-Stokes" AND all:"nonuniqueness"',
    'all:"restriction conjecture"',
    'all:"Floer homology" AND all:"knot"',
    'all:"4-manifold"',
    'all:"homotopy groups of spheres"',
    'all:"geometric Langlands"',
    'all:"modularity" AND all:"imaginary quadratic"',
    'all:"exponential sum" AND all:"improvement"',
    'all:"zero density"',
    'all:"regularity structures"',
    'all:"dispersive" AND all:"scattering"',
    'all:"mean curvature flow"',
    'all:"minimal surfaces" AND all:"existence"',
    'all:"Navier-Stokes" AND all:"regularity"',
    'all:"Einstein equations" AND all:"stability"',
    'all:"Yang-Mills" AND all:"mass gap"',
    'all:"K-stability"',
    'all:"moduli" AND all:"K3"',
    'all:"Hodge conjecture"',
    'all:"derived" AND all:"algebraic geometry"',
]


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


out = {}
for q in QUERIES:
    url = ("https://export.arxiv.org/api/query?search_query="
           + urllib.parse.quote(f'{q} AND submittedDate:[202101010000 TO 202612312359]')
           + "&max_results=10&sortBy=relevance")
    print(f"=== {q}", flush=True)
    try:
        root = ET.fromstring(fetch(url))
        rows = []
        for e in root.findall("a:entry", NS):
            row = {
                "title": " ".join((e.findtext("a:title", default="", namespaces=NS) or "").split()),
                "published": e.findtext("a:published", default="", namespaces=NS)[:10],
                "id": e.findtext("a:id", default="", namespaces=NS),
                "authors": [a.findtext("a:name", default="", namespaces=NS)
                            for a in e.findall("a:author", NS)][:4],
            }
            rows.append(row)
            print(f"  {row['published']} {row['id'].split('/')[-1]} | {row['title'][:105]}")
        out[q] = rows
    except Exception as e:
        out[q] = {"error": str(e)}
        print("  ERROR", e)
    time.sleep(3)
    print(flush=True)

with open("research/discover_more.json", "w") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("written research/discover_more.json")
