#!/usr/bin/env python3
"""Step 2 — edit plan from the transcript: length, what to cut, chapters, cold-open hook.

  python3 studio/tools/plan.py <project>                 # writes edit.json (Claude/student phir isay edit kare)
  python3 studio/tools/plan.py <project> --minutes 45    # apni length
  python3 studio/tools/plan.py <project> --show          # current plan print

edit.json (sab editable):
  keep      [[start, end], ...]  source ke hisse jo video mein jayenge (seconds, source time)
  hook      {"s":..,"e":..,"text":"BIG HOOK TEXT"}   video ki shuruaat ka cold open (asli awaaz ke saath)
  chapters  [{"at": src_sec, "title": "THE STORY CHANGES", "vo": "optional narrator line"}]
  intro_vo  optional narrator line hook ke baad (khali = koi VO nahi)
  facts     {"charge": "...", "date": "...", "agency": "..."}   case-file panel ke liye (sirf jo PAKKA ho)
Rule: dead air (3s+ khamoshi) 0.8s tak chhota hota hai; video phir bhi lambi ho to kam-baat wale hisse katte hain.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, load_json, save_json, dur, target_len, fmt_t

HEAT = re.compile(r"\b(kill\w*|dead|murder\w*|shot|stab\w*|blood|lie|lying|liar|lawyer|attorney|truth|swear|god|"
                  r"cry\w*|sorry|confess\w*|did it|fuck\w*|shit|damn|evidence|dna|camera|video|phone|arrest\w*|"
                  r"prison|jail|baby|kid|child|mom|knife|gun|body|polygraph)\b", re.I)
CHAP = [('THE RIGHTS', r'\b(miranda|your rights|right to remain silent|waive)\b'),
        ('THE FIRST STORY', r'\b(tell me what happened|walk me through|start from the beginning)\b'),
        ('THE EVIDENCE', r'\b(dna|surveillance|camera|video shows|phone records|text messages|fingerprint|we found)\b'),
        ('THE STORY CHANGES', r"\b(that's not what you said|you just said|that doesn't make sense|you're lying)\b"),
        ('THE POLYGRAPH', r'\b(polygraph|lie detector)\b'),
        ('HE WANTS A LAWYER', r'\b(want a lawyer|want an attorney|lawyer up|talk to my lawyer)\b'),
        ('THE ADMISSION', r"\b(i did it|i killed|i shot|i stabbed|it was me|i'm sorry|it was an accident)\b")]

ap = argparse.ArgumentParser()
ap.add_argument('project'); ap.add_argument('--minutes', type=float); ap.add_argument('--show', action='store_true')
ap.add_argument('--force', action='store_true', help='purana edit.json overwrite karo')
a = ap.parse_args()
d = proj_dir(a.project)
ep = os.path.join(d, 'edit.json')
src = os.path.join(d, 'src.mp4')
if a.show:
    E = load_json(ep)
    tot = sum(e - s for s, e in E['keep'])
    print(f"keep {len(E['keep'])} parts = {fmt_t(tot)} | hook {fmt_t(E['hook']['s'])}-{fmt_t(E['hook']['e'])} \"{E['hook']['text']}\"")
    for c in E['chapters']:
        print(f"  [{fmt_t(c['at'])}] {c['title']}" + (f"  vo: {c['vo'][:60]}" if c.get('vo') else ''))
    sys.exit()
if os.path.exists(ep) and not a.force:
    sys.exit(f'edit.json pehle se hai (edits bach gaye). Dobara banana ho: --force. Dekhna: --show')

T = load_json(os.path.join(d, 'tx.json'))
total = dur(src)
target = a.minutes * 60 if a.minutes else target_len(total)

# 1) speech islands: merge segments, shrink silences > 3 s to 0.8 s
keep, cur = [], None
for s in T:
    a0, b0 = max(0, s['s'] - 0.4), min(total, s['e'] + 0.4)
    if cur and a0 - cur[1] <= 3.0:
        cur[1] = b0
    else:
        if cur:
            keep.append(cur)
        cur = [a0, b0]
if cur:
    keep.append(cur)
if not keep:
    sys.exit('❌ transcript khali hai — video mein baat-cheet nahi mili.')

# 2) too long -> drop the least-talky 60 s windows (never the last 15 %: admission usually comes late)
def words_in(s, e):
    return sum(1 for x in T for w in x['w'] if s <= w[0] < e)

def length(k):
    return sum(e - s for s, e in k)

if length(keep) > target:
    wins = []
    for s, e in keep:
        t = s
        while t < e:
            wins.append([t, min(e, t + 60)]); t += 60
    protect = total * 0.85
    scored = sorted(((words_in(s, e) / max(1, e - s) + 0.05 * len(HEAT.findall(' '.join(
        x['t'] for x in T if s <= x['s'] < e))), s, e) for s, e in wins if s < protect))
    drop = set()
    cur_len = length(keep)
    for sc, s, e in scored:
        if cur_len <= target:
            break
        drop.add((s, e)); cur_len -= e - s
    keep = [[s, e] for s, e in wins if (s, e) not in drop]
    merged = []
    for s, e in keep:                              # re-merge touching windows
        if merged and abs(merged[-1][1] - s) < 0.01:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    keep = merged

# 3) chapters by phrases (first hit of each, >= 4 min apart, in order)
chapters = []
for title, rx in CHAP:
    for x in T:
        if re.search(rx, x['t'], re.I):
            if all(abs(x['s'] - c['at']) > 240 for c in chapters):
                chapters.append({'at': round(max(0, x['s'] - 2), 1), 'title': title, 'vo': '', 'quote': x['t'][:120]})
            break
chapters.sort(key=lambda c: c['at'])

# 4) hook: hottest 30 s window (heat words + density), not in the first 3 minutes
best = (0, 0)
for i, x in enumerate(T):
    if x['s'] < min(180, total * 0.1):
        continue
    s0 = x['s']; txt = ' '.join(y['t'] for y in T[i:i + 12] if y['s'] < s0 + 30)
    sc = len(HEAT.findall(txt)) * 3 + len(txt.split()) / 30
    if sc > best[0]:
        best = (sc, s0)
hs = round(max(0, best[1] - 1), 1)
hook = {'s': hs, 'e': round(min(total, hs + 30), 1), 'text': 'HE HAS NO IDEA THEY ALREADY KNOW',
        'quote': ' '.join(y['t'] for y in T if hs <= y['s'] < hs + 30)[:300]}

E = {'source_len': round(total, 1), 'target_len': round(target, 1), 'keep': [[round(s, 1), round(e, 1)] for s, e in keep],
     'hook': hook, 'intro_vo': '', 'outro_vo': '', 'chapters': chapters, 'facts': {'charge': '', 'date': '', 'agency': ''},
     'marks': [], 'photos': [], 'map': {}, 'case_cards': [],
     # Narrator amount = competitor median (14 top channels measured 2026-12-08, library/COMMENTARY-DNA.md):
     # ~8% of runtime (~3.5-4 min per 45 min), ~45 s in the first 2 min, then a 15-55 s block every ~5-7 min, one outro block.
     'vo_plan': {'intro_sec': 45, 'chapter_sec': 25, 'outro_sec': 30, 'every_min': 6, 'target_pct': 8,
                 'basis': 'median of 14 top competitor videos — library/COMMENTARY-DNA.md'}}
save_json(E, ep)
print(f'source {fmt_t(total)} -> target {fmt_t(target)} | keep {fmt_t(length(keep))} in {len(keep)} parts')
print(f'hook  [{fmt_t(hook["s"])}] "{hook["quote"][:110]}..."')
for c in chapters:
    print(f'chapter [{fmt_t(c["at"])}] {c["title"]} — "{c["quote"][:70]}"')
print('\n⚠️  Claude: hook + chapters transcript parh ke CONFIRM karo, hook text apna likho (naam/shehar nahi),')
print('   facts sirf wohi jo pakka ho. Phir: python3 studio/tools/voice.py', a.project, '(agar VO lines likhi) ->',
      'python3 studio/tools/build.py', a.project, '--template T01')
