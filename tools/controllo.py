"""Controllo mattutino: verifica che il palinsesto di oggi abbia tutto quello che l'attività delle 6:10 deve preparare.
Uso: python3 tools/controllo.py [AAAA-MM-GG]  → stampa OK oppure l'elenco di cosa manca (exit 1 se manca qualcosa)."""
import os, sys, json, datetime
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:
    from zoneinfo import ZoneInfo; oggi=datetime.datetime.now(ZoneInfo('Europe/Rome')).date()
except Exception: oggi=datetime.date.today()
d=sys.argv[1] if len(sys.argv)>1 else oggi.isoformat(); dd=datetime.date.fromisoformat(d)
p=os.path.join(R,'pal',d+'.json'); manca=[]
if not os.path.exists(p): print('MANCA: palinsesto pal/'+d+'.json'); sys.exit(1)
H={h['h']:h['items'] for h in json.load(open(p))['hours']}
tg=[h for h in (7,12,16,19) if any(x[3]=='tg' for x in H.get(h,[]))]
if len(tg)<4: manca.append('TG del Gabbah alle ore '+', '.join(str(h) for h in (7,12,16,19) if h not in tg))
if not os.path.exists(os.path.join(R,'tg',d+'.m4a')): manca.append('file tg/'+d+'.m4a')
clip=[x for h in H.values() for x in h if str(x[0]).startswith(('giorno/'+d+'/','x-giorno-'+d+'-'))]   # copertine.py rinomina in x-giorno-<data>-<n> (file in lib/)
mag=[x for x in clip if 'Maggie' in x[2]]; par=[x for x in clip if 'Maggie' not in x[2] and 'dediche' not in x[2].lower()]
met=[x for x in clip if 'meteo' in x[2].lower()]
if not met: manca.append('meteo del pilota delle 8:15')
par=[x for x in par if 'meteo' not in x[2].lower()]
if len(par)<3: manca.append(f'parlati nuovi del giorno: {len(par)} su 3')
# Calendario scolastico Piemonte 2026/27 (DGR n. 2541 dell'11/05/2026): barzellette di Maggie solo nei giorni di scuola.
# Aggiornare ANNO e VACANZE ogni anno scolastico. Fuori dall'anno scolastico (estate) niente barzellette.
ANNO=(datetime.date(2026,9,14),datetime.date(2027,6,10))
VACANZE=[(datetime.date(2026,12,7),datetime.date(2026,12,8)),   # ponte dell'Immacolata
         (datetime.date(2026,12,23),datetime.date(2027,1,6)),   # vacanze di Natale
         (datetime.date(2027,2,6),datetime.date(2027,2,10)),    # Carnevale
         (datetime.date(2027,3,25),datetime.date(2027,3,30)),   # Pasqua
         (datetime.date(2027,6,2),datetime.date(2027,6,2))]     # Festa della Repubblica
FESTE=[(11,1),(12,8),(12,25),(12,26),(1,1),(1,6),(4,25),(5,1),(6,2)]   # festività nazionali (mese, giorno)
def giorno_di_scuola(g):
    if g.weekday()>=5 or (g.month,g.day) in FESTE or not ANNO[0]<=g<=ANNO[1]: return False
    return not any(a<=g<=b for a,b in VACANZE)
# Promemoria: il giorno dopo la fine delle lezioni e poi ogni giorno dal 1° settembre, finché ANNO/VACANZE non sono aggiornati.
if dd==ANNO[1]+datetime.timedelta(days=1) or (dd>ANNO[1] and dd>=datetime.date(ANNO[1].year,9,1)):
    manca.append('calendario scolastico da aggiornare in tools/controllo.py (ANNO e VACANZE del nuovo anno, dalla delibera della Regione Piemonte)')
if giorno_di_scuola(dd):
    vecchie=[x[0] for h in H.values() for x in h if str(x[0]).startswith('v-maggie-')]
    if vecchie or len(mag)<3: manca.append(f'barzellette di Maggie nuove: {len(mag)} su 3 (ancora in onda le vecchie: {", ".join(vecchie) or "nessuna"})')
for f in {x[0] for h in H.values() for x in h if '/' in str(x[0])}:
    if not os.path.exists(os.path.join(R,f)): manca.append('file mancante '+f)
for f in {x[0] for h in H.values() for x in h if str(x[0]).startswith(('x-giorno-'+d,'x-tg-'+d))}:
    if not os.path.exists(os.path.join(R,'lib',f+'.m4a')): manca.append('file mancante lib/'+f+'.m4a')
print('OK '+d if not manca else 'MANCA ('+d+'):\n- '+'\n- '.join(manca)); sys.exit(1 if manca else 0)
