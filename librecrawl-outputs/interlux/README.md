# LibreCrawl outputs — interlux.ir

Generated with [LibreCrawl](https://github.com/PhialsBasement/LibreCrawl) on 2026-08-15.

Target: `https://interlux.ir/`

## Settings used

- max URLs: 2000
- max depth: 6
- delay: 0.5s
- concurrency: 3
- JavaScript rendering: off
- external links: off
- robots.txt: respected
- sitemaps: discovered

## Result snapshot

| Metric | Value |
|---|---|
| Total crawled URLs | 392 |
| HTML pages | 103 |
| Image assets | 289 |
| Links found | 10,387 |
| Issues (all URLs) | 413 |
| Crawl duration | ~161s |
| HTML status codes | all 200 |

LibreCrawl followed image links under `/wp-content/uploads/`, so raw `urls.*` mixes pages and media. Prefer the HTML-filtered files for SEO work.

## Files to use for analysis

### Best starting points

| File | Purpose |
|---|---|
| `summary.json` | High-level totals, SEO gaps, issue counts |
| `html_pages.csv` / `html_pages.json` | Only HTML pages with titles, meta, H1, canonical, etc. |
| `html_issues.csv` / `html_issues.json` | SEO/accessibility/performance issues on HTML pages |
| `links.csv` / `links.json` | Internal/external link graph |
| `images.csv` / `images.json` | Media inventory from the crawl |

### Full dumps

| File | Purpose |
|---|---|
| `full_snapshot.json` | Complete LibreCrawl snapshot (urls + links + issues) |
| `urls.*` / `urls_flat.csv` | All crawled URLs including images |
| `issues.*` / `issues_flat.csv` | All detected issues |
| `links_flat.csv` | Flat CSV of link relationships |

## Top issue types (HTML pages)

See `summary.json` → `html_pages.issue_counts` for the exact counts. Common categories from this run:

- Slow response time
- Images without alt text
- Meta description too long
- Duplicate content
- Title too short / missing H1 / canonical mismatches

## Reproduce

```bash
# Terminal 1
cd LibreCrawl && python3 main.py --local

# Terminal 2
python3 scripts/run_interlux_crawl.py
```
