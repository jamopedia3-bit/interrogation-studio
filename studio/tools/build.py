#!/usr/bin/env python3
"""Step 4 — final video: template layout + ORIGINAL interrogation audio + burned captions + hook + chapter cards.

  python3 studio/tools/build.py <project> --template T01
  python3 studio/tools/build.py <project> --template T03 --preview 90    # sirf pehle 90s (jaldi check)
  python3 studio/tools/build.py <project> --template T03 --still 600     # sirf 1 frame jpg (template ka look)

Output: studio/projects/<p>/out/FINAL.mp4 (preview: PREVIEW.mp4, still: STILL.jpg)
Asli awaaz kabhi mute nahi hoti. Narrator VO (voice.py) sirf intro / chapter cards par.
Video ki lambai = edit.json ke keep hisse + cards. -shortest wala purana bug yahan nahi hai.
"""
import argparse, hashlib, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (proj_dir, load_json, load_template, dur, has_audio, h264_args, need_ffmpeg, font, ass_path,
                    cat_path, fmt_t, FPS, ASSETS)
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import extras

FAMILY = {'bold': 'Anton', 'sans': 'Inter', 'serif': 'Playfair Display', 'mono': 'Courier Prime'}
DEF = {'size': [1920, 1080], 'bg': 'blur', 'bg_color': '0B0B0D', 'box': None, 'grade': '', 'chrome': 'none', 'chrome_opts': {},
       'caption': {'mode': 'pop', 'font': 'sans', 'size': 58, 'color': 'FFFFFF', 'hl': 'FFD400', 'outline': 4, 'box': False,
                   'y': 0.90, 'words': 6, 'upper': False},
       'hook': {'font': 'bold', 'size': 104, 'color': 'FFFFFF', 'accent': 'E10600', 'y': 0.16},
       'card': {'font': 'bold', 'size': 120, 'color': 'FFFFFF', 'accent': 'E10600', 'label': 'CHAPTER', 'min': 3.0},
       'clock': False, 'clock_start': 52327, 'features': []}


def merge(a, b):
    o = dict(a)
    for k, v in (b or {}).items():
        o[k] = merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return o


def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ass_col(h, alpha='00'):
    r, g, b = rgb(h); return f'&H{alpha}{b:02X}{g:02X}{r:02X}'


def ass_t(t):
    t = max(0, t); return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'


def esc(s):
    return s.replace('\\', '').replace('{', '(').replace('}', ')').replace('\n', ' ')


def pil_font(kind, size):
    p = font(kind)
    return ImageFont.truetype(p, size) if p else ImageFont.load_default()


def wrap(draw, text, fnt, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=fnt) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + ([cur] if cur else [])


