# 🎙️ Interrogation Studio

Police **interview-room interrogation** videos (suspect chair par, detective sawal karta hai) → YouTube-ready long video:
asli awaaz + burned captions + cold-open hook + chapter cards + template look + thumbnail prompt + title/description.

> Sirf interview room. Bodycam / dashcam / 911 / court footage is tool mein **nahi** hoti.

## Setup (ek dafa — Claude khud karta hai)
1. Ye folder Claude Code mein kholo.
2. Claude se kaho: **"setup karo"** → woh `python3 CHECK-MY-PC.py` chala kar jo missing hai install karega:
   - Mac: `brew install ffmpeg` · Windows: `winget install Gyan.FFmpeg`
   - `python3 -m pip install -U yt-dlp faster-whisper edge-tts Pillow`
3. Teacher se **license key** lo (ya key page par apni email daalo) aur Claude ko do:
   `python3 tools/license.py activate IQ-XXXX-XXXX-XXXX` — ek key = ek PC.
4. Library: `python3 tools/license.py library`

Voice-over by default **FREE** (edge). Apni ai33 / ai84 / ElevenLabs key ho to Claude ko do —
woh `studio/config.env` mein save hoti hai (sirf tumhare PC par).

## Video banana
Claude se kaho: **"interrogation video banao"**. Woh poochega: source link (ya khud dhoonde), template, length.
Baqi sab Claude chalata hai: `fetch → plan → (voice) → build → thumbnail → metadata`.

Output: `studio/projects/<naam>/out/FINAL.mp4` + `out/thumb/` + `out/metadata.md`

## Templates
`studio/templates/ALL-TEMPLATES.jpg` — 12 looks (raw white captions, yellow pop, black box, case file, security cam,
desktop window, letterbox, red frame, Shorts 9:16, evidence marks, map + case cards, investigation desk). Apna template banana: `studio/docs/TEMPLATES.md`.

## Thumbnail
Viral DNA license wali library mein aata hai: `library/THUMBNAIL-DNA.md`, `TITLE-DNA.md`, `VIRAL-KEYWORDS.md`, `top_viral.csv`. 6 thumbnail styles (`--style rec|arrow|inset|split|label|circle`).

## Qaide
- Asli interrogation awaaz kabhi mute nahi. Music nahi.
- Titles mein koi naam / shehar / case naam nahi.
- Keys sirf `studio/config.env` — kabhi share / upload / screenshot nahi.
- License code edit / bypass nahi hota. Naya PC → teacher se reset.
