#!/usr/bin/env python3
"""Library update — channels.csv ko dekh ke naye interrogation videos index karta hai.

  python3 tools/update.py                    # sab PURE RAW channels
  python3 tools/update.py --channel "Red Crime"
  python3 tools/update.py --limit 20         # har channel se 20 videos

Library = library/index.csv (channel, video_id, title, url, duration, subs, uploads_per_month)
Ye public metadata hai — koi footage download nahi hota.
"""
import argparse
import csv
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import license as lic  # noqa: E402

CH = os.path.join(ROOT, 'library', 'channels.csv')
CSV = os.path.join(ROOT, 'library', 'index.csv')
FIELDS = ['channel', 'video_id', 'title', 'url', 'duration', 'subs', 'uploads_per_month']


def load_channels():
    with open(CH, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def existing():
    if not os.path.exists(CSV):
        return {}
    with open(CSV, newline='', encoding='utf-8') as f:
        return {r['video_id']: r for r in csv.DictReader(f)}


def fetch_channel(url, limit):
    out = subprocess.run(
        ['yt-dlp', '-J', '--flat-playlist', '--playlist-end', str(limit), url.rstrip('/') + '/videos'],
        capture_output=True, text=True, timeout=300).stdout
    try:
        return json.loads(out)
    except Exception:
        return None


def main():
    lic.guard()
    p = argparse.ArgumentParser()
    p.add_argument('--channel')
    p.add_argument('--limit', type=int, default=30)
    p.add_argument('--all', action='store_true', help='narrated channels bhi')
    a = p.parse_args()

    chans = load_channels()
    if a.channel:
        chans = [c for c in chans if a.channel.lower() in c['name'].lower()]
    elif not a.all:
        chans = [c for c in chans if c.get('purity') == 'PURE RAW']

    have = existing()
    added = 0
    for c in chans:
        print(f"→ {c['name'][:40]}")
        d = fetch_channel(c['url'], a.limit)
        if not d:
            print('   (fetch fail)')
            continue
        for e in d.get('entries') or []:
            vid = e.get('id')
            if not vid or vid in have:
                continue
            row = {'channel': c['name'], 'video_id': vid, 'title': e.get('title', ''),
                   'url': f'https://youtu.be/{vid}', 'duration': e.get('duration') or '',
                   'subs': c.get('subs', ''), 'uploads_per_month': c.get('uploads_per_month', '')}
            have[vid] = row
            added += 1

    with open(CSV, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in have.values():
            w.writerow({k: r.get(k, '') for k in FIELDS})
    print(f'\n✅ library: {len(have)} videos ({added} naye)')


if __name__ == '__main__':
    main()
