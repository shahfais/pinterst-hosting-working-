# pinterst hosting working

A static Pinterest SEO video library built from the supplied 60-row keyword CSV and the videos in the provided Google Drive folder.

## Site and publication

- Expected website URL after Pages is enabled: https://shahfais.github.io/pinterst-hosting-working-/
- Video link report: `video-links.csv`
- Updated SEO CSV (with website page and direct video links appended): `pinterest-seo-60-keywords-2027-01-01.csv`

To publish, a repository administrator can open **Settings → Pages → Build and deployment → Source → Deploy from a branch**, select `arena/5eb89fd4-pinterst-hosting-working`, and choose `/` as the folder. The current GitHub integration received HTTP 403 when attempting to enable Pages through the API, so this setting must be completed in GitHub (or by reconnecting Arena's GitHub integration with Pages/admin permission).

## Contents

- `index.html` — responsive video library with all 60 CSV entries.
- `assets/` — styling, filters, and video poster.
- `videos/` — 55 MP4s downloaded from the supplied Drive folder.
- `video-links.csv` — page link and direct GitHub Pages video link for each available entry.
- `scripts/build_site.py` — regenerates the site and both link CSVs.

Entries **16–20** were not present in the Drive folder and are marked **Missing from Drive folder** in the site and CSVs. The source CSV's `[AUTHOR_PROFILE_LINK_PLACEHOLDER]` destination values are intentionally preserved; replace them with real destination URLs before using the Pinterest copy.

## Rebuild

```bash
python3 scripts/build_site.py
```

The generator uses the canonical Pages URL `https://shahfais.github.io/pinterst-hosting-working-` when writing absolute links. Local relative video URLs are used in the HTML so the site also works in a local preview.
