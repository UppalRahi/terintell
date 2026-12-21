# TerIntell: Jammu Region Terror Incident Atlas

## 1. Purpose
Build the most complete, source-backed, geocoded open-source dataset of terrorist attacks, encounters and militant incidents across the Dogri-speaking belt of Jammu & Kashmir. Use it to show **where risk concentrates, how it has moved over time, and why**, through an interactive heatmap and written insights.

Question it answers: *Which places in the Jammu region are most prone to terrorist activity, how has that changed from 1990 to today, and what patterns (terrain, borders, routes, targets, timing) explain it?*

## 2. Geographic scope
Core (Dogri-speaking):
- **Jammu district**: Jammu city, Nagrota, Akhnoor, Chhamb / Pallanwala / Khour, R.S. Pura, Arnia, Bishnah, Marh, Satwari, Sunjwan, Kaluchak
- **Samba district**: Samba, Vijaypur, Ramgarh, Ghagwal, Bari Brahmana
- **Kathua district**: Kathua, Hiranagar, Billawar, Machedi, Bani, Basohli, Rajbagh, Duggain
- **Udhampur district**: Udhampur, Ramnagar, Chenani, Basantgarh, Majalta, Panchari, Dudu
- **Reasi district**: Reasi, Katra (Vaishno Devi), Pouni, Shiv Khori, Mahore, Arnas, Gulabgarh
- **Rajouri south**: Sunderbani, Nowshera, Kalakote, Siot, Thanamandi, Dhangri, Rajouri town

Extended (mixed language, but part of the same corridors): Ramban, Doda, Kishtwar, Poonch (Bhatta Durian, Dera ki Gali, Surankote).

Period: **1990 to present (2026)**, with emphasis on the 2021–2026 shift of militancy south of the Pir Panjal.

## 3. What each incident record holds
| Field | Meaning |
|---|---|
| id | unique slug (`date-place-type`) |
| date | YYYY-MM-DD (or YYYY-MM / YYYY if unknown) |
| district, tehsil, place | admin hierarchy plus the most specific named spot (village, forest, nallah, post) |
| lat, lon | WGS84 decimal degrees |
| geo_precision | `exact` / `village` / `town` / `tehsil` / `district` |
| incident_type | massacre, ambush, encounter, fidayeen, IED, grenade, targeted_killing, infiltration_bid, cross_border, other |
| target | civilians, pilgrims, army, police, BSF, CRPF, VDG, minorities, infrastructure, mixed |
| killed_civilians / killed_security / killed_terrorists / injured | counts (null if unknown) |
| terrorist_names | names as publicly reported |
| terrorist_org | LeT, JeM, HM, PAFF, TRF, Kashmir Tigers, HuJI, etc. |
| victims_notes | units, notable victims, community, as publicly reported |
| summary | 2–4 sentence factual description |
| sources | list of URLs |
| confidence | high (2+ reliable sources) / medium (1 reliable) / low |

## 4. Pipeline
1. **Collect** (Haiku subagents, one per area): web search plus page reads from news archives (The Hindu, Indian Express, Times of India, Hindustan Times, Tribune, Greater Kashmir, Daily Excelsior, State Times), SATP timelines, Wikipedia lists of massacres/attacks, and government statements. Raw JSONL per area.
2. **Normalize and dedupe** (Python): merge areas, collapse duplicates (same date ± 1 day and within 5 km), normalize types and orgs.
3. **Geocode QA**: check that every lat/lon falls inside the Jammu-region bounding box and its stated district, and mark the precision of each point.
4. **Analyze**: hotspot grid (≈5 km cells), per-district and per-decade counts, lethality index, target mix, seasonality, and the shift from border belt (1990s–2000s) to forest belt (2021+).
5. **Visualize**: a single-file Leaflet map with a heatmap weighted by casualties, clustered markers with full incident cards, filters (decade, type, target, district), and a layer for the LoC/IB and key routes.
6. **Insights**: `INSIGHTS.md`, ranked prone areas with reasoning.

## 5. Heatmap weighting
`weight = 1 + killed_total + 0.5 * injured`, capped at 50 so that a few massacres do not wash out the pattern. A toggle shows unweighted frequency (number of incidents).

## 6. Principles
- Only publicly reported, sourced information. Every row links to its sources.
- Flag uncertainty instead of inventing coordinates or counts.
- Use the data for situational awareness, research and public-safety understanding.

## 7. Deliverables
- `data/raw/*.jsonl`: per-area agent output
- `data/processed/incidents.json` / `.csv`: the clean master dataset
- `map/index.html`: the interactive heatmap
- `INSIGHTS.md`: most prone areas, trends, patterns
- `scripts/`: merge, QA and build scripts

## 8. Future extensions
- Scheduled monthly refresh (new incidents appended)
- Terrain overlay (forest cover, elevation) to show how the 2021+ attacks track the forest belt
- Infiltration-route modelling from the IB/LoC to the Kathua–Udhampur–Doda forest corridor
- Time-slider animation
