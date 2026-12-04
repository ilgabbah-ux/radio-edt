"""Elenco dei brani che si possono chiedere con la dedica (pal/brani.json).
Prende le canzoni in rotazione nei palinsesti dei prossimi giorni; 'notte': True = passa solo 23-06 (hardcore/hardstyle).
Lanciato da palinsesto.py; si può anche lanciare da solo: python3 tools/brani.py"""
import json, os, glob, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lib = {x['id']: x for x in json.load(open(os.path.join(R, 'tools', 'lib_music.json')))}
src = open(os.path.join(R, 'tools', 'palinsesto.py')).read()
m = re.search(r"NIGHT_ONLY\s*=\s*\{(.*?)\}", src, re.S)
night = set(re.findall(r"'(s-[^']+)'", m.group(1))) if m else set()
seen = {}
for f in sorted(glob.glob(os.path.join(R, 'pal', '20*.json')))[-8:]:
    for H in json.load(open(f))['hours']:
        for it in H['items']:
            if it[3] == 'song' and not it[0].startswith(('x-', 'giorno/')) and '/' not in it[0]:
                e = seen.setdefault(it[0], {'title': it[2], 'day': False})
                if not (H['h'] < 6 or H['h'] == 23): e['day'] = True
out = []
for i, e in seen.items():
    x = lib.get(i)
    if not x or x['dur'] < 90: continue          # niente intro e pezzi cortissimi
    out.append({'id': i, 'title': e['title'], 'dur': x['dur'], 'cut': round(x['dur'] - x.get('xf', 0), 2) if x.get('xf', 0) >= 0.2 else x['dur'],
                'notte': False})   # 4/12: le hardcore si possono chiedere a qualsiasi ora (in scaletta restano solo di notte)
out.sort(key=lambda b: b['title'].lower())
json.dump({'brani': out}, open(os.path.join(R, 'pal', 'brani.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'brani,', sum(b['notte'] for b in out), 'solo di notte')
