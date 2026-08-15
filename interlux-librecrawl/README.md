# LibreCrawl output for https://interlux.ir/

Crawl completed on **2026-08-15** with [LibreCrawl](https://github.com/PhialsBasement/LibreCrawl) (local mode, HTTP crawl, sitemap discovery, `robots.txt` respected, images included, JavaScript rendering off).

Elapsed: **~3.6 minutes**. All **488** crawled URLs returned HTTP **200**.

## Headline numbers

| Metric | Count |
| --- | --- |
| All crawled URLs | 488 |
| HTML pages | 103 |
| Images | 385 |
| Links discovered | 10,387 |
| SEO/tech issues flagged | 413 |

## Files to analyze

Start with these:

| File | What it is |
| --- | --- |
| `analysis_overview.json` | Counts, duplicate titles/descriptions, missing H1/meta, issue breakdown |
| `html_pages.json` / `html_pages.csv` | HTML pages only, with full SEO fields (best for page-level analysis) |
| `html_url_list.txt` | One HTML URL per line |
| `issues.json` / `issues.csv` | Every flagged issue (`issue`, `type`, `category`, `url`, `details`) |
| `links.json` / `links.csv` | Internal/external links with anchor text, placement, source/target |
| `urls.json` / `urls.csv` / `urls.xml` | All 488 URLs including images |
| `visualization.json` | Graph data for site structure |
| `crawl_status.json` | Raw LibreCrawl snapshot (urls + links + issues + stats) |
| `summary.json` | Crawl settings and raw stats |

## Issue breakdown (HTML pages)

| Count | Severity | Category | Issue |
| ---: | --- | --- | --- |
| 103 | error | Performance | Slow Response Time |
| 83 | warning | Accessibility | Images Without Alt Text |
| 68 | warning | SEO | Meta Description Too Long |
| 56 | warning | Duplication | Duplicate Content Detected |
| 49 | warning | SEO | Title Too Short |
| 16 | warning | Technical | Canonical URL Different |
| 15 | error | SEO | Missing H1 Tag |
| 8 | error | SEO | Missing Meta Description |
| 7 | warning | Technical | Missing Canonical URL |
| 5 | warning | SEO | Meta Description Too Short |
| 2 | error | Indexability | Noindex Tag Present |
| 1 | warning | SEO | Title Too Long |

## Crawl settings

- Start URL: `https://interlux.ir/`
- Max depth: 10 (actual max depth reached: 3)
- Max URLs: 5000
- Delay: 0.5s, concurrency: 3
- Follow redirects: yes
- External links: discovered in `links.*`, not crawled
- Images: crawled
- JavaScript rendering: off (WordPress HTML is server-rendered)
- `robots.txt` + sitemap index honored
- Accept-Language: `fa-IR,fa;q=0.9,en;q=0.8`

Sitemap index at crawl time had 72 listed URLs (pages/posts/products). The rest came from internal links (categories, pagination, uploads, etc.).
