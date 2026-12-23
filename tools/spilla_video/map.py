import json,re,difflib
W=json.load(open('/tmp/sv/words.json'))
n=lambda s:re.sub(r'[^a-zàèéìòù0-9]','',s.lower())
def mapping(spot,vid):
    a=[n(w[0]) for w in W[spot]]; b=[n(w[0]) for w in W[vid]]
    P=[]
    for blk in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
        for i in range(blk.size): P.append((W[spot][blk.a+i][1],W[vid][blk.b+i][1]))
    Q=[]
    for p in P:
        if not Q or (p[0]>Q[-1][0]+.05 and p[1]>Q[-1][1]+.05): Q.append(p)
    return Q
