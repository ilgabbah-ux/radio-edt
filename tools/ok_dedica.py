"""Filtro dediche (uguale a sito e app): ok(name, msg) -> False per link, lettere a caso, insulti pesanti.
Uso da riga di comando: python3 tools/ok_dedica.py "Nome" "Messaggio"  -> stampa ok / scarta"""
import re, sys
BAD = re.compile(r'\b(negr[oaie]|frocio|froci|ricchion[ei]|terrone|zingar[oaie])\b', re.I)
LINK = re.compile(r'https?:|www\.|\.(com|it|net|org|ru)\b', re.I)
def weird(t):
    w = re.sub(r'[^a-zàèéìòù]', '', t.lower())
    if len(w) < 4: return False
    return bool(re.search(r'[jkwxy]', w) or re.search(r'q(?!u)', w) or re.search(r'[^aeiouàèéìòù]{4,}', w) or re.search(r'([^aeiou])\1[^aeiouàèéìòù]', w))
def ok(name, msg):
    if not (name or '').strip() or not (msg or '').strip(): return False
    t = f'{name} {msg}'
    if LINK.search(t) or BAD.search(t): return False
    toks = [x for x in t.split() if len(re.sub(r'[^a-zA-Zàèéìòù]', '', x)) >= 4]
    return not (toks and all(weird(x) for x in toks))
if __name__ == '__main__':
    print('ok' if ok(sys.argv[1], sys.argv[2]) else 'scarta')
