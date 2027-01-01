#!/usr/bin/env python3
"""Build the pinterst hosting working static video library and link CSVs."""

from __future__ import annotations

import csv
import html
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "pinterest-seo-60-keywords-2027-01-01.csv"
VIDEO_DIR = ROOT / "videos"
THUMBNAIL_DIR = ROOT / "assets" / "thumbnails"
SITE_URL = "https://shahfais.github.io/pinterst-hosting-working-"
THUMBNAIL_SECONDS = 6
THUMBNAIL_FRAME = f"00:{THUMBNAIL_SECONDS:02d} ({THUMBNAIL_SECONDS} seconds)"
LINK_FIELDS = [
    "Website Page Link",
    "Website Video Link",
    "Video Filename",
    "Video Status",
    "Video Thumbnail Frame",
    "Video Thumbnail Link",
]


def read_csv() -> tuple[list[dict[str, str]], list[str]]:
    with CSV_PATH.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fields = list(reader.fieldnames or [])
    return rows, fields


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def video_files() -> dict[int, Path]:
    files: dict[int, Path] = {}
    for path in VIDEO_DIR.glob("*.mp4"):
        number = int(path.name.split("__", 1)[0])
        if number in files:
            raise ValueError(f"Duplicate video number: {number}")
        files[number] = path
    return files


def relative_video_url(path: Path) -> str:
    return "videos/" + quote(path.name, safe="")


def absolute_video_url(path: Path) -> str:
    return SITE_URL + "/" + relative_video_url(path)


def thumbnail_path(number: int) -> Path:
    return THUMBNAIL_DIR / f"{number:02d}.jpg"


def relative_thumbnail_url(number: int) -> str:
    return f"assets/thumbnails/{number:02d}.jpg"


def absolute_thumbnail_url(number: int) -> str:
    return SITE_URL + "/" + relative_thumbnail_url(number)


def page_url(number: int) -> str:
    return f"{SITE_URL}/#video-{number:02d}"


