#!/usr/bin/env python3
"""OPTIONAL — VO / commentary lines (intro_vo, chapters[].vo, outro_vo) kisi aur AI se likhwao (DeepSeek waghera).

  python3 studio/tools/script.py <project>             # config.env ka SCRIPT_PROVIDER use hota hai
  python3 studio/tools/script.py <project> --dry       # sirf prompt dikhao, API call nahi

SCRIPT_PROVIDER (studio/config.env, `setup.py --set`):
  claude      (default) — koi API nahi; Claude Code khud edit.json mein lines likhta hai (studio/CLAUDE.md)
  openrouter  — SCRIPT_API_KEY = apni OpenRouter key   · SCRIPT_MODEL default deepseek/deepseek-chat-v3.1
  deepseek    — SCRIPT_API_KEY = apni DeepSeek key     · SCRIPT_MODEL default deepseek-chat
  custom      — koi bhi OpenAI-compatible: SCRIPT_BASE_URL (…/v1) + SCRIPT_API_KEY + SCRIPT_MODEL
Input = sirf transcript + edit.json ki pakki facts. Jo transcript mein nahi woh likhna mana.
Kitni lines / kitne second: edit.json `vo_plan` (plan.py competitors ke naap se bharta hai).
"""
import argparse, json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, cfg, load_json, save_json, fmt_t

BASES = {'openrouter': ('https://openrouter.ai/api/v1', 'deepseek/deepseek-chat-v3.1'),
         'deepseek': ('https://api.deepseek.com/v1', 'deepseek-chat')}

ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--dry', action='store_true')
a = ap.parse_args()
C = cfg(); prov = (C.get('SCRIPT_PROVIDER') or 'claude').lower()
d = proj_dir(a.project); E = load_json(os.path.join(d, 'edit.json'))
tx = open(os.path.join(d, 'transcript.txt'), encoding='utf-8').read()
VP = E.get('vo_plan') or {}
words_per_sec = 2.6

chap = E.get('chapters', [])
want = {'intro_vo': int(VP.get('intro_sec', 45) * words_per_sec),
        'chapter_vo': int(VP.get('chapter_sec', 25) * words_per_sec),
        'outro_vo': int(VP.get('outro_sec', 30) * words_per_sec)}
ctx = '\n'.join(f'- chapter {i + 1} at {fmt_t(c["at"])}: {c["title"]}' for i, c in enumerate(chap))
prompt = f"""You write the narrator lines for a YouTube police-interrogation video (original interview-room footage, the narrator
only adds short context between parts — like the top channels in this niche). Facts you may use = ONLY what is in the
transcript and the facts below. Never invent names, dates, places, motives, verdicts or evidence. No real names of private people.
Tone: calm, tense, true-crime documentary; short sentences; present tense; no questions to the viewer except one hook.

FACTS: {json.dumps(E.get('facts', {}))}
CHAPTERS:
{ctx}

Write JSON only:
{{"intro_vo": "about {want['intro_vo']} words: who is in the room and why, end with a hook",
 "chapters": [{{"n": 1, "vo": "about {want['chapter_vo']} words: context for what happens next in this chapter"}}, ...one per chapter...],
 "outro_vo": "about {want['outro_vo']} words: what the tape shows at the end (no verdict unless the transcript says it)"}}

TRANSCRIPT (timestamps = source seconds):
{tx[:60000]}"""

if prov == 'claude' or a.dry:
    if a.dry:
        print(prompt[:3000] + '\n…'); sys.exit(0)
    sys.exit('ℹ️  SCRIPT_PROVIDER=claude (default): Claude Code khud edit.json mein intro_vo / chapters[].vo / outro_vo likhe '
             f'(lambai: edit.json vo_plan). Doosra AI chahiye to: setup.py --set SCRIPT_PROVIDER=openrouter SCRIPT_API_KEY=...')

key = C.get('SCRIPT_API_KEY') or sys.exit('❌ SCRIPT_API_KEY nahi — setup.py --set SCRIPT_API_KEY=<apni key>')
base, model = BASES.get(prov, (C.get('SCRIPT_BASE_URL', '').rstrip('/'), ''))
if not base:
    sys.exit('❌ custom provider ke liye SCRIPT_BASE_URL chahiye (…/v1)')
model = C.get('SCRIPT_MODEL') or model or sys.exit('❌ SCRIPT_MODEL batao')
body = {'model': model, 'messages': [{'role': 'user', 'content': prompt}], 'max_tokens': 4000, 'temperature': 0.5}
txt = ''
for i in range(3):
    try:
        r = urllib.request.Request(base + '/chat/completions', data=json.dumps(body).encode(),
                                   headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
        txt = json.load(urllib.request.urlopen(r, timeout=300))['choices'][0]['message'].get('content') or ''
        if txt:
            break
    except Exception as e:
        err = e
if not txt:
    sys.exit(f'❌ {prov} se jawab nahi aaya: {err if "err" in dir() else "khali"}')
m = re.findall(r'\{.*\}', txt, re.S)
try:
    J = json.loads(m[-1])
except Exception:
    sys.exit('❌ jawab JSON nahi tha — dobara chalao ya Claude se likhwao.')
E['intro_vo'] = J.get('intro_vo', E.get('intro_vo', ''))
E['outro_vo'] = J.get('outro_vo', E.get('outro_vo', ''))
for c in J.get('chapters', []):
    n = int(c.get('n', 0)) - 1
    if 0 <= n < len(chap):
        chap[n]['vo'] = c.get('vo', '')
save_json(E, os.path.join(d, 'edit.json'))
print(f'✅ {prov}/{model}: intro + {sum(1 for c in chap if c.get("vo"))} chapter lines + outro -> edit.json')
print('Claude: lines parho — koi baat transcript mein nahi to hatao. Phir: python3 studio/tools/voice.py', a.project)
