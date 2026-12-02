import json, os, subprocess, sys
H = os.environ.get('RADIO_BASE', os.environ['HOME'] + '/mnt/CLAUDE/')
M = H + 'canzonigabbah/suno/'
S = H + 'Progetti/Radio EDT/brani_suno/'
P = H + 'Progetti/Radio EDT/Parlati settimana 1/'
PT = H + 'Progetti/Radio EDT/' + os.environ.get('RADIO_PARLATI', 'Parlati settimana 1') + '/'
B = H + 'Progetti/Marocco_2026/Marocco_musica/'
X = H + 'Progetti/Matrix EDT/Musica Suno/'
OUT = os.environ.get('RADIO_OUT', H + 'Progetti/Radio EDT/ore/')
TMP = os.environ.get('RADIO_TMP', os.environ['HOME'] + '/radiotmp/')
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)

def s(t, f): return ('song', t, M + f, None)
def su(t, f): return ('song', t, S + f, None)
def j(f, t='Radio EDT'): return ('jingle', t, P + f, None)
def p(t, f, bed): return ('talk', t, PT + f, bed)
def pub(t, f): return ('jingle', t, P + f, None)

HOURS = {
 'A': [su('Oggi Giro Easy – intro 26', 'OGGI GIRO EASY intro 26.mp3'),
       s('Fango senza Pietà', 'Fango senza Pieta.mp3'),
       p('EDT News con Svetlana', '01_EDT_News_Svetlana.mp3', B + 'EP4 Polvere.wav'),
       s('Kick Up the Dust', 'KICK UP THE DUST.mp3'), s('Mud Monster', 'MUD MONSTER (Uptempo Edit).mp3'),
       j('JINGLE_04_Gabbah.mp3'),
       s('Enduro is not a crime!', 'enduro is not a crime!.mp3'), s('Same Blood', '- Same Blood -.mp3'),
       pub('Pubblicità – Sono un endurista semplice', 'PUB_Endurista_Semplice_Svetlana.mp3'),
       s('Costa vs Linus', 'CostaVsLinus.mp3'),
       j('JINGLE_01_Gabbah.mp3'),
       s('The Mud Critter', 'THE MUD CRITTER (Enduro Core).mp3'), s("L'enduro non è reato", 'l_enduro non e reato.mp3'),
       s('Ansia da Colonnina', 'ANSIA DA COLONNINA V3.mp3'),
       p('Il meteo per enduristi con Costa', '02_Meteo_Costa.mp3', B + 'S5 Sunset A.wav'),
       j('JINGLE_09_Costa.mp3'),
       s("L'ultimo e poi andiamo!", 'L’ULTIMO E POI ANDIAMO! (1).mp3'), s('Fibra & Corazón', 'Fibra & Corazón.mp3'),
       s('Leventino 2026', 'Leventino 2026.mp3'), s('Euro Zero Inferno', 'EURO ZERO INFERNO.mp3'),
       s('Suka Suka', 'SUKA SUKA.mp3'),
       su('Bosco Veloce – Giro Easy Cap. 2', 'Bosco Veloce - Giro Easy Cap. 2.m4a'),
       s('Non Voglio Tornare', 'Non Voglio Tornare (Noi Balliamo Ancora).mp3'),
       j('JINGLE_03_Chiusura_Gabbah.mp3')],
 'B': [su('Oggi Giro Easy – intro 26 short', 'OGGI GIRO EASY intro 26 short.m4a'),
       s("Il Re dell'Ignoranza", '_Il Re dell_Ignoranza_.mp3'),
       p('La telefonata in diretta: Angelo', '03_Telefonata_Gabbah_Angelo.mp3', B + 'S5 TeaBreak A.wav'),
       j('JINGLE_10_Angelo.mp3'),
       s("Il Bosco dell'Ignoranza", 'Il Bosco dell_Ignoranza.mp3'), s("I Re dell'Ignoranza 4x4", 'I Re dell_Ignoranza 4x4 rednek version5 (1).mp3'),
       s('Supereroi contro le GEV!', 'Supereroi contro le gev!.mp3'),
       pub('Pubblicità – Fuck the GEV', 'PUB_Fuck_the_GEV_Katiusha.mp3'),
       j('JINGLE_14_Svetlana.mp3'),
       s('EDT Battle – Sergione vs Renard', 'EDT BATTLE - SERGIONE VS RENARD (1).mp3'),
       j('JINGLE_12_Gabbah.mp3'),
       s('Gusta Ranch', 'Gusta ranch FINAL (3).mp3'), s('Gas a martello – Gusta Ranch Reloaded', 'Gas a martello - GUSTA RANCH Reloaded.mp3'),
       s('Ti Fa Male La Gamba? – Trial Team 4x4', 'trial team 4x4  Ti Fa Male La Gamba_ (1) (1).mp3'),
       j('JINGLE_11_Casco.mp3'),
       p('Classifica cadute con il Casco Parlante', '04_Classifica_Casco.mp3', X + 'Matrix Enduro - Tensione.wav'),
       s('Mirco vs Miti', 'mircoVSmiti.mp3'), s('Purcello vs Paletta', 'PurcelloVSPalettafinal.mp3'),
       s('Palettosky', 'Palettosky.mp3'), su('La Ballata di Paletta', 'La ballata di paletta.mp3'),
       su('Giro Easy (Motovigna 2026)', 'Giro Easy (Motovigna 2026) (1).m4a'),
       s('Angelo Potter SKA', 'Angelo potter SKA.mp3'), s('Angelo Potter', '- Angelo potter -.mp3'), s('Angelo', 'ANGELO.mp3'),
       j('JINGLE_03_Chiusura_Gabbah.mp3')],
 'C': [s('Giro Easy – intro 26', 'GIRO EASY intro 26.mp3'),
       j('JINGLE_08_TreGrazie.mp3'),
       s('Prosecco e Spritz', 'PROSECCO E SPRITZ (1).mp3'),
       p('Il meteo per enduristi con Costa', '02_Meteo_Costa.mp3', B + 'S5 Village A.wav'),
       su("Le Ragazze dell'EDT", "Le Ragazze dell'EDT (Prosecco e Spritz).mp3"),
       s('Caldo Africano', 'Caldo Africano (Ci Squaglia).mp3'), s('Che Calor', 'Che Calor.mp3'),
       pub('Pubblicità – Eau de Trail', 'PUB_Eau_de_Trail_Irina.mp3'),
       j('JINGLE_07_Irina.mp3'),
       s('Angelo vs Gabbah', 'AngeloVSgabbah.mp3'),
       j('JINGLE_02_Gabbah.mp3'),
       s('Sardo-disco 2026', 'sardo-disco 2026.mp3'), s('Sardegna, Mare și Haos', 'Sardegna, Mare și Haos.mp3'),
       s('EDT Manele 3', 'EDT manele 3.mp3'),
       p('La telefonata in diretta: Angelo', '03_Telefonata_Gabbah_Angelo.mp3', B + 'EP4 Chill Bivacco.wav'),
       s('Mirco e Gabbah Fest', '🏆 MIRCO E GABBAH FEST.mp3'), s('Mirco e Gabbah – Ci siamo!', 'mirco e gabbah - ci siamo!.mp3'),
       s('Bubi Bubi Dale', 'Bubi Bubi Dale.mp3'), s('Mami lo Spritz!', 'Mami lo Spritz!.mp3'),
       j('JINGLE_06_Katiusha.mp3'),
       su('Brindisi Easy – Giro Easy Cap. 4', 'Brindisi Easy - Giro Easy Cap. 4.mp3'),
       s('Disgelo Dance', 'DISGELO DANCE (Il Ballo del Tassello) radio edit (1).mp3'),
       s('Ciao Bela (Sensa Dopie)', 'Ciao Bela (Sensa Dopie).mp3'), s('Mirco e Gabbah Fest Edition', 'MIRCO E GABBAH FEST EDITION (1).mp3'),
       s('EDT Manele 4', 'EDT manele 4.mp3'),
       j('JINGLE_03_Chiusura_Gabbah.mp3')],
 'D': [s('Giro Easy Extended', 'GIRO EASY EXTENDED (1).mp3'),
       s('Palincana', 'Palincana.mp3'),
       j('JINGLE_18_Deserto_Svetlana.mp3'),
       p('Racconto dal deserto – Marocco', '05_Racconto_Deserto.mp3', B + 'Marocco Adventure - Mare di Dune.mp3'),
       s('Frattura Easy!', 'FRATTURA EASY!.mp3'), s('Da Domani!', 'DA DOMANI V2.mp3'), s('Vai Ciccio', 'ILGABBAH  -  Vai Ciccio.mp3'),
       j('JINGLE_15_TrialTeam_Gabbah.mp3'),
       pub('Pubblicità – FAN Q LO, Trial Team 4x4', 'PUB_FANQLO_Gabbah.mp3'),
       s('Stan del Gabbah (Sad to Mad)', 'STAN DEL GABBAH (Sad to Mad).mp3'),
       j('JINGLE_13_Gabbah.mp3'),
       ('song', 'Marocco Adventure – Dune Run', B + 'Marocco Adventure - Dune Run.wav', None),
       ('song', 'Marocco Adventure – Benzina e Kasbah', B + 'Marocco Adventure - Benzina e Kasbah.mp3', None),
       s('La Solitudine (della T7)', 'La Solitudine (della T7).mp3'), s('Camomilla Vibes', 'Camomilla Vibes (Gabbah Family).mp3'),
       j('JINGLE_05_Svetlana.mp3'),
       p('EDT News con Svetlana', '01_EDT_News_Svetlana.mp3', B + 'S5 EpicDunes A.wav'),
       s('Mamma ho detto no!', 'MAMMA HO DETTO NO! (Generazione Social 2026).mp3'), s('Hackerato', 'Hackerato.mp3'),
       s('Orto bio!!', 'Orto bio!!.mp3'), s('Quanto Costa?', 'QUANTO COSTA,_.mp3'),
       su("La Fossa dell'Ippopotamo", "La Fossa Dell'Ippopotamo.mp3"),
       s('Lulù (Che fastidio)', 'Lulu (Che fastidio).mp3'),
       ('song', 'Marocco Adventure – Dune Run (B)', B + 'S5 DuneRun A.wav', None),
       ('song', 'Marocco Adventure – Gas Aperto', B + 'EP4 Gas Aperto.wav', None),
       j('JINGLE_03_Chiusura_Gabbah.mp3')],
}

