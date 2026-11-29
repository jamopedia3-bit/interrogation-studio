# 🖼️ Thumbnail (ChatGPT) — 3 variants

Har video ke liye 3 thumbnails, **sirf ChatGPT se**.

## Steps
1. Source video (1080p) se **suspect ka frame** nikalo jisme wo camera ki taraf dekh raha ho.
2. ChatGPT mein 2 images upload karo:
   - `ref-style.jpg` (layout reference)
   - suspect frame (face reference)
3. `prompt.txt` paste karo (menu.py khud banata hai)
4. 3 images aayengi: V1 (text) · V2 (two-shot no text) · V3 (left + red text)

## Rules
- Face **change nahi** hona chahiye (reference se match)
- Line 1 **WHITE**, line 2 **RED #FF0000** — thick black outline
- Brackets + battery + REC har thumbnail mein
- Koi naam / shehar / case naam nahi

## Prompt template
```
IMAGE 1 = style reference (brackets, battery, REC, white+red text)
IMAGE 2 = the real suspect (use this exact face and clothes)

Make 3 thumbnails, 16:9, photorealistic, same man in all three, looking into the camera.

V1 — medium shot, subject on the RIGHT third, arrogant look.
     Text left: "YEARS ON" in WHITE, "THE JOB" in RED #FF0000.
V2 — TWO-SHOT, NO TEXT: detective in foreground left seen from BEHIND,
     suspect right across the table, arms crossed, looking into the lens.
V3 — subject LEFT, text right: "I KNOW" in WHITE, "THE LAW" in RED #FF0000.

Each: 4 white corner brackets, battery icon top-left, red REC dot top-right,
thick black outline on text, no watermarks, no other people.
```
