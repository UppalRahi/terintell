# TerIntell: Jammu Region Terror Incident Atlas

An open, self-updating atlas of terror attacks, encounters and infiltration bids in the Jammu region (Jammu, Samba, Kathua, Udhampur, Reasi, Rajouri, Poonch, Doda, Kishtwar, Ramban), built so residents can see where risk is concentrated and where it is current.

**Live map:** https://uppalrahi.github.io/terintell/

Locally: open `map/index.html` in a browser (it needs internet access for map tiles).

> Compiled from public news reports. Each record lists its sources and a confidence level. It is not an official source; in an emergency call 112.

## How it evolves
- **Weekly sweep** (`.github/workflows/evolve.yml`): every Monday a Claude Haiku agent searches public news for new incidents, checks open issues labelled `data-report`, writes new records to `data/raw/auto_<date>.jsonl`, logs each change in `data/EVOLUTION_LOG.md`, and opens a pull request. The pipeline geocodes, validates and rebuilds it.
- **Community reports**: open an issue with the "Report a missing incident" or "Fix a wrong location" template. The next sweep verifies it against news sources before adding it.
- **Daily redeploy** (`.github/workflows/pages.yml`) keeps the "last 24 months" alert zones current.
- **Validation** (`scripts/validate.py`) runs on every pull request and blocks malformed records or coordinates outside the region.

Setup for the sweep: add an `ANTHROPIC_API_KEY` repository secret. Set the repository variable `AUTO_MERGE=true` to merge sweeps automatically once checks pass; by default they wait for review.

## Files

- `VISION.md`: goals, scope, schema, methodology
- `INSIGHTS.md`: findings and the most prone areas
- `data/raw/*.jsonl`: per-agent collected records (edit or add here)
- `data/processed/incidents.{json,csv}`, `hotspots.json`, `stats.json`: clean outputs
- `scripts/build.py`: merge, dedupe, QA, hotspots, map. Rerun after any data change:

```
python3 scripts/build.py
```

To add data, drop a new `data/raw/<name>.jsonl` file that uses the schema in VISION.md, then rebuild.

## Location accuracy
Each incident's coordinates go through up to three layers. Higher layers win:
1. `data/geo_manual.json`: hand-verified fixes, keyed `"<place>|<district>"`, value `{lat, lon, precision, note}`
2. OpenStreetMap (`scripts/geocode.py` → `data/geo_overrides.json`) and the GeoNames J&K gazetteer (`scripts/gazetteer.py` → `data/geo_gazetteer.json`). A match is accepted only for the specific place name, inside the stated district and close to the reported area.
3. The agent's estimate, shown on the map as a dashed hollow ring and labelled "approximate".

Run order after adding data: `python3 scripts/geocode.py && python3 scripts/gazetteer.py && python3 scripts/build.py`

## License
Code under MIT; data under CC BY 4.0. See `LICENSE`.
