#!/usr/bin/env python3
"""Check a list of known DOIs against Crossref."""
import json
import urllib.request

DOIS = {
    "Wiles1995": "10.2307/2118559",
    "GrossZagier1986": "10.1007/BF01388809",
    "Faltings1983": "10.1007/BF01394054",
    "Milnor1956": "10.2307/1969984",
    "AtiyahSinger1968": "10.2307/1970715",
    "Freedman1982": "10.4310/jdg/1214437136",
    "Hamilton1982": "10.4310/jdg/1214436922",
    "CKN1982": "10.1002/cpa.3160350604",
    "Hormander1971": "10.1007/BF02392052",
    "Hairer2014": "10.1007/s00222-014-0505-4",
    "Colliander2008": "10.4007/annals.2008.167.769",
    "Smale1961": "10.2307/1970239",
    "Manolescu2016": "10.1090/jams829",
    "Agol2013": "10.4171/dm/421",
    "Mori1988": "10.2307/1990969",
    "Prisms2022": "10.4007/annals.2022.196.3.5",
    "Decoupling2015": "10.4007/annals.2015.182.1.9",
    "Nonunique2019": "10.4007/annals.2019.189.1.3",
    "WeilI1974": "10.1007/BF02684373",
    "WeilII1980": "10.1007/BF02684780",
    "Tohoku1957": "10.2748/tmj/1178244839",
    "Hironaka1964": "10.2307/1970486",
    "FAC1955": "10.2307/1969915",
    "BCHM2010": "10.1090/S0894-0347-09-00649-3",
    "Fefferman1974": "10.1007/BF01406845",
    "Yau1978": "10.1002/cpa.3160310304",
    "Leray1934": "10.1007/BF02547354",
}

out = {}
for key, doi in DOIS.items():
    url = f"https://api.crossref.org/works/{doi}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "modern-math-teaching/1.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read())["message"]
        out[key] = {
            "doi": doi,
            "title": (data.get("title") or [""])[0],
            "year": (data.get("issued", {}).get("date-parts") or [[None]])[0][0],
            "container": (data.get("container-title") or [""])[0],
            "authors": [f"{a.get('given','')} {a.get('family','')}".strip()
                        for a in (data.get("author") or [])][:5],
        }
        print(key, "|", out[key]["year"], "|", out[key]["title"][:90], "|", out[key]["container"][:50])
    except Exception as e:
        out[key] = {"doi": doi, "error": str(e)}
        print(key, "ERROR", e)

with open("research/dois_checked.json", "w") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("written research/dois_checked.json")
