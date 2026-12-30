"""Radio EDT – genera il palinsesto giornaliero pal/AAAA-MM-GG.json (orari Europe/Rome).
Uso: python3 palinsesto.py [giorni=14] [--from AAAA-MM-GG] [--tg AAAA-MM-GG:file.m4a:durata] ...
Ogni ora dura esattamente fino all'ora successiva: l'ultimo pezzo viene tagliato (5° campo = secondi da suonare)."""
import json, os, sys, random, datetime
from zoneinfo import ZoneInfo
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TZ=ZoneInfo('Europe/Rome')
LIB=json.load(open(os.path.join(R,'tools','lib_music.json')))
VOCI=json.load(open(os.path.join(R,'tools','lib_voci.json')))
EXTRA=os.path.join(R,'tools','lib_extra.json')   # parlati settimanali/classifica aggiunti dal task: [{id,title,kind,dur,prog}]
EXTRA=json.load(open(EXTRA)) if os.path.exists(EXTRA) else []
CLF=os.path.join(R,'tools','classifica.json'); CLF=json.load(open(CLF)) if os.path.exists(CLF) else None
M={x['id']:x for x in LIB}
OVR=os.path.join(R,'tools','settimana.json'); OVR=json.load(open(OVR)) if os.path.exists(OVR) else {}
# sigle che dicono l'ora: versione giusta per ogni ora del programma
SIGLA_ORA={('v-aperitivo-sigla',18):'v-aperitivo-sigla-18',('v-rock-sigla',19):'v-rock-sigla-19',('v-rock-sigla',20):'v-rock-sigla-20',('v-pranzo-sigla',13):'v-pranzo-sigla-13'}

def V(i,t,k='talk'):
    if i in OVR: return [OVR[i][0],OVR[i][1],t,k]   # parlato rinnovato della settimana
    return [i,VOCI[i],t,k]
def S(i):
    x=M[i]; it=[i,x['dur'],x['title'],x['kind']]
    if x['kind']=='song' and x.get('xf',0)>=0.2: it.append(round(x['dur']-x['xf'],2))   # dissolvenza: il pezzo dopo parte sulla coda (sfumata) del brano
    return it
PL=lambda it: it[4] if len(it)>4 else it[1]
NOVITA={'s-krampus','s-snow-me-your-love','s-a-te-e-famiglia','s-mirtilla-grrr','s-sleigh-of-doom','s-ho-ho-ho-ate-o-chao','s-brrr-que-frio','s-edt-battle-luigi-vs-albo','s-panettonata-nel-fango','s-panettonata-nel-fango-ii','s-il-re-dell-ignoranza','s-christmas-madness-2','s-christmas-madness-2-irish','s-turbo-purcello','s-salvatore-da-dietro','s-the-saviour','s-spinta-divina','s-febbre-a-quaranta'}   # brani nuovi: girano di più per 3-4 settimane, poi togli da qui
def BLOCCO(rnd,spot):   # blocco pubblicità come in radio: jingle di apertura, spot, jingle di chiusura
    J=[x for x in ('j-pub-in','j-pub-out') if x in M]
    a=S('j-pub-in') if 'j-pub-in' in J else S(rnd.choice(JING)); b=S('j-pub-out') if 'j-pub-out' in J else S(rnd.choice(SLOG or JING))
    return [a,spot,b]
