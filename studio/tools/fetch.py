#!/usr/bin/env python3
"""Step 1 — source interrogation download + transcript (word timestamps).

  python3 studio/tools/fetch.py <project> <youtube-url | local-video>
  python3 studio/tools/fetch.py <project> <url> --section 600 4200     # sirf ye hissa (seconds)
  python3 studio/tools/fetch.py <project> <url> --model base.en        # 2x tez transcript

Writes studio/projects/<project>/src.mp4, tx.json, transcript.txt, source.json.
Waqt (12-core Mac): 1 ghante ki audio ≈ 25 min (small.en, behtar captions) ya ≈ 10 min (--model base.en).
Original audio RAKHI jati hai.
"""
import argparse, json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, dur, save_json, tool_cmd, need_ffmpeg, has_audio, fmt_t

ap = argparse.ArgumentParser()
ap.add_argument('project'); ap.add_argument('source')
ap.add_argument('--model', default='small.en')
ap.add_argument('--cookies', metavar='BROWSER', help='YouTube "not a bot" aaye to: --cookies chrome (ya safari / edge / firefox)')
ap.add_argument('--section', nargs=2, type=float, metavar=('START', 'END'))
a = ap.parse_args()
need_ffmpeg()
d = proj_dir(a.project)
src = os.path.join(d, 'src.mp4')
info_p = os.path.join(d, 'source.json')

if os.path.exists(info_p):
    old = json.load(open(info_p, encoding='utf-8'))
    if old.get('source') != a.source:
        sys.exit(f'❌ project "{a.project}" pehle se doosri video ka hai ({old.get("source")}). Naya project naam do.')

if not os.path.exists(src):
    info = {'source': a.source}
    if a.source.startswith('http'):
        meta = subprocess.run([*tool_cmd('yt-dlp'), '--no-warnings', '--remote-components', 'ejs:github', '--skip-download', '-J', a.source],
                              capture_output=True, text=True).stdout
        try:
            m = json.loads(meta)
            info.update(title=m.get('title'), channel=m.get('channel'), channel_id=m.get('channel_id'),
                        views=m.get('view_count'), duration=m.get('duration'), upload_date=m.get('upload_date'), id=m.get('id'))
        except Exception:
            pass
        sec = ['--download-sections', f'*{a.section[0]:.0f}-{a.section[1]:.0f}', '--force-keyframes-at-cuts'] if a.section else []
        r = subprocess.run([*tool_cmd('yt-dlp'), '-q', '--no-warnings', '--remote-components', 'ejs:github', '-f',
                            'bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]/b', '--merge-output-format', 'mp4',
                            *sec, *(['--cookies-from-browser', a.cookies] if a.cookies else []), '-o', src, a.source], capture_output=True, text=True)
        if not os.path.exists(src):
            hint = '\n👉 YouTube bot-check: dobara chalao --cookies chrome (browser mein YouTube login ho)' if 'not a bot' in r.stderr else ''
            if 'challenge' in r.stderr or 'Requested format is not available' in r.stderr:
                hint += '\n👉 yt-dlp purana hai: python3 -m pip install -U "yt-dlp[default]" (Mac brew: brew upgrade yt-dlp) — phir dobara'
            sys.exit(f'❌ download fail:\n{r.stderr[-600:]}{hint}')
        if a.section:
            info['section'] = a.section
    else:
        if not os.path.exists(a.source):
            sys.exit(f'❌ file nahi mili: {a.source}')
        shutil.copy(a.source, src)
        info['title'] = os.path.basename(a.source)
    save_json(info, info_p)

if not has_audio(src):
    sys.exit('❌ is video mein audio nahi hai — interrogation ke liye original awaaz zaroori hai. Doosri source lo.')
print('source:', src, fmt_t(dur(src)), flush=True)

txp = os.path.join(d, 'tx.json')
if not os.path.exists(txp):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit('❌ faster-whisper nahi hai: pip3 install -U faster-whisper')
    print(f'transcribing with {a.model} ... (lambi video = thora waqt)', flush=True)
    m = WhisperModel(a.model, device='cpu', compute_type='int8', cpu_threads=os.cpu_count() or 4)
    segs, _ = m.transcribe(src, word_timestamps=True, vad_filter=True)
    out = []
    for s in segs:
        out.append({'s': round(s.start, 2), 'e': round(s.end, 2), 't': s.text.strip(),
                    'w': [[round(w.start, 2), round(w.end, 2), w.word] for w in (s.words or [])]})
        if len(out) % 100 == 0:
            print(f'  {fmt_t(s.end)} transcribed', flush=True)
    save_json(out, txp)
with open(os.path.join(d, 'transcript.txt'), 'w', encoding='utf-8') as f:
    for s in json.load(open(txp, encoding='utf-8')):
        f.write(f"[{fmt_t(s['s'])}] {s['t']}\n")
print('transcript:', os.path.join(d, 'transcript.txt'))
print('NEXT: python3 studio/tools/plan.py', a.project)
