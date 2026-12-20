# Buffalo 311 Wrapped 2026

A year-in-review of the City of Buffalo's 2026 311 service requests, told as 14 tap-through story cards in the style of a music-streaming "wrapped" recap.

Open `index.html` in a browser. It is one self-contained file: the data is inlined and the only outside request is Google Fonts.

## What's here

| Path | What it is |
|---|---|
| `index.html` | The finished page (built from `src/page.html` + `data/wrapped.json`) |
| `src/page.html` | Page source, with a `__DATA__` placeholder for the JSON |
| `data/y2026.csv` | Every request created Jan 1 – Dec 18, 2026 (84,718 rows) |
| `data/y2025.csv` | Every 2025 request, for year-over-year comparison |
| `data/wrapped.json` | All the numbers the page shows |
| `scripts/build.py` | Turns the CSVs into `wrapped.json` |
| `scripts/an.py`, `scripts/an2.py` | Exploratory analysis (printouts only) |

## Data source

City of Buffalo Open Data, [311 Service Requests (May 2024 – Present)](https://data.buffalony.gov/d/3tj7-3tdz), dataset `3tj7-3tdz`, pulled Dec 20, 2026.

## Rebuild

```bash
# refresh the 2026 data (the dataset updates daily)
curl -s -G https://data.buffalony.gov/resource/3tj7-3tdz.csv \
  --data-urlencode "\$select=createddate,casenumber,department,division,type,status,closeddate,reportedlocation,street,zip,duplicate_request,council_district,planningneighborhood,latitude,longitude" \
  --data-urlencode "\$where=createddate>='2026-01-01T00:00:00'" \
  --data-urlencode "\$limit=500000" -o data/y2026.csv

# rebuild the numbers (needs pandas), then the page
cd scripts && python3 build.py && cd ..
python3 -c "open('index.html','w').write(open('src/page.html').read().replace('__DATA__',open('data/wrapped.json').read().replace('</','<\\\\/')))"
```

## Things to know about the data

- **Timestamps are UTC.** `build.py` converts them to Eastern time. Read as local time, the daily peak would land in the afternoon instead of 9am.
- **Data ends Dec 18, 2026.** December looks light, and year-over-year figures compare Jan 1 – Dec 18 in both years.
- **Two placeholder addresses.** `378 Massachusetts` and `387 Massachusetts Ave` are catch-all locations for parks reports, not real hotspots. They are left out of neighborhood signatures.
- **Large-trash relabel.** In 2026 missed large-trash pickups were split into 2-piece and 3-piece types. Combined they were flat (2,921 → 3,009), so the page does not show them as a drop.
- **Duplicates are included.** 2,185 requests are flagged as duplicates by the city.
- **Fix times** use created and closed dates. Open cases are left out of medians, so slow request types are slower than shown.
- **Neighborhood nicknames and the "Tote Collector" personality are invented for fun.** The counts and multiples behind them come from the data.
