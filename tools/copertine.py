"""Copertine dedicate di rubriche, sketch, jingle e parlati (sito, app e Android Auto).
Uso: python3 tools/copertine.py   (lo lanciano da soli palinsesto.py, tg.py, clip.py e settimana.py)
Le immagini delle rubriche stanno in img/rub/<chiave>.jpg. Per ogni pezzo non-canzone dei palinsesti
copia l'immagine giusta in img/song/<id>.jpg (l'app e il sito cercano lì) e aggiorna "covers" in pal/programmi.json.
Per una rubrica nuova: aggiungi la sua immagine in img/rub/ e una regola in RUB qui sotto."""
import os, json, glob, shutil, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUB = os.path.join(R, 'img', 'rub'); SONG = os.path.join(R, 'img', 'song'); PROG = os.path.join(R, 'img', 'prog')

# id (o slot del parlato settimanale) -> chiave dell'immagine in img/rub/  (le regole sono in ordine)
RULES = [
    (r'oroscopo', 'oroscopo'),   # Le Stelle di Katiusha (giorno/AAAA-MM-GG/oroscopo.m4a)
    (r'^v-opossum-(nav|quiz|mutua|riunione|meteo|spesa|protettore|meccanica|foto|ritrovo|gara|salvataggio)$', lambda m: 'opo-' + m.group(1)),
    (r'^(v-notte-fango|v-notte-ascolto|j-slogan-casco|j-jingle-11-casco)$', 'casco'),
    (r'^v-sveglia-(colazione|check|passaggio)$', 'costamiti'),
    (r'^v-edt-news$', 'news'),
    (r'^v-giro-(bollettino|consiglio|collezione)$', 'linus'),
    (r'^v-rock-(volume|assolo|playlist)$', 'renard'),
    (r'^v-pranzo-ricetta$', 'gusta'),
    (r'^v-pranzo-sfogo-erika$', 'erika'),
    (r'^v-purcello-chiamata$', 'purcello'),
    (r'^v-aperitivo-regola$', 'tregrazie'),
    (r'^v-battle-dedica$', 'dedica'),
    (r'^v-promo-dediche$', 'dediche'),
    (r'^v-vota', 'vota'),
    (r'^v-spot-visionottica', 'visionottica'),
    (r'^v-ora-', 'ora'),
    (r'^j-pub-', 'pub'),
    (r'^j-', 'jingle'),
    (r'^v-maggie', 'prog:maggie'),
    (r'^v-promo-classifica$', 'prog:classifica'),
    (r'^v-annuncio-(\w+)$', lambda m: 'prog:' + m.group(1)),
]
# parlati del giorno (giorno/...) e classifica (lib/w/classifica...): dal titolo
TITLE_RULES = [
    (r'Stelle di Katiusha', 'oroscopo'),
    (r'meteo', 'meteo'), (r'dedich', 'dediche'), (r'Casco', 'casco'), (r'Linus', 'linus'), (r'Renard', 'renard'),
    (r'Gusta', 'gusta'), (r'Erika', 'erika'), (r'Purcello', 'purcello'), (r'Opossum|Mirco|Sergione', 'opossum'),
    (r'Costa|Miti', 'costamiti'), (r'Grazie|Svetlana|Katiusha|Irina', 'tregrazie'), (r'Gabbah', 'dedica'),
    (r'Maggie', 'prog:maggie'), (r'Classifica', 'prog:classifica'),
]

def key_for(iid, title, prog):
    if iid.startswith('x-'): iid = ORIG.get(iid) or re.sub(r'^x-(tg|giorno|lib-w)-', lambda m: {'tg': 'tg/', 'giorno': 'giorno/', 'lib-w': 'lib/w/'}[m.group(1)], iid) + '.m4a'
    if iid.startswith('tg/'): return 'prog:tg'
    slot = iid
    m = re.match(r'^lib/w/(.+)-\d{4}-\d{2}-\d{2}(-\d+)?\.m4a$', iid)
    if m: slot = m.group(1)
    for pat, k in RULES:
        mm = re.search(pat, slot)
        if mm: return k(mm) if callable(k) else k
    if iid.startswith(('giorno/', 'lib/w/')):
        for pat, k in TITLE_RULES:
            if re.search(pat, title or '', re.I): return k
        return 'prog:' + prog
    return None

def src_of(k):
    if k == 'opossum': k = 'prog:opossum'
    p = os.path.join(PROG, k[5:] + '.jpg') if k.startswith('prog:') else os.path.join(RUB, k + '.jpg')
    return p if os.path.exists(p) else None

def flat_id(iid):
    """L'app Android salva le copertine come cover_<id>.jpg: un id con "/" (tg/..., giorno/..., lib/w/...) non funziona.
    Questi pezzi vanno in onda con un id senza "/" (x-...) e l'audio copiato in lib/<id>.m4a."""
    return 'x-' + re.sub(r'\.m4a$', '', iid).replace('/', '-')

def flatten():
    n = 0
    for f in sorted(glob.glob(os.path.join(R, 'pal', '20*.json'))):
        day = json.load(open(f)); ch = False
        for H in day['hours']:
            for it in H['items']:
                if '/' not in it[0]: continue
                fid = flat_id(it[0]); dst = os.path.join(R, 'lib', fid + '.m4a'); src = os.path.join(R, it[0])
                if not os.path.exists(dst):
                    if not os.path.exists(src): continue
                    shutil.copyfile(src, dst)
                ORIG[fid] = it[0]; it[0] = fid; ch = True; n += 1
        if ch: json.dump(day, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    return n

ORIG = {}
def run():
    nf = flatten()
    want = {}
    for f in sorted(glob.glob(os.path.join(R, 'pal', '20*.json'))):
        for H in json.load(open(f))['hours']:
            for it in H['items']:
                if it[3] == 'song' or it[3] == 'pub' and os.path.exists(os.path.join(SONG, it[0] + '.jpg')): continue
                k = key_for(it[0], it[2], H['prog'])
                s = src_of(k) if k else None
                if s: want[it[0]] = s
    for iid, s in want.items():
        dst = os.path.join(SONG, iid + '.jpg')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(s): shutil.copyfile(s, dst)
    # tolgo le copie dei parlati che non sono più in palinsesto (giorno/, lib/w/, tg/)
    for d in ('giorno', 'lib', 'tg'):
        for f in glob.glob(os.path.join(SONG, d, '**', '*.jpg'), recursive=True):
            iid = os.path.relpath(f, SONG)[:-4]
            if iid not in want: os.remove(f)
    covers = sorted(os.path.relpath(f, SONG)[:-4] for f in glob.glob(os.path.join(SONG, '**', '*.jpg'), recursive=True))
    pj = os.path.join(R, 'pal', 'programmi.json')
    if os.path.exists(pj):
        pr = json.load(open(pj)); pr['covers'] = covers
        json.dump(pr, open(pj, 'w'), ensure_ascii=False)
    print('copertine:', len(want), 'pezzi,', len(covers), 'covers,', nf, 'id senza /')

if __name__ == '__main__':
    run()
