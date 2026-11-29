# UPDATES — naye videos library mein laana

Repo khud update nahi hota. Jab chaho:

```bash
python3 tools/update.py --channel "Red Crime" --limit 20
python3 tools/update.py                # sab PURE RAW channels (30 each)
python3 tools/update.py --all          # narrated bhi (sirf research ke liye)
```

Kya hota hai: `library/channels.csv` ke channels se `yt-dlp` metadata leta hai
(title, id, duration) → `library/index.csv` mein add karta hai.

**Footage download nahi hota** — sirf metadata. Video tab download hoti hai jab
`studio/tools/build.py` chalta hai.
