"""«Le Stelle di Katiusha» – l'oroscopo del giorno (rubrica approvata dal Gabbah il 12/12/2026).
Uso: python3 tools/oroscopo.py AAAA-MM-GG /tmp/oroscopo_voce.mp3
 - Monta la voce di Katiusha sulla base lounge anni '70 da TV (tools/beds/oroscopo.m4a: sigla di 2,5 s, poi base bassa, chiusura).
 - Salva giorno/AAAA-MM-GG/oroscopo.m4a e la copia lib/x-giorno-AAAA-MM-GG-oroscopo.m4a (id senza "/").
 - Lo mette nel palinsesto alle 8:40, 12:50, 16:40 e 21:40 (stesso file); salta le ore già passate e quelle dove c'è già.
 - Copertina img/song/<id>.jpg da img/rub/oroscopo.jpg. In Riascolta (sito e app) si trova dal titolo «Le Stelle di Katiusha»."""
import sys, os, json, subprocess, shutil, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TITLE = 'Le Stelle di Katiusha'
ORE = [(8, 40), (12, 50), (16, 40), (21, 40)]
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
d, voice = sys.argv[1], sys.argv[2]
bed = os.path.join(R, 'tools', 'beds', 'oroscopo.m4a')
tmp = '/tmp/oroscopo_voce.wav'
subprocess.run(['ffmpeg','-v','error','-y','-i',voice,'-af','aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-14.5:TP=-1.5:LRA=11,aresample=44100',tmp],check=True)
V = dur(tmp); IN = 2.6; D = IN + V + 3.2
# base lounge anni '70: sigla nei primi 2,4 s, poi bassissima sotto la voce (0.10), poi risale e sfuma alla fine
vol = f"if(lt(t,2.2),0.7,if(lt(t,{IN}),0.7-(t-2.2)/{IN-2.2}*0.6,if(lt(t,{IN+V}),0.10,0.10+(t-{IN+V})*0.18)))"   # base bassa: si sente appena (scelta del Gabbah)
f2 = (f"[0:a]adelay={int(IN*1000)}|{int(IN*1000)},apad=whole_dur={D}[v];"
      f"[1:a]aresample=44100,aformat=channel_layouts=stereo,aloop=loop=-1:size=2e9,atrim=0:{D},asetpts=N/SR/TB,volume='{vol}':eval=frame,afade=t=out:st={D-2.2}:d=2.2[b];"
      f"[v][b]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[o]")
os.makedirs(os.path.join(R, 'giorno', d), exist_ok=True)
rel = f'giorno/{d}/oroscopo.m4a'; out = os.path.join(R, rel)
subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-i',bed,'-filter_complex',f2,'-map','[o]','-ac','2','-ar','44100','-c:a','aac','-b:a','128k','-movflags','+faststart',out],check=True)
iid = f'x-giorno-{d}-oroscopo'
shutil.copyfile(out, os.path.join(R, 'lib', iid + '.m4a'))
cov = os.path.join(R, 'img', 'rub', 'oroscopo.jpg')
if os.path.exists(cov): os.makedirs(os.path.join(R, 'img', 'song'), exist_ok=True); shutil.copyfile(cov, os.path.join(R, 'img', 'song', iid + '.jpg'))
L = round(dur(out), 2); it = [iid, L, TITLE, 'talk']
p = os.path.join(R, 'pal', d + '.json'); day = json.load(open(p)); now = time.time() * 1000
for H, M in ORE:
    Hd = [h for h in day['hours'] if h['h'] == H][0]
    if Hd['t'] + M * 60000 < now: print('ora passata, salto', H, M); continue
    its = [i[:4] for i in Hd['items'] if i[2] != TITLE]
    pos = 0; k = 0
    while k < len(its) and pos < M * 60: pos += its[k][1]; k += 1
    its = its[:k] + [list(it)] + its[k:]
    res = []; acc = 0
    for x in its:
        if acc >= Hd['len']: break
        if acc + x[1] > Hd['len']: x = x + [round(Hd['len'] - acc, 2)]
        res.append(x); acc += x[1] if len(x) < 5 else x[4]
    Hd['items'] = res; print('ok', H, ':', M)
json.dump(day, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
open(os.path.join(R, 'giorno', d, 'titoli.txt'), 'a').write(f'08:40/12:50/16:40/21:40 {TITLE}\n')
print('oroscopo', rel, L, 's')