PROG={
 'notte':     {'name':'Notte Ignorante','hosts':'Casco Parlante','sigla':'v-notte-sigla','talk':['v-notte-ascolto','v-notte-fango']},
 'sveglia':   {'name':'Sveglia Easy','hosts':'Costa e Miti','sigla':'v-sveglia-sigla','talk':['v-sveglia-colazione','v-sveglia-check']},
 'giro':      {'name':'Prima Marcia','hosts':'Linus','sigla':'v-giro-sigla','talk':['v-giro-bollettino','v-giro-consiglio','v-giro-collezione']},
 'rock':      {'name':'Officina Rock','hosts':'Renard','sigla':'v-rock-sigla','talk':['v-rock-volume','v-rock-playlist','v-rock-assolo']},
 'pranzo':    {'name':'Trattoria Gusta Ranch','hosts':'Angelo e Gusta','sigla':'v-pranzo-sigla','talk':['v-pranzo-ricetta']},
 'opossum':   {'name':"L'Ora degli Opossum",'hosts':'Sergione, Mirco e Miti','sigla':'v-opossum-jingle','talk':['v-opossum-nav','v-opossum-quiz','v-opossum-mutua','v-opossum-riunione','v-opossum-meteo','v-opossum-spesa','v-opossum-protettore','v-opossum-meccanica','v-opossum-foto','v-opossum-ritrovo','v-opossum-gara','v-opossum-salvataggio'],'nt':1},   # opossum: 1 sketch per ora, tutti diversi, non tornano prima di 4 giorni
 'aperitivo': {'name':'Donne & Spritz','hosts':'Svetlana, Katiusha e Irina','sigla':'v-aperitivo-sigla','talk':['v-aperitivo-regola']},
 'purcello':  {'name':'Pronto Purcello','hosts':'Purcello','sigla':'v-purcello-sigla','talk':['v-purcello-chiamata']},
 'classifica':{'name':'Classifica EDT','hosts':'Costa e Svetlana','sigla':None,'talk':[]},
 'battle':    {'name':'Gabbah Night','hosts':'il Gabbah','sigla':'v-battle-sigla','talk':['v-battle-dedica']},
}
TITLES={'v-opossum-meteo':'Opossum: il meteo','v-opossum-spesa':'Opossum: la spesa','v-opossum-protettore':'Opossum: il Protettore','v-opossum-meccanica':'Opossum: il corso di meccanica','v-opossum-foto':'Opossum: la foto di gruppo','v-opossum-ritrovo':'Opossum: il ritrovo','v-opossum-gara':'Opossum: la gara di intelligenza','v-opossum-salvataggio':'Opossum: il salvataggio','v-opossum-riunione':'Opossum: la riunione','v-notte-fango':'Il Casco Parlante: il fango non dorme','v-rock-sigla':'Officina Rock – sigla','v-rock-volume':'Renard: il volume in officina','v-rock-playlist':'Renard: la playlist scientifica','v-rock-assolo':'Renard: l\'assolo','v-notte-sigla':'Notte Ignorante – sigla','v-notte-ascolto':'Il Casco Parlante','v-sveglia-sigla':'Sveglia Easy – sigla','v-sveglia-colazione':'Costa e Miti: la colazione',
 'v-sveglia-check':'Costa e Miti: il check prima del giro','v-sveglia-passaggio':'Costa passa la linea a Linus','v-giro-sigla':'Prima Marcia – sigla','v-giro-bollettino':'Linus: bollettino infortuni',
 'v-giro-consiglio':'Il consiglio di Linus','v-giro-collezione':'Linus e le radiografie','v-pranzo-sigla':'Trattoria Gusta Ranch – sigla','v-pranzo-ricetta':'Gusta: la ricetta del giro',
 'v-pranzo-sfogo-erika':'Lo Sfogo di Erika','v-opossum-jingle':'Siamo molto stupidi!','v-opossum-nav':'Opossum: la navigazione','v-opossum-quiz':'Opossum: il quiz',
 'v-opossum-mutua':'Mirco in diretta dalla mutua','v-aperitivo-sigla':'Donne & Spritz – sigla','v-aperitivo-sigla-18':'Donne & Spritz – sigla delle 18','v-pranzo-sigla-13':'Trattoria Gusta Ranch – sigla delle 13','v-rock-sigla-19':'Officina Rock – sigla delle 19','v-rock-sigla-20':'Officina Rock – sigla delle 20','v-aperitivo-regola':'Le Tre Grazie: la regola d\'oro','v-purcello-sigla':'Pronto Purcello – sigla',
 'v-purcello-chiamata':'Pronto Purcello: la chiamata','v-battle-sigla':'Gabbah Night – sigla','v-battle-dedica':'La dedica del Gabbah','v-edt-news':'EDT News',
 'v-maggie-1':'Le Barzellette di Maggie','v-maggie-2':'Le Barzellette di Maggie','v-maggie-3':'Le Barzellette di Maggie'}
def prog_of(h): return 'notte' if h<6 or h==23 else 'sveglia' if h<9 else 'giro' if h<11 else 'purcello' if h<12 else 'pranzo' if h<14 else 'opossum' if h<17 else 'aperitivo' if h<19 else 'rock' if h<21 else 'battle'   # dal 11/12/2026 Pronto Purcello alle 11 (Purcello la sera non può), Officina Rock 19-21
NIGHT_ONLY={'s-krampus','s-porco-dio','s-bollo-addio-pieno-porco-dio','s-costa-gay','s-speaker-test','s-valkyrie-kick','s-notturna',
 's-same-blood','s-kick-up-the-dust','s-mud-monster','s-the-mud-critter','s-stan-del-gabbah-sad-to-mad','s-hell-can-wait','s-ethereal-hammer'}  # hardcore/hardstyle: solo notte
