#!/usr/bin/env python3
"""Merge raw agent JSONL -> dedupe -> geo QA -> hotspots -> processed data + map/index.html"""
import json, csv, glob, math, os, re, sys
from collections import defaultdict, Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "processed")
MAP = os.path.join(ROOT, "map")

# Approx district bounding boxes (lat_min, lat_max, lon_min, lon_max), padded
BBOX = {
    "Jammu": (32.55, 33.20, 74.35, 75.15), "Samba": (32.40, 32.80, 74.90, 75.35),
    "Kathua": (32.20, 33.00, 75.15, 76.05), "Udhampur": (32.70, 33.30, 74.90, 75.70),
    "Reasi": (32.90, 33.40, 74.50, 75.20), "Rajouri": (32.85, 33.65, 73.95, 74.90),
    "Poonch": (33.35, 34.00, 73.75, 74.50), "Doda": (32.75, 33.45, 75.35, 76.15),
    "Kishtwar": (32.95, 34.05, 75.55, 76.70), "Ramban": (33.00, 33.55, 74.85, 75.50),
}
REGION = (32.15, 34.10, 73.70, 76.80)
DIST_ALIASES = {d.lower(): d for d in BBOX}
TYPES = {"massacre","ambush","encounter","fidayeen","IED","grenade","targeted_killing",
         "infiltration_bid","cross_border","drone","hideout_busted","sighting_search","weapons_drop","other"}

def hav(a, b):
    R = 6371.0
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*R*math.asin(math.sqrt(h))

def num(v):
    if v is None or v == "": return None
    try: return int(float(v))
    except Exception:
        m = re.search(r"\d+", str(v)); return int(m.group()) if m else None

def norm_district(d):
    d = (d or "").strip()
    for k, v in DIST_ALIASES.items():
        if k in d.lower(): return v
    return d or "Unknown"

def norm_type(t):
    t = (t or "other").strip()
    tl = t.lower().replace(" ", "_").replace("-", "_")
    for x in TYPES:
        if x.lower() == tl: return x
    if "ied" in tl or "blast" in tl or "bomb" in tl: return "IED"
    if "fidayeen" in tl or "suicide" in tl: return "fidayeen"
    if "massacre" in tl: return "massacre"
    if "ambush" in tl: return "ambush"
    if "encounter" in tl or "gunfight" in tl: return "encounter"
    if "grenade" in tl: return "grenade"
    if "infiltrat" in tl: return "infiltration_bid"
    if "hideout" in tl: return "hideout_busted"
    if "sighting" in tl or "search" in tl: return "sighting_search"
    if "weapon" in tl or "arms" in tl: return "weapons_drop"
    if "drone" in tl: return "drone"
    if "killing" in tl: return "targeted_killing"
    return "other"

ORG_PATTERNS = [
    ("LeT", r"lashkar|\blet\b"), ("JeM", r"jaish|\bjem\b"), ("HM", r"hizb|\bhm\b"),
    ("PAFF", r"paff|people.?s anti.?fascist"), ("TRF", r"\btrf\b|resistance front"),
    ("Kashmir Tigers", r"kashmir tigers"), ("HuJI", r"huji|harkat.?ul.?jihad"),
    ("HuM", r"harkat.?ul.?mujahideen|\bhum\b|harkat.?ul.?ansar"), ("Al-Badr", r"al.?badr"),
    ("JKLF", r"jklf"), ("Al-Umar", r"al.?umar"),
]

def norm_org(s):
    s = (s or "").lower()
    found = [n for n, p in ORG_PATTERNS if re.search(p, s)]
    if not found: return "Unattributed" if not s.strip() or "unknown" in s or "unclaimed" in s else "Other"
    sus = any(w in s for w in ("suspect", "reported", "alleged", "per one", "claimed", "attribution"))
    return "/".join(found) + (" (attributed)" if sus else "")

def parse_date(s):
    s = str(s or "")
    m = re.match(r"(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?", s)
    if not m: return None, s
    y = int(m.group(1)); mo = int(m.group(2) or 0); d = int(m.group(3) or 0)
    return (y, mo, d), s

