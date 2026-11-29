#!/usr/bin/env python3
"""Interrogation Video Builder — interactive menu.

    python3 studio/tools/menu.py

STEP 1  template chuno (15 editing + 5 value-add)
STEP 2  value input (YouTube link, hook, facts, length)
STEP 3  build (download -> strip audio -> trim -> VO -> visuals -> hook -> export)
STEP 4  thumbnail (ChatGPT spec + prompt file)

Job files: projects/<slug>/job.json  (+ script.txt, prompt.txt)
"""
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import license as lic  # noqa: E402

TPL = os.path.join(ROOT, 'studio', 'templates', 'templates.json')
PROJ = os.path.join(ROOT, 'projects')


def load_templates():
    return json.load(open(TPL))


def slugify(url, title):
    s = (title or url).lower()
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40]
    return s or f'job-{int(time.time())}'


def show_menu(t):
    print('\n' + '=' * 58)
    print('  INTERROGATION VIDEO BUILDER')
    print('=' * 58)
    print('\n  STEP 1 — TEMPLATE CHUNO\n')
    print('  EDITING (visual style)')
    for i, x in enumerate(t['editing'], 1):
        print(f'   {i:2}  {x["name"]:<30} {x["desc"][:34]}')
    print('\n  VALUE ADD (andar value)')
    for i, x in enumerate(t['value_add'], 16):
        print(f'   {i:2}  {x["name"]:<30} {x["desc"][:34]}')
    print()


def ask(prompt, default=None):
    v = input(prompt).strip()
    return v if v else default


def pick_templates(t):
    raw = ask('  Template numbers (misal: 4 1 9  → 04 + 01 + 09): ')
    nums = [int(n) for n in re.findall(r'\d+', raw)]
    allt = t['editing'] + t['value_add']
    chosen = []
    for n in nums:
        if 1 <= n <= len(allt):
            chosen.append(allt[n - 1])
    if not chosen:
        chosen = [allt[3], allt[0], allt[8]]   # 04 + 01 + 09 default
        print('  (default: 04 + 01 + 09)')
    return chosen


def step_input():
    print('\n  STEP 2 — VALUE INPUT\n')
    url = ask('  • YouTube link (source interrogation): ').strip()
    hook = ask('  • Hook line (0-3 sec, 12 words max): ').strip()
    facts = ask('  • Case facts (charge / jagah / saal — optional): ').strip()
    mins = ask('  • Kitne minute chahiye (default 50): ', '50')
    try:
        mins = int(re.sub(r'\D', '', mins) or 50)
    except ValueError:
        mins = 50
    return {'url': url, 'hook': hook, 'facts': facts, 'minutes': mins}


def make_job(t, templates, inp):
    slug = slugify(inp['url'], inp['hook'])
    d = os.path.join(PROJ, slug)
    os.makedirs(d, exist_ok=True)
    job = {
        'slug': slug,
        'created': time.strftime('%Y-%m-%d %H:%M'),
        'source': inp['url'],
        'hook': inp['hook'],
        'facts': inp['facts'],
        'minutes': inp['minutes'],
        'templates': [{'code': x['code'], 'name': x['name']} for x in templates],
        'stages': {'download': 'pending', 'strip_audio': 'pending', 'trim': 'pending',
                   'voice': 'pending', 'visuals': 'pending', 'hook': 'pending',
                   'export': 'pending', 'thumbnail': 'hold'},
    }
    json.dump(job, open(os.path.join(d, 'job.json'), 'w'), indent=1)
    open(os.path.join(d, 'script.txt'), 'w').write(
        f'# VO script — {slug}\n'
        f'# hook: {inp["hook"]}\n'
        f'# facts: {inp["facts"]}\n'
        f'# minutes: {inp["minutes"]}\n\n'
        f'{inp["hook"]}\n\n'
        '# (yahan apni narration likho — ek paragraph = ek VO block)\n')
    open(os.path.join(d, 'prompt.txt'), 'w').write(thumbnail_prompt(inp, templates))
    return d, job


def thumbnail_prompt(inp, templates):
    tpl = ', '.join(x['name'] for x in templates)
    return f"""THUMBNAIL PROMPT (ChatGPT) — {tpl}

I attached the reference images (style + the real suspect from the video).
Make 3 thumbnails, 16:9, photorealistic, same man in all three, looking into the camera.

V1 — TEXT: subject on the RIGHT third, medium shot, arrogant look.
     Text left: line 1 WHITE "{inp['hook'][:22]}", line 2 RED #FF0000
     Chrome: 4 white corner brackets, battery top-left, red REC dot top-right.
V2 — TWO-SHOT, NO TEXT: detective in foreground left seen from BEHIND, suspect on the
     right across the table, arms crossed, looking into the lens. Only brackets + battery + REC.
V3 — TEXT on the right, subject LEFT: line 1 WHITE, line 2 RED #FF0000, tilted +6 degrees.

Rules: keep the suspect's exact face and clothes, no watermarks, no names/cities,
thick black outline on all text.
"""


def show_plan(d, job):
    print('\n' + '=' * 58)
    print('  STEP 3 — BUILD PLAN')
    print('=' * 58)
    print(f'  project : projects/{job["slug"]}/')
    print(f'  source  : {job["source"]}')
    print(f'  hook    : {job["hook"]}')
    print(f'  length  : ~{job["minutes"]} min')
    print(f'  templates: {", ".join(x["code"] for x in job["templates"])}')
    print('\n  stages:')
    for k, v in job['stages'].items():
        print(f'   {k:<12} {v}')
    print('\n  files ready:')
    for f in sorted(os.listdir(d)):
        print(f'   {f}')
    print('\n  STEP 4 — THUMBNAIL (ChatGPT)  [HOLD]')
    print('   → prompt.txt ChatGPT mein paste karo + reference images upload karo')
    print('\n  agla qadam: python3 studio/tools/build.py ' + job['slug'])


def main():
    lic.guard()
    t = load_templates()
    show_menu(t)
    templates = pick_templates(t)
    inp = step_input()
    if not inp['url']:
        sys.exit('\n❌ YouTube link zaroori hai.')
    d, job = make_job(t, templates, inp)
    show_plan(d, job)


if __name__ == '__main__':
    main()
