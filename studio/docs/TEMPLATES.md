# Templates

Har template ek folder: `studio/templates/<ID>-<naam>/template.json` (+ `preview.jpg`).
List: `python3 studio/tools/templates.py` · Previews dobara: `python3 studio/tools/templates.py --previews <project>`

| ID | Look | Kab |
|---|---|---|
| T01 | Raw room + white captions | sab se safe, har source |
| T02 | Yellow word-pop captions | tez / dramatic baat-cheet |
| T03 | Black-box captions | roshan / safed room |
| T04 | Case-file side panel | jab charge / date / agency pakke hon |
| T05 | Security-cam REC + clock | ceiling / CCTV angle |
| T06 | Desktop media-player window | "files dekh rahe hain" feel |
| T07 | Cinematic letterbox | purani / cold-case tapes |
| T08 | Red glowing frame | strong branding |
| T09 | Shorts 9:16 | clips (`--preview` ke saath) |
| T10 | Evidence marks: red circle / arrow + photo cards | jab dikhane wali cheezein hon (haath, phone, evidence) |
| T11 | Map intro + CASE DETAILS cards | jagah / background wale cases |
| T12 | Investigation desk (sab kuch, red frame) | top videos, zyada mehnat |

T10-T12 ke elements `edit.json` se aate hain (`marks`, `photos`, `map`, `case_cards` — studio/CLAUDE.md dekho).
B-roll = sirf stills (map, photos, isi video ke frames). Bodycam / news footage kabhi nahi.

## Apna template (S01, S02 …)
T01 copy karo → `studio/templates/S01-mera/template.json` edit:
```json
{"name": "Mera look", "about": "kab use karna",
 "size": [1920, 1080],
 "bg": "blur",                       "bg_color": "0B0B0D",
 "box": [x, y, w, h],                "grade": "eq=saturation=0.9",
 "chrome": "none | casefile | desktop | securitycam | letterbox | frame | vertical_band",
 "features": ["marks", "photos", "map", "casecards"],   // optional (T10-T12)
 "chrome_opts": {"accent": "E10600", "label": "...", "title": "...", "cam": "...", "watermark": "..."},
 "caption": {"mode": "chunk | pop", "font": "sans | bold | serif | mono", "size": 58, "color": "FFFFFF",
             "hl": "FFD400", "outline": 4, "box": false, "y": 0.92, "words": 6, "upper": false},
 "hook": {"font": "bold", "size": 104, "color": "FFFFFF", "accent": "E10600", "y": 0.16},
 "card": {"font": "bold", "size": 120, "accent": "E10600", "label": "CHAPTER", "min": 3.0},
 "clock": false}
```
Sirf jo badalna hai woh likho — baqi default. Check: `build.py <project> --template S01 --still 600`.
Qaida: koi bodycam / B-roll slot nahi — sirf interview-room footage.
