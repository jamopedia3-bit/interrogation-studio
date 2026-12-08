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

## 0b. Pehli dafa — student ko repo ka tour (HARD, license ke baad sab se pehle)
**Student jis zabaan mein baat kare usi mein** (English → English, Roman Urdu → Roman Urdu, Urdu → Urdu) chhota sa tour do:
| Kahan | Kya hai | Faida |
|---|---|---|
| `library/videos.csv` | 2,300+ interview-room interrogations (har Monday nayi aati hain) | case dhoondne ki zaroorat nahi |
| `library/top_viral.csv` | sab se zyada views wali 150 videos + outlier score | kaun si video kyun viral gayi |
| `library/VIRAL-KEYWORDS.md` | kaunse lafz title mein hon to video average se upar jati hai (kirdaar: killer, mom, wife, cop, teen… · crime · twist: DNA, CCTV…) | viral topic chuno |
| `library/TITLE-DNA.md` | competitors ke 10 winning title formulas + archetypes (Cop, Deputy, Babysitter, Karen…) | titles unhi ke style mein |
| `library/THUMBNAIL-DNA.md` | 48 viral thumbnails ka nichod + starred slang list | thumbnail unhi ke style mein |
| `library/competitors.csv` · `sources.csv` | 482 competitors · 118 verified source channels | kaun kya bana raha hai |
| `library/COMMENTARY-DNA.md` | competitors ka narrator kitna aur kahan (naap) | commentary utni hi |
| `library/TEMPLATE-BREAKDOWN.md` | competitors ke editing styles | editing ideas |
| `studio/templates/ALL-TEMPLATES.jpg` | 12 editing looks (T01-T12) | apna look chuno |
| `studio/projects/<naam>/out/` | FINAL.mp4 + thumb/ + metadata.md | tayyar video |
Phir poochho: "pehli video banayein? link hai ya main viral case dhoondun?" — aur `top_viral.csv` / `VIRAL-KEYWORDS.md` se 5 case ideas do.
Library ki files kabhi kisi ko share / upload / GitHub par mat daalo (license band ho jata hai).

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
- **Narrator / commentary (HARD — andaza nahi, competitors ka naap):** `edit.json` ka `vo_plan` follow karo — `intro_vo` ~45 s (hook ke baad: kaun, kyun room mein), har chapter card par `vo` ~25 s (aage kya hone wala hai ka context), `outro_vo` ~30 s. Kul ~8% video (45 min par ~3.5-4 min). Top competitors yehi karte hain (`library/COMMENTARY-DNA.md`). Bilkul khali VO = reused-content ka khatra.
  Sirf woh likho jo transcript / facts mein PAKKA ho. Student chahe to kam/zyada: `vo_plan` badlo. Doosre AI se likhwana: `studio/tools/script.py`.
- `keywords` = is case ke 3-8 khaas lafz (trunk, surveillance…) — `keywords` caption mode mein yeh bhi bade typewriter mein aate hain
- **Captions:** har template ka default alag (full / keywords / none — `studio/docs/TEMPLATES.md`). Student se poochho chahe to badle: `build.py ... --captions full|keywords|none`
- **Student ka control (HARD):** jo element chahe on/off — is video ke liye `build.py --with/--without/--captions`, hamesha ke liye apna template (`templates.py --copy T12 S01` → `--features` / `--set`). Original T01-T12 kabhi edit nahi. Tafseel: `studio/docs/TEMPLATES.md`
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
python3 studio/tools/metadata.py <project>                 # phir metadata.md ke aakhir wali hidayat: TITLE-DNA se 5 titles
```
Output: `studio/projects/<p>/out/FINAL.mp4`, `out/thumb/`, `out/metadata.md`. Build fail ho to error parh kar theek karo — "✅" sirf tab bolo jab tool ne ✅ diya.

## 5. Thumbnail (student ka apna ChatGPT) — DNA: `library/THUMBNAIL-DNA.md` (pehle parho)
`thumbnail.py` → `out/thumb/frames_sheet.jpg` + `prompt.txt` + `slang_lines.txt` (transcript ki asli gaaliyan, star ke saath).
Competitors ke viral thumbnails ka DNA (data se):
- Criminal **kursi par room mein baitha**, **waist-up / wide** (sirf chehra close-up nahi), image upscaled/saaf
- Text **chhota-medium** (~12% height, 2-6 lafz), safed + black outline, 1 lafz laal, upar
- **HAR thumbnail par starred slang line (HARD).** Transcript ki asli gaali pehle; na ho to case ke hisaab se khud banao (`--text "SHE'S F*CKING LYING"`)
- 6 styles (`--style`): **rec** (REC camera frame, default) · **arrow** · **inset** (chehre ka mugshot box) · **split** (suspect + detective) · **label** (KILLER / LIAR) · **circle** (laal ghera + REC). Har video par style badlo. Side border / glow nahi. Skin natural (plastic nahi)
Frame chuno jismein woh emotion ho (chilla raha / smirk / ro raha) → `prompt.txt` + woh frame + `studio/templates/ref-style.jpg` → ChatGPT.
Ban-ne ke baad khud dekho: room dikh raha? text bahut bara to nahi? spelling / star sahi? Ghalat ho to ChatGPT mein correction do.
Koi naam / shehar nahi. Slurs (nasli / mazhabi) kabhi nahi.

## Qaide (HARD)
| Rule | Detail |
|---|---|
| Audio | **Asli interrogation awaaz hamesha** (−16 LUFS). Kabhi mute nahi. |
| VO | `vo_plan` ke mutabiq (~8%: intro ~45 s + har chapter ~25 s + outro ~30 s) — competitors ka naap, andaza nahi |
| Music | kabhi nahi |
| Footage | sirf interview room — bodycam / dashcam / 911 / court mix nahi |
| Titles | koi naam / shehar / case naam nahi |
| Keys | student ki apni, sirf `studio/config.env` (`setup.py --set`). Kabhi git / chat / screenshot mein nahi. |
| License | kabhi edit / bypass nahi |
