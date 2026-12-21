#!/usr/bin/env python3
"""Validate data/raw/*.jsonl. Exits non-zero on any hard error, so CI can gate merges."""
import json, sys, glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQ = ["date", "district", "place", "incident_type", "summary", "sources"]
LAT, LON = (32.15, 34.10), (73.70, 76.80)
errors, warns, n = [], [], 0
for f in sorted(glob.glob(os.path.join(ROOT, "data/raw/*.jsonl"))):
    name = os.path.basename(f)
    for i, line in enumerate(open(f, encoding="utf-8"), 1):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception as e:
            errors.append(f"{name}:{i} invalid JSON ({e})"); continue
        n += 1
        if not r.get("date"):
            warns.append(f"{name}:{i} no date (skipped by build)"); continue
        for k in REQ:
            if not r.get(k):
                errors.append(f"{name}:{i} missing '{k}'")
        if r.get("date") and not re.match(r"^\d{4}(-\d{2}(-\d{2})?)?$", str(r["date"])):
            errors.append(f"{name}:{i} bad date {r['date']!r}")
        lat, lon = r.get("lat"), r.get("lon")
        if lat is None or lon is None:
            warns.append(f"{name}:{i} no coordinates")
        elif not (LAT[0] <= float(lat) <= LAT[1] and LON[0] <= float(lon) <= LON[1]):
            errors.append(f"{name}:{i} coordinates outside Jammu region ({lat},{lon})")
        if not isinstance(r.get("sources", []), list):
            errors.append(f"{name}:{i} 'sources' must be a list")
        for s in r.get("sources") or []:
            if not str(s).startswith("http"):
                warns.append(f"{name}:{i} non-URL source {str(s)[:40]!r}")
print(f"validated {n} records: {len(errors)} errors, {len(warns)} warnings")
for w in warns[:20]:
    print("WARN", w)
for e in errors:
    print("ERROR", e)
sys.exit(1 if errors else 0)
