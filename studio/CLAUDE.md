# 🎙️ Interrogation Studio — Claude ke liye full instructions

Student ko commands chalane ko **mat** kaho — tum chalao.

## 0. License (HARD — sab se pehle)
Har tool `tools/license.py` ka `guard()` chalata hai.
- Key chahiye → student se lo: `python3 tools/license.py activate IQ.xxxx.yyyy`
- "doosre PC par active hai" / "band kar di gayi" → student ko kaho owner se rabta kare
- License code kabhi edit / bypass / disable mat karo

## 1. Shuru mein student se 2 cheezein poocho (ek message)
1. **Source** — interrogation ka YouTube link (ya "tum dhoondo" bole to library se)
2. **Template** — `studio/templates/templates.json` se 2-3 suggest karo

Default length: **50 min** (2 ghante wali video se). Student number bole to wahi.

### Template guide
| Source | Suggest |
|---|---|
| 1 camera, room clean | T01 + T04 + T09 |
| 2 cameras (suspect + detective) | T03 + T04 + T12 |
| Ceiling cam / jail | T05 + T11 + T06 |
| Purani tape / cold case | T11 + T08 + T06 |
| High drama reveal | T10 + T03 + T09 |
| Shorts | T07 + T04 |

## 2. Case dhoondna (link na ho to)
```bash
python3 tools/find_case.py topics
python3 tools/find_case.py search --channel "Red Crime" --n 8
python3 tools/find_case.py search --text "confession" --n 8
python3 tools/find_case.py suggest --n 8
```
Student ko **5-8 options** do (title, channel, duration, kyun accha). Phir 1 recommend karo.

## 3. Video banana
```bash
python3 studio/tools/menu.py                 # STEP 1-2 -> projects/<slug>/
# script.txt mein VO narration likho (hook + paragraphs)
python3 studio/tools/build.py <slug>          # STEP 3: download -> audio -> trim -> VO -> render -> hook
```
Output: `projects/<slug>/FINAL.mp4`

## 4. Thumbnail (STEP 4 — sirf ChatGPT)
`projects/<slug>/prompt.txt` ChatGPT mein paste karo + 2 reference images:
1. `studio/templates/ref-style.jpg` (layout)
2. source video ka suspect frame (camera ki taraf dekhta hua)

3 variants: V1 text (white+red) · V2 two-shot no text · V3 left + red text.

## Qaide (HARD)
| Rule | Detail |
|---|---|
| Source audio | **100% muted** |
| Music | **kabhi nahi** |
| VO | A2, -16 LUFS |
| Titles | koi naam/shehar/case naam nahi |
| Source channels | sirf PURE RAW (bodycam/commentary nahi) |
| Thumbnail | sirf ChatGPT |
