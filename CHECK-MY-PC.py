#!/usr/bin/env python3
"""PC check — kya kya installed hai aur repo chalta hai ya nahi.

    python3 CHECK-MY-PC.py
"""
import os
import shutil
import subprocess
import sys

OK, BAD = '✅', '❌'


def run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return (r.stdout or r.stderr).strip().splitlines()[0] if (r.stdout or r.stderr) else ''
    except Exception as e:
        return f'({e})'


def main():
    print('\n=== 1. TOOLS ===')
    py = sys.version.split()[0]
    print(f'{OK} python {py}')
    for tool, install in [('ffmpeg', 'brew install ffmpeg | winget install Gyan.FFmpeg'),
                          ('yt-dlp', 'brew install yt-dlp | pip install yt-dlp'),
                          ('git', 'https://git-scm.com')]:
        p = shutil.which(tool)
        print(f'{OK if p else BAD} {tool:<8} {p or "-> " + install}')

    print('\n=== 2. REPO FILES ===')
    for f in ['studio/tools/menu.py', 'studio/tools/build.py', 'tools/find_case.py',
              'tools/license.py', 'studio/templates/templates.json']:
        print(f'{OK if os.path.exists(f) else BAD} {f}')

    print('\n=== 3. LICENSE ===')
    src = open('tools/license.py', encoding='utf-8').read() if os.path.exists('tools/license.py') else ''
    if 'LICENSE_ENABLED = False' in src:
        print(f'{OK} license OFF — bina key chalega')
    elif 'LICENSE_ENABLED = True' in src:
        print(f'{BAD} license ON — key chahiye hogi')
    else:
        print(f'{BAD} license.py samajh nahi aaya')

    print('\n=== 4. SMOKE TEST ===')
    checks = [
        ('library search', [sys.executable, 'tools/find_case.py', 'stats']),
        ('menu import', [sys.executable, '-c',
                         "import sys; sys.path.insert(0,'studio/tools'); import menu; "
                         "assert menu.load_templates()['editing']"]),
        ('templates', [sys.executable, '-c',
                       "import json; d=json.load(open('studio/templates/templates.json')); "
                       "assert len(d['editing'])==15 and len(d['value_add'])==5"]),
    ]
    for name, cmd in checks:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            good = r.returncode == 0
            print(f'{OK if good else BAD} {name}' + ('' if good else ' -> ' + (r.stderr or '')[-90:]))
        except Exception as e:
            print(f'{BAD} {name} -> {e}')

    print('\n=== 5. NEXT ===')
    print('  python3 studio/tools/menu.py          # template + link + hook + length')
    print('  python3 studio/tools/build.py <slug>  # download -> trim -> VO -> render')
    print('\n⚠️  PC par VO (AI84) aur 14s intro nahi chalega — sirf Mac par hai.')
    print('    Baqi sab (menu, download, trim, render, library) chalega.\n')


if __name__ == '__main__':
    main()
