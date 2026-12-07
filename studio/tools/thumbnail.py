#!/usr/bin/env python3
"""Step 5 — thumbnail ke liye: suspect ke best frames + ChatGPT prompt.

  python3 studio/tools/thumbnail.py <project>              # out/thumb/frames_sheet.jpg + frame_01..12.jpg + prompt.txt
  python3 studio/tools/thumbnail.py <project> --at 1234    # is second ka frame bhi

ChatGPT (student ka apna account) mein: prompt.txt paste + 2 images upload:
  1) studio/templates/ref-style.jpg  (layout / vibe)
  2) out/thumb/ ka sabse acha frame (suspect camera ki taraf / emotion wala)
Rules: 16:9, asli suspect ka chehra (frame se), koi naam/shehar nahi, max 4 words text.
"""
import argparse, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, load_json, dur, TEMPLATES
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--at', type=float, action='append', default=[])
a = ap.parse_args()
d = proj_dir(a.project); src = os.path.join(d, 'src.mp4'); E = load_json(os.path.join(d, 'edit.json'))
td = os.path.join(d, 'out', 'thumb'); os.makedirs(td, exist_ok=True)
L = dur(src)
ts = list(a.at)
hk = E.get('hook') or {}
if hk.get('e'):
    ts += [hk['s'] + (hk['e'] - hk['s']) * f for f in (0.25, 0.5, 0.75)]
ts += [c['at'] + 8 for c in E.get('chapters', [])]
ts += [L * f for f in (0.2, 0.4, 0.6, 0.8, 0.9)]
ts = sorted({round(min(max(1, t), L - 1), 1) for t in ts})[:12]
paths = []
for i, t in enumerate(ts):
    p = os.path.join(td, f'frame_{i + 1:02d}.jpg')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t}', '-i', src, '-frames:v', '1', '-q:v', '2', p], capture_output=True)
    if os.path.exists(p):
        paths.append((p, t))
if not paths:
    sys.exit('❌ frames nahi nikle.')
cols = 4; W = 480; Hh = 270; rows = (len(paths) + cols - 1) // cols
sheet = Image.new('RGB', (cols * W, rows * Hh), 'black'); dr = ImageDraw.Draw(sheet)
for i, (p, t) in enumerate(paths):
    im = Image.open(p).convert('RGB').resize((W, Hh)); x, y = i % cols * W, i // cols * Hh
    sheet.paste(im, (x, y)); dr.rectangle([x, y, x + 60, y + 30], fill='black'); dr.text((x + 8, y + 6), f'#{i + 1}', fill='yellow')
sheet.save(os.path.join(td, 'frames_sheet.jpg'), quality=88)

hook = (hk.get('text') or 'HE KNEW IT WAS OVER').upper()
words = hook.split()[:4]
prompt = f"""Create a YouTube thumbnail, 16:9 (1280x720), photo-realistic, high contrast, police interrogation room.
Use the SECOND image as the real suspect: keep his/her exact face, hair, clothes and the real interview-room look
(do not invent a different person). Use the FIRST image only for layout and style.
- Suspect large on one side, strong emotion (shock / fear / smirk) matching the moment, sharp face, slight vignette.
- Dim interview room background, cold blue-grey with a red accent.
- Text, max 4 words, huge bold condensed white letters with one red keyword: "{' '.join(words)}"
- Do NOT write any real names, city names, case names, logos or watermarks.
- No blood, no weapons, no gore (YouTube ad-friendly).
"""
open(os.path.join(td, 'prompt.txt'), 'w', encoding='utf-8').write(prompt)
print(f'✅ {len(paths)} frames + sheet: {td}/frames_sheet.jpg')
print('   prompt:', os.path.join(td, 'prompt.txt'))
print('   style ref:', os.path.join(TEMPLATES, 'ref-style.jpg'))
print('Claude: sheet dekh kar woh frame chuno jismein chehra saaf + emotion ho; student ko frame + prompt + ref do (ChatGPT mein).')
