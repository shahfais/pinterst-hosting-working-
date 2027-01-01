# pinterst hosting working

A static Pinterest SEO video library built from the supplied 60-row keyword CSV and the videos in the provided Google Drive folder.

## Site and publication

- Website: https://shahfais.github.io/pinterst-hosting-working-/
- Video link report: `video-links.csv`
- Updated SEO CSV (with website page, direct video, and 6-second thumbnail links appended): `pinterest-seo-60-keywords-2027-01-01.csv`

GitHub Pages is enabled with `main` and `/` as its publishing source. Changes must be merged into `main` before the published site and its CSV/video links reflect them.

## Contents

- `index.html` — responsive video library with all 60 CSV entries.
- `assets/` — styling, filters, generic poster, and 55 real video thumbnails in `assets/thumbnails/`.
- `videos/` — 55 MP4s downloaded from the supplied Drive folder.
- `video-links.csv` — page link, direct GitHub Pages video link, and thumbnail frame/link for each available entry.

All available video posters are captured at **00:06 (6 seconds)**. The Pinterest CSV and link report include `Video Thumbnail Frame` and `Video Thumbnail Link` columns; entries 16–20 are marked as having no video or thumbnail.

`Schedule Slot` values use **Pakistan time (PKT)** with **05:00 AM** and **11:00 PM** slots. Existing dates and row order are preserved.
- `scripts/build_site.py` — regenerates the site and both link CSVs.

Entries **16–20** were not present in the Drive folder and are marked **Missing from Drive folder** in the site and CSVs. The source CSV's `[AUTHOR_PROFILE_LINK_PLACEHOLDER]` destination values are intentionally preserved; replace them with real destination URLs before using the Pinterest copy.

## Rebuild

```bash
python3 scripts/build_site.py
```

The generator uses the canonical Pages URL `https://shahfais.github.io/pinterst-hosting-working-` when writing absolute links. Local relative video URLs are used in the HTML so the site also works in a local preview.
