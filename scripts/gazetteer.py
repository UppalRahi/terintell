#!/usr/bin/env python3
"""Second-pass geocoder: match places not verified by OSM against the GeoNames J&K gazetteer
(data/ref/geonames_jk.tsv), with fuzzy spelling, constrained to district bbox and <=30 km from the
agent estimate. Output: data/geo_gazetteer.json  (same shape as geo_overrides.json)."""
import json, glob, os, re, sys, difflib, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from build import BBOX, norm_district, hav
from geocode import candidates

def nz(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z]", "", s)
    for a, b in (("oo", "u"), ("ee", "i"), ("aa", "a"), ("w", "v"), ("dh", "d"), ("bh", "b"), ("kh", "k"), ("th", "t"), ("ph", "f")):
        s = s.replace(a, b)
    return s

rows = []
for line in open(os.path.join(ROOT, "data", "ref", "geonames_jk.tsv"), encoding="utf-8"):
    gid, name, ascii_, alts, lat, lon, fcl, fcode = line.rstrip("\n").split("\t")
    names = {name, ascii_} | {a for a in alts.split(",") if a and re.search(r"[A-Za-z]", a)}
    rows.append({"names": names, "keys": {nz(n) for n in names}, "lat": float(lat), "lon": float(lon),
                 "fcl": fcl, "fcode": fcode, "name": ascii_})
index = {}
for r in rows:
    for k in r["keys"]: index.setdefault(k, []).append(r)
allkeys = list(index)

STOP = {"gali","ghat","kotli","katha","nala","nalla","kandi","top","dhar","battal","camp","sector","loc","jungle","bus","stand","police","station","army","base","village","forest","temple","road","jammu","kashmir"}
OK_CODES = ("PPL","PPLX","PPLL","PPLQ","PPLF","PPLS","TMPL","MT","MTS","PASS","LCTY","HLL","RDGE","SPUR","FRST","MILB","INSM","AIRB","AIRP","RSTN","BUSTN")
def find(cand, dist, orig):
    b = BBOX[dist]; k = nz(cand)
    if len(k) < 4 or cand.lower() in STOP: return None
    keys = [k] if k in index else [x for x in difflib.get_close_matches(k, allkeys, n=6, cutoff=0.86) if x[:3] == k[:3]]
    best = None
    for kk in keys:
        for r in index[kk]:
            if not (b[0] <= r["lat"] <= b[1] and b[2] <= r["lon"] <= b[3]): continue
            if r["fcode"] not in OK_CODES: continue
            d = hav(orig, (r["lat"], r["lon"])) if orig[0] else 0
            if d > (30 if kk == k else 15): continue
            score = (0 if kk == k else 1, d)
            if best is None or score < best[0]: best = (score, r, kk, d)
    return best

def main():
    osm = json.load(open(os.path.join(ROOT, "data", "geo_overrides.json")))
    out, seen = {}, set()
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "raw", "*.jsonl"))):
        for line in open(f):
            if not line.strip(): continue
            r = json.loads(line); dist = norm_district(r.get("district"))
            key = f"{r.get('place','')}|{dist}"
            if key in seen or dist not in BBOX: continue
            seen.add(key)
            try: orig = (float(r["lat"]), float(r["lon"]))
            except Exception: orig = (None, None)
            cands, _ = candidates(r.get("place"), r.get("tehsil"))
            cands = [c for c in cands if nz(c) not in (nz(dist), nz(r.get("tehsil") or "x"))]
            hit = None
            for c in cands:
                for w in [c]:
                    m = find(w, dist, orig)
                    if m: hit = (c, w, m); break
                if hit: break
            if hit:
                c, w, (score, g, kk, d) = hit
                prec = "village" if g["fcl"] == "P" else "exact" if g["fcl"] in ("S", "T", "V", "H") else "village"
                if c != cands[0]: prec = "town"
                out[key] = {"hit": {"lat": g["lat"], "lon": g["lon"], "name": f"{g['name']} ({g['fcode']}, GeoNames)",
                                    "query": w, "precision": prec, "fuzzy": score[0] == 1}, "moved_km": round(d, 1)}
                print(f"OK {'~' if score[0] else '='} {d:5.1f} km {dist:9} {r.get('place','')[:48]:48} -> {g['name']} [{g['fcode']}]")
    json.dump(out, open(os.path.join(ROOT, "data", "geo_gazetteer.json"), "w"), indent=1, ensure_ascii=False)
    print("matched", len(out))

if __name__ == "__main__":
    main()