def day_num(t):
    y, m, d = t
    return y*372 + max(m, 1)*31 + max(d, 1)

def load():
    rows = []
    for f in sorted(glob.glob(os.path.join(RAW, "*.jsonl"))):
        src = os.path.basename(f).replace(".jsonl", "")
        bad = 0
        for line in open(f, encoding="utf-8"):
            line = line.strip().rstrip(",")
            if not line or line.startswith("//"): continue
            try: r = json.loads(line)
            except Exception: bad += 1; continue
            r["_src"] = src; rows.append(r)
        print(f"  {src}: loaded, {bad} bad lines", file=sys.stderr)
    return rows

_OVR = None
def overrides():
    global _OVR
    if _OVR is None:
        o = os.path.join(ROOT, "data", "geo_overrides.json"); m = os.path.join(ROOT, "data", "geo_manual.json")
        g = os.path.join(ROOT, "data", "geo_gazetteer.json")
        _OVR = (json.load(open(o)) if os.path.exists(o) else {}, json.load(open(m)) if os.path.exists(m) else {},
                json.load(open(g)) if os.path.exists(g) else {})
    return _OVR

def clean(r):
    t, ds = parse_date(r.get("date"))
    if not t: return None
    try: lat = float(r.get("lat")); lon = float(r.get("lon"))
    except Exception: return None
    if lat and lon and not (REGION[0] <= lat <= REGION[1] and REGION[2] <= lon <= REGION[3]):
        # common swap error
        if REGION[0] <= lon <= REGION[1] and REGION[2] <= lat <= REGION[3]: lat, lon = lon, lat
        else: return None
    dist = norm_district(r.get("district"))
    flags = []
    if dist in BBOX:
        b = BBOX[dist]
        if not (b[0] <= lat <= b[1] and b[2] <= lon <= b[3]): flags.append("coord_outside_district")
    geo_source, geo_note = "agent", ""
    prec = r.get("geo_precision") or "town"
    osm, manual, gaz = overrides()
    key = f"{r.get('place','')}|{dist}"
    if key in manual:
        mm = manual[key]; lat, lon, prec = mm["lat"], mm["lon"], mm.get("precision", "exact")
        geo_source, geo_note = "manual", mm.get("note", ""); flags = []
    elif key in osm and osm[key].get("hit"):
        h = osm[key]["hit"]; mv = osm[key].get("moved_km") or 0
        cands = osm[key].get("cands") or []
        specific = h.get("precision") in ("village", "exact") and h.get("query", "").lower() not in (dist.lower(), (r.get("tehsil") or "").lower())
        dname = {"Rajouri": "rajouri|rajauri", "Poonch": "poonch|punch"}.get(dist, dist.lower())
        same_dist = re.search(dname, h.get("name", "").lower()) is not None
        town_fallback = (not specific) and prec in ("town", "tehsil", "district")
        if same_dist and ((specific and mv <= 40) or town_fallback):
            lat, lon = round(h["lat"], 5), round(h["lon"], 5)
            prec = h.get("precision", "village") if specific else "town"; geo_source = "osm" if specific else "agent"; geo_note = h["name"]; flags = []
            b = BBOX.get(dist)
            if b and not (b[0] <= lat <= b[1] and b[2] <= lon <= b[3]): flags.append("coord_outside_district")
        elif specific and same_dist:
            flags.append("geocode_conflict")
    if geo_source == "agent" and key in gaz:
        h = gaz[key]["hit"]
        if h["precision"] != "town" or prec in ("town", "tehsil", "district"):
            lat, lon, prec = round(h["lat"], 5), round(h["lon"], 5), h["precision"]
            geo_source, geo_note = ("gazetteer" if h["precision"] != "town" else "agent"), h["name"]
            flags = [f for f in flags if f != "geocode_conflict"]
    kc, ks, kt, inj = (num(r.get(k)) for k in ("killed_civilians","killed_security","killed_terrorists","injured"))
    names = r.get("terrorist_names") or []
    if isinstance(names, str): names = [n.strip() for n in re.split(r"[,;]", names) if n.strip()]
    srcs = r.get("sources") or []
    if isinstance(srcs, str): srcs = [srcs]
    return {
        "date": ds[:10], "year": t[0], "month": t[1], "_t": t,
        "district": dist, "tehsil": (r.get("tehsil") or "").strip(), "place": (r.get("place") or "").strip(),
        "lat": round(lat, 5), "lon": round(lon, 5), "geo_precision": prec, "geo_source": geo_source, "geo_note": geo_note,
        "incident_type": norm_type(r.get("incident_type")), "target": (r.get("target") or "mixed").strip(),
        "killed_civilians": kc, "killed_security": ks, "killed_terrorists": kt, "injured": inj,
        "terrorist_names": [n for n in names if n and n.lower() not in ("unknown","unidentified","n/a")],
        "terrorist_org": norm_org(r.get("terrorist_org")), "terrorist_org_raw": (r.get("terrorist_org") or "").strip(),
        "victims_notes": (r.get("victims_notes") or "").strip(), "summary": (r.get("summary") or "").strip(),
        "sources": [s for s in srcs if isinstance(s, str) and s.startswith("http")],
        "confidence": r.get("confidence") or "medium", "flags": flags, "collected_by": [r["_src"]],
    }

