#!/usr/bin/env python3
"""Templates — list, preview, apni copy, har cheez on/off / edit.

  python3 studio/tools/templates.py                               # list (captions + features ke saath)
  python3 studio/tools/templates.py --show T12                    # poori settings
  python3 studio/tools/templates.py --copy T12 S01 "Mera desk"    # apni copy (original T01-T12 kabhi edit nahi hote)
  python3 studio/tools/templates.py --features S01 +map -photos   # editing elements on/off
  python3 studio/tools/templates.py --set S01 caption.mode=full caption.hl=FF3B30 chrome=letterbox
  python3 studio/tools/templates.py --delete S01
  python3 studio/tools/templates.py --previews <project>          # har template ka preview.jpg + ALL-TEMPLATES.jpg

Ek video ke liye bina template badle: build.py <p> --template T04 --with map,marks --without photos --captions keywords
"""
import json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import TEMPLATES, list_templates, load_template, proj_dir, dur, STUDIO

FEATURES = {'marks': 'laal circle / arrow (edit.json marks)', 'photos': 'postcard photo cards (edit.json photos)',
            'map': 'satellite map + pin hook ke baad (edit.json map)', 'casecards': 'CASE DETAILS cards (edit.json case_cards)',
            'nohook': 'cold-open hook band', 'nocards': 'chapter cards band'}
CHOICES = {'caption.mode': ['chunk', 'pop', 'keywords', 'none'], 'chrome': ['none', 'casefile', 'desktop', 'securitycam', 'frame',
           'letterbox', 'vertical_band'], 'bg': ['blur', 'color'], 'caption.font': ['sans', 'bold', 'serif', 'mono']}
CAPNAME = {'chunk': 'full', 'pop': 'full (pop)', 'keywords': 'keywords', 'none': 'none'}


def path(tid):
    return os.path.join(load_template(tid)['dir'], 'template.json')


def mine(tid):
    t = load_template(tid)
    if not t['id'].upper().startswith('S'):
        sys.exit(f'❌ {t["id"]} original template hai (update mein badal jata hai). Pehle copy banao:\n'
                 f'   python3 studio/tools/templates.py --copy {t["id"][:3]} S01 "Mera look"')
    return os.path.join(t['dir'], 'template.json')


def val(v):
    try:
        return json.loads(v)
    except Exception:
        return v


a = sys.argv[1:]
if a[:1] == ['--previews'] and len(a) > 1:
    from PIL import Image, ImageDraw
    p = a[1]; d = proj_dir(p); at = dur(os.path.join(d, 'src.mp4')) * 0.4
    tiles = []
    for t in list_templates():
        r = subprocess.run([sys.executable, os.path.join(STUDIO, 'tools', 'build.py'), p, '--template', t, '--still', f'{at:.0f}'],
                           capture_output=True, text=True)
        still = os.path.join(d, 'out', 'STILL.jpg')
        if r.returncode or not os.path.exists(still):
            print('❌', t, r.stderr[-300:] or r.stdout[-300:]); continue
        im = Image.open(still).convert('RGB'); im.save(os.path.join(TEMPLATES, t, 'preview.jpg'), quality=85)
        tiles.append((t, im.resize((640, 360) if im.width > im.height else (203, 360)))); print('✅', t)
    cols = 3; rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 640, rows * 400), (15, 15, 18)); dr = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(tiles):
        x, y = i % cols * 640, i // cols * 400
        sheet.paste(im, (x + (640 - im.width) // 2, y + 40)); dr.text((x + 10, y + 10), t, fill='white')
    sheet.save(os.path.join(TEMPLATES, 'ALL-TEMPLATES.jpg'), quality=85)
    print('✅', os.path.join(TEMPLATES, 'ALL-TEMPLATES.jpg')); sys.exit()

if a[:1] == ['--show'] and len(a) > 1:
    print(json.dumps(json.load(open(path(a[1]), encoding='utf-8')), indent=1, ensure_ascii=False))
    print('\nFeatures:', ', '.join(f'{k} = {v}' for k, v in FEATURES.items()))
    sys.exit()

if a[:1] == ['--copy'] and len(a) > 2:
    src = load_template(a[1]); new = a[2].upper()
    if not new.startswith('S') or not new[1:].split('-')[0].isdigit():
        sys.exit('❌ apni copy ka naam S01, S02 … se shuru ho')
    name = a[3] if len(a) > 3 else f'{src["name"]} (meri copy)'
    folder = os.path.join(TEMPLATES, f'{new}-' + ''.join(ch if ch.isalnum() else '-' for ch in name.lower()).strip('-')[:30])
    if any(t.split('-')[0] == new for t in list_templates()):
        sys.exit(f'❌ {new} pehle se hai')
    os.makedirs(folder)
    j = json.load(open(os.path.join(src['dir'], 'template.json'), encoding='utf-8')); j['name'] = name
    j['about'] = f'copy of {src["id"]}'
    json.dump(j, open(os.path.join(folder, 'template.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(f'✅ {os.path.basename(folder)} bana. Ab: --features {new} +map -photos · --set {new} caption.mode=full'); sys.exit()

if a[:1] == ['--features'] and len(a) > 2:
    p = mine(a[1]); j = json.load(open(p, encoding='utf-8')); f = set(j.get('features') or [])
    for x in a[2:]:
        k = x.lstrip('+-').lower()
        if k not in FEATURES:
            sys.exit(f'❌ {k}? features: {", ".join(FEATURES)}')
        (f.discard if x.startswith('-') else f.add)(k)
    j['features'] = sorted(f); json.dump(j, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('✅ features:', ', '.join(j['features']) or '(koi nahi)'); sys.exit()

if a[:1] == ['--set'] and len(a) > 2:
    p = mine(a[1]); j = json.load(open(p, encoding='utf-8'))
    for kv in a[2:]:
        if '=' not in kv:
            sys.exit(f'❌ {kv} — likho key=value (jaise caption.size=64)')
        k, v = kv.split('=', 1); v = val(v)
        if k == 'caption.mode' and v == 'full':
            v = 'pop'
        if k in CHOICES and v not in CHOICES[k]:
            sys.exit(f'❌ {k} = {"|".join(CHOICES[k])}')
        cur = j; parts = k.split('.')
        for q in parts[:-1]:
            cur = cur.setdefault(q, {})
        cur[parts[-1]] = v
    json.dump(j, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('✅ saved. Check: build.py <project> --template', a[1], '--still 600'); sys.exit()

if a[:1] == ['--delete'] and len(a) > 1:
    p = mine(a[1]); shutil.rmtree(os.path.dirname(p)); print('🗑️  deleted', a[1]); sys.exit()

for t in list_templates():
    j = json.load(open(os.path.join(TEMPLATES, t, 'template.json'), encoding='utf-8'))
    cap = CAPNAME.get((j.get('caption') or {}).get('mode', 'pop'), '?')
    print(f'{t:28s} {j.get("name", "")}\n{"":28s} captions: {cap} · features: {", ".join(j.get("features") or []) or "-"} · {j.get("about", "")}')
print(f'\nSab ek nazar mein: {os.path.join(TEMPLATES, "ALL-TEMPLATES.jpg")}')
print('Apni copy / on-off: python3 studio/tools/templates.py --copy T12 S01 "Mera look"  (--help: file ke upar)')
