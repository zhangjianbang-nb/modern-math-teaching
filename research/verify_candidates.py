#!/usr/bin/env python3
"""Verify candidate paper metadata against arXiv API and Crossref.

Usage:
  python3 -I research/verify_candidates.py --titles
  python3 -I research/verify_candidates.py --discover
"""
import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ARXIV = "https://export.arxiv.org/api/query"
CROSSREF = "https://api.crossref.org/works"
UA = {"User-Agent": "modern-math-teaching/1.0 (research verification)"}
NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}

CANDIDATES = [
    # algebraic geometry
    "Faisceaux algebriques coherents",
    "Sur quelques points d'algebre homologique",
    "Resolution of singularities of an algebraic variety over a field of characteristic zero",
    "La conjecture de Weil I",
    "Flip theorem and the existence of minimal models for 3-folds",
    "Homological algebra of mirror symmetry",
    "Existence of minimal models for varieties of log general type",
    "Prisms and prismatic cohomology",
    "Proof of the geometric Langlands conjecture I",
    "P=W conjecture for GL_n",
    "K-stability of Fano varieties",
    "The geometric Langlands conjecture",
    "Non-abelian Hodge correspondence",
    "Moduli of K3 surfaces",
    "The integral Hodge conjecture",
    # number theory
    "Modular elliptic curves and Fermat's Last Theorem",
    "Ring-theoretic properties of certain Hecke algebras",
    "La conjecture de Weil II",
    "Heegner points and derivatives of L-series",
    "Bounded gaps between primes",
    "Small gaps between primes",
    "The ternary Goldbach conjecture is true",
    "Endlichkeitssatze fur abelsche Varietaten uber Zahlkorpern",
    "Geometrization of the local Langlands correspondence",
    "The Andre-Oort conjecture",
    "Modularity of elliptic curves over imaginary quadratic fields",
    "The Duffin-Schaeffer conjecture",
    "Categorical local Langlands correspondence",
    "The Emerton-Gee stack",
    "Integral p-adic Hodge theory",
    # topology
    "Analysis situs",
    "On manifolds homeomorphic to the 7-sphere",
    "Generalized Poincare's conjecture in dimensions greater than four",
    "The index of elliptic operators I",
    "The topology of four-dimensional manifolds",
    "An application of gauge theory to four-dimensional topology",
    "The entropy formula for the Ricci flow and its geometric applications",
    "The Kervaire invariant problem in dimensions",
    "Pin(2)-equivariant Seiberg-Witten Floer homology and the triangulation conjecture",
    "The virtual Haken conjecture",
    "On the telescope conjecture",
    "The Kervaire invariant one problem in dimension 126",
    "The 4-dimensional smooth Poincare conjecture",
    "Homotopy groups of spheres",
    # PDE / analysis
    "Sur le mouvement d'un liquide visqueux emplissant l'espace",
    "Fourier integral operators I",
    "The Bergman kernel and biholomorphic mappings of pseudoconvex domains",
    "On the Ricci curvature of a compact Kahler manifold and the complex Monge-Ampere equation I",
    "Three-manifolds with positive Ricci curvature",
    "Partial regularity of suitable weak solutions of the Navier-Stokes equations",
    "The proof of the l^2 decoupling conjecture",
    "A theory of regularity structures",
    "The nonlinear stability of Kerr",
    "Volume estimates for unions of convex sets and the Kakeya set conjecture in three dimensions",
    "Global well-posedness and scattering for the energy-critical nonlinear Schrodinger equation",
    "The fractal uncertainty principle",
    "Finite time blowup for an averaged three-dimensional Navier-Stokes equation",
    "Nonuniqueness of weak solutions to the Navier-Stokes equation",
]

