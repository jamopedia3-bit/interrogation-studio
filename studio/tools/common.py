"""Shared helpers for Interrogation Studio: paths, config, ffmpeg, templates, fonts."""
import json, os, platform, shutil, subprocess, sys

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(STUDIO)
TEMPLATES = os.path.join(STUDIO, 'templates')
PROJECTS = os.path.join(STUDIO, 'projects')
ASSETS = os.path.join(STUDIO, 'assets')
FPS = 30

sys.path.insert(0, os.path.join(ROOT, 'tools'))
import license as _lic                           # one key = one PC (teacher deta hai)
_lic.require()


def proj_dir(name):
    if not name or any(c in name for c in '/\\') or name.startswith('.'):
        sys.exit(f'❌ project ka naam sirf letters/numbers/dash ho: {name!r}')
    d = os.path.join(PROJECTS, name)
    os.makedirs(d, exist_ok=True)
    return d


def cfg():
    """studio/config.env (student ki apni keys) + environment override."""
    c = {}
    p = os.path.join(STUDIO, 'config.env')
    if os.path.exists(p):
        for ln in open(p, encoding='utf-8'):
            ln = ln.strip()
            if ln and not ln.startswith('#') and '=' in ln:
                k, v = ln.split('=', 1)
                c[k.strip()] = v.split(' #')[0].strip().strip('"')
    for k in list(c) + ['VOICE_PROVIDER', 'AI33_KEY', 'AI84_KEY', 'ELEVENLABS_KEY']:
        if os.environ.get(k):
            c[k] = os.environ[k]
    return c


def tool_cmd(name, module=None):
    """CLI that may only exist as a python module on Windows: yt-dlp, edge-tts."""
    exe = shutil.which(name)
    return [exe] if exe else [sys.executable, '-m', module or name.replace('-', '_')]


def need_ffmpeg():
    for t in ('ffmpeg', 'ffprobe'):
        if not shutil.which(t):
            sys.exit(f'❌ {t} nahi mila. Mac: brew install ffmpeg | Windows: winget install Gyan.FFmpeg')


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.exit(f'❌ command fail: {" ".join(map(str, cmd[:4]))} ...\n{(r.stderr or "")[-800:]}')
    return r


def dur(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                         capture_output=True, text=True).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


def video_size(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                          '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
    w, h = out.split(',')[:2]
    return int(w), int(h)


def has_audio(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', path],
                         capture_output=True, text=True).stdout.strip()
    return bool(out)


def h264_args(quality='high'):
    """Hardware encoder on macOS, libx264 elsewhere."""
    if platform.system() == 'Darwin':
        return ['-c:v', 'h264_videotoolbox', '-b:v', '8M' if quality == 'high' else '3M', '-pix_fmt', 'yuv420p']
    return ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20' if quality == 'high' else '26', '-pix_fmt', 'yuv420p']


def load_json(path, default=None):
    if not os.path.exists(path):
        if default is not None:
            return default
        sys.exit(f'❌ missing: {path}')
    return json.load(open(path, encoding='utf-8'))


def save_json(obj, path):
    tmp = path + '.tmp'
    json.dump(obj, open(tmp, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    os.replace(tmp, path)


def list_templates():
    return sorted(d for d in os.listdir(TEMPLATES) if os.path.isfile(os.path.join(TEMPLATES, d, 'template.json')))


def load_template(tid):
    """'T3', 'T03' ya poora folder naam 'T03-security-cam'. Student templates: S01-..."""
    def key(x):
        x = x.split('-')[0].upper()
        return x[:1], x[1:].lstrip('0')
    for d in list_templates():
        if d == tid or key(d) == key(tid):
            t = json.load(open(os.path.join(TEMPLATES, d, 'template.json'), encoding='utf-8'))
            t['dir'] = os.path.join(TEMPLATES, d)
            t['id'] = d
            return t
    sys.exit(f'❌ template {tid} nahi mila. Available: {", ".join(list_templates())}')


def font(kind='bold'):
    """Bundled open fonts (studio/assets/fonts) so Mac + Windows look the same."""
    names = {'bold': 'Anton-Regular.ttf', 'sans': 'Inter-Bold.ttf', 'serif': 'PlayfairDisplay-Bold.ttf',
             'mono': 'CourierPrime-Bold.ttf'}
    p = os.path.join(ASSETS, 'fonts', names.get(kind, names['sans']))
    return p if os.path.exists(p) else None


def ass_path(p):
    """path usable inside an ffmpeg filter argument (Windows: C:\\x -> C\\:/x)."""
    p = os.path.abspath(p).replace('\\', '/')
    return "'" + p.replace(':', '\\:').replace("'", "\\'") + "'"


def cat_path(p):
    return os.path.abspath(p).replace('\\', '/').replace("'", "'\\''")


def target_len(src_sec):
    """Default final length (seconds). Owner rule: lambi interrogation ko 8-10 min mat banao.
    <=30 min -> almost all | 1 hr -> ~45 min | 2 hr -> ~60 min | 3 hr+ -> ~75 min."""
    m = src_sec / 60.0
    if m <= 30:
        return src_sec * 0.95
    if m <= 60:
        return (28.5 + (m - 30) * 0.55) * 60
    if m <= 120:
        return (45 + (m - 60) * 0.25) * 60
    return min(75, 60 + (m - 120) * 0.25) * 60


def fmt_t(s):
    s = int(s)
    return f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}' if s >= 3600 else f'{s // 60}:{s % 60:02d}'
