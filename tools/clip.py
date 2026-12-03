"""Monta un parlato del giorno (una o più voci in fila, con la base del programma) e lo mette nel palinsesto.
Uso: python3 tools/clip.py AAAA-MM-GG ORA MINUTO "Titolo" voce1.mp3 [voce2.mp3 ...]
 - ORA 0-23, MINUTO 0-59: il parlato parte alla fine del pezzo in corso a quell'ora (minuto ≥ 2 e ≤ 50).
 - Scrive giorno/AAAA-MM-GG/<n>.m4a e aggiorna pal/AAAA-MM-GG.json senza toccare TG, segnale orario e sigle.
 - Opzione --al-posto-di ID: sostituisce il pezzo ID di quell'ora (es. v-maggie-1) invece di inserire al minuto.
 - Da non usare per ore già passate: chi sta ascoltando salterebbe."""
import sys, os, json, subprocess, glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
args=sys.argv[1:]; REPL=None
if '--al-posto-di' in args: k=args.index('--al-posto-di'); REPL=args[k+1]; del args[k:k+2]
d,H,M,title=args[0],int(args[1]),int(args[2]),args[3]; voices=args[4:]
M=max(2,min(50,M))
BEDS={'notte':'Matrix Enduro - Tensione','sveglia':'S5 Sunset A','giro':'S5 Village A','pranzo':'S5 TeaBreak A','opossum':'EP4 Polvere',
 'aperitivo':'EP4 Chill Bivacco','purcello':'S5 EpicDunes A','battle':'EP4 Gas Aperto'}
p=os.path.join(R,'pal',d+'.json'); day=json.load(open(p)); Hd=[h for h in day['hours'] if h['h']==H][0]
bed=os.path.join(R,'tools','beds',Hd['prog']+'.m4a')
if not os.path.exists(bed): bed=os.path.join(R,'tools','beds','tg_bed.m4a')
norm='loudnorm=I=-14.5:TP=-1.5:LRA=11'
ins=[];fc=''
for i,v in enumerate(voices):
    ins+=['-i',v]; fc+=f'[{i}:a]aresample=44100,aformat=channel_layouts=stereo,apad=pad_dur=0.35[s{i}];'
fc+=''.join(f'[s{i}]' for i in range(len(voices)))+f'concat=n={len(voices)}:v=0:a=1,{norm},aresample=44100[o]'
tmp='/tmp/clip_voice.wav'; subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]',tmp],check=True)
D=dur(tmp)+2.6
os.makedirs(os.path.join(R,'giorno',d),exist_ok=True); n=len(glob.glob(os.path.join(R,'giorno',d,'*.m4a')))+1
rel=f'giorno/{d}/{n}.m4a'; out=os.path.join(R,rel)
f2=(f"[0:a]adelay=900|900,apad=whole_dur={D}[v];[1:a]aresample=44100,aloop=loop=-1:size=2e9,atrim=0:{D},asetpts=N/SR/TB,volume=0.16,afade=t=in:d=0.8,afade=t=out:st={D-1.8}:d=1.8[b];[v][b]amix=inputs=2:duration=first:normalize=0")
subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-i',bed,'-filter_complex',f2,'-ac','2','-ar','44100','-c:a','aac','-b:a','128k','-movflags','+faststart',out],check=True)
L=round(dur(out),2); it=[rel,L,title,'talk']
its=[i[:4] for i in Hd['items']]; pos=0; k=0
if REPL:
    k=[x[0] for x in its].index(REPL); its=its[:k]+[it]+its[k+1:]
else:
    while k<len(its) and pos<M*60: pos+=its[k][1]; k+=1
    its=its[:k]+[it]+its[k:]
res=[];acc=0
for x in its:
    if acc>=Hd['len']: break
    if acc+x[1]>Hd['len']: x=x+[round(Hd['len']-acc,2)]
    res.append(x); acc+=x[1] if len(x)<5 else x[4]
Hd['items']=res
json.dump(day,open(p,'w'),ensure_ascii=False,separators=(',',':'))
open(os.path.join(R,'giorno',d,'titoli.txt'),'a').write(f'{H:02d}:{M:02d} {title}\n')
print('ok',rel,L,'s alle',H,':',M)
import importlib.util as _u, os as _o; _s=_u.spec_from_file_location('copertine', _o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'copertine.py')); _m=_u.module_from_spec(_s); _s.loader.exec_module(_m); _m.run()   # copertine dedicate