HOURS['N'] = [j('JINGLE_16_NotteIgnorante_Gabbah.mp3'),
   su('Valkyrie Kick', 'VALKYRIE KICK.m4a'), su('Hell Can Wait', 'HELL CAN WAIT.mp3'),
   s('Ethereal Hammer', 'ETHEREAL HAMMER.mp3'), s('Porco Dio!', 'Porco Dio! (2).mp3'),
   j('JINGLE_12_Gabbah.mp3'),
   s('Speaker Test', 'SPEAKER TEST.mp3'), s('Bollo addio! Pieno? Porco Dio!', 'BOLLO ADDIO! PIENO_ PORCO DIO! (1).mp3'),
   s('Costa Gay', 'COSTA GAY.mp3'), s('Halloween (Trial Team Night)', 'HALLOWEEN (Trial Team Night).mp3'),
   j('JINGLE_13_Gabbah.mp3'),
   s('Gas a martello – Gusta Ranch Reloaded', 'Gas a martello - GUSTA RANCH Reloaded.mp3'), s('Fango senza Pietà', 'Fango senza Pieta.mp3'),
   s('Mud Monster', 'MUD MONSTER (Uptempo Edit).mp3'), s('The Mud Critter', 'THE MUD CRITTER (Enduro Core).mp3'),
   s('Euro Zero Inferno', 'EURO ZERO INFERNO.mp3'),
   j('JINGLE_04_Gabbah.mp3'),
   s("I Re dell'Ignoranza 4x4", 'I Re dell_Ignoranza 4x4 rednek version5 (1).mp3'), s('Supereroi contro le GEV!', 'Supereroi contro le gev!.mp3'),
   s('Kick Up the Dust', 'KICK UP THE DUST.mp3'), s('Hackerato', 'Hackerato.mp3'),
   j('JINGLE_16_NotteIgnorante_Gabbah.mp3')]
