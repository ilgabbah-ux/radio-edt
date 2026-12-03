"""Rinnova i parlati fissi della settimana (stesse fasce, testi nuovi).
Uso: python3 tools/settimana.py SLOT voce1.mp3 [voce2.mp3 ...]
SLOT = uno di: v-maggie-1 v-maggie-2 v-maggie-3 v-edt-news v-sveglia-colazione v-sveglia-check v-giro-bollettino v-giro-consiglio
 v-giro-collezione v-pranzo-ricetta v-pranzo-sfogo-erika v-opossum-nav v-opossum-quiz v-opossum-mutua v-opossum-riunione
 v-opossum-meteo v-opossum-spesa v-opossum-protettore v-opossum-meccanica v-opossum-foto v-opossum-ritrovo v-opossum-gara v-opossum-salvataggio v-aperitivo-regola
 v-purcello-chiamata v-battle-dedica v-notte-ascolto v-rock-volume v-rock-playlist v-rock-assolo
Monta il parlato con la base del programma in lib/w/<slot>-<data>.m4a e lo registra in tools/settimana.json.
Dopo aver rinnovato gli slot: python3 tools/palinsesto.py 14 --from <domani>."""
import sys,os,json,subprocess,datetime
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
slot=sys.argv[1]; voices=sys.argv[2:]
prog={'maggie':'sveglia','edt':'opossum'}.get(slot.split('-')[1],slot.split('-')[1])
bed=os.path.join(R,'tools','beds',prog+'.m4a')
norm='loudnorm=I=-14.5:TP=-1.5:LRA=11'; ins=[];fc=''
for i,v in enumerate(voices): ins+=['-i',v]; fc+=f'[{i}:a]aresample=44100,aformat=channel_layouts=stereo,apad=pad_dur=0.35[s{i}];'
fc+=''.join(f'[s{i}]' for i in range(len(voices)))+f'concat=n={len(voices)}:v=0:a=1,{norm},aresample=44100[o]'
tmp='/tmp/set_voice.wav'; subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]',tmp],check=True)
D=dur(tmp)+2.6; d=datetime.date.today().isoformat(); os.makedirs(os.path.join(R,'lib','w'),exist_ok=True)
rel=f'lib/w/{slot}-{d}.m4a'
f2=(f"[0:a]adelay=900|900,apad=whole_dur={D}[v];[1:a]aresample=44100,aloop=loop=-1:size=2e9,atrim=0:{D},asetpts=N/SR/TB,volume=0.16,afade=t=in:d=0.8,afade=t=out:st={D-1.8}:d=1.8[b];[v][b]amix=inputs=2:duration=first:normalize=0")
subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-i',bed,'-filter_complex',f2,'-ac','2','-ar','44100','-c:a','aac','-b:a','128k','-movflags','+faststart',os.path.join(R,rel)],check=True)
p=os.path.join(R,'tools','settimana.json'); o=json.load(open(p)) if os.path.exists(p) else {}
o[slot]=[rel,round(dur(os.path.join(R,rel)),2)]; json.dump(o,open(p,'w'),indent=0)
print('ok',slot,o[slot])
