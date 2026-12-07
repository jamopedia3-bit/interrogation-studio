#!/usr/bin/env python3
"""Case dhoondo — library (sirf interview-room interrogations, bodycam NAHI) + naye uploads.

  python3 tools/find_case.py suggest --n 8                 # best unused cases (10 min - 3 hr, zyada views pehle)
  python3 tools/find_case.py search --text "confession" --n 10
  python3 tools/find_case.py search --channel "Sheriff" --min 30 --max 180
  python3 tools/find_case.py topics                        # kis qisam ke cases kitne hain
  python3 tools/find_case.py use <video_id>                # is case par video bana li (dobara suggest nahi hogi)
  python3 tools/find_case.py stats

Library teacher ke server se aati hai (license): python3 tools/license.py library
Naye uploads: python3 tools/update.py  -> library/new.csv (yeh bhi search mein shamil)
"""
import argparse, csv, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import license as lic
lic.require()

LIB = os.path.join(ROOT, 'library')
USED = os.path.join(LIB, 'used.json')
TOPICS = {'murder': r'murder|kill|homicide|shot|stab|strangl', 'child / family': r'child|baby|kid|son|daughter|mom|dad|mother|father|wife|husband',
          'teen': r'teen|\b1[3-9]\b|high school|student', 'robbery / theft': r'robb|theft|steal|burglar|heist',
          'sex crime': r'rape|sexual|assault|predator', 'missing person': r'missing|disappear|vanish',
          'arson / fire': r'arson|fire', 'cold case': r'cold case|decades|years later|\b19[5-9]\d\b',
          'confession': r'confess|admits|did it', 'lie / story changes': r'lie|lying|story|caught'}
BAD = re.compile(r'bodycam|body cam|dashcam|dash cam|911|arrest|traffic stop|court|sentenc|trial|press conference|reacts?|react|explained|analysis', re.I)


def load():
    rows = []
    for name in ('videos.csv', 'new.csv'):
        p = os.path.join(LIB, name)
        if os.path.exists(p):
            with open(p, newline='', encoding='utf-8') as f:
                rows += list(csv.DictReader(f))
    if not rows:
        sys.exit('❌ library khali. Chalao: python3 tools/license.py library   (aur naye uploads: python3 tools/update.py)')
    seen, out = set(), []
    for r in rows:
        if r['video_id'] in seen or BAD.search(r.get('title', '')):
            continue
        seen.add(r['video_id']); out.append(r)
    return out


def used():
    try:
        return set(json.load(open(USED)))
    except Exception:
        return set()


def num(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return 0


def show(rs, n):
    for r in rs[:n]:
        print(f"- {r['title'][:90]}\n    {r['channel']} [{r.get('source_type', '')}] · {(str(num(r.get('duration')) // 60) + ' min') if r.get('duration') else 'NEW'} · "
              f"{num(r.get('views')):,} views · {r['url']}")
        if r.get('source_type') == 'COMPETITOR':
            print("    ⚠️  competitor ki EDITED video — sirf case pehchano. Footage isi case ki RAW video se lo (search: '<case> full interrogation raw').")
    print(f'({min(n, len(rs))} of {len(rs)})')


ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['suggest', 'search', 'topics', 'use', 'stats'])
ap.add_argument('arg', nargs='?'); ap.add_argument('--n', type=int, default=8); ap.add_argument('--text'); ap.add_argument('--channel')
ap.add_argument('--raw', action='store_true', help='sirf raw (bina edit) videos')
ap.add_argument('--min', type=float, default=10); ap.add_argument('--max', type=float, default=240)
a = ap.parse_args()
R = load(); U = used()
if a.cmd == 'use':
    if not a.arg:
        sys.exit('video_id do')
    U.add(a.arg); json.dump(sorted(U), open(USED, 'w')); print('✅ marked used:', a.arg); sys.exit()
if a.cmd == 'stats':
    print(len(R), 'room videos |', len({r['channel'] for r in R}), 'channels |', len(U), 'used'); sys.exit()
if a.cmd == 'topics':
    for k, rx in TOPICS.items():
        print(f'{k:22s} {sum(1 for r in R if re.search(rx, r["title"], re.I) and r["video_id"] not in U)}')
    sys.exit()
rs = [r for r in R if r['video_id'] not in U and (not r.get('duration') or a.min * 60 <= num(r.get('duration')) <= a.max * 60)]
if a.text:
    rs = [r for r in rs if re.search(a.text, r['title'], re.I)]
if a.raw:
    rs = [r for r in rs if r.get('source_type') in ('RAW_REUPLOAD', 'OFFICIAL', 'NEWS', 'SEARCH')]
if a.channel:
    rs = [r for r in rs if a.channel.lower() in r['channel'].lower()]
rs.sort(key=lambda r: -num(r.get('views')))
show(rs, a.n)
