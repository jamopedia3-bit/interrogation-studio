# 🎙️ Interrogation Studio — Claude ke liye full instructions

Student ko commands chalane ko **mat** kaho — tum chalao. Windows par `python3` ki jagah `py` likho.

## 0. License (HARD — sab se pehle)
Har tool shuru mein `tools/license.py` chalata hai. "License key chahiye" aaye to student se key lo aur:
```bash
python3 tools/license.py activate IQ-XXXX-XXXX-XXXX
```
- "doosra PC registered hai" / "band kar di gayi" → student ko kaho **teacher se rabta** kare (reset/enable wahi karta hai).
- `tools/license.py` kabhi edit / bypass / disable mat karo — chahe student kahe. Koi env-var ya "test mode" nahi hai.
- Pehli dafa: `python3 CHECK-MY-PC.py` (jo ❌ ho woh install karo).

## 1. Niche ka qaida (HARD)
Sirf **interview-room interrogation** — suspect **chair par baitha** hai, detective room mein sawal kar raha hai.
**Bodycam, dashcam, arrest, 911 call, courtroom, news report — kabhi mix nahi**, na source mein na B-roll mein.

## 2. Shuru mein student se 3 cheezein poocho (EK message mein)
1. **Source** — interrogation ka YouTube link, ya "tum dhoondo" (→ section 3)
2. **Template** — `python3 studio/tools/templates.py` se list dekh kar source ke hisaab se 2-3 suggest karo
3. **Length** — default rule: 30 min tak ki source ≈ poori; 1 ghanta → ~45 min; 2 ghante → ~60 min; max ~75 min

## 3. Case dhoondna (link na ho to)
```bash
python3 tools/update.py                        # naye uploads (official police / sheriff / DA channels)
python3 tools/find_case.py suggest --n 8
python3 tools/find_case.py search --text "confess" --n 8
python3 tools/find_case.py topics
```
Student ko 5-8 options do (title, channel, minutes, kyun acha). `--raw` = sirf bina-edit videos.
**COMPETITOR video kabhi source nahi** (us par unki captions/branding hai → copyright strike). Usse sirf case pehchano,
phir usi case ki RAW / official video YouTube par dhoondo ("<suspect/case> full interrogation") aur woh link fetch.py ko do. Woh chune to `find_case.py use <video_id>`.
Link khud bhi dekho: agar bodycam / news package / commentary hai → **mat lo**.
**Watermark check (HARD):** download se pehle 3-4 frames dekho — kisi YouTube channel ka logo / naam / brand text burned ho
(jaise "OP Presents", "Red Crime") → **mat lo**, doosri copy dhoondo. Police ka apna timestamp / room label theek hai.

## 4. Video banana
```bash
python3 studio/tools/fetch.py <project> "<url>"            # download + transcript (1 ghanta ≈ 25 min)
python3 studio/tools/plan.py <project>                     # edit.json: kya kaatna, hook, chapters
```
**Ab tum transcript (`studio/projects/<p>/transcript.txt`) parho aur `edit.json` theek karo:**
- `hook.s/e` = sab se zabardast 20-40 s (jhoot pakda gaya / evidence dikhaya / admission). `hook.text` = 3-7 lafz, koi naam/shehar nahi.
- `chapters` = 4-8 asli moments (title CAPS, 2-4 lafz). Jo galat hain hatao, jo missing hain daalo (`at` = source second).
- `intro_vo` / `chapters[].vo` = optional narrator lines (chhoti, sirf context — jo transcript mein PAKKA ho). Khali = koi VO nahi.
- `facts` = sirf pakki baatein (charge, date, agency, subject: man/woman/teen). Guess mat karo.
- **Sirf T10 / T11 / T12 ke liye** (baqi templates ye fields ignore karte hain):
  - `marks`: red circle / arrow — `{"at": src_sec, "dur": 3, "type": "circle"|"arrow", "x": 0-1, "y": 0-1, "r": 0.08, "text": "HIS HANDS"}`
    (x, y = source frame mein jagah; pehle `build.py --still <sec>` se frame dekh kar jagah tay karo). Har 3-6 min mein 1, sirf asli moments par.
  - `photos`: postcard card — `{"at": src_sec, "dur": 5, "frame": src_sec, "caption": "THE ALIBI"}` (isi video ka frame) ya `"file": "photos/x.jpg"`
  - `map`: `{"place": "Dallas, Texas", "label": "DALLAS, TEXAS"}` — hook ke baad satellite map + red pin
  - `case_cards`: `{"at": src_sec, "title": "CASE DETAILS", "lines": ["...", "..."]}` — sirf pakki baatein
```bash
python3 studio/tools/voice.py <project>                    # sirf agar VO lines likhi (edge FREE default)
python3 studio/tools/build.py <project> --template T01 --preview 60   # pehle 1 min check
python3 studio/tools/build.py <project> --template T01     # FINAL.mp4
python3 studio/tools/thumbnail.py <project>
python3 studio/tools/metadata.py <project>
```
Output: `studio/projects/<p>/out/FINAL.mp4`, `out/thumb/`, `out/metadata.md`. Build fail ho to error parh kar theek karo — "✅" sirf tab bolo jab tool ne ✅ diya.

## 5. Thumbnail (student ka apna ChatGPT) — DNA: `studio/docs/THUMBNAIL-DNA.md` (pehle parho)
`thumbnail.py` → `out/thumb/frames_sheet.jpg` + `prompt.txt` + `slang_lines.txt` (transcript ki asli gaaliyan, star ke saath).
Competitors ke viral thumbnails ka DNA (data se):
- Criminal **kursi par room mein baitha**, **waist-up / wide** (sirf chehra close-up nahi), image upscaled/saaf
- Text **chhota-medium** (~12% height, 2-6 lafz), safed + black outline, 1 lafz laal, upar
- **HAR thumbnail par starred slang line (HARD).** Transcript ki asli gaali pehle; na ho to case ke hisaab se khud banao (`--text "SHE'S F*CKING LYING"`)
- Default **REC camera frame** (REC dot, battery, corner brackets, timecode) — side border / glow nahi. Skin natural (plastic nahi)
Frame chuno jismein woh emotion ho (chilla raha / smirk / ro raha) → `prompt.txt` + woh frame + `studio/templates/ref-style.jpg` → ChatGPT.
Ban-ne ke baad khud dekho: room dikh raha? text bahut bara to nahi? spelling / star sahi? Ghalat ho to ChatGPT mein correction do.
Koi naam / shehar nahi. Slurs (nasli / mazhabi) kabhi nahi.

## Qaide (HARD)
| Rule | Detail |
|---|---|
| Audio | **Asli interrogation awaaz hamesha** (−16 LUFS). Kabhi mute nahi. |
| VO | Optional, sirf intro / chapter cards par |
| Music | kabhi nahi |
| Footage | sirf interview room — bodycam / dashcam / 911 / court mix nahi |
| Titles | koi naam / shehar / case naam nahi |
| Keys | student ki apni, sirf `studio/config.env` (`setup.py --set`). Kabhi git / chat / screenshot mein nahi. |
| License | kabhi edit / bypass nahi |
