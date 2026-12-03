"""Pulizia settimanale: toglie dal sito i file giornalieri vecchi (più di 14 giorni) per tenere la radio leggera.
Cancella: tg/AAAA-MM-GG.m4a, giorno/AAAA-MM-GG/, pal/AAAA-MM-GG.json più vecchi di 14 giorni,
e i file in lib/w/ che non sono più usati né da pal/ né da tools/classifica.json.
Tiene sempre i testi tg/*.txt (servono alle clip social). Uso: python3 tools/pulizia.py [giorni]"""
import os, sys, glob, re, shutil, datetime
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
keep=int(sys.argv[1]) if len(sys.argv)>1 else 14
lim=(datetime.date.today()-datetime.timedelta(days=keep)).isoformat()
via=[]
for f in glob.glob(os.path.join(R,'tg','20*.m4a'))+glob.glob(os.path.join(R,'pal','20*.json')):
    if os.path.basename(f)[:10]<lim: os.remove(f); via.append(os.path.relpath(f,R))
for d in glob.glob(os.path.join(R,'giorno','20*')):
    if os.path.basename(d)[:10]<lim: shutil.rmtree(d); via.append(os.path.relpath(d,R)+'/')
usati=set()
for f in glob.glob(os.path.join(R,'pal','20*.json'))+[os.path.join(R,'tools','classifica.json')]:
    if os.path.exists(f): usati|=set(re.findall(r'lib/w/[^"]+',open(f).read()))
for f in glob.glob(os.path.join(R,'lib','w','*')):
    if os.path.relpath(f,R) not in usati: os.remove(f); via.append(os.path.relpath(f,R))
usati_x=set()
for f in glob.glob(os.path.join(R,'pal','20*.json')): usati_x|=set(re.findall(r'"(x-[^"]+)"',open(f).read()))
for f in glob.glob(os.path.join(R,'lib','x-*.m4a'))+glob.glob(os.path.join(R,'img','song','x-*.jpg')):
    if os.path.basename(f).rsplit('.',1)[0].replace('.m4a','') not in usati_x: os.remove(f); via.append(os.path.relpath(f,R))
print('rimossi',len(via),'file'); [print(' ',v) for v in via]