XM = {'A': s('Jingle Brap!', 'JINGLE BRAP!.mp3'), 'B': s('All I Want for Xmas is EDT', 'ALL I WANT FOR XMAS IS EDT (7).mp3'),
      'C': s('Christmas Madness', 'christmas madness (1).mp3'), 'D': s('Jingle Brap!', 'JINGLE BRAP!.mp3')}
for k in 'ABCD':
    HOURS['X'+k] = HOURS[k][:1] + [j('JINGLE_17_Natale_Gabbah.mp3'), XM[k]] + HOURS[k][1:]

def dur(f):
    return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip())

def render(i, kind, path, bed, out):
    norm = 'loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100'
    if kind == 'talk':
        d = dur(path) + 2.0
        fc = (f"[0:a]{norm},adelay=800|800,apad=whole_dur={d}[v];"
              f"[1:a]aloop=loop=-1:size=2e9,atrim=0:{d},asetpts=N/SR/TB,{norm},volume=0.18,afade=t=in:d=1,afade=t=out:st={d-2}:d=2[b];"
              f"[v][b]amix=inputs=2:duration=first:normalize=0")
        cmd = ['ffmpeg','-y','-loglevel','error','-i',path,'-i',bed,'-filter_complex',fc,'-ac','2','-ar','44100',out]
    else:
        d = dur(path)
        fade = ''
        cmd = ['ffmpeg','-y','-loglevel','error','-i',path,'-af',norm+fade,'-ac','2','-ar','44100',out]
    subprocess.run(cmd, check=True)