XMAS=['s-ho-ho-ho-ate-o-chao','s-jingle-brap','s-all-i-want-for-xmas-is-edt','s-christmas-madness','s-panettonata-nel-fango','s-panettonata-nel-fango-ii','s-christmas-madness-2','s-christmas-madness-2-irish','s-sleigh-of-doom','s-a-te-e-famiglia','s-snow-me-your-love']
INTRO=set()   # dal 3/12/2026 'Oggi Giro Easy – intro 26' e 'Giro Easy Extended' girano come brani normali (di casa in Giro Easy)
POOL={
 'notte':['s-krampus','s-same-blood','s-stan-del-gabbah-sad-to-mad','s-notturna','s-edt-assietta-rock','s-marocco-adventure-hook-sabbia','s-valkyrie-kick','s-hell-can-wait','s-ethereal-hammer','s-porco-dio','s-speaker-test','s-bollo-addio-pieno-porco-dio','s-costa-gay','s-gas-a-martello-gusta-ranch-reloaded','s-fango-senza-pieta','s-mud-monster','s-the-mud-critter','s-euro-zero-inferno','s-i-re-dell-ignoranza-4x4','s-supereroi-contro-le-gev','s-kick-up-the-dust','s-hackerato','s-marocco-adventure-dune-run','s-marocco-adventure-gas-aperto','s-la-solitudine-della-t7','s-camomilla-vibes'],
 'sveglia':['s-campa-giu','s-mutua-ma-in-moto','s-pieno-e-via','s-riserva-accesa','s-sveglia-e-di-ti','s-gas-aperto','s-marocco-adventure-sabbia-rock','s-kick-up-the-dust','s-enduro-is-not-a-crime','s-l-enduro-non-e-reato','s-l-ultimo-e-poi-andiamo','s-bosco-veloce-giro-easy-cap-2','s-giro-easy-motovigna-2026','s-vai-ciccio','s-da-domani','s-palincana','s-same-blood','s-non-voglio-tornare'],
 'giro':['s-brindisi-easy-giro-easy-cap-4','s-enduro-is-not-a-crime','s-l-enduro-non-e-reato','s-il-bosco-dell-ignoranza','s-non-voglio-tornare','s-brindisi-tra-i-filari','s-salita-infame-giro-easy-cap-3','s-edt-kingdom-giro-easy-cap-5','s-giro-isi-iv','s-giro-isi-iii','s-giro-isi-ii','s-giro-isi','s-il-re-dell-ignoranza','s-oggi-giro-easy-intro-26','s-giro-easy-extended','s-edt-assietta-rock-iii','s-frattura-easy','s-ti-fa-male-la-gamba-trial-team-4x4','s-costa-vs-linus','s-giro-easy-motovigna-2026','s-bosco-veloce-giro-easy-cap-2','s-l-ultimo-e-poi-andiamo','s-ansia-da-colonnina','s-la-fossa-dell-ippopotamo'],
 'rock':['s-sleigh-of-doom','s-tsm-learn-to-fly','s-tsm-rockin-in-the-free-world','s-tsm-thunderstruck','s-tsm-no-surrender','s-tsm-long-way-to-the-top','s-tsm-hammer-to-fall','s-marocco-adventure-sabbia-rock','s-rock-4-all','s-odore-di-zolfo','s-giro-isi-iv','s-giro-isi-iii','s-giro-isi-ii','s-giro-isi','s-siglarock','s-edt2','s-kahm-pah-joo','s-turbo-purcello','s-spinta-divina','s-the-saviour','s-certificato-medico','s-stadium-hook','s-rock-2-life','s-gas-aperto','s-edt-assietta-rock-ii','s-edt-assietta-rock-iii','s-burn-it-down','s-4x4-festa-rock','s-4x4-festa-rock-ii','s-marocco-adventure-hook-sabbia','s-marocco-adventure-sabbia-rock','s-vergogna-off','s-sergione-day-3','s-fango-senza-pieta','s-euro-zero-inferno','s-supereroi-contro-le-gev','s-i-re-dell-ignoranza-4x4'],
 'pranzo':['s-snow-me-your-love','s-a-te-e-famiglia','s-angelo-vs-gabbah','s-brindisi-easy-giro-easy-cap-4','s-bubi-bubi-dale','s-fibra-coraz-n','s-sardo-disco-2026','s-che-calor','s-prosecco-e-spritz','s-mami-lo-spritz','s-ciao-bela-sensa-dopie','s-camomilla-vibes','s-mamma-ho-detto-no','s-lulu-che-fastidio','s-brindisi-tra-i-filari-ii','s-gusta-ranch','s-gas-a-martello-gusta-ranch-reloaded','s-angelo-potter-ska','s-angelo-potter','s-angelo','s-orto-bio','s-quanto-costa','s-i-re-dell-ignoranza-4x4'],
 'opossum':['s-mirtilla-grrr','s-edt-battle-luigi-vs-albo','s-vai-ciccio','s-hackerato','s-la-solitudine-della-t7','s-certificato-medico','s-kahm-pah-joo','s-campa-giu','s-mutua-ma-in-moto','s-febbre-a-quaranta','s-mirco-vs-miti','s-mirco-e-gabbah-ci-siamo','s-mirco-e-gabbah-fest','s-mirco-e-gabbah-fest-edition','s-lulu-che-fastidio','s-mamma-ho-detto-no','s-il-bosco-dell-ignoranza'],
 'aperitivo':['s-snow-me-your-love','s-a-te-e-famiglia','s-mirtilla-grrr','s-ho-ho-ho-ate-o-chao','s-brrr-que-frio','s-palincana','s-disgelo-dance','s-edt-manele-4','s-brindisi-tra-i-filari-ii','s-brindisi-tra-i-filari','s-4x4-festa-rock-ii','s-prosecco-e-spritz','s-caldo-africano','s-che-calor','s-sardo-disco-2026','s-sardegna-mare-i-haos','s-edt-manele-3','s-bubi-bubi-dale','s-mami-lo-spritz','s-brindisi-easy-giro-easy-cap-4','s-ciao-bela-sensa-dopie','s-fibra-coraz-n','s-suka-suka'],
 'purcello':['s-tsm-learn-to-fly','s-tsm-rockin-in-the-free-world','s-tsm-thunderstruck','s-tsm-no-surrender','s-tsm-long-way-to-the-top','s-tsm-hammer-to-fall','s-febbre-a-quaranta','s-certificato-medico','s-mutua-ma-in-moto','s-campa-giu','s-la-fossa-dell-ippopotamo','s-salita-infame-giro-easy-cap-3','s-fango-senza-pieta','s-purcello-vs-paletta','s-sergione-day-3','s-spinta-divina','s-the-saviour','s-salvatore-da-dietro','s-turbo-purcello','s-vergogna-off','s-edt-assietta-rock-ii','s-palettosky','s-la-ballata-di-paletta','s-ti-fa-male-la-gamba-trial-team-4x4','s-frattura-easy','s-l-enduro-non-e-reato','s-supereroi-contro-le-gev'],
 'battle':['s-sleigh-of-doom','s-mirtilla-grrr','s-ho-ho-ho-ate-o-chao','s-brrr-que-frio','s-edt-battle-luigi-vs-albo','s-stadium-hook','s-rock-2-life','s-edt-assietta-rock','s-heavy-drum-stomp-ii','s-heavy-drum-stomp','s-edt2','s-turbo-purcello','s-certificato-medico','s-febbre-a-quaranta','s-burn-it-down','s-4x4-festa-rock','s-edt-battle-sergione-vs-renard','s-costa-vs-linus','s-mirco-vs-miti','s-purcello-vs-paletta','s-angelo-vs-gabbah','s-edt-manele-4','s-disgelo-dance','s-stan-del-gabbah-sad-to-mad','s-leventino-2026'],
}
TOLTI=(  # 4/12/2026: Fango da Paura (s-halloween-trial-team-night) rimessa in rotazione con gli altri brani
 's-marocco-adventure-dune-run','s-marocco-adventure-benzina-e-kasbah','s-marocco-adventure-gas-aperto','s-marocco-adventure-hook-sabbia')   # brani tolti dal palinsesto (restano in lib/)
