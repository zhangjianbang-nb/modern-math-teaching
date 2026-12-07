#!/usr/bin/env python3
"""Targeted Crossref/arXiv checks for papers whose exact-title search failed."""
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "modern-math-teaching/1.0"}
NS = {"a": "http://www.w3.org/2005/Atom"}
QUERIES = [
    "On manifolds homeomorphic to the 7-sphere",
    "Endlichkeitssatze fur abelsche Varietaten uber Zahlkorpern",
    "Global well-posedness and scattering for the energy-critical nonlinear Schrodinger equation in R^3",
    "The Kervaire invariant problem in dimensions 2^j-2",
    "The Kervaire invariant one problem in dimension 126",
    "On the telescope conjecture",
    "Analysis situs Poincare",
    "P=W conjecture",
    "Andre-Oort conjecture",
    "K-stability of Fano varieties an algebro-geometric approach",
    "The nonlinear stability of Kerr",
    "The nonlinear stability of slowly rotating Kerr black holes",
    "The topology of four-dimensional manifolds",
    "Modularity of elliptic curves over imaginary quadratic fields",
    "Compact moduli of K3 surfaces",
    "The geometric Langlands conjecture II",
    "Geometrization of the local Langlands correspondence",
]


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()


def crossref(q):
    url = ("https://api.crossref.org/works?query.bibliographic=" + urllib.parse.quote(q)
           + "&rows=3&select=title,author,issued,container-title,DOI,type")
    try:
        data = json.loads(fetch(url))
        return [{
            "title": (it.get("title") or [""])[0],
            "year": (it.get("issued", {}).get("date-parts") or [[None]])[0][0],
            "container": (it.get("container-title") or [""])[0],
            "doi": it.get("DOI"),
        } for it in data["message"]["items"]]
    except Exception as e:
        return [{"error": str(e)}]


def arxiv(q):
    url = ("https://export.arxiv.org/api/query?search_query="
           + urllib.parse.quote(f'ti:"{q}"') + "&max_results=4")
    try:
        root = ET.fromstring(fetch(url))
        return [{
            "title": " ".join((e.findtext("a:title", default="", namespaces=NS) or "").split()),
            "published": e.findtext("a:published", default="", namespaces=NS)[:10],
            "id": e.findtext("a:id", default="", namespaces=NS),
        } for e in root.findall("a:entry", NS)]
    except Exception as e:
        return [{"error": str(e)}]


out = {}
for q in QUERIES:
    print(f"=== {q}", flush=True)
    cr = crossref(q)
    for m in cr:
        if "error" in m:
            print("  CR ERROR", m["error"])
        else:
            print(f"  CR {m['year']} {m['doi']} | {m['title'][:95]} | {m['container'][:45]}")
    time.sleep(1)
    ax = arxiv(q)
    for m in ax:
        if "error" in m:
            print("  ARXIV ERROR", m["error"])
        else:
            print(f"  AX {m['published']} {m['id'].split('/')[-1]} | {m['title'][:95]}")
    out[q] = {"crossref": cr, "arxiv": ax}
    time.sleep(3)
    print(flush=True)

with open("research/targeted_checks.json", "w") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("written research/targeted_checks.json")
