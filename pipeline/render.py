"""Interrogation Studio — production pipeline (editable settings).

Ye wohhi pipeline hai jo batch 4/5/6 mein use hui. Sab kuch config se editable hai.

Editable knobs (studio/config.env):
  LAYOUT        = full | box            (full = poora frame, box = blurred bg + box)
  TRIM_START    = 0.05                  (shuru se kitna % chhodo)
  TRIM_END      = 0.15                  (aakhir se kitna % chhodo) -> 80% use
  BAR_TEXT      = FULL INTERROGATION  •  NO COMMENTARY
  VOICE_ID      = onwK4e9ZLuTAKqWW03F9
  TTS_MODEL     = eleven_multilingual_v2

Usage:
  python3 pipeline/render.py <youtube_id> "<source title>" <outdir>
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "studio", "tools"))

W, H = 1280, 720
BOX_W, BOX_H = 1072, 602


# ------------------------------------------------------------------ settings
def load_conf():
    d = {}
    p = os.path.join(ROOT, "studio", "config.env")
    if os.path.exists(p):
        for ln in open(p):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                d[k.strip()] = v.strip()
    return d


def conf(key, default):
    return load_conf().get(key, default)


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def dur_of(p):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p])
    try:
        return float(r.stdout.strip())
    except Exception:
        return 0.0


# ------------------------------------------------------------------ overlay
def make_bar(text, path, full=True):
    from PIL import Image, ImageDraw, ImageFont
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if full:
        bar_h = 96
        d.rectangle([0, H - bar_h, W, H], fill=(4, 4, 6, 235))
        try:
            f = ImageFont.truetype("/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf", 32)
        except Exception:
            f = ImageFont.load_default()
        tw = d.textlength(text, font=f)
        d.text(((W - tw) / 2, H - bar_h + 34), text, font=f, fill=(255, 255, 255, 240))
    else:
        x = (W - BOX_W) // 2
        y = (H - BOX_H) // 2
        bar_h = 108
        d.rectangle([x, y + BOX_H - bar_h, x + BOX_W, y + BOX_H], fill=(4, 4, 6, 242))
        try:
            f = ImageFont.truetype("/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf", 30)
        except Exception:
            f = ImageFont.load_default()
        tw = d.textlength(text, font=f)
        d.text((x + (BOX_W - tw) / 2, y + BOX_H - bar_h + 38), text, font=f, fill=(255, 255, 255, 240))
    ov.save(path)
    return path


# ------------------------------------------------------------------ render
def render(src, out, dur, start=0.0, layout="full", bar_text=None):
    overlay = os.path.join(ROOT, "pipeline", f"overlay_{layout}.png")
    bar_text = bar_text or conf("BAR_TEXT", "FULL INTERROGATION  •  NO COMMENTARY")
    make_bar(bar_text, overlay, full=(layout == "full"))

    if os.path.exists(out):
        os.remove(out)

    if layout == "full":
        vf = (f"[0:v]crop=iw*0.92:ih*0.80:iw*0.04:ih*0.09,"
              f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
              f"eq=contrast=1.06:saturation=1.05[base];[base][1:v]overlay=0:0[outv]")
    else:
        bg = out + ".bg.png"
        sh(["ffmpeg", "-v", "error", "-y", "-ss", "5", "-i", src, "-frames:v", "1",
            "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                   f"boxblur=40:3,eq=brightness=-0.34:saturation=0.5", bg], timeout=120)
        vf = (f"[0:v]crop=iw*0.92:ih*0.74:iw*0.04:ih*0.12,"
              f"scale={BOX_W}:{BOX_H}:force_original_aspect_ratio=increase,crop={BOX_W}:{BOX_H},"
              f"eq=contrast=1.06:saturation=1.05[fg];"
              f"[2:v][fg]overlay=(W-w)/2:(H-h)/2,"
              f"drawbox=x=(iw-{BOX_W})/2-4:y=(ih-{BOX_H})/2-4:w={BOX_W}+8:h={BOX_H}+8:"
              f"color=white@0.85:t=3[base];[base][1:v]overlay=0:0[outv]")

    cmd = ["ffmpeg", "-y", "-ss", str(max(0.0, start)), "-i", src]
    if layout == "box":
        cmd += ["-loop", "1", "-i", out + ".bg.png"]
    cmd += ["-i", overlay, "-t", str(min(dur, 5400)),
            "-filter_complex", vf, "-map", "[outv]", "-an",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "27",
            "-maxrate", "1500k", "-bufsize", "3000k", "-r", "30", out]
    r = sh(cmd, timeout=14400)
    for f in (out + ".bg.png",):
        try:
            os.remove(f)
        except OSError:
            pass
    if r.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) < 10000:
        raise RuntimeError("render failed: " + str(r.stderr)[-400:])
    return out


def main():
    vid, title, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    layout = conf("LAYOUT", "full")
    trim_start = float(conf("TRIM_START", "0.05"))
    trim_end = float(conf("TRIM_END", "0.15"))

    src = os.path.join(outdir, "src.mp4")
    if not (os.path.exists(src) and os.path.getsize(src) > 100000):
        sh(["yt-dlp", "-f", "b[height<=720]/bv*[height<=720]+ba/b",
            "--merge-output-format", "mp4", "--no-warnings", "-q", "-o", src,
            f"https://youtu.be/{vid}"], timeout=9000)
        import glob
        cands = [f for f in glob.glob(src + "*") if os.path.getsize(f) > 100000]
        if not cands:
            raise SystemExit("download failed")
        if cands[0] != src:
            os.replace(cands[0], src)

    total = dur_of(src)
    start = total * trim_start
    use = total * (1 - trim_start - trim_end)
    body = os.path.join(outdir, "body.mp4")
    render(src, body, use, start=start, layout=layout)

    print(json.dumps({"ok": True, "used_pct": int((1 - trim_start - trim_end) * 100),
                      "body": body, "duration": dur_of(body)}))


if __name__ == "__main__":
    main()
