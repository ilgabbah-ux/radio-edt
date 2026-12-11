"""Parlati «lo trovi su Spotify» (11/12/2026, testi approvati dal Gabbah).
Uso: python3 tools/stm_parlati.py /cartella/con/mp3   (svetlana.mp3 costa.mp3 katiusha.mp3 linus.mp3 irina.mp3 angelo.mp3)
Monta ogni voce sulla base del suo programma in lib/v-stm-<voce>.m4a e lo mette in tools/lib_extra.json (una volta al giorno).
Poi: python3 tools/palinsesto.py 14 --from <domani>."""
import sys, os, json, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sys.argv[1]
# voce: (programma, ora, secondo dell'ora, titolo, extra)
P = {
 'linus':    ('giro', 9, 1200, 'Linus: la playlist della radio su Spotify', {}),
 'costa':    ('pranzo', 12, 1200, 'Costa: le canzoni sono anche su Spotify', {}),
 'katiusha': ('opossum', 14, 2100, 'Katiusha: il tasto verde', {}),
 'angelo':   ('opossum', 16, 1200, 'Angelo: salvala su Spotify', {}),
 'svetlana': ('aperitivo', 17, 1200, 'Svetlana: IlGabbah su Spotify', {}),
 'irina':    ('battle', 22, 1200, 'Irina: Christmas Madness Irish in anteprima', {'to': '2026-12-21'}),
}
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
ex_p = os.path.join(R, 'tools', 'lib_extra.json'); ex = json.load(open(ex_p))
ex = [e for e in ex if not e['id'].startswith('v-stm-')]
for v, (prog, h, at, tit, extra) in P.items():
    mp3 = os.path.join(src, v + '.mp3')
    if not os.path.exists(mp3): print('manca', mp3); continue
    tmp = '/tmp/stm_voice.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',mp3,'-af','aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-14.5:TP=-1.5:LRA=11,aresample=44100',tmp],check=True)
    D = dur(tmp) + 2.6; bed = os.path.join(R, 'tools', 'beds', prog + '.m4a'); rel = f'lib/v-stm-{v}.m4a'
    f2 = (f"[0:a]adelay=900|900,apad=whole_dur={D}[v];[1:a]aresample=44100,aloop=loop=-1:size=2e9,atrim=0:{D},asetpts=N/SR/TB,volume=0.16,"
          f"afade=t=in:d=0.8,afade=t=out:st={D-1.8}:d=1.8[b];[v][b]amix=inputs=2:duration=first:normalize=0[o]")
    subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-i',bed,'-filter_complex',f2,'-map','[o]','-ac','2','-ar','44100','-c:a','aac','-b:a','128k','-movflags','+faststart',os.path.join(R,rel)],check=True)
    d = round(dur(os.path.join(R, rel)), 2)
    e = {'id': f'v-stm-{v}', 'title': tit, 'kind': 'talk', 'dur': d, 'prog': prog, 'hour': h, 'at': at, 'nota': 'parlati Spotify 11/12'}
    e.update(extra); ex.append(e); print('ok', rel, d)
json.dump(ex, open(ex_p, 'w'), ensure_ascii=False, indent=1)
