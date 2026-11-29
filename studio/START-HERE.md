# START HERE — 3 steps

## 1. Setup (ek dafa)
```bash
python3 studio/tools/setup.py
```
Poochta hai:
- **Voice-over tool** — AI84 / AI33 / baad mein
- **API key** — check hoti hai (credits dikhata hai)
- **Voice ID** — 4 options ya apni
- **ChatGPT** — thumbnail ke liye ready?
- **Pexels** (optional, stock visuals)

Save: `studio/config.env` + `~/.iq-studio/setup.json`

## 2. Video banao
```bash
python3 studio/tools/menu.py
```
Flow:
```
STEP 1  editing template   (1-15)
STEP 2  value-add          (16-20)
STEP 3  source             (1 = link, 2 = latest videos scrape)
STEP 4  hook + facts + length
```
Phir:
```bash
python3 studio/tools/build.py <slug>
```

## 3. Thumbnail
`projects/<slug>/prompt.txt` → ChatGPT + 2 reference images → 3 variants.

## Latest videos (scrape)
```bash
python3 studio/tools/scrape.py              # 5 per channel, sirf naye
python3 studio/tools/scrape.py --n 10       # 10 per channel
python3 studio/tools/scrape.py --all        # narrated bhi
```
Queue: `library/queue.csv`