LIB=[x for x in LIB if not x['id'].startswith(TOLTI)]
for _k in POOL: POOL[_k]=[s for s in POOL[_k] if not s.startswith(TOLTI)]
NIGHT_ONLY={s for s in NIGHT_ONLY if not s.startswith(TOLTI)}
for _k in POOL:
    if _k!='notte': POOL[_k]=[s for s in POOL[_k] if s not in NIGHT_ONLY]
SONGS=[x['id'] for x in LIB if x['kind']=='song']
GEN_DAY=[s for s in SONGS if s not in NIGHT_ONLY|set(XMAS)|INTRO]
SOLO_PURCELLO={'s-gusta-ranch-purcello-chitarra'}   # chiusura fissa di Pronto Purcello (11:54), non gira altrove
GEN_DAY=[s for s in GEN_DAY if s not in SOLO_PURCELLO]
JING=[x['id'] for x in LIB if x['kind']=='jingle' and 'natale' not in x['id'] and 'notteignorante' not in x['id'] and 'chiusura' not in x['id'] and 'slogan' not in x['id'] and not x['id'].startswith('j-pub-') and 'spilla' not in x['id']]
SLOG=[x['id'] for x in LIB if x['id'].startswith('j-slogan-')]   # slogan della radio: inizio di ogni ora + metà dei jingle
PUBS=[x['id'] for x in LIB if x['kind']=='pub' and 'spilla' not in x['id']]
SPILLA_PUBS=[x['id'] for x in LIB if x['kind']=='pub' and 'spilla' in x['id']]   # spot della spilla: solo nel blocco delle :20, massimo 5 al giorno (7-22)
JOLLY=['v-giro-consiglio','v-giro-bollettino','v-giro-collezione','v-purcello-chiamata','v-aperitivo-regola','v-pranzo-ricetta','v-battle-dedica','v-rock-playlist','v-rock-volume','v-pranzo-sfogo-erika','v-promo-dediche']
JOLLY=[x for x in JOLLY if x in VOCI]
XJ=[x['id'] for x in LIB if 'natale' in x['id'] and x['kind']=='jingle']   # jingle di Natale (solo a dicembre)
import re as _re
LASTT={}   # brano -> ultimo istante (epoch) in cui è andato in onda: memoria tra le ore e tra i giorni
def FAM(s):   # "famiglia" di un brano: versioni dello stesso pezzo (II, III, Irish, ska, Edition...)
    return 's-marocco-adventure' if s.startswith('s-marocco-adventure') else _re.sub(r'(-2-irish|-iii|-ii|-iv|-2|-3|-4|-ska|-edition)$','',s)
