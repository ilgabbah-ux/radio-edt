"""TG del Gabbah: monta il TG del giorno e lo inserisce nel palinsesto alle 7:30, 12:30, 16:30 e 19:30.
Uso: python3 tools/tg.py AAAA-MM-GG voce_notizie.mp3
 - voce_notizie.mp3: la lettura delle notizie (voce ILGABBAH), senza sigle.
Scrive tg/AAAA-MM-GG.m4a e aggiorna pal/AAAA-MM-GG.json (solo le ore 7, 12 e 19, che a quell'ora non sono ancora iniziate)."""
import sys, os, json, subprocess
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
d, voice = sys.argv[1], sys.argv[2]
T=os.path.join(R,'tools','beds'); out=os.path.join(R,'tg',d+'.m4a'); tmp='/tmp/tg_'+d+'.wav'
norm='loudnorm=I=-14.5:TP=-1.5:LRA=11'
# sigla d'apertura + notizie + sigla di chiusura, con la base sotto
subprocess.run(['ffmpeg','-v','error','-y','-i',T+'/tg_in.wav','-i',voice,'-i',T+'/tg_out.wav','-filter_complex',
 '[0:a]aresample=44100,aformat=channel_layouts=stereo,apad=pad_dur=0.6[a];[1:a]aresample=44100,aformat=channel_layouts=stereo,apad=pad_dur=0.6[b];[2:a]aresample=44100,aformat=channel_layouts=stereo[c];[a][b][c]concat=n=3:v=0:a=1,'+norm+',aresample=44100',tmp],check=True)
D=dur(tmp)+2.5
fc=(f"[0:a]adelay=1200|1200,apad=whole_dur={D}[v];[1:a]aresample=44100,aloop=loop=-1:size=2e9,atrim=0:{D},asetpts=N/SR/TB,volume=0.13,afade=t=in:d=0.8,afade=t=out:st={D-2}:d=2[b];[v][b]amix=inputs=2:duration=first:normalize=0")
subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-i',T+'/tg_bed.m4a','-filter_complex',fc,'-ac','2','-ar','44100','-c:a','aac','-b:a','128k','-movflags','+faststart',out],check=True)
L=round(dur(out),2); tgi=['tg/'+d+'.m4a',L,'Il TG del Gabbah','tg']
p=os.path.join(R,'pal',d+'.json'); day=json.load(open(p))
for H in day['hours']:
    if H["h"] not in (7,12,16,19): continue
    its=[i for i in H['items'] if i[3]!='tg']; its=[i[:4] for i in its]   # tolgo un TG vecchio e i tagli
    pos=0; k=0
    while k<len(its) and pos+its[k][1]<=1790: pos+=its[k][1]; k+=1
    if k<len(its) and pos<1700: pos+=its[k][1]; k+=1   # finisce il brano in corso
    new=its[:k]+[tgi]+its[k:]
    acc=0; res=[]
    for it in new:
        if acc>=H['len']: break
        if acc+it[1]>H['len']: it=it+[round(H['len']-acc,2)]
        res.append(it); acc+=it[1] if len(it)<5 else it[4]
    if acc<H['len']-0.05: res[-1]=res[-1][:4]   # (non dovrebbe succedere: le ore sono piene)
    H['items']=res
json.dump(day,open(p,'w'),ensure_ascii=False,separators=(',',':'))
# copertina del TG (img/prog/tg.jpg) per sito, app e Android Auto: copia come img/song/tg/<data>.m4a.jpg e aggiunge l'id alle copertine
import shutil, glob
cd=os.path.join(R,'img','song','tg'); os.makedirs(cd,exist_ok=True)
shutil.copyfile(os.path.join(R,'img','prog','tg.jpg'),os.path.join(cd,d+'.m4a.jpg'))
for f in sorted(glob.glob(os.path.join(cd,'*.m4a.jpg')))[:-3]: os.remove(f)   # tengo solo gli ultimi 3 giorni
pj=os.path.join(R,'pal','programmi.json'); pr=json.load(open(pj))
pr['covers']=sorted(c for c in pr.get('covers',[]) if not c.startswith('tg/'))+sorted('tg/'+os.path.basename(f)[:-4] for f in glob.glob(os.path.join(cd,'*.m4a.jpg')))
json.dump(pr,open(pj,'w'),ensure_ascii=False)
print('TG',out,L,'s inserito in',p)
import importlib.util as _u, os as _o; _s=_u.spec_from_file_location('copertine', _o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'copertine.py')); _m=_u.module_from_spec(_s); _s.loader.exec_module(_m); _m.run()   # copertine dedicate