DISCOVER_QUERIES = [
    ("math.AG", 'abs:"geometric Langlands"'),
    ("math.AG", 'abs:"P=W"'),
    ("math.AG", 'abs:"K-stability"'),
    ("math.AG", 'abs:"prismatic cohomology"'),
    ("math.AG", 'abs:"derived algebraic geometry"'),
    ("math.AG", 'abs:"moduli" AND abs:"stability"'),
    ("math.NT", 'abs:"Langlands"'),
    ("math.NT", 'abs:"modularity"'),
    ("math.NT", 'abs:"Andre-Oort"'),
    ("math.NT", 'abs:"exponential sums"'),
    ("math.NT", 'abs:"Diophantine"'),
    ("math.AT", 'abs:"telescope conjecture"'),
    ("math.AT", 'abs:"Kervaire invariant"'),
    ("math.GT", 'abs:"4-manifold"'),
    ("math.GT", 'abs:"Floer homology"'),
    ("math.GT", 'abs:"hyperbolic" AND abs:"manifold"'),
    ("math.AP", 'abs:"Kakeya"'),
    ("math.AP", 'abs:"Navier-Stokes"'),
    ("math.AP", 'abs:"regularity structures"'),
    ("math.AP", 'abs:"Schrodinger" AND abs:"scattering"'),
    ("math.AP", 'abs:"minimal surface"'),
    ("math.AP", 'abs:"dispersive"'),
]


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def arxiv_title(title, max_results=3):
    q = urllib.parse.quote(f'ti:"{title}"')
    url = f"{ARXIV}?search_query={q}&max_results={max_results}"
    try:
        raw = fetch(url)
    except Exception as e:
        return {"error": str(e)}
    root = ET.fromstring(raw)
    out = []
    for e in root.findall("a:entry", NS):
        out.append({
            "title": " ".join((e.findtext("a:title", default="", namespaces=NS) or "").split()),
            "published": e.findtext("a:published", default="", namespaces=NS)[:10],
            "id": e.findtext("a:id", default="", namespaces=NS),
            "authors": [a.findtext("a:name", default="", namespaces=NS)
                        for a in e.findall("a:author", NS)][:4],
        })
    return {"matches": out}


def crossref(title, rows=2):
    q = urllib.parse.quote(title)
    url = f"{CROSSREF}?query.bibliographic={q}&rows={rows}&select=title,author,issued,container-title,DOI,type"
    try:
        raw = fetch(url)
    except Exception as e:
        return {"error": str(e)}
    data = json.loads(raw)
    out = []
    for it in data["message"]["items"]:
        out.append({
            "title": (it.get("title") or [""])[0],
            "year": (it.get("issued", {}).get("date-parts") or [[None]])[0][0],
            "container": (it.get("container-title") or [""])[0],
            "doi": it.get("DOI"),
            "type": it.get("type"),
            "authors": [f"{a.get('given','')} {a.get('family','')}".strip()
                        for a in (it.get("author") or [])][:4],
        })
    return {"matches": out}


def discover(cat, phrase, max_results=8):
    q = urllib.parse.quote(f'cat:{cat} AND {phrase} AND submittedDate:[202101010000 TO 202612312359]')
    url = f"{ARXIV}?search_query={q}&max_results={max_results}&sortBy=relevance"
    try:
        raw = fetch(url)
    except Exception as e:
        return {"error": str(e)}
    root = ET.fromstring(raw)
    out = []
    for e in root.findall("a:entry", NS):
        out.append({
            "title": " ".join((e.findtext("a:title", default="", namespaces=NS) or "").split()),
            "published": e.findtext("a:published", default="", namespaces=NS)[:10],
            "id": e.findtext("a:id", default="", namespaces=NS),
        })
    return {"matches": out}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--titles", action="store_true")
    ap.add_argument("--discover", action="store_true")
    ap.add_argument("--out", default="research/meta_candidates.json")
    args = ap.parse_args()
    if not (args.titles or args.discover):
        ap.print_help()
        return 1
    result = {}
    if args.titles:
        for t in CANDIDATES:
            print(f"=== {t}", flush=True)
            ax = arxiv_title(t)
            time.sleep(3)
            cr = crossref(t)
            time.sleep(1)
            result[t] = {"arxiv": ax, "crossref": cr}
            for m in ax.get("matches", []):
                print(f"  arXiv {m['published']} {m['id'].split('/')[-1]} | {m['title'][:100]}")
            for m in cr.get("matches", []):
                print(f"  CR {m['year']} {m['doi']} | {m['title'][:90]} | {m['container'][:40]}")
            print(flush=True)
    if args.discover:
        for cat, phrase in DISCOVER_QUERIES:
            key = f"{cat} :: {phrase}"
            print(f"=== {key}", flush=True)
            res = discover(cat, phrase)
            result[key] = res
            for m in res.get("matches", []):
                print(f"  {m['published']} {m['id'].split('/')[-1]} | {m['title'][:110]}")
            time.sleep(3)
            print(flush=True)
    with open(args.out, "w") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print(f"written {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
