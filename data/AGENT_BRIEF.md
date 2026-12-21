# Sweep agent brief (read fully before starting)

You are collecting a **public-safety dataset** of militant / terrorist activity in the **Jammu division** of J&K, for a citizen alert map. Use only publicly reported news and official statements. Never invent facts. If a detail is unknown, use null or "".

## Area (only these districts)
Jammu (incl. Akhnoor, Khour, Pallanwala, Chhamb, R.S. Pura, Arnia, Nagrota, Bishnah, Marh), Samba (Vijaypur, Ramgarh, Ghagwal), Kathua (Hiranagar, Rajbagh, Billawar, Machedi, Bani, Basohli, Duggain), Udhampur (Basantgarh, Ramnagar, Dudu, Majalta, Chenani, Panchari), Reasi (Katra, Pouni, Mahore, Arnas, Chassana, Gulabgarh), Rajouri (Sunderbani, Nowshera, Kalakote, Thanamandi, Dharhal, Budhal, Khawas, Manjakote), Poonch (Surankote, Mendhar, Krishna Ghati, Balakote, Bhatta Durian), Doda (Bhaderwah, Gandoh, Thathri, Desa, Assar), Kishtwar (Chatroo, Padder, Kuntwara, Marwah, Warwan), Ramban (Banihal, Gool, Batote).

## What counts (all of these matter to citizens)
attacks / ambushes / fidayeen / massacres / grenade / IED blasts / targeted killings / encounters (gunfights) / infiltration bids at LoC or IB / **hideouts busted** (type `hideout_busted`) / **suspicious-person sightings that triggered search operations** (type `sighting_search`) / **drone or weapon drops and big arms recoveries** (type `weapons_drop`) / drone attacks (`drone`) / cross-border shelling deaths (`cross_border`).

## Method
1. FIRST, see what we already have in your period so you do not repeat it:
   `python3 -c "import csv;[print(r['date'],r['district'],r['place'][:60]) for r in csv.DictReader(open('/Users/rahiuppal/Desktop/jammu/terintell/data/processed/incidents.csv')) if '<FROM>'<=r['date']<='<TO>']"`
   (replace <FROM>/<TO> with your period like 2025-01-01 / 2025-12-31)
2. Search **month by month** with WebSearch (mode "standard"). Good queries:
   - "<Month> <Year> encounter Rajouri OR Poonch", "<Month> <Year> Kathua OR Udhampur encounter terrorists"
   - "<Month> <Year> Doda OR Kishtwar terrorists", "<Month> <Year> Jammu Akhnoor OR Samba infiltration BSF"
   - "<Month> <Year> hideout busted Rajouri / Poonch / Reasi / Udhampur", "<Month> <Year> suspicious persons spotted search operation Kathua / Jammu"
   - "<Month> <Year> drone weapons dropped Samba / Kathua / Jammu"
   Do at least 30 searches. Prefer Daily Excelsior, State Times, Tribune, Greater Kashmir, The Hindu, Indian Express, Hindustan Times, Times of India, NDTV, PTI, All India Radio (newsonair.gov.in), J&K Police statements.
3. One record per distinct event. If an operation spans several days, use the start date and describe it.

## Location: be precise in NAMES (we geocode centrally)
Put the most specific **village / forest / nallah / post name exactly as reported** first in `place`, then tehsil, e.g. "Jogwan, Battal, near Asan temple". Put the tehsil in `tehsil`. Give your best lat/lon, but the place name matters most.

## Output
Write ONE JSON object per line to the file named in your task (Write tool), exactly these keys:
{"id":"","date":"YYYY-MM-DD","district":"","tehsil":"","place":"","lat":0.0,"lon":0.0,"geo_precision":"exact|village|town|tehsil|district","incident_type":"massacre|ambush|encounter|fidayeen|IED|grenade|targeted_killing|infiltration_bid|cross_border|drone|hideout_busted|sighting_search|weapons_drop|other","target":"civilians|pilgrims|army|police|BSF|CRPF|VDG|minorities|infrastructure|mixed","killed_civilians":null,"killed_security":null,"killed_terrorists":null,"injured":null,"terrorist_names":[],"terrorist_org":"","victims_notes":"","summary":"","sources":["url"],"confidence":"high|medium|low"}
- `terrorist_names`: ONLY militants. Never victims, police or soldiers.
- `victims_notes`: named victims / units / ranks as reported.
- `summary`: 2-4 factual sentences incl. what was recovered (weapons, etc.).
- `confidence`: high = 2+ outlets; medium = 1 reliable outlet; low = otherwise.
Final reply: just the record count, under 30 words.
