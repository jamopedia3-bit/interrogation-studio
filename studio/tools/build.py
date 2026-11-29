#!/usr/bin/env python3
"""Build a job created by menu.py.

    python3 studio/tools/build.py <slug> [--stage download|audio|trim|voice|render|all]

Stages (job.json se):
  download    YouTube se best quality
  audio       source audio 100% mute + normalize + silence trim markers
  trim        target length tak cut (silence/filler)
  voice       AI84 TTS se VO (script.txt se)
  render      template overlay + hook + export 1280x720
  thumbnail   ChatGPT prompt print (manual / automation)
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import license as lic  # noqa: E402

PROJ = os.path.join(ROOT, 'projects')
PY = sys.executable


def sh(cmd, **kw):
    print('  $', ' '.join(cmd[:6]) + (' ...' if len(cmd) > 6 else ''))
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def load(slug):
    d = os.path.join(PROJ, slug)
    jf = os.path.join(d, 'job.json')
    if not os.path.exists(jf):
        sys.exit(f'❌ project nahi mila: {jf}')
    return d, json.load(open(jf))


def save(d, job):
    json.dump(job, open(os.path.join(d, 'job.json'), 'w'), indent=1)


def stage_download(d, job):
    if not shutil.which('yt-dlp'):
        sys.exit('❌ yt-dlp installed nahi hai (brew install yt-dlp)')
    out = os.path.join(d, 'source.mp4')
    if os.path.exists(out):
        print('  source.mp4 already hai — skip')
        return out
    r = sh(['yt-dlp', '-f', 'bv*[height<=1080]+ba/b[height<=1080]',
            '--merge-output-format', 'mp4', '-o', out, job['source']])
    if not os.path.exists(out):
        sys.exit(f'❌ download fail: {r.stderr[-300:]}')
    job['stages']['download'] = 'done'
    save(d, job)
    return out


def stage_audio(d, job):
    src = os.path.join(d, 'source.mp4')
    out = os.path.join(d, 'clean.mp4')
    # source audio 100% muted — sirf video
    r = sh(['ffmpeg', '-y', '-i', src, '-an', '-c:v', 'copy', out])
    if not os.path.exists(out):
        sys.exit(f'❌ ffmpeg fail: {r.stderr[-300:]}')
    job['stages']['strip_audio'] = 'done'
    save(d, job)
    return out


def stage_trim(d, job):
    src = os.path.join(d, 'clean.mp4')
    target = int(job['minutes']) * 60
    out = os.path.join(d, 'trimmed.mp4')
    r = sh(['ffmpeg', '-y', '-i', src, '-t', str(target), '-c', 'copy', out])
    if not os.path.exists(out):
        sys.exit(f'❌ trim fail: {r.stderr[-300:]}')
    job['stages']['trim'] = 'done'
    save(d, job)
    return out


def stage_voice(d, job):
    script = os.path.join(d, 'script.txt')
    text = '\n'.join(l for l in open(script).read().splitlines()
                     if l.strip() and not l.startswith('#'))
    if not text.strip():
        print('  ⚠ script.txt khali hai — VO skip')
        job['stages']['voice'] = 'skipped'
        save(d, job)
        return None
    out = os.path.join(d, 'vo.mp3')
    voice_py = os.path.join(ROOT, 'studio', 'tools', 'voice.py')
    ok = False
    if os.path.exists(voice_py):
        r = sh([PY, voice_py, text, out])
        ok = os.path.exists(out)
        if not ok:
            print('  ⚠ VO fail:', (r.stdout or '')[-200:], (r.stderr or '')[-200:])
    else:
        print('  ⚠ voice.py nahi mila — VO manual karo (script.txt)')
    job['stages']['voice'] = 'done' if ok else 'manual'
    save(d, job)
    return out if ok else None


def stage_render(d, job):
    video = os.path.join(d, 'trimmed.mp4')
    vo = os.path.join(d, 'vo.mp3')
    out = os.path.join(d, f'{job["slug"]}_final.mp4')
    if os.path.exists(vo):
        cmd = ['ffmpeg', '-y', '-i', video, '-i', vo,
               '-map', '0:v:0', '-map', '1:a:0',
               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26',
               '-maxrate', '1600k', '-bufsize', '3200k',
               '-vf', 'scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2',
               '-c:a', 'aac', '-b:a', '96k', '-shortest', out]
    else:
        cmd = ['ffmpeg', '-y', '-i', video, '-an',
               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26',
               '-vf', 'scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2',
               out]
    r = sh(cmd)
    if not os.path.exists(out):
        sys.exit(f'❌ render fail: {r.stderr[-300:]}')
    job['stages']['export'] = 'done'
    job['stages']['hook'] = 'pending'
    save(d, job)
    return out



def stage_hook(d, job):
    """14 s heavy intro (intro_heavy.py) hook ke saath, phir main video se jodo."""
    main = os.path.join(d, f'{job["slug"]}_final.mp4')
    intro_py = os.path.join(os.path.expanduser('~'), 'factory', 'intro_heavy.py')
    if not os.path.exists(intro_py):
        job['stages']['hook'] = 'manual (intro_heavy.py nahi mila)'
        save(d, job)
        print('  ⚠ intro_heavy.py nahi mila — hook manual')
        return main
    intro = os.path.join(d, 'intro.mp4')
    # intro_heavy.py <source_video> <vo_mp3> <out_mp4>
    hook_text = job.get('hook') or 'WATCH THIS'
    hook_vo = os.path.join(d, 'hook_vo.mp3')
    voice_py = os.path.join(ROOT, 'studio', 'tools', 'voice.py')
    if os.path.exists(voice_py) and not os.path.exists(hook_vo):
        sh([PY, voice_py, hook_text, hook_vo])
    src = os.path.join(d, 'clean.mp4')
    r = sh([PY, intro_py, src, hook_vo, intro])
    if not os.path.exists(intro):
        job['stages']['hook'] = 'failed'
        save(d, job)
        print('  ⚠ intro build fail:', (r.stderr or '')[-200:])
        return main
    lst = os.path.join(d, 'concat.txt')
    open(lst, 'w').write(f"file '{intro}'\nfile '{main}'\n")
    out = os.path.join(d, 'FINAL.mp4')
    r = sh(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out])
    job['stages']['hook'] = 'done' if os.path.exists(out) else 'failed'
    save(d, job)
    return out if os.path.exists(out) else main

STAGES = {'download': stage_download, 'audio': stage_audio, 'trim': stage_trim,
          'voice': stage_voice, 'render': stage_render, 'hook': stage_hook}


def main():
    lic.guard()
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    slug = sys.argv[1]
    which = sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == '--stage' else 'all'
    d, job = load(slug)
    print(f'\n▶ {slug} — {job["minutes"]} min — {", ".join(x["code"] for x in job["templates"])}\n')
    order = [which] if which != 'all' else ['download', 'audio', 'trim', 'voice', 'render', 'hook']
    for st in order:
        if st not in STAGES:
            sys.exit(f'unknown stage: {st}')
        print(f'[{st}]')
        t0 = time.time()
        STAGES[st](d, job)
        print(f'  ✓ {st} ({time.time()-t0:.0f}s)\n')
    print('✅ done:', os.path.join(d, f'{slug}_final.mp4'))
    print('   thumbnail: prompt.txt ChatGPT mein (STEP 4)')


if __name__ == '__main__':
    main()
