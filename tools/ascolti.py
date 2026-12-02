"""Riepilogo ascoltatori di Radio EDT (dati anonimi da Firebase /ascolti/AAAA-MM-GG/<id>/hHH = "w" sito | "a" app).
Uso: python3 tools/ascolti.py [giorni=7]
Stampa per ogni giorno: ascoltatori unici (sito/app) e, sull'intero periodo, ascoltatori per programma."""
import sys, json, urllib.request, datetime, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FB = 'https://radio-edt-default-rtdb.europe-west1.firebasedatabase.app'
N = int(sys.argv[1]) if len(sys.argv) > 1 else 7
try:
    from palinsesto import prog_of, PROG
except Exception:
    prog_of = None; PROG = {}
oggi = datetime.date.today()
tot = collections.Counter(); per_prog = collections.defaultdict(set)
for k in range(N, 0, -1):
    d = oggi - datetime.timedelta(days=k)
    try:
        data = json.load(urllib.request.urlopen(f'{FB}/ascolti/{d}.json', timeout=20)) or {}
    except Exception as e:
        print(d, 'errore', e); continue
    data = {k: v for k, v in data.items() if not k.startswith('ztest')}
    web = sum(1 for v in data.values() if 'w' in v.values()); app = sum(1 for v in data.values() if 'a' in v.values())
    print(f'{d}: {len(data)} ascoltatori (sito {web}, app {app})')
    for lid, hours in data.items():
        for h in hours:
            hh = int(h[1:])
            name = (PROG.get(prog_of(hh), {}).get('name') if prog_of else None) or f'ore {hh}'
            per_prog[name].add(lid)
print('\nAscoltatori per programma (unici sul periodo):')
for name, s in sorted(per_prog.items(), key=lambda x: -len(x[1])):
    print(f'  {name}: {len(s)}')
