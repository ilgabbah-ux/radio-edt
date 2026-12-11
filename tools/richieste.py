"""Canzoni più richieste con le dediche negli ultimi N giorni (da GET /onda del Worker, pubblico).
Divide i brani già usciti sulle piattaforme (pal/streaming.json) da quelli non ancora usciti:
i non usciti più richiesti sono i candidati da pubblicare con Ditto.
Uso: python3 tools/richieste.py [giorni=7]"""
import json, os, sys, urllib.request, datetime, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = 'https://radio-edt-moderazione.radio-edt.workers.dev/onda?d='
giorni = int(sys.argv[1]) if len(sys.argv) > 1 else 7
oggi = datetime.date.today()
cont = collections.Counter(); titoli = {}
for k in range(giorni):
    d = (oggi - datetime.timedelta(days=k)).isoformat()
    try:
        j = json.load(urllib.request.urlopen(urllib.request.Request(W + d, headers={'User-Agent': 'curl/8'}), timeout=15)) or {}
    except Exception as e:
        print('  (errore', d, e, ')'); continue
    for blocco in j.values():
        for it in blocco.get('items') or []:
            if len(it) > 3 and it[3] == 'song':
                cont[it[0]] += 1; titoli[it[0]] = it[2].split(' · ')[0]
try: stm = json.load(open(os.path.join(R, 'pal', 'streaming.json')))
except Exception: stm = {}
usciti = [(n, i) for i, n in cont.most_common() if i in stm]
non = [(n, i) for i, n in cont.most_common() if i not in stm]
print(f'Canzoni richieste negli ultimi {giorni} giorni: {sum(cont.values())}')
print('Già su Spotify:'); [print(f'  {n}× {titoli[i]}') for n, i in usciti[:10]] or print('  nessuna')
print('NON ancora uscite (candidate per Ditto):'); [print(f'  {n}× {titoli[i]}') for n, i in non[:10]] or print('  nessuna')
