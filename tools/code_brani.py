"""Calcola per ogni brano quanti secondi di coda (sfumata o silenzio finale) possono sovrapporsi al pezzo dopo (campo "xf" in lib_music.json).
Uso: python3 tools/code_brani.py   (rifallo dopo aver aggiunto brani nuovi)"""
import json, subprocess, os, numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p=os.path.join(R,'tools','lib_music.json'); L=json.load(open(p))
def xf(f):
    a=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)
    fr=400; n=len(a)//fr; rms=np.sqrt((a[:n*fr].reshape(n,fr)**2).mean(1))+1e-3
    ref=np.median(rms[rms>np.percentile(rms,20)]); loud=np.where(rms>ref*0.3)[0]   # -10 dB sotto il livello tipico del brano
    if not len(loud): return 0.0
    tail=(n-1-loud[-1])*fr/8000
    return round(float(min(3.0,max(0.0,tail))),2)
for x in L:
    if x['kind']=='song': x['xf']=xf(os.path.join(R,'lib',x['id']+'.m4a'))
json.dump(L,open(p,'w'),ensure_ascii=False,indent=1)
v=[x['xf'] for x in L if x['kind']=='song']; print('brani',len(v),'coda media',round(sum(v)/len(v),2),'s · zero:',sum(1 for t in v if t<0.2))