def esc(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def destination_html(value: str) -> str:
    if not value or value == "[AUTHOR_PROFILE_LINK_PLACEHOLDER]":
        return '<span class="placeholder">Add your destination link in the CSV</span>'
    if value.startswith(("https://", "http://")):
        return f'<a href="{esc(value)}" target="_blank" rel="noopener">Open destination</a>'
    return esc(value)


def seo_details(row: dict[str, str]) -> str:
    tags = [tag.strip() for tag in row.get("Tags", "").split(",") if tag.strip()]
    tag_html = "".join(f'<span class="tag">{esc(tag)}</span>' for tag in tags)
    return f"""
<details class="seo-details">
  <summary>Pinterest copy &amp; SEO details</summary>
  <div class="seo-body">
    <p class="full-title">{esc(row.get('Pinterest Title', ''))}</p>
    <p>{esc(row.get('Pinterest Description', ''))}</p>
    <div class="tag-list">{tag_html}</div>
    <dl class="metadata">
      <div><dt>Board</dt><dd>{esc(row.get('Board Suggestion', ''))}</dd></div>
      <div><dt>Schedule</dt><dd>{esc(row.get('Schedule Slot', ''))}</dd></div>
      <div><dt>Destination</dt><dd>{destination_html(row.get('Destination Link', ''))}</dd></div>
    </dl>
  </div>
</details>"""


def card_html(row: dict[str, str], video: Path | None) -> str:
    number = int(row["#"])
    anchor = f"video-{number:02d}"
    category = row.get("Category", "")
    board = row.get("Board Suggestion", "")
    status = "available" if video else "missing"
    search_text = " ".join(
        [
            row.get("Keyword", ""),
            row.get("Pinterest Title", ""),
            row.get("Pinterest Description", ""),
            row.get("Tags", ""),
            row.get("Creator Mention", ""),
            board,
            row.get("Schedule Slot", ""),
            video.name if video else "missing unavailable",
        ]
    ).lower()
    title = esc(row.get("Pinterest Title", row.get("Keyword", "")))
    keyword = esc(row.get("Keyword", ""))
    creator = esc(row.get("Creator Mention", ""))
    schedule = esc(row.get("Schedule Slot", ""))
    if video:
        relative = relative_video_url(video)
        thumbnail = thumbnail_path(number)
        if not thumbnail.is_file():
            raise FileNotFoundError(f"Missing 6-second thumbnail for video {number}: {thumbnail}")
        poster = relative_thumbnail_url(number)
        size_mb = video.stat().st_size / (1024 * 1024)
        media = f"""
<div class="video-frame">
  <video controls preload="none" playsinline poster="{esc(poster)}" src="{esc(relative)}" aria-label="{title} video"></video>
</div>
<p class="thumbnail-note">Video thumbnail frame: {THUMBNAIL_FRAME}</p>
<div class="card-actions">
  <a class="text-link" href="{esc(relative)}" target="_blank" rel="noopener">Open video file</a>
  <a class="text-link" href="{esc(poster)}" target="_blank" rel="noopener">View 00:06 thumbnail</a>
  <span class="file-size">{size_mb:.1f} MB</span>
</div>"""
    else:
        media = """
<div class="missing-video">
  <span class="missing-icon" aria-hidden="true">!</span>
  <div><strong>Video not provided</strong><p>This Drive folder has no MP4 for this entry.</p></div>
</div>
<p class="thumbnail-note">Thumbnail frame unavailable - video missing.</p>"""
    return f"""
<article class="video-card" id="{anchor}" data-category="{esc(category)}" data-board="{esc(board)}" data-status="{status}" data-search="{esc(search_text)}">
  <div class="card-topline">
    <span class="pin-number">{number:02d}</span>
    <span class="badge">{esc(category)}</span>
    <span class="schedule">{schedule}</span>
  </div>
  <h3>{title}</h3>
  <p class="keyword">{keyword}</p>
  {media}
  <p class="creator">Creator: {creator}</p>
  {seo_details(row)}
</article>"""


def build() -> None:
    rows, original_fields = read_csv()
    videos = video_files()
    if len(rows) != 60:
        raise ValueError(f"Expected 60 CSV rows, found {len(rows)}")

    # Add the published links to the user's supplied CSV as well as a compact report.
    fields = original_fields + [field for field in LINK_FIELDS if field not in original_fields]
    link_rows: list[dict[str, str]] = []
    for row in rows:
        number = int(row["#"])
        video = videos.get(number)
        row["Website Page Link"] = page_url(number)
        row["Website Video Link"] = absolute_video_url(video) if video else ""
        row["Video Filename"] = video.name if video else ""
        row["Video Status"] = "Available" if video else "Missing from Drive folder"
        if video:
            if not thumbnail_path(number).is_file():
                raise FileNotFoundError(f"Missing 6-second thumbnail for video {number}")
            row["Video Thumbnail Frame"] = THUMBNAIL_FRAME
            row["Video Thumbnail Link"] = absolute_thumbnail_url(number)
        else:
            row["Video Thumbnail Frame"] = "N/A - video missing"
            row["Video Thumbnail Link"] = ""
        link_rows.append(
            {
                "#": row["#"],
                "Keyword": row.get("Keyword", ""),
                "Website Page Link": row["Website Page Link"],
                "Website Video Link": row["Website Video Link"],
                "Video Filename": row["Video Filename"],
                "Video Status": row["Video Status"],
                "Video Thumbnail Frame": row["Video Thumbnail Frame"],
                "Video Thumbnail Link": row["Video Thumbnail Link"],
            }
        )
    write_csv(CSV_PATH, fields, rows)
    write_csv(
        ROOT / "video-links.csv",
        [
            "#",
            "Keyword",
            "Website Page Link",
            "Website Video Link",
            "Video Filename",
            "Video Status",
            "Video Thumbnail Frame",
            "Video Thumbnail Link",
        ],
        link_rows,
    )

    categories = sorted({row.get("Category", "") for row in rows})
    boards = sorted({row.get("Board Suggestion", "") for row in rows})
    cards = "".join(card_html(row, videos.get(int(row["#"]))) for row in rows)
    category_options = "".join(f'<option value="{esc(value)}">{esc(value)}</option>' for value in categories)
    board_options = "".join(f'<option value="{esc(value)}">{esc(value)}</option>' for value in boards)
    available_count = len(videos)
    missing_count = len(rows) - available_count

    document = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="pinterst hosting working — a Pinterest SEO video library with 55 slow cooker video ideas and a 30-day publishing plan.">
  <title>pinterst hosting working | Pinterest video library</title>
  <link rel="stylesheet" href="assets/styles.css">
</head>
<body>
  <header class="site-header">
    <a class="brand" href="#top">pinterst hosting working</a>
    <nav aria-label="Main navigation">
      <a href="#videos">Videos</a>
      <a href="#plan">30-day plan</a>
      <a href="video-links.csv">Video links</a>
    </nav>
  </header>

  <main id="top">
    <section class="hero">
      <div class="hero-copy">
        <p class="eyebrow">PINTEREST SEO · VIDEO LIBRARY</p>
        <h1>Ideas worth saving.<br><span>Videos worth sharing.</span></h1>
        <p class="hero-description">A ready-to-browse collection of slow cooker inspiration, creator mentions, Pinterest copy, board ideas, and a 30-day pin schedule. Every available video includes a thumbnail captured at 00:06 (6 seconds).</p>
        <div class="hero-actions">
          <a class="button" href="#videos">Browse the videos</a>
          <a class="button button-secondary" href="video-links.csv">Download video links</a>
        </div>
      </div>
      <div class="hero-card" aria-label="Library summary">
        <span class="hero-card-label">YOUR LIBRARY</span>
        <strong>{available_count}<small> videos ready</small></strong>
        <div class="hero-card-line"></div>
        <p>60 Pinterest SEO entries<br>30 days of pin ideas</p>
        <span class="hero-card-note">Hosted on GitHub Pages</span>
      </div>
    </section>

    <section class="stats" aria-label="Library statistics">
      <div><strong>{available_count}</strong><span>available videos</span></div>
      <div><strong>{len(rows)}</strong><span>Pinterest SEO pins</span></div>
      <div><strong>30</strong><span>day schedule</span></div>
      <div><strong>{missing_count}</strong><span>missing Drive videos</span></div>
    </section>

    <section class="library" id="videos">
      <div class="section-heading">
        <div>
          <p class="eyebrow">THE COLLECTION</p>
          <h2>Find your next pin</h2>
        </div>
        <p>Search by recipe, creator, board, or schedule. Press play to load a video. Thumbnail posters use the frame at 00:06 (6 seconds).</p>
      </div>
      <div class="filters" aria-label="Video filters">
        <label class="search-label"><span>Search</span><input id="search" type="search" placeholder="Try “chicken” or “Day 12”"></label>
        <label><span>Category</span><select id="category-filter"><option value="">All categories</option>{category_options}</select></label>
        <label><span>Board</span><select id="board-filter"><option value="">All boards</option>{board_options}</select></label>
        <label><span>Video status</span><select id="status-filter"><option value="">All entries</option><option value="available">Available</option><option value="missing">Missing</option></select></label>
        <button id="clear-filters" class="clear-button" type="button">Clear filters</button>
      </div>
      <div class="results-line"><span id="results-count" aria-live="polite">Showing {len(rows)} of {len(rows)} entries</span><a href="pinterest-seo-60-keywords-2027-01-01.csv">Download the updated SEO CSV</a></div>
      <div id="video-grid" class="video-grid">{cards}</div>
      <div id="empty-state" class="empty-state" hidden><h3>No matching pins</h3><p>Try a different search or clear the filters.</p></div>
    </section>

    <section class="plan-section" id="plan">
      <div>
        <p class="eyebrow">PUBLISHING PLAN</p>
        <h2>One idea for every pin slot</h2>
        <p>Each entry includes its board suggestion and schedule slot from the supplied CSV. Schedule slots use Pakistan time (PKT): <strong>05:00 AM</strong> and <strong>11:00 PM</strong>. Use the filters above to find a day, then open the video or copy its link.</p>
      </div>
      <div class="plan-note"><strong>Need the links and thumbnail times?</strong><p>The updated SEO CSV and <a href="video-links.csv">video-links.csv</a> contain website page links, direct video links, and the 00:06 (6-second) thumbnail frame for every available entry.</p></div>
    </section>

    <section class="availability-note">
      <strong>Drive availability note</strong>
      <p>The supplied Drive folder contains 55 MP4s. Entries 16–20 were not present, so they are shown as missing instead of being given placeholder video links. Destination links in the source CSV remain placeholders for you to replace.</p>
    </section>
  </main>

  <footer><span>pinterst hosting working</span><span>Built for your Pinterest workflow · GitHub Pages</span></footer>
  <script src="assets/app.js"></script>
</body>
</html>
"""
    (ROOT / "index.html").write_text(document, encoding="utf-8")
    print(f"Built {len(rows)} entries with {available_count} videos and {missing_count} missing entries")


if __name__ == "__main__":
    build()