h = sys.argv[1]
items = HOURS[h]
for _,t,f,b in items:
    for x in [f]+([b] if b else []):
        if not os.path.exists(x): print('MISSING', x); sys.exit(1)
cues=[]; files=[]; durs=[]; kinds=[]
for i,(k,t,f,b) in enumerate(items):
    o = f"{TMP}{h}_{i:02d}.wav"
    if not os.path.exists(o): render(i,k,f,b,o)
    files.append(o); durs.append(dur(o)); kinds.append(k)
ov=[0.0]
for i in range(1,len(files)):
    ov.append(2.5 if kinds[i-1]=='song' and kinds[i]=='song' else 0.4)
t0=0.0
for i,(k,t,f,b) in enumerate(items):
    if i>0: t0-=ov[i]
    cues.append({'t':round(t0,1),'title':t,'kind':k}); t0+=durs[i]
args=['ffmpeg','-y','-loglevel','error']
for x in files: args+=['-i',x]
fc=''; prev='[0:a]'
for i in range(1,len(files)):
    out=f'[m{i}]' if i<len(files)-1 else '[out]'
    fc+=f"{prev}[{i}:a]acrossfade=d={ov[i]}:c1=tri:c2=tri{out};"; prev=out
args+=['-filter_complex',fc.rstrip(';'),'-map','[out]','-c:a','aac','-b:a','64k','-f','segment','-segment_time','1500','-segment_format','mp4','-segment_format_options','movflags=+faststart','-reset_timestamps','1',f"{OUT}ora_{h}_%d.m4a"]
subprocess.run(args,check=True)
parts=sorted(x for x in os.listdir(OUT) if x.startswith(f'ora_{h}_') and x.endswith('.m4a'))
json.dump({'hour':h,'total':round(t0,1),'parts':[{'file':x,'dur':round(dur(OUT+x),2)} for x in parts],'cues':cues},open(f"{OUT}ora_{h}.json",'w'),ensure_ascii=False)
print(h,'OK',round(t0/60,1),'min',parts)
