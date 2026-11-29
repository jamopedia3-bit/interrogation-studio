#!/usr/bin/env python3
"""FIRST-RUN SETUP — ek dafa chalta hai, phir videos banane ka flow khulta hai.

    python3 studio/tools/setup.py

Poochta hai:
  1. Voice-over tool  — AI84 / AI33 / baad mein
  2. Key + Voice ID   — key check hoti hai (credits)
  3. ChatGPT          — thumbnail ke liye (bas confirm)
  4. Stock visuals    — Pexels key (optional)

Sab kuch save hota hai:
  studio/config.env        (gitignored, chmod 600)
  ~/.iq-studio/setup.json  (setup done ka marker)
"""
import json
import os
import re
import stat
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOME = os.path.join(os.path.expanduser('~'), '.iq-studio')
MARK = os.path.join(HOME, 'setup.json')
CONF = os.path.join(ROOT, 'studio', 'config.env')

PROVIDERS = {
    '1': ('ai84', 'https://api.ai84.pro', 'xi-api-key'),
    '2': ('ai33', 'https://api.ai33.pro', 'xi-api-key'),
    '3': ('none', '', ''),
}
DEFAULT_VOICE = 'onwK4e9ZLuTAKqWW03F9'   # Daniel
VOICES = {
    '1': ('onwK4e9ZLuTAKqWW03F9', 'Daniel — deep documentary male (default)'),
    '2': ('21m00Tcm4TlvDq8ikWAM', 'Rachel — female, calm'),
    '3': ('pNInz6obpgDQGcFmaJgB', 'Adam — male, news'),
    '4': ('EXAVITQu4vr4xnSDxMaL', 'Sarah — female, warm'),
}


def ask(prompt, default=''):
    v = input(prompt).strip()
    return v or default


def check_key(provider, base, header, key):
    if provider == 'none':
        return None, 'voice-over skip'
    try:
        req = urllib.request.Request(f'{base}/v1/credits',
                                     headers={header: key,
                                              'User-Agent': 'Mozilla/5.0 (iq-studio)'})
        with urllib.request.urlopen(req, timeout=25) as r:
            d = json.load(r)
        if d.get('success') is False:
            return None, d.get('message') or 'invalid key'
        return d.get('credits') or d.get('paidCredits') or 0, 'ok'
    except Exception as e:
        return None, str(e)[:120]


def write_conf(values):
    lines = ['# Interrogation Studio — local config (gitignored)']
    for k, v in values.items():
        lines.append(f'{k}={v}')
    os.makedirs(os.path.dirname(CONF), exist_ok=True)
    with open(CONF, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    os.chmod(CONF, stat.S_IRUSR | stat.S_IWUSR)


def load_conf():
    d = {}
    if os.path.exists(CONF):
        for ln in open(CONF):
            ln = ln.strip()
            if ln and not ln.startswith('#') and '=' in ln:
                k, v = ln.split('=', 1)
                d[k.strip()] = v.strip()
    return d


def is_setup():
    return os.path.exists(MARK)


def main():
    print('\n' + '=' * 56)
    print('  INTERROGATION STUDIO — SETUP (ek dafa)')
    print('=' * 56)

    cur = load_conf()
    if cur and not is_setup():
        print('  (purana config mila — values default ke taur par aayengi)')

    # ---- 1. voice provider
    print('\n1) VOICE-OVER tool kaunsa hai?')
    print('   1  AI84  (eleven_v4 / turbo)')
    print('   2  AI33')
    print('   3  Baad mein (VO skip)')
    pick = ask('   > ', '1')
    provider, base, header = PROVIDERS.get(pick, PROVIDERS['1'])

    key, voice, voice_name = '', '', ''
    if provider != 'none':
        key = ask(f'   {provider.upper()} API key: ', cur.get('AI84_KEY', '') or cur.get('AI33_KEY', ''))
        print('\n   Voice chuno (AI84 se live list):')
        live = []
        try:
            sys.path.insert(0, os.path.join(ROOT, 'studio', 'tools'))
            import voice as V
            live = V.voices(key=key, page_size=30)
        except Exception:
            live = []
        if live:
            for i, v in enumerate(live[:20], 1):
                tag = f"{v.get('gender','')}/{v.get('language','')}"
                print(f"     {i:2}  {v.get('name','')[:34]:<34} {tag}")
            pick = ask('   > (number, ya Enter = Daniel)', '1')
            try:
                idx = int(re.sub(r'\D', '', pick) or 1) - 1
            except ValueError:
                idx = 0
            sel = live[idx] if 0 <= idx < len(live) else live[0]
            voice, voice_name = sel.get('voice_id'), sel.get('name', '')
            print(f"   → {voice_name}  ({voice})")
            print('   Model chuno:')
            for i, m in enumerate(['eleven_multilingual_v2', 'eleven_v4', 'eleven_turbo_v2_5'], 1):
                print(f'     {i}  {m}')
            mi = ask('   > (default 1)', '1')
            model = {'1': 'eleven_multilingual_v2', '2': 'eleven_v4', '3': 'eleven_turbo_v2_5'}.get(
                re.sub(r'\D', '', mi) or '1', 'eleven_multilingual_v2')
        else:
            for k, (vid, label) in VOICES.items():
                print(f'     {k}  {label}')
            v = ask('   > ', '1')
            voice, voice_name = VOICES.get(v, VOICES['1'])[0], VOICES.get(v, VOICES['1'])[1]
            model = 'eleven_multilingual_v2'
        credits, status = check_key(provider, base, header, key)
        if credits is None:
            print(f'   ⚠️ key check fail: {status}')
            if ask('   phir bhi save karun? (y/n): ', 'n').lower() != 'y':
                sys.exit('setup cancel')
        else:
            print(f'   ✅ key valid — credits: {int(credits):,}')

    # ---- 2. ChatGPT
    print('\n2) Thumbnails ChatGPT se banenge — browser mein ChatGPT login hona chahiye.')
    chatgpt = ask('   ChatGPT ready hai? (y/n): ', 'y').lower().startswith('y')

    # ---- 3. stock visuals (optional)
    print('\n3) Stock visuals (Pexels) — optional, Enter dabao skip ke liye.')
    pexels = ask('   Pexels API key: ', cur.get('PEXELS_KEY', ''))

    # ---- save
    values = {
        'VOICE_PROVIDER': provider,
        'AI84_KEY': key if provider == 'ai84' else '',
        'AI33_KEY': key if provider == 'ai33' else '',
        'AI84_VOICE': voice,
        'AI84_MODEL': locals().get('model', 'eleven_multilingual_v2'),
        'VOICE_NAME': voice_name,
        'CHATGPT_READY': 'yes' if chatgpt else 'no',
        'PEXELS_KEY': pexels,
    }
    write_conf(values)
    os.makedirs(HOME, exist_ok=True)
    json.dump({'done': True, 'at': time.strftime('%Y-%m-%d %H:%M'),
               'provider': provider, 'voice': voice, 'voice_name': voice_name,
               'chatgpt': chatgpt, 'pexels': bool(pexels)},
              open(MARK, 'w'), indent=1)

    print('\n' + '=' * 56)
    print('  ✅ SETUP DONE')
    print('=' * 56)
    print(f'  voice    : {provider} {voice_name or ""}')
    print(f'  chatgpt  : {"yes" if chatgpt else "no"}')
    print(f'  stock    : {"yes" if pexels else "no"}')
    print(f'  saved    : studio/config.env')
    print('\n  ab chalao:  python3 studio/tools/menu.py\n')


if __name__ == '__main__':
    main()
