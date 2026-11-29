#!/usr/bin/env python3
"""Library search — interrogation videos/channels.

  python3 tools/find_case.py topics
  python3 tools/find_case.py search --channel "Red Crime" --n 10
  python3 tools/find_case.py search --text "confession" --n 10
  python3 tools/find_case.py suggest --n 8
  python3 tools/find_case.py stats

Library: library/index.csv  (channel, video_id, title, url, duration, subs, uploads_per_month)
"""
import argparse
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import license as lic  # noqa: E402

CSV = os.path.join(ROOT, 'library', 'index.csv')
CH = os.path.join(ROOT, 'library', 'channels.csv')


def rows(path=CSV):
    if not os.path.exists(path):
        sys.exit('❌ library/index.csv nahi mili — python3 tools/update.py chalao')
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def channels():
    if not os.path.exists(CH):
        return []
    with open(CH, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def cmd_topics(_):
    ch = channels()
    seen = {}
    for c in ch:
        seen[c.get('type', 'unknown')] = seen.get(c.get('type', 'unknown'), 0) + 1
    print('channels by type:')
    for k, v in sorted(seen.items(), key=lambda x: -x[1]):
        print(f'  {k:<22} {v}')
    r = rows()
    print(f'\nvideos indexed: {len(r)}')
    tops = {}
    for x in r:
        tops[x.get('channel', '?')] = tops.get(x.get('channel', '?'), 0) + 1
    print('\ntop channels in library:')
    for k, v in sorted(tops.items(), key=lambda x: -x[1])[:10]:
        print(f'  {k[:40]:<40} {v}')


def cmd_search(a):
    r = rows()
    out = r
    if a.channel:
        out = [x for x in out if a.channel.lower() in x.get('channel', '').lower()]
    if a.text:
        q = a.text.lower()
        out = [x for x in out if q in (x.get('title', '') + ' ' + x.get('channel', '')).lower()]
    if not out:
        print('kuch nahi mila')
        return
    print(f'{len(out)} results\n')
    for x in out[:a.n]:
        print(f"  {x.get('video_id', ''):<14} {x.get('title', '')[:62]}")
        print(f"     {x.get('channel', '')[:34]:<34} {x.get('duration', '?'):>6}s  "
              f"subs {x.get('subs', '?'):>8}  {x.get('uploads_per_month', '?')}/mo")
        print(f"     https://youtu.be/{x.get('video_id', '')}")


def cmd_suggest(a):
    r = rows()
    ch = {c['name']: c for c in channels()}
    scored = []
    for x in r:
        c = ch.get(x.get('channel', ''), {})
        try:
            score = float(c.get('uploads_per_month') or 0) * 10 + float(c.get('subs') or 0) / 50000
        except ValueError:
            score = 0
        if c.get('purity') == 'PURE RAW':
            score += 40
        scored.append((score, x, c))
    scored.sort(key=lambda t: -t[0])
    print('best picks (purity + volume):\n')
    for s, x, c in scored[:a.n]:
        print(f"  [{c.get('purity', '?')}] {x.get('title', '')[:58]}")
        print(f"     {x.get('channel', '')[:32]:<32} {x.get('duration', '?'):>6}s   score {s:.0f}")
        print(f"     https://youtu.be/{x.get('video_id', '')}")


def cmd_stats(_):
    r = rows()
    ch = channels()
    print(f'channels: {len(ch)}')
    print(f'videos  : {len(r)}')
    pure = [c for c in ch if c.get('purity') == 'PURE RAW']
    print(f'pure raw channels: {len(pure)}')
    if r:
        durs = [int(x['duration']) for x in r if x.get('duration', '').isdigit()]
        if durs:
            print(f'avg duration: {sum(durs)//len(durs)//60} min')


def main():
    lic.guard()
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('topics')
    sub.add_parser('stats')
    s = sub.add_parser('search')
    s.add_argument('--channel')
    s.add_argument('--text')
    s.add_argument('--n', type=int, default=10)
    g = sub.add_parser('suggest')
    g.add_argument('--n', type=int, default=8)
    a = p.parse_args()
    {'topics': cmd_topics, 'search': cmd_search, 'suggest': cmd_suggest, 'stats': cmd_stats}[a.cmd](a)


if __name__ == '__main__':
    main()