PREC_RANK = {"exact": 0, "village": 1, "town": 2, "tehsil": 3, "district": 4}

def merge(a, b):
    for k in ("killed_civilians","killed_security","killed_terrorists","injured"):
        vals = [v for v in (a[k], b[k]) if v is not None]
        a[k] = max(vals) if vals else None
    SR = {"manual": 0, "osm": 1, "gazetteer": 1, "agent": 2}
    rk = lambda x: (SR.get(x["geo_source"], 3), PREC_RANK.get(x["geo_precision"], 5))
    if rk(b) < rk(a):
        a["lat"], a["lon"], a["geo_precision"], a["place"] = b["lat"], b["lon"], b["geo_precision"], b["place"] or a["place"]
        a["geo_source"], a["geo_note"] = b["geo_source"], b["geo_note"]
        a["flags"] = b["flags"]
    a["terrorist_names"] = sorted(set(a["terrorist_names"]) | set(b["terrorist_names"]))
    a["sources"] = list(dict.fromkeys(a["sources"] + b["sources"]))
    a["collected_by"] = sorted(set(a["collected_by"]) | set(b["collected_by"]))
    if a["terrorist_org"] in ("Unattributed","Other") and b["terrorist_org"] not in ("Unattributed","Other"): a["terrorist_org"] = b["terrorist_org"]
    for k in ("summary","victims_notes","tehsil"):
        if len(b[k]) > len(a[k]): a[k] = b[k]
    if len(a["sources"]) >= 2 or len(a["collected_by"]) >= 2: a["confidence"] = "high"
    return a

def dedupe(rows):
    rows.sort(key=lambda r: day_num(r["_t"]))
    out = []
    for r in rows:
        hit = None
        for o in reversed(out[-60:]):
            if abs(day_num(o["_t"]) - day_num(r["_t"])) > 2: continue
            same_place = r["place"] and o["place"] and (r["place"].lower()[:6] == o["place"].lower()[:6])
            if hav((o["lat"], o["lon"]), (r["lat"], r["lon"])) <= 12 or same_place:
                hit = o; break
        if hit: merge(hit, r)
        else: out.append(r)
    return out

def weight(r):
    k = sum(v or 0 for v in (r["killed_civilians"], r["killed_security"], r["killed_terrorists"]))
    return min(50, 1 + k + 0.5*(r["injured"] or 0))

