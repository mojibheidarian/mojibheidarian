#!/usr/bin/env python3
"""Crawl interlux.ir with LibreCrawl and export analysis outputs."""
import csv
import io
import json
import time
import urllib.parse
from pathlib import Path

import requests

BASE = 'http://localhost:5000'
TARGET = 'https://interlux.ir/'
OUT = Path('/workspace/librecrawl-outputs/interlux')

URL_FIELDS = [
    'url', 'status_code', 'error_type', 'content_type', 'size', 'is_internal',
    'depth', 'title', 'meta_description', 'h1', 'h2', 'h3', 'word_count',
    'canonical_url', 'lang', 'charset', 'viewport', 'robots', 'author',
    'keywords', 'generator', 'theme_color', 'response_time', 'internal_links',
    'external_links', 'og_tags', 'twitter_tags', 'json_ld', 'analytics',
    'images', 'redirects', 'hreflang', 'schema_org', 'linked_from', 'error',
]


def configure(session):
    settings = session.get(f'{BASE}/api/get_settings', timeout=30).json()['settings']
    settings.update({
        'maxUrls': 2000,
        'maxDepth': 6,
        'crawlDelay': 0.5,
        'concurrency': 3,
        'crawlExternalLinks': False,
        'crawlImages': False,
        'enableJavaScript': False,
        'respectRobotsTxt': True,
        'discoverSitemaps': True,
        'enablePageSpeed': False,
        'followRedirects': True,
        'exportFormat': 'json',
        'exportFields': URL_FIELDS,
        'userAgent': 'LibreCrawl/1.0 (SEO audit for site owner analysis)',
    })
    reply = session.post(f'{BASE}/api/save_settings', json=settings, timeout=30).json()
    if not reply.get('success'):
        raise SystemExit(f'save_settings failed: {reply}')


def wait_for_completion(session, timeout=1800):
    deadline = time.time() + timeout
    seq = 0
    epoch = ''
    last_print = 0
    while time.time() < deadline:
        data = session.get(
            f'{BASE}/api/crawl_status',
            params={'since_seq': seq, 'epoch': epoch},
            timeout=60,
        ).json()
        if data.get('reset'):
            seq = 0
        epoch = data.get('epoch', epoch)
        seq = data.get('latest_seq', seq)
        stats = data.get('stats') or {}
        status = data.get('status')
        now = time.time()
        if now - last_print >= 10:
            print(
                f"  status={status} crawled={stats.get('crawled')} "
                f"discovered={stats.get('discovered')} depth={stats.get('current_depth')} "
                f"speed={stats.get('crawl_speed')}"
            )
            last_print = now
        if status in ('completed', 'demo_stopped', 'stopped', 'error'):
            # Drain remaining events
            for _ in range(5):
                tail = session.get(
                    f'{BASE}/api/crawl_status',
                    params={'since_seq': seq, 'epoch': epoch},
                    timeout=60,
                ).json()
                seq = tail.get('latest_seq', seq)
                if not tail.get('events'):
                    break
                time.sleep(0.5)
            return status, stats
        time.sleep(1)
    raise SystemExit('crawl timed out')


def download_export(session, data_type, fmt, fields=None):
    params = {'format': fmt, 'type': data_type}
    if fields:
        params['fields'] = ','.join(fields)
    query = urllib.parse.urlencode(params)
    response = session.get(f'{BASE}/api/export_stream?{query}', timeout=600)
    response.raise_for_status()
    return response.content


