# Radio EDT v2: ore da 3600 s esatti (riempitivi + micro-atempo), uscita MP3 96k e AAC 60k
import json, os, subprocess, sys, itertools
os.environ.setdefault('RADIO_BASE','/mnt/user-data/uploads/CLAUDE/')
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'build_hours.py')).read()
exec(src.split("def dur(")[0])                     # HOURS, helpers
exec("def dur("+src.split("def dur(")[1].split("h = sys.argv[1]")[0])  # dur(), render()
CACHE=os.environ.get('RADIO_CACHE','/home/claude/radio/tmp3/'); FC=os.environ.get('RADIO_FILL','/home/claude/radio/v2/fill/'); os.makedirs(FC,exist_ok=True)
O_MP3=os.environ.get('RADIO_MP3','/home/claude/radio/v2/mp3/'); O_AAC=os.environ.get('RADIO_AAC','/home/claude/radio/v2/aac/')
for d in (O_MP3,O_AAC): os.makedirs(d,exist_ok=True)
T=3600.0
def base(h): return h[1:] if h.startswith('X') else h
GEN=[j('JINGLE_01_Gabbah.mp3'),j('JINGLE_02_Gabbah.mp3'),j('JINGLE_04_Gabbah.mp3'),j('JINGLE_12_Gabbah.mp3'),j('JINGLE_13_Gabbah.mp3')]
PUBS=[x for it in HOURS.values() for x in it if x[1].startswith('Pubblicità')]
def rend(item, h=None, i=None):
    k,t,f,b=item
    if h is not None:
        o=f"{CACHE}{h}_{i:02d}.wav"
        if os.path.exists(o): return o
    o=FC+(os.path.basename(f).rsplit('.',1)[0]+('__'+os.path.basename(b).rsplit('.',1)[0] if b else '')).replace(' ','_')+'.wav'
    if not os.path.exists(o): render(0,k,f,b,o)
    return o
def ovl(a,b): return 2.5 if a=='song' and b=='song' else 0.4
def total(items,durs):
    t=sum(durs)
    for i in range(1,len(items)): t-=ovl(items[i-1][0],items[i][0])
    return t
h=sys.argv[1]
orig=HOURS[h]; files=[rend(x,h,i) for i,x in enumerate(orig)]; durs=[dur(x) for x in files]
items=list(orig)
body,bf,bd=items[:-1],files[:-1],durs[:-1]; close,cf,cd=items[-1],files[-1],durs[-1]
if total(items,durs)>T+40:   # troppo lunga: tolgo l'ultimo brano prima della chiusura
    body,bf,bd=body[:-1],bf[:-1],bd[:-1]
have={x[2] for x in body}
if h=='N': pool_h=['A','B','C','D']
else: pool_h=[x for x in (['XA','XB','XC','XD'] if h.startswith('X') else ['A','B','C','D']) if x!=h]
songs=[]
for ph in pool_h:
    for x in HOURS[ph]:
        if x[0]=='song' and 'intro' not in x[1].lower() and 'Extended' not in x[1] and x[2] not in have and x[2] not in {s[2] for s in songs}: songs.append(x)
pubs=[x for x in PUBS if x[2] not in have]; pubs=list({x[2]:x for x in pubs}.values())
gens=[x for x in GEN if x[2] not in have] or GEN
def cur(): return total(body+[close],bd+[cd])
# riempio con brani interi finché manca tanto, intercalando jingle
si=0
while T-cur()>260 and si<len(songs):
    if si%2==0 and gens: g=gens[si//2%len(gens)]; body.append(g); bf.append(rend(g)); bd.append(dur(bf[-1]))
    x=songs[si]; si+=1; body.append(x); bf.append(rend(x)); bd.append(dur(bf[-1]))
# best fit sul resto: al massimo 1 brano + 1 pubblicità + 1 jingle
cands=[]
rs=songs[si:si+12]
for so in [None]+rs:
    for pu in [None]+pubs:
        for g in [None]+gens[:2]:
            add=[x for x in (g,pu,so) if x]
            fs=[rend(x) for x in add]; ds=[dur(x) for x in fs]
            tt=total(body+add+[close],bd+ds+[cd])
            cands.append((abs(tt-T),add,fs,ds))
cands.sort(key=lambda c:c[0]); _,add,fs,ds=cands[0]
body+=add; bf+=fs; bd+=ds
items=body+[close]; files=bf+[cf]; durs=bd+[cd]
raw=total(items,durs); fac=raw/T
assert abs(fac-1)<0.015, (h,raw)
cues=[]; t0=0.0
for i,x in enumerate(items):
    if i>0: t0-=ovl(items[i-1][0],x[0])
    cues.append({'t':round(t0/fac,1),'title':x[1],'kind':x[0]}); t0+=durs[i]
args=['ffmpeg','-y','-loglevel','error']
for x in files: args+=['-i',x]
fc=''; prev='[0:a]'
for i in range(1,len(files)):
    fc+=f"{prev}[{i}:a]acrossfade=d={ovl(items[i-1][0],items[i][0])}:c1=tri:c2=tri[m{i}];"; prev=f'[m{i}]'
fc+=f"{prev}atempo={fac:.6f},atrim=0:{T},apad=whole_dur={T},asplit=2[o1][o2]"
for i in range(1,len(files)): pass
args+=['-filter_complex',fc,
 '-map','[o1]','-c:a','libmp3lame','-b:a','96k','-f','segment','-segment_time','1500','-reset_timestamps','1',f"{O_MP3}ora_{h}_%d.mp3",
 '-map','[o2]','-c:a','aac','-b:a','60k','-f','segment','-segment_time','1500','-segment_format','mp4','-segment_format_options','movflags=+faststart','-reset_timestamps','1',f"{O_AAC}ora_{h}_%d.mp4"]
subprocess.run(args,check=True)
for O,ext in ((O_MP3,'mp3'),(O_AAC,'mp4')):
    parts=sorted(x for x in os.listdir(O) if x.startswith(f'ora_{h}_') and x.endswith(ext))
    json.dump({'hour':h,'total':T,'parts':[{'file':x,'dur':round(dur(O+x),3)} for x in parts],'cues':cues},open(f"{O}ora_{h}.json",'w'),ensure_ascii=False)
print(h,'raw',round(raw,1),'atempo',round(fac,4),'added',[x[1] for x in items if x not in HOURS[h]])