_F={}
for _s in SONGS: _F.setdefault(FAM(_s),[]).append(_s)
FAMM={_s:[x for x in _F[FAM(_s)] if x!=_s] for _s in SONGS}   # le altre versioni dello stesso brano
HOME={}
for _k,_v in POOL.items():
    for _s in _v: HOME.setdefault(_s,set()).add(_k)
GAP=120; FGAP=120; CAP=6; CAPN=7   # minuti minimi tra due passaggi dello stesso brano / tra due versioni; tetto al giorno (normale / novità)
TLAST={}   # parlato -> ultimo giorno in cui è andato in onda
SPILLA_H={}   # giorno -> ore in cui passa il richiamo della spilla
def make_day(d, tg=None, recent=None):
    _r=random.Random('spilla'+d.isoformat()); SPILLA_H[d.isoformat()]={_r.randint(9,12),_r.randint(14,17),_r.randint(19,22)}   # mattina, pomeriggio, sera: mai due richiami vicini
    rnd=random.Random(d.isoformat()); recent=recent if recent is not None else []
    start=datetime.datetime(d.year,d.month,d.day,tzinfo=TZ); nxt=start+datetime.timedelta(days=1)
    hours=[]; t=start; tc={}; lasth={}; dc={}   # dc: quante volte è già passato ogni brano oggi (max 6)
    school=d.weekday()<5; xmas=(d.month==12)
    while t<nxt:
        h=t.astimezone(TZ).hour; t2=(t.astimezone(datetime.timezone.utc)+datetime.timedelta(hours=1)).astimezone(TZ)
        L=(t2-t).total_seconds(); p=prog_of(h); P=PROG[p]
        clf = CLF and d.weekday()>=5 and h==10 and d.isoformat()>=CLF['from']
        if clf: p='classifica'; P=PROG[p]
        items=[V(f'v-ora-{h:02d}',f'Segnale orario – ore {h}','ora')]+([list(x) for x in CLF['items']] if clf else ([V(SIGLA_ORA.get((P['sigla'],h),P['sigla']),TITLES[SIGLA_ORA.get((P['sigla'],h),P['sigla'])],'sigla')] if P['sigla'] else []))
        if SLOG: items.append(S(rnd.choice(SLOG)))
        spec=[]  # (secondi target, item)
        nt=P.get('nt',2)   # parlati del programma per ora
        talks=[x for x in P['talk'] if tc.get(x,0)<(1 if nt==1 else 2) and lasth.get(x,-9)<h-1]; rnd.shuffle(talks)
        talks.sort(key=lambda x: TLAST.get(x,-99))   # prima quelli non sentiti da più giorni (memoria tra i giorni)
        for k,tt in enumerate(talks[:nt]):
            tc[tt]=tc.get(tt,0)+1; lasth[tt]=h; TLAST[tt]=d.toordinal(); spec.append(((1500 if nt==1 else 780+k*1500)+rnd.randint(-60,60), V(tt,TITLES[tt])))
        if h==8 and school or (h==8 and not school): pass
        if h in (8,13,18): spec.append((40,V('v-edt-news','EDT News')))
        if school and h==7: spec+= [(900,V('v-maggie-1',TITLES['v-maggie-1'])),(2700,V('v-maggie-2',TITLES['v-maggie-2']))]
        if school and h==8: spec.append((300,V('v-maggie-3',TITLES['v-maggie-3'])))
        if h==8: spec.append((3420,V('v-sveglia-passaggio',TITLES['v-sveglia-passaggio'])))
        if h==13: spec.append((1800,V('v-pranzo-sfogo-erika',TITLES['v-pranzo-sfogo-erika'])))
        for e in EXTRA:
            if e.get('prog')==p and e.get('hour',h)==h and e.get('days',[d.weekday()]).count(d.weekday()) and e.get('from','0000')<=d.isoformat()<=e.get('to','9999'):   # from/to: spot a tempo (es. concerti)
                if e.get('rot'):   # spot a rotazione: ogni fascia e ogni giorno una versione diversa
                    r=e['rot'][(d.toordinal()+e.get('rotk',0))%len(e['rot'])]; it=[r[0],r[1],r[2],e.get('kind','talk')]; spec.append((e.get('at',2100),BLOCCO(rnd,it) if r[0].startswith('v-spot') else it))
                else: spec.append((e.get('at',2100),[e['id'],e['dur'],e['title'],e.get('kind','talk')]))
        if tg and h in tg: spec.append((1800,tg[h]))
        if 7<=h<=22 and p not in ('rock','classifica') and not any(2100<=x[0]<=2900 for x in spec):   # un parlato in più verso :40
            jc=[x for x in JOLLY if x not in P['talk'] and tc.get(x,0)<2 and lasth.get(x,-9)<h-3]
            if jc: jj=rnd.choice(jc); tc[jj]=tc.get(jj,0)+1; lasth[jj]=h; spec.append((2400+rnd.randint(-90,90),V(jj,TITLES.get(jj,'Radio EDT'))))
        if h in SPILLA_H.get(d.isoformat(),()) and 'j-spilla-richiamo' in M: spec.append((rnd.choice((600,1500,2400,3000))+rnd.randint(-120,120),S('j-spilla-richiamo')))   # spilla Very Ignorant Person: richiamo 3 volte al giorno (9-22), poi 5 minuti per la dedica
        if PUBS and rnd.random()<0.6 and not any(x[0]==1200 for x in spec): spec.append((1200,BLOCCO(rnd,S(SPILLA_PUBS[(d.toordinal()+dc.get('_spilla',0))%len(SPILLA_PUBS)] if SPILLA_PUBS and 7<=h<=22 and dc.get('_spilla',0)<5 and rnd.random()<0.6 and not dc.__setitem__('_spilla',dc.get('_spilla',0)+1) else rnd.choice(PUBS)))))   # pubblicità alle :20
        spec.sort(key=lambda x:x[0])
        pool=POOL.get(p,POOL['battle'])[:]; gen=GEN_DAY if p!='notte' else GEN_DAY+POOL['notte']
        if p=='rock': gen=pool[:]   # Officina Rock (ex Rock+): solo rock
        pos=sum(PL(i) for i in items); ns=0; xdone=False; T0=t.timestamp()
        _q=0
        for _it in items:   # brani già fissati nell'ora (classifica): contano per le distanze
            if _it[3]=='song': LASTT[_it[0]]=T0+_q; dc[_it[0]]=dc.get(_it[0],0)+1; recent.append(_it[0])
            _q+=PL(_it)
        blk={x[0] for x in CLF['items'] if x[3]=='song'} if (CLF and d.weekday()>=5 and 8<=h<=11 and d.isoformat()>=CLF['from']) else set()   # brani della classifica: non prima né subito dopo
        if p=='purcello':   # Pronto Purcello: blocco fisso "The Sound Machine live" alle 11:30 (Purcello presenta 2 cover di fila) e chiusura con Purcello alla chitarra
            tsm=[x for x in POOL['purcello'] if x.startswith('s-tsm-') and x in M]
            pair=sorted(tsm,key=lambda s:(dc.get(s,0),LASTT.get(s,-1e9),rnd.random()))[:2]
            for k,sid in enumerate(pair): dc[sid]=dc.get(sid,0)+1; LASTT[sid]=T0+1800+k*240; recent.append(sid)
            if pair and 'v-tsm-intro-1' in VOCI: spec.append((1800,[V(f'v-tsm-intro-{d.toordinal()%4+1}','Purcello presenta: The Sound Machine live')]+[S(x) for x in pair]))
            if 's-gusta-ranch-purcello-chitarra' in M:
                g='s-gusta-ranch-purcello-chitarra'; dc[g]=dc.get(g,0)+1; LASTT[g]=T0+3200; spec.append((3200,S(g)))
            spec.sort(key=lambda x:x[0])
            blk=blk|(set(tsm)-set(pair))   # le altre cover della band non escono sparse nell'ora: solo nel blocco
        allp=GEN_DAY+(POOL['notte'] if p=='notte' else [])
        nextp={prog_of((h+k)%24) for k in (1,2,3)}-{p}
        mx=lambda s: CAPN if s in NOVITA else CAP
        def free(s,gap,now):   # il brano (e le sue altre versioni) non è passato da abbastanza tempo
            return now-LASTT.get(s,-1e9)>=gap*60 and all(now-LASTT.get(x,-1e9)>=min(gap*1.5,FGAP)*60 for x in FAMM.get(s,()))
        def cands(src,now):   # mai lo stesso brano entro GAP minuti: si allenta solo se il catalogo non basta
            for lst,gap,cap in ((src,GAP,1),(gen,GAP,1))+(((gen,GAP,0),(gen,75,0)) if p=='rock' else ())+((allp,GAP,1),(allp,GAP,0),(allp,90,0),(allp,60,0),(allp,30,0)):
                c=[x for x in dict.fromkeys(lst) if x not in blk and free(x,gap,now) and (not cap or dc.get(x,0)<mx(x))]
                if c: return c
            return list(allp)
        def W(s,now):
            w=(6 if s in NOVITA else 1)/(1+dc.get(s,0))**2*(1+min((now-LASTT.get(s,now-12*3600))/3600,12)/4)
            hm=HOME.get(s,set())
            if p in hm: w*=2   # il brano è "di casa" in questo programma
            elif hm & nextp: w*=0.2   # sta per arrivare il suo programma: lo tengo fresco per lì
            return w
        def play(sid):
            nonlocal pos,ns,xdone
            dc[sid]=dc.get(sid,0)+1; LASTT[sid]=T0+pos; recent.append(sid); xdone=xdone or sid in XMAS
            it=S(sid); items.append(it); pos+=PL(it); ns+=1
        def fill():   # chiude l'ora con spot/jingle (mai un brano troncato)
            nonlocal pos
            used=set()
            while L-pos>2.5:
                r=L-pos; fl=[x for x in ((PUBS if r>=22 else [])+JING+SLOG+(XJ if xmas and p!='notte' else [])) if x not in used]
                if not fl: break
                fit=[x for x in fl if M[x]['dur']<=r+1.5]
                x=rnd.choice(sorted(fit,key=lambda y:-M[y]['dur'])[:3]) if fit else min(fl,key=lambda y:M[y]['dur'])
                used.add(x); it=S(x); items.append(it); pos+=PL(it)
        while pos<L-2.5:
            if spec and spec[0][0]<=pos+60:
                v=spec.pop(0)[1]
                for it in (v if isinstance(v[0],list) else [v]): items.append(it); pos+=PL(it)
                ns=1   # dopo un parlato o un blocco niente jingle subito
                continue
            rem=L-pos
            if rem<=480:   # FINALE DELL'ORA: scelgo 1 o 2 brani che ci stanno interi, poi chiudo con jingle
                if spec and spec[0][0]<3300:
                    v=spec.pop(0)[1]
                    for it in (v if isinstance(v[0],list) else [v]): items.append(it); pos+=PL(it)
                    ns=1; continue
                late=[x[1] for x in spec]; spec=[]
                flat=[it for v in late for it in (v if isinstance(v[0],list) else [v])]
                R=rem-sum(PL(it) for it in flat); now=T0+pos
                C=cands(pool if rnd.random()<0.75 else gen,now)
                if len(C)<25: C=list(dict.fromkeys(C+cands(allp,now)))
                D={x:PL(S(x)) for x in C}; ww={x:W(x,now) for x in C}
                opt=[((a,),ww[a]) for a in C if R-30<=D[a]<=R+4]
                if R>170: opt+=[((a,b),ww[a]*ww[b]*0.5) for a in C for b in C if a!=b and FAM(a)!=FAM(b) and R-30<=D[a]+D[b]<=R+4]
                if opt:
                    for sid in rnd.choices([o[0] for o in opt],weights=[o[1] for o in opt])[0]: play(sid)
                elif R>60:   # nessun incastro preciso: un brano che ci sta intero e lascia spazio per chiudere bene, poi riprovo
                    und=[a for a in C if D[a]<=R-150] or [a for a in C if D[a]<=R+4]
                    if und:
                        spec=[(9999,v) for v in late]; play(rnd.choices(und,weights=[ww[a] for a in und])[0]); continue
                for it in flat: items.append(it); pos+=PL(it)
                fill(); break
            if ns and ns%3==0 and rnd.random()<0.85:
                it=S(rnd.choice(XJ if xmas and XJ and p!='notte' and rnd.random()<0.25 else SLOG if SLOG and rnd.random()<0.5 else JING))
                items.append(it); pos+=PL(it)
            src=pool if rnd.random()<0.75 else gen
            if xmas and p not in ('notte','rock') and not xdone and ns>=1 and rnd.random()<(0.75 if d.day>=15 else 0.55): src=list(XMAS)
            now=T0+pos; c=cands(src,now)
            if rem<=700: c=[x for x in c if PL(S(x))<=rem-150] or c   # verso fine ora: lascio lo spazio per chiudere con brani interi
            play(rnd.choices(c,weights=[W(x,now) for x in c])[0])
        over=pos-L; last=items[-1]
        if over>0.01: items[-1]=last[:4]+[round(PL(last)-over,2)]
        hours.append({'h':h,'t':int(t.timestamp()*1000),'len':int(L),'prog':p,'items':items})
        t=t2
    return {'date':d.isoformat(),'hours':hours}
