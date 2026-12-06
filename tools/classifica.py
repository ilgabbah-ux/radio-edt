"""Classifica EDT: i brani più votati con le reazioni dell'app negli ultimi 7 giorni.
1) python3 tools/classifica.py conta            -> stampa la top 5 (con i voti) e scrive tools/classifica_top.json
2) genera le voci (intro + annuncio per ogni posizione dalla 5 alla 1 + chiusura) e poi
   python3 tools/classifica.py monta voce1.mp3 voce2.mp3 ... (7 file in ordine: intro, n5, n4, n3, n2, n1, chiusura)
   -> lib/w/classifica-AAAA-MM-GG-k.m4a e tools/classifica.json, usato da palinsesto.py sabato e domenica 10–11."""
import sys, os, json, glob, subprocess, urllib.request, time, random, datetime
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FB='https://radio-edt-default-rtdb.europe-west1.firebasedatabase.app/reazioni.json'
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
LIB={x['id']:x for x in json.load(open(os.path.join(R,'tools','lib_music.json')))}
if sys.argv[1]=='conta':
    since=int((time.time()-7*86400)*1000)
    r=json.loads(urllib.request.urlopen(FB+f'?orderBy=%22ts%22&startAt={since}',timeout=20).read() or b'null') or {}
    items=[]
    for f in [f for f in sorted(glob.glob(os.path.join(R,'pal','20*.json'))) if os.path.basename(f)[:10]<=datetime.date.today().isoformat()][-8:]:   # solo i giorni già andati in onda (i palinsesti futuri non hanno voti)
        for H in json.load(open(f))['hours']:
            t=H['t']
            for it in H['items']:
                L=(it[4] if len(it)>4 else it[1])*1000; items.append((t,t+L,it)); t+=L
    votes={}
    for v in r.values():
        ts=v.get('ts',0)
        for a,b,it in items:
            if a<=ts<b:
                if it[3]=='song': votes.setdefault(it[0],{'n':0,'e':{}}); votes[it[0]]['n']+=1; votes[it[0]]['e'][v.get('e')]=votes[it[0]]['e'].get(v.get('e'),0)+1
                break
    top=sorted(((k,v) for k,v in votes.items() if not k.startswith(('s-marocco-adventure','s-porco','s-bollo','s-costa-gay','s-speaker'))),key=lambda x:-x[1]['n'])[:5]
    # se i voti non bastano, completo con brani a caso (dichiarato nell'annuncio: "scelti dalla redazione")
    rnd=random.Random(datetime.date.today().isoformat())
    pool=[k for k,x in LIB.items() if x['kind']=='song' and k not in dict(top) and not k.startswith(('s-oggi','s-giro-easy-intro','s-porco','s-bollo','s-costa-gay','s-speaker','s-marocco-adventure'))]
    while len(top)<5:
        k=rnd.choice(pool); pool.remove(k); top.append((k,{'n':0,'e':{}}))
    out=[{'id':k,'title':LIB[k]['title'],'voti':x['n'],'emoji':x['e']} for k,x in top]
    json.dump(out,open(os.path.join(R,'tools','classifica_top.json'),'w'),ensure_ascii=False,indent=1)
    print(json.dumps(out,ensure_ascii=False,indent=1)); print('reazioni lette:',len(r))
else:
    voices=sys.argv[2:]; top=json.load(open(os.path.join(R,'tools','classifica_top.json')))
    assert len(voices)==7, 'servono 7 file: intro, n5, n4, n3, n2, n1, chiusura'
    d=datetime.date.today().isoformat(); os.makedirs(os.path.join(R,'lib','w'),exist_ok=True)
    bed=os.path.join(R,'tools','beds','battle.m4a'); norm='loudnorm=I=-14.5:TP=-1.5:LRA=11'
    clips=[]
    for k,v in enumerate(voices):
        rel=f'lib/w/classifica-{d}-{k}.m4a'; tmp=f'/tmp/clf{k}.wav'
        subprocess.run(['ffmpeg','-v','error','-y','-i',v,'-af',f'aresample=44100,aformat=channel_layouts=stereo,{norm},aresample=44100','-ar','44100',tmp],check=True)
        D=dur(tmp)+2.2
        fc=(f"[0:a]adelay=700|700,apad=whole_dur={D}[v];[1:a]aresample=44100,aloop=loop=-1:size=2e9,atrim=0:{D},asetpts=N/SR/TB,volume=0.18,afade=t=in:d=0.5,afade=t=out:st={D-1.5}:d=1.5[b];[v][b]amix=inputs=2:duration=first:normalize=0")
        subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-i',bed,'-filter_complex',fc,'-ac','2','-ar','44100','-c:a','aac','-b:a','128k','-movflags','+faststart',os.path.join(R,rel)],check=True)
        clips.append([rel,round(dur(os.path.join(R,rel)),2)])
    seq=[[clips[0][0],clips[0][1],'Classifica EDT – si parte!','sigla']]
    for pos,(c,t) in zip([5,4,3,2,1],zip(clips[1:6],reversed(top))):
        seq.append([c[0],c[1],f'Classifica EDT: numero {pos}','talk'])
        x=LIB[t['id']]; seq.append([x['id'],x['dur'],f"#{pos} · {x['title']}",'song'])
    seq.append([clips[6][0],clips[6][1],'Classifica EDT – alla prossima','talk'])
    json.dump({'from':d,'items':seq},open(os.path.join(R,'tools','classifica.json'),'w'),ensure_ascii=False,indent=0)
    print('ok', sum(i[1] for i in seq),'s')
