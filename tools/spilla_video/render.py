import sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/tmp/svw')
from map import mapping, W, n
FW,FH,FPS=1280,720,25
ANTON='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'; BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'; DJB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
YEL=(255,214,0);RED=(225,30,40);WHITE=(245,242,235);GREY=(120,120,120)
PIN=Image.open('/tmp/sv/pin.webp').convert('RGBA')
F=lambda p,s:ImageFont.truetype(p,s)
def ctext(d,x,y,w,t,f,fill): d.text((x+(w-d.textlength(t,font=f))/2,y),t,font=f,fill=fill)
def background():
    yy,xx=np.mgrid[0:FH,0:FW]; r=np.hypot((xx-FW/2)/FW,(yy-FH/2)/FH); g=np.zeros((FH,FW,3),np.float32)
    g[...,0]=40*(1-r);g[...,1]=8*(1-r);g[...,2]=10*(1-r); return Image.fromarray(np.clip(g+12,0,255).astype(np.uint8))
def panels(cx0,cx1,mode,hl):
    im=background();d=ImageDraw.Draw(im);lw=cx0
    p=PIN.resize((min(300,lw-60),)*2,Image.LANCZOS); im.paste(p,((lw-p.width)//2,70),p); y=70+p.height+20
    ctext(d,0,y,lw,'SPILLA',F(ANTON,34),WHITE); ctext(d,0,y+44,lw,'VERY IGNORANT PERSON',F(ANTON,34),YEL)
    d.rounded_rectangle(((lw-270)//2,y+104,(lw+270)//2,y+152),10,fill=RED); ctext(d,0,y+108,lw,'SOLO 40 · IN REGALO',F(ANTON,32),WHITE)
    rx,rw=cx1+24,FW-cx1-48
    if mode=='richiamo':
        d.rounded_rectangle((rx,60,rx+rw,140),12,fill=RED); ctext(d,rx,74,rw,'IL RICHIAMO È ADESSO!',F(ANTON,36),WHITE)
        ctext(d,rx,175,rw,'Manda una DEDICA',F(BOLD,30),WHITE); ctext(d,rx,215,rw,'con scritto:',F(BOLD,26),GREY)
        d.rounded_rectangle((rx,260,rx+rw,340),12,outline=YEL,width=4); ctext(d,rx,268,rw,'SIIII COSÌ SI FA!',F(ANTON,46),YEL)
        ctext(d,rx,380,rw,'HAI 5 MINUTI',F(ANTON,64),WHITE); ctext(d,rx,480,rw,'Chi lo scrive in tempo',F(BOLD,26),WHITE); ctext(d,rx,515,rw,'vince la spilla!',F(BOLD,26),WHITE)
        ctext(d,rx,600,rw,'Dediche: sito e app Radio EDT',F(BOLD,20),GREY); return im
    ctext(d,rx,40,rw,'COME SI VINCE',F(ANTON,48),WHITE)
    boxes=[('1','GIRO EASY',['Fai 100 voli dalla moto','il gioco ti dà un codice:','mandalo al Gabbah su WhatsApp']),('2','RADIO EDT',['Quando passa il richiamo','manda una dedica con scritto','"SIIII COSÌ SI FA!"','entro 5 minuti'])]
    y=130
    for i,(num,tit,lines) in enumerate(boxes,1):
        on=hl==i;h=60+34*len(lines)+16
        d.rounded_rectangle((rx,y,rx+rw,y+h),14,fill=(40,30,0) if on else (24,24,28),outline=YEL if on else (70,70,70),width=5 if on else 2)
        d.ellipse((rx+16,y+12,rx+62,y+58),fill=YEL if on else GREY); ctext(d,rx+16,y+10,46,num,F(ANTON,32),(0,0,0)); d.text((rx+78,y+10),tit,font=F(ANTON,36),fill=YEL if on else WHITE)
        for k,ln in enumerate(lines):
            fs=24
            while d.textlength(ln,font=F(BOLD,fs))>rw-36: fs-=1
            d.text((rx+20,y+64+34*k),ln,font=F(BOLD,fs),fill=(YEL if ln[0]=='"' else WHITE) if on else (170,170,170))
        y+=h+26
        if i==1: ctext(d,rx,y-22,rw,'OPPURE',F(ANTON,26),RED); y+=14
    return im
K1={'giro','easy','voli','gioco','codice','whatsapp','moto','giroeasy','volte'}
K2={'radio','richiamo','dedica','minuti','quarto','ascolta','ascolti','senti','orario','rintiamo','ritiamo'}
def highlights(spot):
    ev=[(s,1 if n(w) in K1 else 2) for w,s,e in W[spot] if n(w) in K1|K2]
    def at(t):
        h=0
        for s,v in ev:
            if s<=t+.2:h=v
        return h
    return at
def interp(Q,t):
    if t<=Q[0][0]: return Q[0][1]-(Q[0][0]-t)
    for (a,b),(c,d) in zip(Q,Q[1:]):
        if t<=c: return b+(d-b)*(t-a)/(c-a)
    return Q[-1][1]+(t-Q[-1][0])
# correzione delle scritte "15 minuti" dentro i video verticali: (inizio scena radio, inizio scena dedica, fine)
FA={'s_gabbah':(20.3,24.84,29.9),'s_katiusha':(15.18,19.72,24.58),'s_linus':(10.78,15.32,19.9)}
REF=cv2.imread('/tmp/sv/a1.png')[640:690,50:330]
def fix(fr,src,pos):
    A,B,E=FA[src]; t=pos/FPS
    if not A<=t<=E: return fr
    im=Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(im); hit=False
    if t<B+.05 and cv2.matchTemplate(fr[640:690,50:330],REF,cv2.TM_CCOEFF_NORMED)[0,0]>.8:
        d.rectangle((56,652,330,682),fill=tuple(int(v) for v in fr[690,300][::-1])); d.text((60,657),'Hai 5 minuti per la dedica',font=F(DJB,16),fill=(226,205,130)); hit=True
    y=fr[850:895,218:322].astype(int)
    if t>=B-.05 and ((y[...,2]>170)&(y[...,1]<90)).mean()>.35:
        l=max(0,300-40*(t-B)); d.rectangle((216,844,323,906),fill=(222,32,38)); ctext(d,216,842,107,'%02d:%02d'%(l//60,l%60),F(ANTON,42),(255,255,255)); hit=True
    z=fr[674:680,84:456].astype(int)
    if t>=B-.05 and ((z[...,2]>90)&(z[...,1]>70)&(z[...,0]<90)).mean()>.6:
        d.rectangle((46,660,494,745),fill=tuple(int(v) for v in fr[760,60][::-1])); d.rectangle((88,669,452,730),fill=(253,207,20)); ctext(d,88,668,364,'DEDICA ENTRO 5 MINUTI',F(ANTON,40),(8,8,8)); hit=True
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR) if hit else fr
def render(k,spot,vid,src,crop):
    audio=f'/home/claude/sp/out/{spot}.m4a' if k!='svetlana' else f'/home/claude/sp/{spot}.m4a'
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',audio],capture_output=True,text=True).stdout)
    Q=ANG if k=='angelo' else mapping(spot,vid); cap=cv2.VideoCapture(f'/tmp/sv/{src}.mp4'); N=int(cap.get(7)); sh=int(960*crop); cw=round(540*FH/sh)//2*2; cx0=(FW-cw)//2;cx1=cx0+cw
    cache={};hl=highlights(spot);mode='richiamo' if k=='richiamo' else 'steps'
    def pan(h):
        if h not in cache: cache[h]=cv2.cvtColor(np.array(panels(cx0,cx1,mode,h)),cv2.COLOR_RGB2BGR)
        return cache[h]
    out=f'/home/claude/sp/video/Spilla VIP radio 5 min - {k}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{FW}x{FH}','-r',str(FPS),'-i','-','-i',audio,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','27','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',out],stdin=subprocess.PIPE)
    pos,fr=-1,None
    for i in range(int(dur*FPS)+1):
        t=i/FPS; tgt=max(pos,min(N-1,max(0,round(interp(Q,t)*FPS))))
        while pos<tgt:
            ok,f=cap.read();pos+=1
            if not ok:break
            fr=f
        img=pan(0 if mode=='richiamo' else hl(t)).copy(); img[:,cx0:cx1]=cv2.resize(fix(fr,src,pos)[:sh],(cw,FH),interpolation=cv2.INTER_AREA)
        img[:,cx0-3:cx0]=(0,214,255); img[:,cx1:cx1+3]=(0,214,255); p.stdin.write(img.tobytes())
    p.stdin.close();p.wait();print(k,round(dur,2),len(Q),flush=True)
ANG=[(0,0.3),(5.6,5.9),(5.8,11.12),(7.35,13.22),(7.45,20.6),(9.4,24.6),(9.5,24.9),(11.9,29.0),(12.0,32.52),(14.1,34.52)]
G=('v_gabbah','s_gabbah')
J={'gabbah':('p-pub-spilla-gabbah',*G,1.),'katiusha':('p-pub-spilla-katiusha','v_katiusha','s_katiusha',1.),'linus':('p-pub-spilla-linus','v_linus','s_linus',1.),'svetlana':('p-pub-spilla-svetlana',*G,.78),'angelo':('p-pub-spilla-angelo',*G,.78),'richiamo':('j-spilla-richiamo',*G,.78)}
for k in sys.argv[1:]: render(k,*J[k])