def summarize(snapshot):
    urls = snapshot.get('urls') or []
    links = snapshot.get('links') or []
    issues = snapshot.get('issues') or []
    codes = {}
    for row in urls:
        codes[str(row.get('status_code'))] = codes.get(str(row.get('status_code')), 0) + 1
    issue_types = {}
    for issue in issues:
        key = issue.get('issue') or issue.get('type') or 'unknown'
        issue_types[key] = issue_types.get(key, 0) + 1
    missing_title = sum(1 for u in urls if not (u.get('title') or '').strip())
    missing_desc = sum(1 for u in urls if not (u.get('meta_description') or '').strip())
    missing_h1 = sum(1 for u in urls if not (u.get('h1') or '').strip())
    missing_canonical = sum(1 for u in urls if not (u.get('canonical_url') or '').strip())
    internal = sum(1 for l in links if l.get('is_internal'))
    external = sum(1 for l in links if not l.get('is_internal'))
    return {
        'target': TARGET,
        'generated_at': time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime()),
        'stats': snapshot.get('stats') or {},
        'totals': {
            'urls': len(urls),
            'links': len(links),
            'issues': len(issues),
            'internal_links': internal,
            'external_links': external,
        },
        'status_codes': dict(sorted(codes.items())),
        'seo_gaps': {
            'missing_title': missing_title,
            'missing_meta_description': missing_desc,
            'missing_h1': missing_h1,
            'missing_canonical': missing_canonical,
        },
        'issue_counts': dict(sorted(issue_types.items(), key=lambda kv: (-kv[1], kv[0]))),
    }


def write_csv_from_json_list(path, rows, fieldnames):
    with path.open('w', encoding='utf-8', newline='') as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()
        for row in rows:
            out = {}
            for field in fieldnames:
                value = row.get(field, '')
                if isinstance(value, (dict, list)):
                    out[field] = json.dumps(value, ensure_ascii=False)
                else:
                    out[field] = value
            writer.writerow(out)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.get(f'{BASE}/', timeout=30)
    configure(session)

    print(f'Starting crawl of {TARGET}')
    started = time.time()
    reply = session.post(f'{BASE}/api/start_crawl', json={'url': TARGET}, timeout=60).json()
    if not reply.get('success'):
        raise SystemExit(f'start_crawl failed: {reply}')
    crawl_id = reply.get('crawl_id')
    print(f'crawl_id={crawl_id}')

    status, light_stats = wait_for_completion(session)
    elapsed = time.time() - started
    print(f'Crawl finished: status={status} in {elapsed:.0f}s stats={light_stats}')

    print('Fetching full snapshot...')
    snapshot = session.get(f'{BASE}/api/crawl_status', timeout=600).json()
    summary = summarize(snapshot)
    summary['elapsed_seconds'] = round(elapsed, 1)
    summary['crawl_id'] = crawl_id
    summary['final_status'] = status

    (OUT / 'summary.json').write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8'
    )
    (OUT / 'full_snapshot.json').write_text(
        json.dumps({
            'status': snapshot.get('status'),
            'stats': snapshot.get('stats'),
            'urls': snapshot.get('urls'),
            'links': snapshot.get('links'),
            'issues': snapshot.get('issues'),
        }, ensure_ascii=False, indent=2),
        encoding='utf-8',
    )

    print('Exporting stream files...')
    url_fields = ','.join(URL_FIELDS)
    exports = {
        'urls.json': download_export(session, 'urls', 'json', URL_FIELDS),
        'urls.csv': download_export(session, 'urls', 'csv', URL_FIELDS),
        'links.json': download_export(session, 'links', 'json'),
        'links.csv': download_export(session, 'links', 'csv'),
        'issues.json': download_export(session, 'issues', 'json'),
        'issues.csv': download_export(session, 'issues', 'csv'),
    }
    for name, content in exports.items():
        (OUT / name).write_bytes(content)
        print(f'  wrote {name} ({len(content)} bytes)')

    # Convenience flat CSVs from snapshot for analysis tools
    write_csv_from_json_list(
        OUT / 'urls_flat.csv',
        snapshot.get('urls') or [],
        URL_FIELDS,
    )
    write_csv_from_json_list(
        OUT / 'links_flat.csv',
        snapshot.get('links') or [],
        ['source_url', 'target_url', 'anchor_text', 'is_internal', 'target_domain', 'target_status', 'placement'],
    )
    write_csv_from_json_list(
        OUT / 'issues_flat.csv',
        snapshot.get('issues') or [],
        ['url', 'type', 'category', 'issue', 'details'],
    )

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f'\nOutputs saved to {OUT}')


if __name__ == '__main__':
    main()
