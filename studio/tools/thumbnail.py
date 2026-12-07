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
ap.add_argument('--text', help='thumbnail text (starred slang) — na do to transcript ki pehli gaali wali line')
ap.add_argument('--style', choices=['rec', 'arrow', 'inset', 'split', 'label', 'circle'], default='rec',
               help='thumbnail look — library/THUMBNAIL-DNA.md dekho')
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

# ---- slang: transcript mein asli gaali wali lines (censored) — studio/docs/THUMBNAIL-DNA.md ----
import re
CENSOR = [(r'motherfuck\w*', lambda w: 'MOTHERF*CK' + w[10:].upper()), (r'fuck\w*', lambda w: 'F*' + w[2:].upper()),
          (r'bullshit\w*', lambda w: 'BULLSH*' + w[7:].upper()), (r'shit\w*', lambda w: 'SH*' + w[3:].upper()),
          (r'bitch\w*', lambda w: 'B*' + w[2:].upper()), (r'bastard\w*', lambda w: 'B*STARD' + w[7:].upper()),
          (r'asshole\w*', lambda w: 'A**HOLE' + w[7:].upper()), (r'goddamn\w*', lambda w: 'GODD*MN' + w[7:].upper()),
          (r'damn\w*', lambda w: 'D*MN' + w[4:].upper()), (r'dick\w*', lambda w: 'D*CK' + w[4:].upper()),
          (r'cocksucker', lambda w: 'C*CKSUCKER'), (r'crap\w*', lambda w: 'CR*P' + w[4:].upper()),
          (r'pissed|piss', lambda w: 'P*SS' + w[4:].upper()), (r'whore', lambda w: 'WH*RE'), (r'slut', lambda w: 'SL*T'),
          (r'prick', lambda w: 'PR*CK'), (r'(?:jack|dumb)ass', lambda w: w[:-3].upper() + '*SS'), (r'scumbag', lambda w: 'SC*MBAG'),
          (r'hell', lambda w: 'H*LL')]
def censor(line):
    hit = False
    for pat, f in CENSOR:
        def rep(m):
            nonlocal hit; hit = True; return f(m.group(0).lower())
        line = re.sub(r'\b' + pat + r'\b', rep, line, flags=re.I)
    return line, hit
slang = []
for ln in open(os.path.join(d, 'transcript.txt'), encoding='utf-8'):
    m = re.match(r'\[([\d:]+)\]\s*(.+)', ln.strip())
    if not m:
        continue
    txt, hit = censor(m.group(2))
    if hit and len(txt.split()) <= 9:
        slang.append((m.group(1), txt.upper().rstrip('.')))
open(os.path.join(td, 'slang_lines.txt'), 'w', encoding='utf-8').write(
    '\n'.join(f'[{t}] {x}' for t, x in slang) or '(transcript mein koi gaali nahi — quote / label use karo)')

text = (a.text or (slang[0][1] if slang else '')).strip()
if not text:
    print('⚠️  transcript mein gaali nahi. Claude: case ke hisaab se 2-5 lafz ki STARRED slang line banao '
          '(THUMBNAIL-DNA.md list se, jaise "SHE\'S F*CKING LYING", "YOU B*STARD", "WHAT THE H*LL?") aur dobara chalao: --text "..."')
    text = 'WHAT THE H*LL?'
STYLES = {   # competitors ke viral thumbnails ke 6 looks (data: library/THUMBNAIL-DNA.md)
    'rec': '- Camera RECORDING frame over the whole image like real interview-room CCTV: small red "REC" dot top-left, battery icon,\n'
           '  thin white corner brackets, small timecode and "CAM 01" in a corner. NO coloured side borders, NO red glow.',
    'arrow': '- One thin hand-drawn red arrow pointing at the suspect. No frame, NO side borders, NO glow.',
    'inset': '- Wide shot of the room, plus a small sharp close-up of the suspect\'s face in a rounded box with a thin white outline\n'
             '  in the bottom-right corner (mugshot-style inset). A thin red arrow from the inset to the suspect in the room.',
    'split': '- Suspect on the right seated and reacting, the detective on the left (side / back view) — both clearly in the same room.\n'
             '  The text is the line said between them. No frame, no borders.',
    'label': '- ONE big label word or two instead of a sentence (like KILLER, PURE EVIL, LIAR, with the swear word if any), next to the suspect,\n'
             '  with a thin red arrow pointing at the suspect. Small text height still ~12-15%.',
    'circle': '- A red hand-drawn circle around the suspect\'s face or the key object on the table (phone, paper, evidence bag), and\n'
              '  the REC camera UI corners (REC dot, battery, timecode). No side borders, no glow.',
}
cue = STYLES[a.style]
prompt = f"""Create a YouTube thumbnail, 16:9 (1280x720), photo-realistic, viral police-interrogation style.
Use the SECOND image as the real suspect: keep his/her exact face, hair and clothes (do not invent a different person).
Use the FIRST image only for colour / vibe.
- The suspect is SEATED in a chair at the table in the real police interview room (grey walls, table, CCTV corner angle),
  WAIST-UP or wide so the room is visible (NOT a face-only close-up). A detective may be seen from behind / at the side.
- Clean and sharp, but NATURAL: real skin texture and pores, real wrinkles, slight CCTV grain and real room lighting.
  NOT plastic, NOT airbrushed, NOT glossy AI skin, no beauty filter, no HDR glow.
- Strong emotion matching the line (shouting with mouth open and leaning forward; smug smirk; shock; crying).
- Text top area, NOT huge: biggest line about 12% of image height, white bold letters with a black outline,
  the swear word in red. Write EXACTLY (keep the * censoring): "{text}"
{cue}
- No real names, city names, case names, logos, watermarks, blood, weapons. Swear words ONLY censored with *.
"""
open(os.path.join(td, 'prompt.txt'), 'w', encoding='utf-8').write(prompt)
print(f'✅ {len(paths)} frames + sheet: {td}/frames_sheet.jpg')
print('   prompt:', os.path.join(td, 'prompt.txt'))
print(f'   slang lines: {len(slang)} -> out/thumb/slang_lines.txt (doosri line chahiye to prompt.txt mein text badlo)')
print(f'   style: {a.style}  (doosre: rec arrow inset split label circle — har video par alag try karo)')
print('   style ref:', os.path.join(TEMPLATES, 'ref-style.jpg'))
print('Claude: sheet dekh kar woh frame chuno jismein chehra saaf + emotion ho; student ko frame + prompt + ref do (ChatGPT mein).')
