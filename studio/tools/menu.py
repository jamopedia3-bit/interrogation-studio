#!/usr/bin/env python3
"""Interrogation Video Builder — interactive flow.

    python3 studio/tools/setup.py        # PEHLE (ek dafa): VO key, voice, ChatGPT
    python3 studio/tools/menu.py         # phir: template -> value-add -> source -> build

Flow:
  STEP 1  editing template  (01-15)
  STEP 2  value-add         (16-20)
  STEP 3  source            (YouTube link ya latest videos from channels)
  STEP 4  hook + facts + length
  -> projects/<slug>/job.json + script.txt + prompt.txt
"""
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'studio', 'tools'))
import license as lic  # noqa: E402

TPL = os.path.join(ROOT, 'studio', 'templates', 'templates.json')
PROJ = os.path.join(ROOT, 'projects')
MARK = os.path.join(os.path.expanduser('~'), '.iq-studio', 'setup.json')


def setup_done():
    return os.path.exists(MARK)


def load_templates():
    return json.load(open(TPL))


def ask(prompt, default=None):
    try:
        v = input(prompt).strip()
    except EOFError:
        v = ''
    return v if v else default


def slugify(url, title):
    s = (title or url).lower()
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40]
    return s or f'job-{int(time.time())}'


def step1_editing(t):
    print('\n' + '=' * 58)
    print('  STEP 1 — EDITING TEMPLATE (visual style)')
    print('=' * 58)
    for i, x in enumerate(t['editing'], 1):
        print(f'  {i:2}  {x["name"]:<28} {x["desc"][:36]}')
    n = ask('\n  Template number (1-15): ', '1')
    try:
        n = int(re.sub(r'\D', '', n) or 1)
    except ValueError:
        n = 1
    n = min(max(n, 1), len(t['editing']))
    chosen = t['editing'][n - 1]
    print(f'  → {chosen["code"]} {chosen["name"]}')
    return chosen


def step2_value(t):
    print('\n' + '=' * 58)
    print('  STEP 2 — VALUE ADD')
    print('=' * 58)
    for i, x in enumerate(t['value_add'], 16):
        print(f'  {i:2}  {x["name"]:<28} {x["desc"][:36]}')
    raw = ask('\n  Numbers (misal: 17 16 — Enter = sirf 17 AI Voice): ', '17')
    nums = [int(x) for x in re.findall(r'\d+', raw)]
    out = []
    for n in nums:
        if 16 <= n <= 20:
            out.append(t['value_add'][n - 16])
    if not out:
        out = [t['value_add'][1]]          # V02 AI Voice default
    print('  → ' + ', '.join(f'{x["code"]} {x["name"]}' for x in out))
    return out


def step3_source():
    print('\n' + '=' * 58)
    print('  STEP 3 — SOURCE')
    print('=' * 58)
    print('  1  YouTube link do')
    print('  2  Latest videos scrape karo (channels se)')
    pick = ask('\n  > ', '1')

    if pick == '2':
        n = ask('  Kitni videos scrape karun (har channel se)? ', '3')
        print('\n  scraping ...')
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'studio', 'tools', 'scrape.py'),
                            '--n', re.sub(r'\D', '', n) or '3'], capture_output=True, text=True)
        print(r.stdout[-2500:] if r.stdout else r.stderr[-500:])
        url = ask('  Kisi video ka link paste karo (ya Enter = pehla): ', '')
        if not url:
            qf = os.path.join(ROOT, 'library', 'queue.csv')
            if os.path.exists(qf):
                import csv as _csv
                with open(qf, newline='', encoding='utf-8') as f:
                    rows = list(_csv.DictReader(f))
                if rows:
                    url = rows[0]['url']
                    print(f'  → {url}')
        return url

    return ask('  YouTube link: ', '')


def thumbnail_prompt(hook, templates):
    tpl = ', '.join(x['name'] for x in templates)
    return f"""THUMBNAIL PROMPT (ChatGPT) — {tpl}

IMAGE 1 = style reference (white corner brackets, battery icon, red REC, thick outlined text).
IMAGE 2 = the real suspect from this video (use this exact face and clothes).

Make 3 thumbnails, 16:9, photorealistic, same person in all three, looking into the camera.

V1 — TEXT: subject on the RIGHT third, medium shot, arrogant look.
     Text left: line 1 WHITE "{hook[:22]}", line 2 RED #FF0000.
     Chrome: 4 white corner brackets, battery top-left, red REC dot top-right.
V2 — TWO-SHOT, NO TEXT: detective in foreground left seen from BEHIND, suspect on the
     right across the table, arms crossed, looking into the lens. Only brackets + battery + REC.
V3 — TEXT on the right, subject LEFT: line 1 WHITE, line 2 RED #FF0000, tilted +6 degrees.

Rules: keep the suspect's exact face, no watermarks, no names/cities, thick black outline.
"""


def main():
    lic.guard()

    if not setup_done():
        print('\n⚠️  Pehle setup chalao (ek dafa):')
        print('     python3 studio/tools/setup.py\n')
        if ask('  Abhi setup chalaun? (y/n): ', 'y').lower().startswith('y'):
            subprocess.run([sys.executable, os.path.join(ROOT, 'studio', 'tools', 'setup.py')])
        else:
            sys.exit(0)

    t = load_templates()
    editing = step1_editing(t)
    value = step2_value(t)
    templates = [editing] + value

    url = step3_source()
    if not url:
        sys.exit('\n❌ YouTube link zaroori hai.')

    print('\n' + '=' * 58)
    print('  STEP 4 — VALUE INPUT')
    print('=' * 58)
    hook = ask('  • Hook line (0-3 sec, 12 words max): ', 'WATCH THIS')
    facts = ask('  • Case facts (charge / jagah / saal — optional): ', '')
    mins = ask('  • Kitne minute chahiye (default 50): ', '50')
    mins = int(re.sub(r'\D', '', mins) or 50)

    slug = slugify(url, hook)
    d = os.path.join(PROJ, slug)
    os.makedirs(d, exist_ok=True)
    job = {
        'slug': slug, 'created': time.strftime('%Y-%m-%d %H:%M'),
        'source': url, 'hook': hook, 'facts': facts, 'minutes': mins,
        'templates': [{'code': x['code'], 'name': x['name']} for x in templates],
        'stages': {'download': 'pending', 'strip_audio': 'pending', 'trim': 'pending',
                   'voice': 'pending', 'visuals': 'pending', 'hook': 'pending',
                   'export': 'pending', 'thumbnail': 'hold'},
    }
    json.dump(job, open(os.path.join(d, 'job.json'), 'w'), indent=1)
    open(os.path.join(d, 'script.txt'), 'w').write(
        f'# VO script — {slug}\n# hook: {hook}\n# facts: {facts}\n# minutes: {mins}\n\n{hook}\n\n'
        '# (yahan narration likho — ek paragraph = ek VO block)\n')
    open(os.path.join(d, 'prompt.txt'), 'w').write(thumbnail_prompt(hook, templates))

    print('\n' + '=' * 58)
    print('  ✅ JOB READY')
    print('=' * 58)
    print(f'  project  : projects/{slug}/')
    print(f'  templates: {", ".join(x["code"] for x in templates)}')
    print(f'  source   : {url}')
    print(f'  length   : ~{mins} min')
    print(f'\n  agla:  python3 studio/tools/build.py {slug}\n')


if __name__ == '__main__':
    main()
