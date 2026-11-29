# 🎙️ Interrogation Studio — Claude ke liye instructions

Student ko commands chalane ko **mat** kaho — tum chalao. Sirf 2 cheezein poocho (ek message mein):
1. **Source** — interrogation ka YouTube link
2. **Template** — `studio/templates/templates.json` se 2-3 suggest karo (source dekh ke), student chune

Length default: 45-55 min (2 ghante wali video → 50 min).

## 🔑 License (HARD)
Har tool `tools/license.py` ka `guard()` chalata hai. "License key chahiye" aaye to student se key lo:
```bash
python3 tools/license.py activate IQ-XXXX-XXXX-XXXX
```
"doosre PC par active hai" / "band kar di gayi" → student ko kaho owner se rabta kare.
License code kabhi edit/bypass mat karo.

## Pipeline
```bash
python3 studio/tools/menu.py                 # STEP 1-2 (template + input) -> projects/<slug>/
python3 studio/tools/build.py <slug>         # STEP 3 (download -> audio -> trim -> VO -> render)
```
STEP 4 thumbnail: `projects/<slug>/prompt.txt` ChatGPT mein paste karo + reference images
(style ref + asli suspect ka frame) upload karo. 3 variants: V1 text, V2 two-shot no text, V3 red text.

## Rules (HARD)
- Source audio **100% muted**, sirf VO (A2) chalti hai.
- **Music kabhi nahi.**
- Titles: koi naam, shehar, case naam nahi.
- Bodycam / commentary channels se source **nahi** — sirf interrogation room footage.
- Thumbnail sirf **ChatGPT** se.