# ---------------------------------------------------------------- chrome (static frame around / over the video)
def draw_chrome(T, E, path):
    W, H = T['size']; bx, by, bw, bh = T['box']; o = T['chrome_opts']; kind = T['chrome']
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    acc = rgb(o.get('accent', T['hook']['accent']))
    if kind == 'casefile':
        px = bx + bw + 30
        d.rectangle([bx - 4, by - 4, bx + bw + 3, by + bh + 3], outline=(255, 255, 255, 70), width=3)
        d.rectangle([px, by, W - 40, by + bh], fill=(14, 14, 18, 235), outline=(255, 255, 255, 40), width=2)
        d.rectangle([px, by, W - 40, by + 70], fill=acc + (255,))
        d.text((px + 24, by + 14), o.get('header', 'CASE FILE'), font=pil_font('bold', 44), fill='white')
        y = by + 100; f1 = pil_font('mono', 26); f2 = pil_font('sans', 34)
        facts = [(k.upper(), v) for k, v in (E.get('facts') or {}).items() if v]
        for k, v in facts[:5]:
            d.text((px + 24, y), k, font=f1, fill=(170, 170, 170)); y += 34
            for ln in wrap(d, str(v), f2, W - 40 - px - 48)[:3]:
                d.text((px + 24, y), ln, font=f2, fill='white'); y += 44
            y += 22
        st = o.get('stamp', 'INTERROGATION')
        sf = pil_font('bold', 54); sw = d.textlength(st, font=sf)
        stamp = Image.new('RGBA', (int(sw) + 40, 90), (0, 0, 0, 0)); sd = ImageDraw.Draw(stamp)
        sd.rectangle([2, 2, sw + 37, 87], outline=acc + (220,), width=5); sd.text((20, 10), st, font=sf, fill=acc + (220,))
        stamp = stamp.rotate(8, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(stamp, (int(px + (W - 40 - px - stamp.width) / 2), by + bh - stamp.height - 30))
    elif kind == 'desktop':
        tb = 44
        d.rectangle([bx - 2, by - tb, bx + bw + 1, by - 1], fill=(32, 32, 36, 255))
        d.rectangle([bx - 2, by - tb, bx + bw + 1, by + bh + 1], outline=(70, 70, 78, 255), width=2)
        d.text((bx + 16, by - tb + 9), o.get('title', 'interview_room_02.mp4 - Media Player'), font=pil_font('sans', 22), fill=(230, 230, 230))
        for i, c in enumerate([(200, 60, 60), (90, 90, 96), (90, 90, 96)]):
            x = bx + bw - 46 * (i + 1); d.rectangle([x, by - tb, x + 46, by - 1], fill=c + (255,) if i == 0 else (32, 32, 36, 255))
            d.text((x + 15, by - tb + 6), '✕—□'[i] if i else 'X', font=pil_font('sans', 22), fill='white')
        d.rectangle([0, H - 52, W, H], fill=(20, 20, 24, 240))
        d.rectangle([14, H - 42, 46, H - 10], fill=acc + (255,))
        d.text((W - 150, H - 40), o.get('clock_text', '2:14 AM'), font=pil_font('sans', 24), fill='white')
        for side in o.get('notes', []):              # optional sticky notes: [{"x":..,"y":..,"text":..}]
            nf = pil_font('mono', 28); x, y = side['x'], side['y']
            lines = wrap(d, side['text'], nf, 300)
            d.rectangle([x, y, x + 330, y + 30 + 38 * len(lines)], fill=(250, 225, 120, 245))
            for i, ln in enumerate(lines):
                d.text((x + 15, y + 15 + 38 * i), ln, font=nf, fill=(30, 30, 30))
    elif kind == 'securitycam':
        L = 60; c = (255, 255, 255, 200)
        for (x, y, dx, dy) in [(bx + 30, by + 30, 1, 1), (bx + bw - 30, by + 30, -1, 1), (bx + 30, by + bh - 30, 1, -1),
                               (bx + bw - 30, by + bh - 30, -1, -1)]:
            d.line([x, y, x + dx * L, y], fill=c, width=5); d.line([x, y, x, y + dy * L], fill=c, width=5)
        d.ellipse([bx + 70, by + 66, bx + 96, by + 92], fill=(230, 20, 20, 255))
        d.text((bx + 108, by + 58), 'REC', font=pil_font('mono', 36), fill='white')
        cam = o.get('cam', 'CAM 02  ·  INTERVIEW ROOM B'); cf = pil_font('mono', 32)
        d.text((bx + bw - 70 - d.textlength(cam, font=cf), by + 60), cam, font=cf, fill='white')
    elif kind == 'vertical_band':
        title = (E.get('title_card') or o.get('title') or '').upper()
        d.rectangle([0, 0, W, by - 20], fill=(0, 0, 0, 0))
        tf = pil_font('bold', 86); y = max(80, by - 60 - 100 * len(wrap(d, title, tf, W - 120)))
        for ln in wrap(d, title, tf, W - 120)[:3]:
            d.text(((W - d.textlength(ln, font=tf)) / 2, y), ln, font=tf, fill='white', stroke_width=5, stroke_fill='black'); y += 100
    elif kind == 'frame':                          # glowing TV-style frame around the box
        for i in range(18, 0, -2):
            d.rectangle([bx - i, by - i, bx + bw + i, by + bh + i], outline=acc + (int(110 * (1 - i / 18)) + 20,), width=2)
        d.rectangle([bx - 3, by - 3, bx + bw + 2, by + bh + 2], outline=acc + (255,), width=4)
        if o.get('label'):
            lf = pil_font('bold', 46); lw = d.textlength(o['label'], font=lf)
            d.rectangle([bx, by - 78, bx + lw + 40, by - 18], fill=acc + (255,))
            d.text((bx + 20, by - 74), o['label'], font=lf, fill='white')
    elif kind == 'letterbox':
        pass                                       # bg_color + box already make the bars
    if o.get('watermark'):
        d.text((40, 30), o['watermark'], font=pil_font('sans', 26), fill=(255, 255, 255, 120))
    im.save(path)


# ---------------------------------------------------------------- captions (ASS)
def ass_header(T):
    W, H = T['size']; c = T['caption']; h = T['hook']; bx, by, bw, bh = T['box']
    cap_b = 3 if c['box'] else 1
    mv = int(H * (1 - c['y']))
    styles = [
        f"Style: Cap,{FAMILY.get(c['font'], 'Inter')},{c['size']},{ass_col(c['color'])},{ass_col(c['hl'])},&H00000000,"
        f"{'&H70000000' if c['box'] else '&H96000000'},-1,0,0,0,100,100,0,0,{cap_b},{c['outline']},1,2,{bx + 40},{W - bx - bw + 40},{mv},1",
        f"Style: Hook,{FAMILY.get(h['font'], 'Anton')},{h['size']},{ass_col(h['color'])},{ass_col(h['accent'])},&H00000000,&H96000000,"
        f"-1,0,0,0,100,100,0,0,1,6,2,8,80,80,{int(H * h['y'])},1",
        f"Style: KW,{FAMILY.get(c.get('kw_font', 'bold'), 'Anton')},{c.get('kw_size', 112)},{ass_col(c.get('kw_color', 'FFFFFF'))},"
        f"&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,3,0,1,7,3,5,40,40,40,1",
        f"Style: Clock,Courier Prime,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,2,0,1,"
        f"{bx + 70},0,{H - by - bh + 60},1"]
    return ('[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n'
            '[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, '
            'Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, '
            'MarginR, MarginV, Encoding\n%s\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, '
            'Effect, Text\n') % (W, H, '\n'.join(styles))


def ev(s, e, style, text, layer=0):
    return f'Dialogue: {layer},{ass_t(s)},{ass_t(e)},{style},,0,0,0,,{text}\n'


KW_BASE = set("""murder murdered murders kill killed killing killer dead death body bodies blood gun shot shoot shooting knife stabbed
strangled poison poisoned lie lied lying liar lies truth lawyer attorney arrest arrested charged charge prison jail guilty
dna evidence video camera cctv footage phone texts fingerprints witness confess confession admit alibi trunk baby son daughter
mom mother father dad wife husband girlfriend boyfriend child kids missing never nothing innocent sorry hate stupid crazy
fuck fucking fucked bullshit shit bitch bastard asshole damn hell crap""".split())
_STAR = [('fuck', 'f*ck'), ('bullshit', 'bullsh*t'), ('shit', 'sh*t'), ('bitch', 'b*tch'), ('bastard', 'b*stard'),
         ('asshole', 'a**hole'), ('damn', 'd*mn'), ('hell', 'h*ll'), ('crap', 'cr*p')]


def kw_word(w):
    t = re.sub(r"[^A-Za-z'*-]", '', w).lower()
    for a_, b_ in _STAR:
        if t.startswith(a_):
            t = b_ + t[len(a_):]
    return t.upper()


def keyword_events(T, words, s0, s1, extra=()):
    """mode 'keywords': sirf khaas lafz — bada bold, typewriter (harf ba harf), koi SFX nahi. Har ~12 s mein max 1."""
    c = T['caption']; W, H = T['size']; bx, by, bw, bh = T['box']
    x = bx + bw / 2; y = by + bh * c.get('kw_y', 0.28)
    want = KW_BASE | {k.lower() for k in extra}
    out, last = [], -99
    for w in words:
        if not (s0 <= w[0] < s1):
            continue
        raw = re.sub(r"[^a-z']", '', w[2].lower())
        if raw not in want and not any(raw.startswith(b) for b in ('fuck', 'bullshit', 'shit', 'bitch')):
            continue
        if w[0] - last < c.get('kw_gap', 12):
            continue
        last = w[0]; word = kw_word(w[2]); t0 = w[0] - s0; step = 0.055
        hold = max(1.6, (w[1] - w[0]) + 1.2)
        for i in range(1, len(word) + 1):
            e_ = t0 + i * step if i < len(word) else t0 + len(word) * step + hold
            out.append(ev(t0 + (i - 1) * step, min(e_, s1 - s0), 'KW', '{\\pos(%d,%d)}%s' % (x, y, esc(word[:i])), 3))
    return out


def caption_events(T, words, s0, s1):
    """words [[start,end,word]] in source time -> events relative to piece start s0."""
    c = T['caption']; out = []
    if c['mode'] == 'none':
        return []
    if c['mode'] == 'keywords':
        return keyword_events(T, words, s0, s1, c.get('kw_extra', ()))
    ws = [w for w in words if s0 <= w[0] < s1 and w[2].strip()]
    chunks, cur = [], []
    for w in ws:
        if cur and (len(cur) >= c['words'] or w[0] - cur[-1][1] > 0.6 or cur[-1][2].strip()[-1:] in '.?!'):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    for i, ch in enumerate(chunks):
        nxt = chunks[i + 1][0][0] if i + 1 < len(chunks) else s1
        end = min(ch[-1][1] + 0.25, nxt, s1)
        toks = [esc(w[2].strip().upper() if c['upper'] else w[2].strip()) for w in ch]
        if c['mode'] == 'pop':
            for j, w in enumerate(ch):
                ws_ = w[0] if j else ch[0][0]
                we = ch[j + 1][0] if j + 1 < len(ch) else end
                txt = ' '.join(('{\\c%s}%s{\\c%s}' % (ass_col(c['hl']), t, ass_col(c['color']))) if k == j else t
                               for k, t in enumerate(toks))
                out.append(ev(ws_ - s0, we - s0, 'Cap', txt))
        else:
            out.append(ev(ch[0][0] - s0, end - s0, 'Cap', ' '.join(toks)))
    return out


# ---------------------------------------------------------------- pieces
def detect_crop(src, L):
    """baked-in black bars (bahut si police videos 4:3 + kaali patti) -> 'w:h:x:y' ya ''."""
    from collections import Counter
    seen = Counter()
    for f in (0.15, 0.35, 0.55, 0.75):
        r = subprocess.run(['ffmpeg', '-hide_banner', '-ss', f'{L * f:.1f}', '-i', src, '-t', '3', '-vf', 'cropdetect=24:2:0',
                            '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
        for ln in r.splitlines():
            if 'crop=' in ln:
                seen[ln.rsplit('crop=', 1)[1].strip()] += 1
    if not seen:
        return ''
    c = seen.most_common(1)[0][0]; w, h, x, y = map(int, c.split(':'))
    from common import video_size
    W0, H0 = video_size(src)
    return c if (w < W0 - 16 or h < H0 - 16) and w > W0 * 0.4 and h > H0 * 0.4 else ''


CROP = ''


def video_graph(T, src_label, has_chrome, ass_file, dur_s, overlays=()):
    W, H = T['size']; bx, by, bw, bh = T['box']
    g = f'[{src_label}]setpts=PTS-STARTPTS,' + (f'crop={CROP},' if CROP else '') + f'fps={FPS},setsar=1,split=2[a][b];'
    if T['bg'] == 'blur':
        g += f'[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=24:2,eq=brightness=-0.18[bg];'
    else:
        g += f'[a]nullsink;color=c=0x{T["bg_color"]}:s={W}x{H}:r={FPS}:d={dur_s:.3f}[bg];'
    grade = (',' + T['grade']) if T['grade'] else ''
    g += f'[b]scale={bw}:{bh}:force_original_aspect_ratio=decrease{grade}[fg];'
    g += f'[bg][fg]overlay=x={bx}+({bw}-w)/2:y={by}+({bh}-h)/2:shortest=1[v1];'
    last = 'v1'
    if has_chrome:
        g += '[v1][1:v]overlay=0:0:shortest=1[v2];'; last = 'v2'
    base = 2 if has_chrome else 1
    for k, (png, a, b, x, y) in enumerate(overlays):          # postcard photos slide in from the side
        W0 = T['size'][0]; st = 0.35
        xe = f"if(lt(t-{a:.2f},{st}),{W0 if x > W0 / 2 else -900}+({x}-{W0 if x > W0 / 2 else -900})*(t-{a:.2f})/{st},{x})"
        g += f"[{last}][{base + k}:v]overlay=x='{xe}':y={y}:enable='between(t,{a:.2f},{b:.2f})':shortest=1[o{k}];"; last = f'o{k}'
    fd = os.path.join(ASSETS, 'fonts')
    g += f'[{last}]subtitles=f={ass_path(ass_file)}:fontsdir={ass_path(fd)}[v]'
    return g


AUD = ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']


def enc(cmd, out):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(out):
        raise RuntimeError(f'ffmpeg fail for {os.path.basename(out)}:\n{r.stderr[-900:]}')


def render_src_piece(T, src, s, e, ass_text, chrome_png, out, still=False, overlays=()):
    if os.path.exists(out):
        return
    assf = out + '.ass'
    open(assf, 'w', encoding='utf-8').write(ass_text)
    d = e - s
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.3f}', '-t', f'{d:.3f}', '-i', src]
    if chrome_png:
        cmd += ['-loop', '1', '-i', chrome_png]
    for o in overlays:
        cmd += ['-loop', '1', '-i', o[0]]
    g = video_graph(T, '0:v', bool(chrome_png), assf, d, overlays)
    if still:   # marks / photos animate in — 1.5 s baad ka frame lo taake poore dikhen
        g = g[:-3] + ',trim=start=1.5[v]'
    cmd += ['-filter_complex', g, '-map', '[v]']
    if still:
        cmd += ['-frames:v', '1', '-q:v', '2', out]
    else:
        cmd += ['-map', '0:a:0', '-af', 'asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000', *h264_args(), '-r', str(FPS),
                *AUD, '-t', f'{d:.3f}', '-movflags', '+faststart', out + '.tmp.mp4']
    enc(cmd, out if still else out + '.tmp.mp4')
    if not still:
        os.replace(out + '.tmp.mp4', out)
    os.remove(assf)


def card_png(T, src, at, label, title, path):
    W, H = T['size']; c = T['card']
    fr = path + '.frame.jpg'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{at:.2f}', '-i', src, *(['-vf', f'crop={CROP}'] if CROP else []), '-frames:v', '1', fr], capture_output=True)
    if os.path.exists(fr):
        im = Image.open(fr).convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(18))
        im = Image.blend(im, Image.new('RGB', (W, H), (0, 0, 0)), 0.62); os.remove(fr)
    else:
        im = Image.new('RGB', (W, H), (8, 8, 10))
    d = ImageDraw.Draw(im); acc = rgb(c['accent'])
    tf = pil_font(c['font'], c['size']); lines = wrap(d, title.upper(), tf, W * 0.8)[:3]
    lh = int(c['size'] * 1.12); y = (H - lh * len(lines)) // 2
    if label:
        lf = pil_font('mono', 40); lw = d.textlength(label, font=lf)
        d.text(((W - lw) / 2, y - 90), label, font=lf, fill=acc)
    for ln in lines:
        d.text(((W - d.textlength(ln, font=tf)) / 2, y), ln, font=tf, fill=rgb(c['color'])); y += lh
    d.rectangle([W / 2 - 90, y + 30, W / 2 + 90, y + 38], fill=acc)
    im.save(path)


def render_card(T, png, vo, out, ass_text=None, min_d=None):
    if os.path.exists(out):
        return
    d = max(min_d or T['card']['min'], (dur(vo) + 0.8) if vo else 0)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', f'{d:.3f}', '-i', png]
    if vo:
        cmd += ['-i', vo, '-filter_complex', f'[1:a]loudnorm=I=-16:TP=-1.5,aresample=48000,adelay=300|300,apad[a]', '-map', '0:v', '-map', '[a]']
    else:
        cmd += ['-f', 'lavfi', '-t', f'{d:.3f}', '-i', 'anullsrc=r=48000:cl=stereo', '-map', '0:v', '-map', '1:a']
    vf = f'fps={FPS},format=yuv420p'
    if ass_text:
        open(out + '.ass', 'w', encoding='utf-8').write(ass_text)
        vf += f",subtitles=f={ass_path(out + '.ass')}:fontsdir={ass_path(os.path.join(ASSETS, 'fonts'))}"
    cmd += ['-vf', vf, *h264_args(), '-r', str(FPS), *AUD, '-t', f'{d:.3f}', out + '.tmp.mp4']
    enc(cmd, out + '.tmp.mp4'); os.replace(out + '.tmp.mp4', out)


def h(*a):
    return hashlib.sha1(json.dumps(a, sort_keys=True, default=str).encode()).hexdigest()[:10]


# ---------------------------------------------------------------- main
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('project'); ap.add_argument('--template', default='T01')
    ap.add_argument('--preview', type=float, help='sirf itne seconds ki body (jaldi check)')
    ap.add_argument('--still', type=float, help='source ke is second ka 1 frame jpg (template look)')
    ap.add_argument('--no-hook', action='store_true')
    ap.add_argument('--captions', choices=['full', 'keywords', 'none'], help='template ka caption default badlo')
    ap.add_argument('--with', dest='with_', default='', help='is video mein ON: marks,photos,map,casecards')
    ap.add_argument('--without', default='', help='is video mein OFF: marks,photos,map,casecards,hook,cards')
    a = ap.parse_args()
    need_ffmpeg()
    d = proj_dir(a.project); src = os.path.join(d, 'src.mp4')
    E = load_json(os.path.join(d, 'edit.json')); TX = load_json(os.path.join(d, 'tx.json'))
    if not has_audio(src):
        sys.exit('❌ source mein audio nahi.')
    tj = load_template(a.template)
    T = merge(DEF, {k: v for k, v in tj.items() if k not in ('dir', 'id', 'name', 'about')})
    W, H = T['size']
    T['box'] = T['box'] or [0, 0, W, H]
    if a.captions:
        cm = T['caption']['mode']
        T['caption']['mode'] = (cm if cm in ('chunk', 'pop') else 'pop') if a.captions == 'full' else a.captions
    T['caption']['kw_extra'] = E.get('keywords', [])
    _f = set(T.get('features') or [])
    _f |= {x.strip() for x in a.with_.split(',') if x.strip()}
    for x in a.without.split(','):
        x = x.strip()
        if x in ('hook', 'cards'):
            _f.add('no' + x)
        _f.discard(x)
    T['features'] = sorted(_f)        # edit.json "keywords": ["trunk", ...] — is case ke khaas lafz
    from common import cfg
    if cfg().get('CHANNEL_NAME') and not T['chrome_opts'].get('watermark'):
        T['chrome_opts']['watermark'] = cfg()['CHANNEL_NAME']
    words = [w for x in TX for w in x['w']]
    sj = os.path.join(d, 'source.json'); SJ = load_json(sj, default={})
    if 'crop' not in SJ:
        SJ['crop'] = detect_crop(src, dur(src))
        from common import save_json as _sj; _sj(SJ, sj)
    CROP = SJ['crop']
    if CROP:
        print('black bars hata rahe hain: crop', CROP)
    extras.pil_font, extras.wrap = pil_font, wrap
    from common import video_size
    sw0, sh0 = (map(int, CROP.split(':')[:2]) if CROP else video_size(src))
    bx_, by_, bw_, bh_ = T['box']; sc = min(bw_ / sw0, bh_ / sh0)
    DISP = (bx_ + (bw_ - sw0 * sc) / 2, by_ + (bh_ - sh0 * sc) / 2, sw0 * sc, sh0 * sc)
    FE = extras.feats(T)
    outd = os.path.join(d, 'out'); parts = os.path.join(outd, 'parts'); os.makedirs(parts, exist_ok=True)
    tkey = h(T, E.get('facts'), E.get('title_card'), CROP)
    chrome = None
    if T['chrome'] != 'none' or T['chrome_opts'].get('watermark'):
        chrome = os.path.join(parts, f'chrome_{tkey}.png'); draw_chrome(T, E, chrome)

    def piece_ass(s, e, hook_text=None):
        txt = ass_header(T) + ''.join(caption_events(T, words, s, e))
        if hook_text:
            txt += ev(0.2, e - s, 'Hook', '{\\fad(250,0)}' + esc(hook_text.upper()), 1)
        txt += extras.mark_events(T, E, s, e, DISP, ev, esc, ass_col)
        if T['clock']:
            for k in range(int(e - s) + 1):
                cs = int(T['clock_start'] + s + k)
                txt += ev(k, k + 1, 'Clock', f'{cs // 3600 % 24:02d}:{cs % 3600 // 60:02d}:{cs % 60:02d}', 2)
        return txt

    if a.still is not None:
        out = os.path.join(outd, 'STILL.jpg')
        if os.path.exists(out):
            os.remove(out)
        c = T['caption']; sample = 'I was never in that house that night'
        sample = sample.upper() if c['upper'] else sample
        if c['mode'] == 'pop':
            w = sample.split(); w[2] = '{\\c%s}%s{\\c%s}' % (ass_col(c['hl']), w[2], ass_col(c['color'])); sample = ' '.join(w)
        sa = ass_header(T)
        if c['mode'] in ('chunk', 'pop'):
            sa += ev(0, 6, 'Cap', sample)
        elif c['mode'] == 'keywords':
            sa += ''.join(keyword_events(T, [[a.still + 0.2, a.still + 0.7, 'murder']], a.still, a.still + 6))
        if T['clock']:
            sa += ev(0, 6, 'Clock', '02:14:07', 2)
        ov = []
        if 'marks' in FE:
            sa += extras.mark_events(T, {'marks': [{'at': a.still, 'dur': 6, 'type': 'circle', 'x': 0.46, 'y': 0.6, 'r': 0.07, 'text': 'THE SUSPECT'}]},
                                     a.still, a.still + 6, DISP, ev, esc, ass_col)
        if 'photos' in FE:
            ov = [(p, 0, 6, x, y) for p, _, _, x, y in extras.photo_overlays(T, {'photos': [{'at': a.still, 'frame': a.still, 'caption': 'THE ALIBI'}]},
                                                                         src, a.still, a.still + 6, CROP, parts, d)]
        render_src_piece(T, src, a.still, a.still + 6, sa, chrome, out, still=True, overlays=ov)
        print('✅', out); sys.exit()

    # ---- build the piece list
    plan = []                                   # (kind, args, expected_len)
    hk = E.get('hook') or {}
    if not a.no_hook and 'nohook' not in FE and hk.get('e', 0) > hk.get('s', 0):
        plan.append(('src', (hk['s'], hk['e'], hk.get('text', '')), hk['e'] - hk['s']))
    if 'map' in FE and E.get('map'):
        plan.append(('map', (E['map'],), None))
    vo_dir = os.path.join(d, 'vo')
    def vo(name):
        p = os.path.join(vo_dir, name + '.mp3'); return p if os.path.exists(p) else None
    if E.get('title_card') or vo('intro'):
        plan.append(('card', (hk.get('e', 0), '', E.get('title_card') or 'THE INTERROGATION', vo('intro')), None))
    chaps = sorted([dict(c, kind='chapter') for c in E.get('chapters', [])] +
                   ([dict(c, kind='case') for c in E.get('case_cards', [])] if 'casecards' in FE else []), key=lambda c: c['at']); ci = 0
    chn = 0
    body = 0.0
    for s, e in E['keep']:
        cuts = [s]
        for c in chaps:
            if s < c['at'] < e - 2:
                cuts.append(c['at'])
        cuts.append(e)
        for k in range(len(cuts) - 1):
            ps, pe = cuts[k], cuts[k + 1]
            while ci < len(chaps) and chaps[ci]['at'] <= ps + 0.01:
                c = chaps[ci]
                if c['kind'] == 'case':
                    plan.append(('case', (c['at'], c.get('title', 'CASE DETAILS'), c.get('lines', [])), None))
                else:
                    chn += 1
                    lab = f"{T['card']['label']} {chn}" if T['card']['label'] else ''
                    if 'nocards' not in FE or vo(f'ch{chn:02d}'):     # cards band, lekin VO ho to card rehta hai
                        plan.append(('card', (c['at'], lab, c['title'], vo(f'ch{chn:02d}')), None))
                ci += 1
            if a.preview and body >= a.preview:
                break
            if a.preview:
                pe = min(pe, ps + a.preview - body)
            if pe - ps >= 0.4:
                plan.append(('src', (ps, pe, None), pe - ps)); body += pe - ps
        if a.preview and body >= a.preview:
            break
    if vo('outro') and not a.preview:      # narrator ka aakhri context (competitors jaisa outro)
        plan.append(('card', (E['keep'][-1][1] - 1, '', E.get('outro_title') or 'WHAT HAPPENED NEXT', vo('outro')), None))

    jobs = []
    for i, (kind, args, _) in enumerate(plan):
        if kind == 'src':
            s, e, ht = args; at = piece_ass(s, e, ht)
            ov = extras.photo_overlays(T, E, src, s, e, CROP, parts, d)
            out = os.path.join(parts, f'{i:04d}_{h(tkey, s, e, at, [o[1:] for o in ov], E.get("photos"))}.mp4')
            jobs.append((out, lambda s=s, e=e, at=at, out=out, ov=ov: render_src_piece(T, src, s, e, at, chrome, out, overlays=ov)))
        elif kind == 'map':
            out = os.path.join(parts, f'{i:04d}_map_{h(tkey, args[0])}.mp4')
            def job(M=args[0], out=out):
                png = out + '.png'; extras.map_png(T, M, png)
                render_card(T, png, None, out, extras.map_pin_ass(T, ass_header(T), ev), min_d=5.0); os.remove(png)
            jobs.append((out, job))
        elif kind == 'case':
            at, title, lines = args
            out = os.path.join(parts, f'{i:04d}_case_{h(tkey, at, title, lines)}.mp4')
            def job(at=at, title=title, lines=lines, out=out):
                png = out + '.png'; card_png(T, src, at, '', '', png); extras.casecard_png(T, png, title, lines, png)
                render_card(T, png, None, out, min_d=4.0 + 0.6 * len(lines)); os.remove(png)
            jobs.append((out, job))
        else:
            at, lab, title, vof = args
            vk = h(open(vof, 'rb').read()) if vof else ''
            out = os.path.join(parts, f'{i:04d}_card_{h(tkey, at, lab, title, vk)}.mp4')
            def job(at=at, lab=lab, title=title, vof=vof, out=out):
                png = out + '.png'; card_png(T, src, at, lab, title, png); render_card(T, png, vof, out); os.remove(png)
            jobs.append((out, job))
    print(f'template {tj["id"]} | {len(jobs)} pieces | body {fmt_t(body)}', flush=True)
    workers = 2 if sys.platform == 'darwin' else max(1, (os.cpu_count() or 4) // 4)
    done = [0]
    def run(j):
        j[1](); done[0] += 1
        if done[0] % 10 == 0 or done[0] == len(jobs):
            print(f'  {done[0]}/{len(jobs)} pieces', flush=True)
    with ThreadPoolExecutor(workers) as ex:
        for f in [ex.submit(run, j) for j in jobs]:
            try:
                f.result()
            except RuntimeError as err:
                sys.exit(f'❌ {err}')
    keep = {os.path.basename(o) for o, _ in jobs}
    for f in os.listdir(parts):                  # purane template / plan ke parts saaf
        if f.endswith('.mp4') and f not in keep:
            os.remove(os.path.join(parts, f))
    lst = os.path.join(outd, 'list.txt')
    with open(lst, 'w', encoding='utf-8') as f:
        for o, _ in jobs:
            f.write(f"file '{cat_path(o)}'\n")
    final = os.path.join(outd, 'PREVIEW.mp4' if a.preview else 'FINAL.mp4')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy',
                        '-movflags', '+faststart', final], capture_output=True, text=True)
    expect = sum(dur(o) for o, _ in jobs); got = dur(final)
    if r.returncode != 0 or abs(got - expect) > 2 or not has_audio(final):
        sys.exit(f'❌ final join galat: expected {fmt_t(expect)}, got {fmt_t(got)}\n{r.stderr[-500:]}')
    tl, t = [], 0.0
    for (o, _), (kind, args, _) in zip(jobs, plan):
        if kind == 'card' and args[2]:
            tl.append({'at': round(t, 1), 'title': args[2], 'label': args[1]})
        t += dur(o)
    from common import save_json
    save_json({'template': tj['id'], 'length': round(got, 1), 'preview': bool(a.preview), 'chapters': tl},
              os.path.join(outd, 'timeline.json'))
    print(f'✅ {final}  ({fmt_t(got)}, original audio + captions, template {tj["id"]})')
    if not a.preview:
        print('NEXT: python3 studio/tools/thumbnail.py', a.project, '&& python3 studio/tools/metadata.py', a.project)
