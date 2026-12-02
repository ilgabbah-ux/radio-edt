import json,re,sys,os
D=os.path.dirname(os.path.abspath(__file__))
ENG=open(D+'/engine3.js').read()
CSS='''
.carBtn{display:inline-flex;align-items:center;gap:8px;font:700 15px Inter,sans-serif;min-height:44px;padding:0 16px;border-radius:22px;border:1px solid #3a3a42;background:#1b1b20;color:#f1efe9;cursor:pointer}
.carBtn:focus-visible,.car button:focus-visible{outline:3px solid var(--lcd);outline-offset:3px}
#buf{display:block;margin-top:4px;color:var(--lcd);font-size:13px}
.car{position:fixed;inset:0;z-index:50;background:#000;color:#f1efe9;display:grid;grid-template-rows:auto minmax(0,1fr) auto;padding:max(16px,env(safe-area-inset-top)) max(18px,4vw) max(18px,env(safe-area-inset-bottom))}
.car[hidden]{display:none}
.car .cTop{display:flex;justify-content:space-between;align-items:center;font-family:"Share Tech Mono",monospace;color:var(--lcd);font-size:clamp(22px,5vw,40px)}
.car .cMid{display:flex;flex-direction:column;justify-content:center;gap:10px;min-height:0}
.car .cHour{font:700 clamp(16px,3.4vw,24px) Oswald,sans-serif;color:var(--red);text-transform:uppercase;letter-spacing:.04em}
.car .cNow{font:700 clamp(34px,8vw,80px)/1.02 Oswald,sans-serif;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.car .cNext{font-size:clamp(16px,3.4vw,26px);color:#b9b5ad}
.car .cBar{height:8px;background:#222;border-radius:4px;overflow:hidden}.car .cBar i{display:block;height:100%;width:0;background:var(--lcd)}
.car .cBtns{display:grid;grid-template-columns:1fr 1.6fr 1fr;gap:14px;align-items:stretch;margin-top:16px}
.car button{border:0;border-radius:22px;background:#1b1b20;color:#f1efe9;font:700 clamp(22px,5vw,40px) Inter,sans-serif;min-height:clamp(88px,22vh,180px);cursor:pointer}
.car #cPlay{background:var(--red);display:grid;place-items:center}.car #cPlay svg{width:clamp(56px,12vw,110px);height:auto}
.car .cVol{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px}.car .cVol small{font-size:14px;color:#9a968e;font-weight:600}
.car #cExit{min-height:52px;font-size:17px;padding:0 18px;border-radius:26px;background:#1b1b20}
@media (orientation:landscape) and (max-height:520px){.car{grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);grid-template-rows:auto minmax(0,1fr);column-gap:24px}.car .cTop{grid-column:1/-1}.car .cBtns{margin:0;grid-template-columns:1fr 1fr;grid-template-rows:2fr 1fr}.car #cPlay{grid-column:1/-1;grid-row:1}.car #cDn,.car #cUp{grid-row:2}.car button{min-height:0}.car .cNow{font-size:clamp(28px,6vw,48px);-webkit-line-clamp:2}}
body.carMode{overflow:hidden}
.carBtn{white-space:nowrap}.ctl{flex-wrap:wrap}.dedBtn{background:#e2553f;border-color:#e2553f;color:#fff;text-decoration:none;justify-content:center}@media(max-width:700px){.dedBtn{flex:1 1 100%;order:9}}html{scroll-behavior:smooth}@media(max-width:480px){.vol{display:none}}
'''
CAR='''<div class="car" id="car" hidden role="dialog" aria-label="Modalità auto">
  <div class="cTop"><span id="cClock">--:--</span><button id="cExit">Esci</button></div>
  <div class="cMid"><div class="cHour" id="cHour"></div><div class="cNow" id="cNow"></div><div class="cNext" id="cNext"></div><div class="cBar"><i id="cProg"></i></div></div>
  <div class="cBtns"><button id="cDn" class="cVol" aria-label="Abbassa volume">−<small>VOLUME</small></button><button id="cPlay" aria-label="Accendi la radio"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg></button><button id="cUp" class="cVol" aria-label="Alza volume">+<small id="cVolN">10</small></button></div>
</div>
'''
def build(src_path,out_path,variant_js):
    s=open(src_path).read()
    s=s.replace('</style>',CSS+'.sched li .k{white-space:nowrap}</style>',1)
    s=re.sub(r'<button class="knob" id="play"[^>]*><svg id="ico"','<button class="knob" id="play" aria-label="Accendi la radio"><svg',s)
    s=s.replace('<label class="vol">','<button class="carBtn" id="carBtn" type="button">🚗 Modalità auto</button>\n      <a class="carBtn dedBtn" href="#form" onclick="setTimeout(()=>document.getElementById(\'fMsg\').focus(),500)">🎙 Manda una dedica</a>\n      <label class="vol">',1)
    s=re.sub(r'(<p class="hint" id="hint">)(.*?)(</p>)',lambda m:m.group(1)+'Diretta agganciata all’orologio, con un palinsesto vero: programmi, conduttori, segnale orario e TG del Gabbah alle 7:30, 12:30, 16:30 e 19:30.<span id="buf"></span>'+m.group(3),s,flags=re.S)
    s=re.sub(r'<audio id="au"[^>]*></audio>\n?','',s)
    s=s.replace('<footer>',CAR+'  <footer>',1)
    s=s.replace('src="img/A.jpg"','src="img/prog/sveglia.jpg"').replace('>ORA A<','>RADIO EDT<')
    js='<script>\n{\nlet presFn=()=>{};function pres(){presFn()}\n'+ENG+'\n'+variant_js+'\n}\n</script>'
    s=re.sub(r'<script>\n\{.*?\n\}\n</script>',lambda m:js,s,flags=re.S)
    s=re.sub(r'parlati settimana 1[^<]*','palinsesto v3',s)
    assert 'carBtn' in s and 'engine' not in s[:0] and 'id="car"' in s
    open(out_path,'w').write(s); print(out_path,len(s))
import sys
ver=sys.argv[1]
GH=open(D+'/gh_extra.js').read()+'''
if('serviceWorker' in navigator){navigator.serviceWorker.register('sw.js').catch(()=>{})}
const VER='%s';let newV=null;
function chkV(){fetch('version.json?'+Date.now(),{cache:'no-store'}).then(r=>r.json()).then(v=>{if(v.v&&v.v!==VER){newV=v.v;tryReload()}}).catch(()=>{})}
function tryReload(){if(!newV||(on&&new Date().getMinutes()!==0))return;try{if(sessionStorage.getItem('rv')===newV)return;sessionStorage.setItem('rv',newV)}catch(e){}location.reload()}
chkV();setInterval(chkV,300000);setInterval(tryReload,15000);
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')chkV()});window.addEventListener('focus',chkV);'''%ver
build(D+'/gh_index.tpl.html',sys.argv[2],GH)