def hotspots(rows, cell=0.05):
    g = defaultdict(list)
    for r in rows: g[(round(r["lat"]/cell), round(r["lon"]/cell))].append(r)
    hs = []
    for (a, b), rs in g.items():
        places = Counter(r["place"] or r["tehsil"] or r["district"] for r in rs)
        yrs = [r["year"] for r in rs]
        hs.append({
            "lat": round(sum(r["lat"] for r in rs)/len(rs), 4), "lon": round(sum(r["lon"] for r in rs)/len(rs), 4),
            "label": places.most_common(1)[0][0], "district": Counter(r["district"] for r in rs).most_common(1)[0][0],
            "incidents": len(rs), "weight": round(sum(weight(r) for r in rs), 1),
            "killed": sum(sum(v or 0 for v in (r["killed_civilians"], r["killed_security"])) for r in rs),
            "first": min(yrs), "last": max(yrs), "recent": sum(1 for y in yrs if y >= 2021),
            "types": dict(Counter(r["incident_type"] for r in rs).most_common(3)),
        })
    for h in hs:  # composite risk: weight + frequency + recency
        h["risk"] = round(h["weight"]*0.5 + h["incidents"]*3 + h["recent"]*4, 1)
    hs.sort(key=lambda h: -h["risk"])
    return hs

def main():
    raw = load()
    rows = [c for c in (clean(r) for r in raw) if c]
    print(f"raw {len(raw)} -> valid {len(rows)}", file=sys.stderr)
    rows = dedupe(rows)
    for i, r in enumerate(rows):
        r["id"] = f"{r['date']}-{re.sub(r'[^a-z0-9]+','-',(r['place'] or r['district']).lower()).strip('-')}-{r['incident_type']}"
        r["weight"] = weight(r); r.pop("_t", None)
    print(f"after dedupe {len(rows)}", file=sys.stderr)
    hs = hotspots(rows)
    os.makedirs(OUT, exist_ok=True)
    json.dump(rows, open(os.path.join(OUT, "incidents.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(hs, open(os.path.join(OUT, "hotspots.json"), "w"), indent=1, ensure_ascii=False)
    keys = ["id","date","district","tehsil","place","lat","lon","geo_precision","incident_type","target",
            "killed_civilians","killed_security","killed_terrorists","injured","terrorist_names","terrorist_org",
            "victims_notes","summary","sources","confidence","flags","collected_by"]
    with open(os.path.join(OUT, "incidents.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(keys)
        for r in rows: w.writerow(["; ".join(r[k]) if isinstance(r[k], list) else r[k] for k in keys])
    # stats
    st = {
        "total": len(rows),
        "by_district": dict(Counter(r["district"] for r in rows).most_common()),
        "by_type": dict(Counter(r["incident_type"] for r in rows).most_common()),
        "by_decade": dict(sorted(Counter(f"{r['year']//10*10}s" for r in rows).items())),
        "by_year_recent": dict(sorted(Counter(r["year"] for r in rows if r["year"] >= 2015).items())),
        "killed_civilians": sum(r["killed_civilians"] or 0 for r in rows),
        "killed_security": sum(r["killed_security"] or 0 for r in rows),
        "killed_terrorists": sum(r["killed_terrorists"] or 0 for r in rows),
        "orgs": dict(Counter(o for r in rows for o in r["terrorist_org"].replace(" (attributed)","").split("/")).most_common(12)),
        "flagged": sum(1 for r in rows if r["flags"]),
        "by_month": dict(sorted(Counter(r["month"] for r in rows if r["month"]).items())),
    }
    json.dump(st, open(os.path.join(OUT, "stats.json"), "w"), indent=1)
    tpl = open(os.path.join(MAP, "template.html"), encoding="utf-8").read()
    html = tpl.replace("/*__DATA__*/null", json.dumps(rows, ensure_ascii=False)) \
              .replace("/*__HOTSPOTS__*/null", json.dumps(hs[:25], ensure_ascii=False)) \
              .replace("/*__STATS__*/null", json.dumps(st))
    open(os.path.join(MAP, "index.html"), "w", encoding="utf-8").write(html)
    print(json.dumps(st, indent=1))
    print("TOP HOTSPOTS")
    for h in hs[:20]:
        print(f"  {h['risk']:6} {h['label'][:30]:30} {h['district']:9} n={h['incidents']:3} killed={h['killed']:4} {h['first']}-{h['last']} recent={h['recent']}")

if __name__ == "__main__":
    main()
