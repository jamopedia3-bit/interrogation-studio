#!/usr/bin/env python3
"""Step 6 — YouTube title options + description (with real chapter timestamps) + tags -> out/metadata.md

  python3 studio/tools/metadata.py <project>

Facts edit.json ke "facts" se aate hain (charge / date / agency / subject). Jo khali hai woh likha hi nahi jata —
koi crime ya role guess NAHI hota. Titles mein koi naam / shehar / case naam nahi (channel rule).
Claude: ye draft hai — transcript parh kar 1-2 titles apne behtar likho, phir student ko do.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, load_json, fmt_t, cfg

d = proj_dir(sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__))
E = load_json(os.path.join(d, 'edit.json'))
TL = load_json(os.path.join(d, 'out', 'timeline.json'), default={})
if not TL:
    sys.exit('❌ pehle build.py chalao (out/timeline.json chahiye).')
if TL.get('preview'):
    print('⚠️  ye PREVIEW build ka timeline hai — final build ke baad dobara chalao.')
F = E.get('facts') or {}
charge = (F.get('charge') or '').strip()
subj = (F.get('subject') or 'suspect').strip().lower()
S = {'man': 'He', 'woman': 'She', 'boy': 'He', 'girl': 'She', 'teen': 'The Teen'}.get(subj, 'The Suspect')
OBJ = {'He': 'Him', 'She': 'Her'}.get(S, 'Them')
def tc(t):   # Title Case jo "Doesn't" ko "Doesn'T" na banaye
    return ' '.join(w[:1].upper() + w[1:].lower() if w[:1].isalpha() else w[:2].upper() + w[2:].lower() if w[:1] in '"\'' else w for w in t.split())


noun = subj.title() if subj in ('man', 'woman', 'teen', 'boy', 'girl') else 'Suspect'
hook = (E.get('hook') or {}).get('text', '').strip()

titles = [
    f'{S} Had No Idea The Detectives Already Knew Everything',
    f'Detective Lets {OBJ} Talk Until The Story Falls Apart',
    f'{noun} Realizes Mid-Interrogation That It\'s Over',
    f'"I Didn\'t Do It" — Then The Detective Shows The Evidence',
    f'Full Interrogation: {S} Changes The Story Three Times',
]
if charge:
    titles.insert(0, f'{charge.title()} Suspect Thinks {S if S != "The Suspect" else "He"}\'s Smarter Than The Detectives')
if hook:
    titles.insert(0, tc(hook))
titles = [re.sub(r'\s+', ' ', t)[:100] for t in titles]

chaps = TL.get('chapters', [])
lines, seen = ['0:00 Intro'], set()
for c in chaps:
    if c['at'] >= 10 and c['title'] not in seen:   # intro title card == chapter title -> ek hi dafa
        seen.add(c['title']); lines.append(f'{fmt_t(c["at"])} {tc(c["title"])}')
if len(lines) < 3:
    lines = []                                  # YouTube needs 3+ chapters, first at 0:00, each >= 10 s
desc = []
desc.append('Full interview-room interrogation with the original audio and burned-in subtitles. No music, no re-enactment.')
if charge:
    desc.append(f'Case type: {charge}.')
if F.get('agency'):
    desc.append(f'Agency: {F["agency"]}.')
if F.get('date'):
    desc.append(f'Date of interview: {F["date"]}.')
desc.append('Everyone is presumed innocent until proven guilty in a court of law. Shown for education and public interest.')
if lines:
    desc += ['', 'Chapters:'] + lines
desc += ['', '#interrogation #truecrime #police #detective']
tags = ['interrogation', 'police interrogation', 'full interrogation', 'interview room', 'detective', 'true crime',
        'suspect interview', 'confession'] + ([charge.lower()] if charge else [])

out = os.path.join(d, 'out', 'metadata.md')
with open(out, 'w', encoding='utf-8') as f:
    f.write('# Title options (koi naam / shehar nahi)\n' + '\n'.join(f'{i + 1}. {t}' for i, t in enumerate(titles)))
    f.write('\n\n# Description\n' + '\n'.join(desc))
    f.write('\n\n# Tags\n' + ', '.join(tags) + '\n')
    f.write('\n# Claude: competitor-style titles\n'
            'library/TITLE-DNA.md (10 viral formulas) + library/VIRAL-KEYWORDS.md parho aur is case ke liye 5 aur titles likho:\n'
            'archetype (Killer Mom / Cop / Deputy / Babysitter / Teen Killer / Husband...) + power phrase (Has No Idea, Thinks He\'s Going Home,\n'
            'Realizes, The Most Disturbing...). 9-12 lafz, sirf transcript ki pakki baat, gaali ho to star (*). Sab se best upar rakho.\n')
print(open(out, encoding='utf-8').read())
print('✅', out)
