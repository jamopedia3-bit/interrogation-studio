#!/usr/bin/env python3
"""AI84 async TTS client — text -> mp3 (with polling).

    python3 studio/tools/voice.py "Hello world" out.mp3
    python3 studio/tools/voice.py --text-file script.txt out.mp3
    python3 studio/tools/voice.py --voices            # shared voices list
    python3 studio/tools/voice.py --models            # models list

API (ai84.pro):
  POST /v2/text-to-speech/async   {text, voice_id, model_id}   -> 201 {job_id}
  GET  /v2/text-to-speech/async/:job_id                        -> {job: {status, audioUrl}}
  GET  /v1/shared-voices?page_size=..&gender=..                -> {voices:[...]}
  GET  /v1/models?tts_only=true                                -> {data:[...])

Config: studio/config.env  (AI84_KEY=..., AI84_VOICE=...)
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = 'https://api.ai84.pro'
CONF = os.path.join(ROOT, 'studio', 'config.env')
UA = 'Mozilla/5.0 (iq-studio)'
DEFAULT_MODEL = 'eleven_multilingual_v2'
CHUNK = 4500            # characters per request (safe under 10k model limit)


def load_conf():
    d = {}
    if os.path.exists(CONF):
        for ln in open(CONF):
            ln = ln.strip()
            if ln and not ln.startswith('#') and '=' in ln:
                k, v = ln.split('=', 1)
                d[k.strip()] = v.strip()
    return d


def api_key():
    k = os.environ.get('AI84_KEY') or load_conf().get('AI84_KEY', '')
    if not k:
        sys.exit('❌ AI84 key nahi mili — python3 studio/tools/setup.py chalao')
    return k


def call(path, method='GET', body=None, key=None, timeout=40):
    key = key or api_key()
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={'xi-api-key': key, 'User-Agent': UA,
                                          'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return json.load(e)
        except Exception:
            return {'success': False, 'error': f'HTTP {e.code}'}


def credits(key=None):
    return call('/v1/credits', key=key).get('credits')


def models(key=None):
    d = call('/v1/models?tts_only=true', key=key)
    return d.get('data') or []


def voices(key=None, gender=None, page_size=50, search=''):
    q = f'/v1/shared-voices?page_size={page_size}&page=0&sort=trending'
    if gender:
        q += f'&gender={gender}'
    if search:
        q += f'&search={urllib.parse.quote(search)}'
    return call(q, key=key).get('voices') or []


def chunk_text(text, limit=CHUNK):
    """Sentence-aware chunking under `limit` chars."""
    text = ' '.join(text.split())
    if len(text) <= limit:
        return [text]
    parts, cur = [], ''
    for sent in text.replace('\n', ' ').split('. '):
        s = sent if sent.endswith('.') else sent + '.'
        if len(cur) + len(s) > limit:
            if cur:
                parts.append(cur.strip())
            cur = s
        else:
            cur += (' ' if cur else '') + s
    if cur.strip():
        parts.append(cur.strip())
    return parts


def tts_chunk(text, voice, model, key=None, timeout=600):
    r = call('/v2/text-to-speech/async', 'POST',
             {'text': text, 'voice_id': voice, 'model_id': model}, key=key)
    if not r.get('success'):
        raise RuntimeError(r.get('error') or r.get('message') or 'create failed')
    job = r.get('job_id')
    t0 = time.time()
    delay = 2.0
    while time.time() - t0 < timeout:
        time.sleep(delay)
        delay = min(delay * 1.35, 8.0)
        st = call(f'/v2/text-to-speech/async/{job}', key=key)
        j = st.get('job') or {}
        s = j.get('status')
        if s == 'done':
            url = j.get('audioUrl')
            if not url:
                raise RuntimeError('done but no audioUrl')
            return url
        if s == 'failed':
            raise RuntimeError(j.get('errorMessage') or 'TTS job failed')
    raise RuntimeError('TTS timeout')


def download(url, dest):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=180) as r, open(dest, 'wb') as f:
        f.write(r.read())
    return dest


def synthesize(text, dest, voice=None, model=None, key=None):
    """Full text -> dest mp3. Long text = multiple chunks + concat."""
    conf = load_conf()
    voice = voice or conf.get('AI84_VOICE') or 'onwK4e9ZLuTAKqWW03F9'
    model = model or conf.get('AI84_MODEL') or DEFAULT_MODEL
    key = key or api_key()
    chunks = chunk_text(text)
    tmpdir = os.path.dirname(os.path.abspath(dest))
    os.makedirs(tmpdir, exist_ok=True)
    files = []
    for i, ch in enumerate(chunks, 1):
        print(f'  VO chunk {i}/{len(chunks)} ({len(ch)} chars) ...', flush=True)
        url = tts_chunk(ch, voice, model, key=key)
        f = os.path.join(tmpdir, f'.vo_{i}.mp3')
        download(url, f)
        files.append(f)
    if len(files) == 1:
        os.replace(files[0], dest)
        return dest
    lst = os.path.join(tmpdir, '.vo_list.txt')
    with open(lst, 'w') as f:
        for x in files:
            f.write(f"file '{x}'\n")
    subprocess.run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', lst,
                    '-c', 'copy', dest], capture_output=True)
    for x in files + [lst]:
        try:
            os.remove(x)
        except OSError:
            pass
    return dest


def main():
    p = argparse.ArgumentParser()
    p.add_argument('text', nargs='?')
    p.add_argument('dest', nargs='?')
    p.add_argument('--text-file')
    p.add_argument('--voice')
    p.add_argument('--model')
    p.add_argument('--voices', action='store_true')
    p.add_argument('--models', action='store_true')
    p.add_argument('--credits', action='store_true')
    a = p.parse_args()

    if a.credits:
        print('credits:', credits())
        return
    if a.models:
        for m in models():
            print(f"  {m['model_id']:<24} {m.get('name','')}")
        return
    if a.voices:
        import urllib.parse  # noqa: F401
        for v in voices():
            print(f"  {v.get('voice_id','')}  {v.get('name','')[:24]:<24} {v.get('gender','')} {v.get('language','')}")
        return

    text = a.text
    if a.text_file:
        text = '\n'.join(l for l in open(a.text_file) if l.strip() and not l.startswith('#'))
    if not text or not a.dest:
        sys.exit(__doc__)
    out = synthesize(text, a.dest, a.voice, a.model)
    print('✅', out)


if __name__ == '__main__':
    main()
