# TerIntell: Insights (build of 2026-12-21, v3)

Dataset: **303 unique incidents, 1992–2026** (390 valid raw records from about 30 Haiku agent runs and roughly 600 searches, plus Wikipedia, OpenStreetMap and GeoNames). Recorded deaths: **726 civilians, 215 security personnel, 233 militants**. Confidence: 98 high, 117 medium, 88 low. 85 incidents have coordinates checked against OpenStreetMap, GeoNames or by hand; the other 218 are approximate (shown as dashed rings).

> **Coverage note:** 2021–2026 is now swept month by month and is the most complete part. 1990–2017 is still a sample, because news archives from those years are thin online and SATP blocks automated access. Low-confidence records (single outlet or snippet only) are kept but marked, and open questions are in `data/LEADS.md`.

---

## 1. The big shift: from city and civilians to forest and soldiers
| | Before 2021 | 2021 onward |
|---|---|---|
| Incidents | 134 | 169 |
| Top districts | Jammu 26, Doda 20, Rajouri 17, Samba 14 | **Poonch 35, Rajouri 31, Kathua 21, Kishtwar 18**, Samba 14 |
| Main target | civilians (47), army (42), BSF (22) | army (102 of 169) |
| Civilians killed | 684 | 42 |
| Security forces : militants killed | 134 : 120 | **81 : 113** |

- **1990s–2000s**: massacres of minority villagers in the Doda / Kishtwar / Reasi / Rajouri hills (Chapnari, Prankote, Kulhand, Sarthal, Barshalla, Sailan, Swarni) and fidayeen or bomb attacks in Jammu city and on camps (Kaluchak, Qasim Nagar, Raghunath temple, Sunjwan, Hiranagar Morh bus).
- **2021–2026**: small, well-trained foreign-led groups (JeM, LeT, and the PAFF / Kashmir Tigers fronts) operate in forest corridors. The 2023–24 ambush wave killed security forces almost one for one. Since 2025 the balance has moved toward security forces, with more hideouts busted and infiltration bids stopped.
- **What the 2021+ data is made of**: 65 encounters, 29 infiltration bids, **24 hideouts busted, 12 sightings that triggered searches, 7 weapons / drone drops**, and 11 ambushes. This preparatory activity (caches, shelter-seeking, drops) is the early-warning signal that matters most to residents.

## 2. Alert zones right now (last 24 months)
1. **Poonch LoC belt** (Krishna Ghati, Balakote, Mendhar, Surankote, Behramgala): the most repeated infiltration point, plus hideouts with IEDs (Gani forest, Kasblari, Sawjian) and the May 2025 shelling deaths in Poonch town.
2. **Samba–Kathua international border** (Ramgarh, Ghagwal, Regal, Dhandhar, Pansar, Hiranagar): constant infiltration bids, drone weapon drops and tunnels (Regal, Sadde Check). This is the entry point of the inland corridor.
3. **Kathua–Udhampur–Doda forest corridor** (Billawar, Lohai Malhar, Seoj Dhar, Basantgarh, Dudu, Ramnagar, Majalta / Sohan): a moving route rather than a single spot. It produces repeated encounters, police killings (Sufain 2025, Soan 2025) and searches.
4. **Kishtwar–Chatroo** (Chatroo, Naidgam, Dichhar, Keshwan, Kiyar): the densest recent cluster of encounters, with soldiers killed in Sep 2026 and two SPOs in Nov 2026.
5. **Rajouri south / LoC** (Nowshera–Kalal, Sunderbani–Dadal, Thanamandi, Budhal, Kalakote, Darhal): infiltration bids, hideouts, and the Dhangri / Kunda Tope civilian killings.
6. **Jammu–Akhnoor–R.S. Pura**: lower frequency but high-consequence targets, including the Jogwan / Battal ambulance attack in 2024, airbase drones and the Narwal blasts.

## 3. Patterns
- **Seasonality**: peaks in July and August (38 and 36) and January (40, partly because January 2026 was swept more thoroughly), with a low in October–December. The summer peak matches the opening of the high passes and dense forest cover.
- **Attribution**: two-thirds of incidents are unattributed. Among attributed ones, LeT (43) and JeM (38) dominate, then HM (19, mostly the 1990s–2000s). PAFF and Kashmir Tigers appear only from 2021.
- **Repeat sites predict future sites**: Bhatta Durian / Dera ki Gali, Chatroo, Krishna Ghati, Sunjwan, Ban toll plaza, Kathua's Sufain / Juthana, and Basantgarh have each been hit three or more times.
- **Mass-casualty events (25+ dead) all targeted civilians**, nearly always religious minorities or pilgrims (Kulhand, Kaluchak, Prankote, Qasim Nagar, Chapnari, Reasi bus).

## 4. Caveats on the map
- Approximate points (dashed rings) sit at the reported town or sector, for example "LoC, Poonch sector". Read hotspot size as an area, not a pinpoint.
- 6 records are flagged for location review (Nowshera Kalal, Dadal, Pansar, Ramkot, Rajbagh).
- Casualty figures conflict between sources for many events. The pipeline keeps the highest figure reported.
- Search results often carry the wrong year. Agents rejected many such items, but a few low-confidence records may still be misdated. Each incident card shows its confidence and sources.

## 5. Next steps
1. Add SATP's year-by-year timelines (approval needed) to bring 1990–2017 to the same depth as recent years.
2. Verify the leads in `data/LEADS.md` and the low-confidence 2022–2026 records against a second outlet.
3. Run a monthly refresh agent so new incidents appear on the map within days.