if __name__=='__main__':
    a=sys.argv[1:]; n=14; frm=datetime.datetime.now(TZ).date(); tgs={}
    i=0
    while i<len(a):
        if a[i]=='--from': frm=datetime.date.fromisoformat(a[i+1]); i+=2
        elif a[i]=='--tg':
            ds,hh,f,du=a[i+1].split(':'); tgs.setdefault(ds,{})[int(hh)]=[f,float(du),'Il TG del Gabbah','tg']; i+=2
        else: n=int(a[i]); i+=1
    out=os.path.join(R,'pal'); os.makedirs(out,exist_ok=True); recent=[]
    _pv=os.path.join(out,(frm-datetime.timedelta(days=1)).isoformat()+'.json')
    if os.path.exists(_pv):   # riparto dalle distanze di ieri: niente ripetizioni a cavallo della mezzanotte
        for _H in json.load(open(_pv))['hours']:
            _q=_H['t']/1000
            for _it in _H['items']:
                if _it[3]=='song': LASTT[_it[0]]=_q; recent.append(_it[0])
                _q+=PL(_it)
    for k in range(n):
        d=frm+datetime.timedelta(days=k); day=make_day(d,tgs.get(d.isoformat()),recent)
        json.dump(day,open(os.path.join(out,d.isoformat()+'.json'),'w'),ensure_ascii=False,separators=(',',':'))
    COV=sorted(f[:-4] for f in os.listdir(os.path.join(R,'img','song')) if f.endswith('.jpg')) if os.path.isdir(os.path.join(R,'img','song')) else []
    TGD=os.path.join(R,'img','song','tg'); COV+=sorted('tg/'+f[:-4] for f in os.listdir(TGD) if f.endswith('.m4a.jpg')) if os.path.isdir(TGD) else []   # copertina del TG
    json.dump({'programs':PROG,'covers':COV,'from':frm.isoformat(),'days':n},open(os.path.join(out,'programmi.json'),'w'),ensure_ascii=False)
    print('ok',frm,n)
    import importlib.util as _u, os as _o; _s=_u.spec_from_file_location('copertine', _o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'copertine.py')); _m=_u.module_from_spec(_s); _s.loader.exec_module(_m); _m.run()   # copertine dedicate
    import subprocess as _sp, sys as _sy; _sp.run([_sy.executable, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'brani.py')])   # elenco brani per le richieste
