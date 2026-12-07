# 🎙️ Interrogation Studio

Interrogation channel ka poora system — **ek repo mein**:

| Folder | Kya |
|---|---|
| `studio/` | 15 editing + 5 value-add templates, menu, build pipeline, setup |
| `tools/` | library search, scrape, license system |
| `library/` | 40 channels (14 PURE RAW) + video index |
| `niche/` | playbook, competitor report, source channels |
| `thumbnail-gpt/` | ChatGPT thumbnail guide (3 variants) |

## Shuru (3 steps)
```bash
python3 studio/tools/setup.py        # 1. ek dafa: VO key, voice, ChatGPT
python3 studio/tools/menu.py         # 2. template -> value-add -> source -> job
python3 studio/tools/build.py <slug> # 3. download -> trim -> VO -> render -> hook
```

## Flow
```
STEP 1  editing template  (01 Clean Full Frame ... 15 A/B Timeline)
STEP 2  value-add         (16 Trim ... 20 Data Cards)
STEP 3  source            (YouTube link ya latest videos scrape)
STEP 4  hook + facts + length  ->  projects/<slug>/
BUILD   download -> strip audio -> trim -> VO -> render -> 14s hook -> FINAL.mp4
THUMB   prompt.txt -> ChatGPT -> 3 variants
```

## Latest videos
```bash
python3 studio/tools/scrape.py --n 10     # channels.csv se naye uploads
python3 tools/find_case.py suggest --n 8  # library se best picks
```

## License
Abhi **OFF** (`LICENSE_ENABLED = False`) — bina key chalta hai.
On karna ho to `tools/license.py` mein `True` + keys (`OWNER-GUIDE.md`).

## Docs
`studio/docs/` — SETUP · TEMPLATES · SCRIPT-GUIDE · TITLES-SEO


## Production pipeline (batch 4/5/6 wali)

```bash
python3 pipeline/render.py <youtube_id> "<source title>" work/<id>
python3 pipeline/metadata.py <id> "<source title>" work/<id>   # 6 story titles + best pick
```

Sab settings **editable** hain `studio/config.env` mein:

| Setting | Kya |
|---|---|
| `LAYOUT` | `full` (poora frame) ya `box` (blur bg + box) |
| `TRIM_START` / `TRIM_END` | kitna % chhodna hai (default 5% + 15% = 80% use) |
| `BAR_TEXT` | neeche ka bar text |
| `VOICE_ID` / `TTS_MODEL` | AI84 voice + model |

Templates bhi editable: `studio/templates/templates.json`
