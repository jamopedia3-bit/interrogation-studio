# 🎙️ Interrogation Studio

Interrogation-room YouTube channel ka **poora system ek repo mein**:

1. **Studio** — 15 editing templates + 5 value-add templates, VO (AI84), hook, render, thumbnail (ChatGPT).
2. **Menu** — student ko sirf template chunna hai, link dena hai, baaki system chalata hai.
3. **License** — har banda apni key se chalta hai; **ek key = ek PC**, aage share nahi hoti.
4. **Docs** — templates, setup, workflow.

## Students: kaise use karein
```bash
git clone <your-repo> interrogation-studio
cd interrogation-studio
python3 tools/license.py activate IQ-XXXX-XXXX-XXXX     # owner se key milti hai
python3 studio/tools/menu.py
```

## Workflow (4 steps)
```
STEP 1  template chuno (01-15 editing, 16-20 value add)
STEP 2  value input: YouTube link, hook line, case facts, length
STEP 3  build: download → strip audio → trim → VO (AI84) → visuals → hook → export
STEP 4  thumbnail: ChatGPT (prompt.txt + reference images)
```

## Folders
| | |
|---|---|
| `tools/license.py` | key check (har tool ise chalata hai) |
| `tools/make_key.py` | **owner only** — nayi key banata hai |
| `tools/pub.pem` | public key (keys verify karne ke liye, repo mein rehti hai) |
| `studio/tools/menu.py` | interactive builder |
| `studio/tools/build.py` | pipeline stages |
| `studio/templates/templates.json` | 20 templates |
| `studio/docs/` | templates + setup |
| `projects/` | har video ka job (gitignored) |

## License model (zaroori)
- Owner (`make_key.py` + private key) har bande ke liye **ek key** banata hai.
- Key pehli activation par **us PC se bandh** ho jati hai.
- Doosre PC par wahi key → "ye key doosre PC par active hai" (owner se nayi key).
- Key band karni ho → `tools/revoked.txt` mein `kid` likh do (git push).
- Private key **kabhi repo mein nahi** jati.
