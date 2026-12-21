#!/usr/bin/env python3
"""Geocode every raw record's place against OpenStreetMap Nominatim, constrained to its district bbox.
Writes data/geocache.json (query -> result) and data/geo_overrides.json (raw place|district -> coords).
Manual fixes in data/geo_manual.json always win. Rate-limited to 1 req/s per Nominatim policy."""
import json, glob, os, re, time, urllib.parse, urllib.request, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from build import BBOX, norm_district, hav

CACHE = os.path.join(ROOT, "data", "geocache.json")
OVR = os.path.join(ROOT, "data", "geo_overrides.json")
cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
GENERIC = r"\b(slum|forest|forests|village|villages|area|areas|hamlets?|belt|heights|outskirts of|near|town|city|district|tehsil|sector|army camp|camp|police station|post|nallah|range|top|region|upper|lower|general|jungle|of|the|then|now|in|en route|on|road|highway)\b"

def candidates(place, tehsil):
    parts = re.split(r",|/|\(|\)|;| near | - |–| and ", place or "")
    out = []
    for p in parts:
        c = re.sub(GENERIC, " ", p, flags=re.I)
        c = re.sub(r"[^A-Za-z .'-]", " ", c)
        c = re.sub(r"\s+", " ", c).strip(" .-")
        if len(c) >= 3 and c.lower() not in ("jammu", "kashmir", "j&k") and c not in out: out.append(c)
    return out[:4], (tehsil or "").strip()

def q(name, dist):
    key = f"{name}|{dist}"
    if key in cache: return cache[key]
    b = BBOX[dist]
    params = urllib.parse.urlencode({"q": f"{name}, {dist}", "format": "jsonv2", "limit": 5, "countrycodes": "in",
        "viewbox": f"{b[2]},{b[1]},{b[3]},{b[0]}", "bounded": 1})
    req = urllib.request.Request("https://nominatim.openstreetmap.org/search?" + params,
                                 headers={"User-Agent": "terintell-research-geocoder/0.1"})
    try:
        res = json.load(urllib.request.urlopen(req, timeout=20))
    except Exception as e:
        print("ERR", key, e, file=sys.stderr); res = None
    time.sleep(1.1)
    best = None
    if res:
        pref = [x for x in res if x.get("category") in ("place","boundary","landuse","military","amenity","natural","tourism","building","railway","aeroway")]
        r = (pref or res)[0]
        best = {"lat": float(r["lat"]), "lon": float(r["lon"]), "name": r.get("display_name", "")[:120],
                "type": r.get("addresstype") or r.get("type"), "query": name}
    cache[key] = best
    return best

PREC = {"village": "village", "hamlet": "village", "isolated_dwelling": "exact", "neighbourhood": "exact",
        "suburb": "exact", "quarter": "exact", "amenity": "exact", "building": "exact", "military": "exact",
        "town": "town", "city": "town", "county": "tehsil", "state_district": "district", "district": "district"}

def main():
    ovr = {}
    seen = set()
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "raw", "*.jsonl"))):
        for line in open(f):
            if not line.strip(): continue
            r = json.loads(line); dist = norm_district(r.get("district"))
            k = f"{r.get('place','')}|{dist}"
            if k in seen or dist not in BBOX: continue
            seen.add(k)
            cands, teh = candidates(r.get("place"), r.get("tehsil"))
            hit = None
            for c in cands:
                hit = q(c, dist)
                if hit: hit = dict(hit, precision=PREC.get(hit["type"], "village")); break
            if not hit and teh:
                h = q(teh, dist)
                if h: hit = dict(h, precision="tehsil")
            old = (r.get("lat"), r.get("lon"))
            moved = round(hav(old, (hit["lat"], hit["lon"])), 1) if hit and old[0] else None
            ovr[k] = {"hit": hit, "orig": old, "moved_km": moved, "cands": cands}
            print(f"{'OK ' if hit else 'MISS'} {moved if moved is not None else '-':>6} km  {dist:9} {r.get('place','')[:50]:50} -> {hit['query'] + ' | ' + hit['name'][:60] if hit else cands}", flush=True)
            json.dump(cache, open(CACHE, "w"), indent=0)
    json.dump(ovr, open(OVR, "w"), indent=1, ensure_ascii=False)
    print("done", sum(1 for v in ovr.values() if v["hit"]), "/", len(ovr))

if __name__ == "__main__":
    main()
