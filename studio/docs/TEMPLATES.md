# Templates

Har template ek folder: `studio/templates/<ID>-<naam>/template.json` (+ `preview.jpg`).
List: `python3 studio/tools/templates.py` · Previews dobara: `python3 studio/tools/templates.py --previews <project>`

| ID | Look | Captions (default) | Kab |
|---|---|---|---|
| T01 | Raw room + white captions | full | sab se safe, har source |
| T02 | Yellow word-pop captions | full (word pop) | tez / dramatic baat-cheet |
| T03 | Black-box captions | full | roshan / safed room |
| T04 | Case-file side panel | keywords | jab charge / date / agency pakke hon |
| T05 | Security-cam REC + clock | none | ceiling / CCTV angle |
| T06 | Desktop media-player window | keywords | "files dekh rahe hain" feel |
| T07 | Cinematic letterbox | keywords | purani / cold-case tapes |
| T08 | Red glowing frame | full (word pop) | strong branding |
| T09 | Shorts 9:16 | full (word pop) | clips (`--preview` ke saath) |
| T10 | Evidence marks: red circle / arrow + photo cards | keywords | jab dikhane wali cheezein hon (haath, phone, evidence) |
| T11 | Map intro + CASE DETAILS cards | keywords | jagah / background wale cases |
| T12 | Investigation desk (sab kuch, red frame) | keywords | top videos, zyada mehnat |

**Captions 3 qisam:** `full` = poori baat neeche · `keywords` = sirf khaas lafz (MURDER, LAWYER, B*TCH…) bada bold typewriter, koi SFX nahi · `none` = koi caption nahi.
Student badalna chahe: `build.py <p> --template T04 --captions full|keywords|none`. Is case ke khaas lafz: edit.json `"keywords": ["trunk", "surveillance"]`.

T10-T12 ke elements `edit.json` se aate hain (`marks`, `photos`, `map`, `case_cards` — studio/CLAUDE.md dekho).
B-roll = sirf stills (map, photos, isi video ke frames). Bodycam / news footage kabhi nahi.

## Sab kuch student ke control mein
**Sirf is video ke liye** (template wahi rahe):
```bash
build.py <p> --template T04 --with map,marks              # extra element ON
build.py <p> --template T12 --without photos,hook          # element OFF (marks, photos, map, casecards, hook, cards)
build.py <p> --template T07 --captions full                # full | keywords | none
```
**Apna template** (original T01-T12 update mein badalte hain, is liye unki copy edit hoti hai):
```bash
templates.py --copy T12 S01 "Mera desk"                    # copy
templates.py --features S01 +map +marks -photos -casecards  # elements on/off (nohook / nocards bhi)
templates.py --set S01 caption.mode=full caption.hl=FF3B30 caption.size=64 chrome=letterbox chrome_opts.label="FULL TAPE"
templates.py --show S01                                    # poori settings
templates.py --delete S01
```
Student bas bole ("T12 jaisa par map nahi, captions poori") — Claude ye commands chalata hai, phir `--still` se dikhata hai.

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
 "caption": {"mode": "chunk | pop | keywords | none", "kw_size": 112, "kw_y": 0.28, "kw_gap": 12, "font": "sans | bold | serif | mono", "size": 58, "color": "FFFFFF",
             "hl": "FFD400", "outline": 4, "box": false, "y": 0.92, "words": 6, "upper": false},
 "hook": {"font": "bold", "size": 104, "color": "FFFFFF", "accent": "E10600", "y": 0.16},
 "card": {"font": "bold", "size": 120, "accent": "E10600", "label": "CHAPTER", "min": 3.0},
 "clock": false}
```
Sirf jo badalna hai woh likho — baqi default. Check: `build.py <project> --template S01 --still 600`.
Qaida: koi bodycam / B-roll slot nahi — sirf interview-room footage.
