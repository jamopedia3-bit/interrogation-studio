#!/usr/bin/env python3
"""Latest videos scrape — channels.csv se naye uploads (sirf PURE RAW).

    python3 studio/tools/scrape.py                 # 5 per channel, sirf naye
    python3 studio/tools/scrape.py --n 10 --all    # narrated bhi
    python3 studio/tools/scrape.py --json          # machine ke liye

Output: library/queue.csv  (channel, video_id, title, url, duration, upload_date)
Seen videos: library/seen.json (dobara nahi aayenge)
"""
import argparse
import csv
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CH = os.path.join(ROOT, 'library', 'channels.csv')
QUEUE = os.path.join(ROOT, 'library', 'queue.csv')
SEEN = os.path.join(ROOT, 'library', 'seen.json')
FIELDS = ['channel', 'video_id', 'title', 'url', 'duration', 'upload_date']


def load_seen():
    try:
        return set(json.load(open(SEEN)))
    except Exception:
        return set()


def save_seen(s):
    json.dump(sorted(s), open(SEEN, 'w'), indent=0)


def channels(all_types=False):
    with open(CH, newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    if not all_types:
        rows = [r for r in rows if r.get('purity') == 'PURE RAW']
    return rows


def rss_feed(channel_url, n):
    """YouTube RSS — latest videos + dates (fast, no yt-dlp)."""
    import urllib.request
    import xml.etree.ElementTree as ET
    cid = channel_url.rstrip('/').rsplit('/', 1)[-1]
    feed = f'https://www.youtube.com/feeds/videos.xml?channel_id={cid}'
    try:
        req = urllib.request.Request(feed, headers={'User-Agent': 'Mozilla/5.0'})
        xml = urllib.request.urlopen(req, timeout=20).read()
    except Exception:
        return None
    ns = {'a': 'http://www.w3.org/2005/Atom'}
    try:
        root = ET.fromstring(xml)
    except Exception:
        return None
    out = []
    for e in root.findall('a:entry', ns)[:n]:
        vid = (e.find('a:id', ns).text or '').split(':')[-1]
        title = e.find('a:title', ns).text or ''
        pub = (e.find('a:published', ns).text or '')[:10].replace('-', '')
        out.append({'id': vid, 'title': title, 'upload_date': pub, 'duration': ''})
    return out


def fetch(url, n):
    out = subprocess.run(['yt-dlp', '-J', '--flat-playlist', '--playlist-end', str(n),
                          url.rstrip('/') + '/videos'],
                         capture_output=True, text=True, timeout=300).stdout
    try:
        return json.loads(out)
    except Exception:
        return None


def scrape(n=5, all_types=False, limit_channels=None):
    seen = load_seen()
    rows = channels(all_types)
    if limit_channels:
        rows = rows[:limit_channels]
    found = []
    for c in rows:
        got = rss_feed(c['url'], n)
        if got is not None:
            for e in got:
                vid = e['id']
                if not vid or vid in seen:
                    continue
                found.append({'channel': c['name'], 'video_id': vid, 'title': e['title'],
                              'url': f'https://youtu.be/{vid}', 'duration': '',
                              'upload_date': e['upload_date']})
            continue
        d = fetch(c['url'], n)
        if not d:
            continue
        for e in (d.get('entries') or []):
            vid = e.get('id')
            if not vid or vid in seen:
                continue
            ts = e.get('timestamp') or e.get('release_timestamp')
            found.append({
                'channel': c['name'],
                'video_id': vid,
                'title': e.get('title', ''),
                'url': f'https://youtu.be/{vid}',
                'duration': e.get('duration') or '',
                'upload_date': (e.get('upload_date') or
                                (time_str(ts) if ts else '')),
            })
    found.sort(key=lambda r: r['upload_date'] or '', reverse=True)
    with open(QUEUE, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(found)
    return found


def time_str(ts):
    import datetime
    try:
        return datetime.datetime.utcfromtimestamp(ts).strftime('%Y%m%d')
    except Exception:
        return ''


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--n', type=int, default=5)
    p.add_argument('--all', action='store_true')
    p.add_argument('--channels', type=int, default=None)
    p.add_argument('--json', action='store_true')
    a = p.parse_args()
    rows = scrape(a.n, a.all, a.channels)
    if a.json:
        print(json.dumps(rows, indent=1))
        return
    print(f'\n{len(rows)} naye videos\n')
    for i, r in enumerate(rows[:20], 1):
        mins = f"{int(r['duration'])//60}m" if str(r['duration']).isdigit() else '?'
        print(f"  {i:2}. [{r['upload_date'] or '?'}] {r['title'][:58]}")
        print(f"      {r['channel'][:34]:<34} {mins:>5}  {r['url']}")
    if rows:
        print(f'\nqueue: {QUEUE}')


if __name__ == '__main__':
    main()
