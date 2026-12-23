# Buffalo 311 Wrapped 2026

A year-in-review of the City of Buffalo's 2026 311 service requests, told as 14 tap-through story cards in the style of a music-streaming "wrapped" recap.

## View it online

The stories are live on GitHub Pages:

- **[Choose an edition](https://jamiebono.github.io/buffalo-311-wrapped/)**: the landing page, which features the neighborhood edition
- **[Neighborhood edition](https://jamiebono.github.io/buffalo-311-wrapped/v2/)**: `/v2/`
- **[Classic edition](https://jamiebono.github.io/buffalo-311-wrapped/classic/)**: `/classic/`

Sharing the landing page link shows a preview image (`social/link-preview.png`) in Slack, LinkedIn and other apps that read Open Graph tags.

To view it locally, open `index.html` in a browser. Each page is self-contained: the data is inlined and the only outside request is Google Fonts.

## Two versions

- **Original** (`classic/index.html`): 14 cards in a bright multi-color style.
- **Neighborhood edition** (`v2/index.html`): red, white and royal blue, full music framing (top artist, eras, sound towns), plus a pick-your-neighborhood section covering 35 neighborhoods. Tap any day on its calendar to see that day's top requests and busiest neighborhood. Each neighborhood gets a "vs the rest of Buffalo" card: what it asks for more and less often than everywhere else, and whether its faster or slower fixes come from the kinds of request it files or from how fast the same kinds get closed there.

The landing page highlights the neighborhood edition and links to both stories. A breadcrumb bar on every card links back to the landing page and to the first card of the edition, and shows which card you're on. Each story's final card links to the other edition. Old links to classic cards redirect to the corresponding card, except `#intro`, which opens the chooser.

Pages deploys from the root of `main` (Settings → Pages → Deploy from a branch), so a push to `main` updates the live site within a minute or two. The `.nojekyll` file tells Pages to serve the files as they are, without running Jekyll.

## What's here

| Path | What it is |
|---|---|
| `index.html` | Landing page for both editions |
| `classic/index.html`, `v2/index.html` | The finished stories (built from `src/` + `data/`) |
| `src/page.html`, `src/page_v2.html` | Page sources, with placeholders for the JSON |
| `data/y2026.csv` | Every request created Jan 1 – Dec 18, 2026 (84,718 rows) |
| `data/y2025.csv` | Every 2025 request, for year-over-year comparison |
| `data/wrapped.json`, `data/hoods.json` | All the numbers the pages show (citywide, per neighborhood) |
| `scripts/build.py`, `scripts/build_hoods.py` | Turn the CSVs into the JSON files |
| `scripts/build_pages.py` | Inlines the JSON into the page sources |
| `scripts/export_social.js` | Renders each card as a 1080×1350 PNG, plus a link-preview image |
| `scripts/export_video.js` | Renders a version as a 1080×1920, 30 fps MP4 |
| `scripts/export_pdf.py` | Bundles the card images into one PDF per version, for LinkedIn document carousels (`social/pdf/`) |
| `social/` | Card images for the original; `social/royal/` for the neighborhood edition; `social/video/` for the two videos |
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

# rebuild the numbers (needs pandas), then the pages
cd scripts && python3 build.py && python3 build_hoods.py && python3 build_pages.py && cd ..

# re-render social images and videos (needs Node, Playwright and ffmpeg)
node scripts/export_social.js
node scripts/export_social.js v2/index.html social/royal your-neighborhood,your-top,your-stats,your-diff,your-card
(cd scripts && python3 export_pdf.py)
node scripts/export_video.js classic/index.html social/video/buffalo-311-wrapped-classic.mp4
node scripts/export_video.js v2/index.html social/video/buffalo-311-wrapped-royal.mp4 your-neighborhood,your-top,your-stats,your-diff,your-card
```

## Things to know about the data

- **Timestamps are UTC.** `build.py` converts them to Eastern time. Read as local time, the daily peak would land in the afternoon instead of 9am.
- **Time of day reflects office hours, not when problems happen.** On weekdays volume jumps about ninefold at 8:30am and collapses at 4:30pm, and 86% of requests fall in that window. That looks like a staffed phone line; the data has no field for how a request came in.
- **Neighborhood rankings are raw counts,** not per resident, so bigger neighborhoods rank higher.
- **Data ends Dec 18, 2026.** December looks light, and year-over-year figures compare Jan 1 – Dec 18 in both years.
- **Two placeholder addresses.** `378 Massachusetts` and `387 Massachusetts Ave` are catch-all locations for parks reports, not real hotspots. They are left out of neighborhood signatures.
- **Large-trash relabel.** In 2026 missed large-trash pickups were split into 2-piece and 3-piece types. Combined they were flat (2,921 → 3,009), so the page does not show them as a drop.
- **Duplicates are included.** 2,185 requests are flagged as duplicates by the city.
- **Fix times** use created and closed dates. Open cases are left out of medians, so slow request types are slower than shown.
- **Neighborhood nicknames and the "Tote Collector" personality are invented for fun.** The counts and multiples behind them come from the data.
