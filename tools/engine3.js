/* ===== Radio EDT v3: palinsesto del giorno a pezzi singoli, agganciato all'orologio (Europe/Rome) ===== */
const KIND={song:'Brano',talk:'Parlato',jingle:'Jingle',pub:'Pubblicità',ora:'Segnale orario',sigla:'Sigla',tg:'TG'};
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const romeDate=ms=>new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Rome'}).format(new Date(ms));
const hhmm=ms=>new Date(ms).toLocaleTimeString('it-IT',{timeZone:'Europe/Rome',hour:'2-digit',minute:'2-digit'});
const addDays=(d,n)=>{const x=new Date(d+'T12:00:00Z');x.setUTCDate(x.getUTCDate()+n);return x.toISOString().slice(0,10)};
/* giorni caricati -> elenco piatto di pezzi con inizio assoluto */
const DAYS=new Map();let TL=[];
async function loadDay(d){if(DAYS.has(d))return DAYS.get(d);
 for(let k=0;k<=28;k+=7){const f=addDays(d,-k);try{const r=await fetch('pal/'+f+'.json',{cache:'no-cache'});if(!r.ok)continue;const j=await r.json();
  if(k){/* manca il giorno: riuso lo stesso giorno della settimana prima, spostando gli orari */const sh=(new Date(d+'T12:00:00Z')-new Date(f+'T12:00:00Z'));j.hours.forEach(h=>h.t+=sh)}
  DAYS.set(d,j);rebuild();return j}catch(e){}}
 return null}
function rebuild(){const a=[];for(const d of [...DAYS.keys()].sort())for(const H of DAYS.get(d).hours){let t=H.t;H.items.forEach((it,i)=>{const len=(it.length>4?it[4]:it[1])*1000,en=i===H.items.length-1?H.t+H.len*1000:t+len;a.push({id:it[0],dur:it[1],title:it[2],kind:it[3],cut:it.length>4?it[4]:null,st:t,en,prog:H.prog,h:H.h,ht:H.t});t=en})}TL=a}
function idxAt(ms){let lo=0,hi=TL.length-1;if(!TL.length||ms<TL[0].st||ms>=TL[hi].en)return -1;while(lo<hi){const m=(lo+hi+1)>>1;if(TL[m].st<=ms)lo=m;else hi=m-1}return lo}
async function ensure(ms){const d=romeDate(ms);await loadDay(d);if(ms>TL[TL.length-1]?.en-3*3600e3)loadDay(addDays(d,1));}
const urlOf=it=>it.id.includes('/')?it.id:'lib/'+it.id+'.m4a';
let PROGS={},COVERS=new Set();fetch('pal/programmi.json',{cache:'no-cache'}).then(r=>r.json()).then(j=>{PROGS=j.programs||{};COVERS=new Set(j.covers||[]);artP='';tick()}).catch(()=>{});
const coverOf=c=>COVERS.has(c.id)?'img/song/'+c.id+'.jpg':'img/prog/'+c.prog+'.jpg';
const progName=p=>(PROGS[p]&&PROGS[p].name)||p;const progHosts=p=>(PROGS[p]&&PROGS[p].hosts)||'';
/* scorta per le gallerie: i prossimi pezzi scaricati in memoria */
const blobs=new Map();
function want(url){if(blobs.has(url))return blobs.get(url).p;const e={url:null,ok:false};
 e.p=(async()=>{for(let tries=0;tries<30&&on;tries++){try{const r=await fetch(url);if(!r.ok)throw 0;const b=await r.blob();e.url=URL.createObjectURL(b);e.ok=true;showBuf();return e.url}catch(_){await new Promise(r=>setTimeout(r,8000))}}blobs.delete(url);return null})();
 blobs.set(url,e);return e.p}
function prune(keep){for(const[u,e]of blobs)if(!keep.includes(u)){if(e.url)URL.revokeObjectURL(e.url);blobs.delete(u)}}
const srcOf=it=>{const e=blobs.get(urlOf(it));return e&&e.ok?e.url:urlOf(it)};
const P=[new Audio(),new Audio()];P.forEach(a=>{a.preload='auto'});
let duck=1;window.edtDuck=k=>{duck=k;P.forEach(a=>{if(!a._fd)a.volume=vol*duck})};window.edtOn=()=>on;
let lastP='',busy=false,A=0,on=false,ci=-1,vol=1,lastKey='',artP='',retry=null,selH=null;
const act=()=>P[A],sb=()=>P[1-A];
function arm(){const n=TL[ci+1];if(!n)return;const b=sb();b.pause();b.src=srcOf(n);b.load();
 const keep=[urlOf(TL[ci]),urlOf(n)];const n2=TL[ci+2];if(n2)keep.push(urlOf(n2));keep.forEach(u=>want(u));prune(keep)}
async function tune(){clearTimeout(retry);retry=null;busy=true;const now=Date.now();await ensure(now);ci=idxAt(now);if(ci<0){busy=false;fail();return}
 const it=TL[ci],a=act();a.src=srcOf(it);a.volume=vol*duck;const me=ci;
 const go=()=>{try{a.currentTime=Math.max(0,(Date.now()-it.st)/1000)}catch(e){}a.play().then(()=>{busy=false;arm()}).catch(err=>{busy=false;if(err&&err.name==='NotAllowedError'){stop();armGesture()}else fail()})};
 a.addEventListener('loadedmetadata',go,{once:true});a.load();setTimeout(()=>{if(on&&busy&&ci===me){busy=false;fail()}},20000)}
function fail(){if(!on)return;$('nowT').textContent='Segnale perso… riprovo';retry=setTimeout(()=>{retry=null;on&&tune()},5000)}
function fadeOut(a){if(a.paused||a.ended){a.pause();return}a._fd=true;const v0=a.volume,t0=Date.now();const iv=setInterval(()=>{const k=1-(Date.now()-t0)/2800;if(k<=0||!on){clearInterval(iv);a.pause();a._fd=false;a.volume=vol*duck;return}a.volume=Math.max(0,v0*k)},60)}
function advance(){if(!on)return;const nIt=TL[ci+1];if(!nIt){tune();return}ci++;const b=sb(),a=act();A=1-A;fadeOut(a);b.volume=vol*duck;
 const drift=(Date.now()-nIt.st)/1000;if(drift>3){try{b.currentTime=drift}catch(_){}}
 busy=true;b.play().then(()=>{busy=false;setTimeout(arm,a._fd?3000:0);ensure(Date.now())}).catch(()=>tune())}
P.forEach(a=>{a.addEventListener('ended',e=>{if(e.target===act())advance()});a.addEventListener('error',e=>{if(e.target===act()&&on){/* pezzo mancante: salto */setTimeout(advance,500)}});
 a.addEventListener('timeupdate',e=>{const it=TL[ci];if(e.target===act()&&on&&it&&it.cut!=null&&a.currentTime>=it.cut-0.05)advance()})});
function prime(){P.forEach(a=>{if(a.paused&&!a.src){a.src='data:audio/mp3;base64,SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjU4Ljc2LjEwMAAAAAAAAAAAAAAA//tQxAADB8AhSmxhIIEVCSiJrDCQBTcu3UrAIwUdkRgQbFAZC1CQEwTJ9mjRvBA4UOLD8nKVOWfh+UlK3z/177OXrfOdKl7pyn3Xf//WreyTRUoAWgBgkOAGbZHBgG1OF6zM82DWbZaUmMBptgQhGjsyYqc9ae9XFz280948NMBWInljyzsNRFLPWdnZGWrddDsjK1unuSrVN9jJsK8KuQtQCtMBjCEtImISdNKJOopIpBFpNSMbIHCSRpRR5iakjTiyzLhchUUBwCgyKiweBv/7UsQbg8isVNoMPMjAAAA0gAAABEVFGmgqK////9bP/6XCykxBTUUzLjEwMKqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq';a.volume=0;a.play().then(()=>{a.pause();a.volume=vol}).catch(()=>{})}})}
function ui(){document.body.classList.toggle('isOn',on);$('unit').classList.toggle('playing',on);const lbl=on?'Spegni la radio':'Accendi la radio',ico=on?'<path d="M7 5h4v14H7zM13 5h4v14h-4z"/>':'<path d="M8 5v14l11-7z"/>';
 for(const k of ['play','cPlay']){const b=$(k);if(b){b.setAttribute('aria-label',lbl);b.querySelector('svg').innerHTML=ico}}}
function start(){if(on)return;on=true;prime();ui();pres();tune()}
function stop(){on=false;busy=false;clearTimeout(retry);retry=null;P.forEach(a=>a.pause());prune([]);ui();pres();showBuf()}
function setVol(v){vol=Math.min(1,Math.max(0,v));P.forEach(a=>a.volume=vol*duck);$('vol').value=vol;if($('cVolN'))$('cVolN').textContent=Math.round(vol*10)}
$('play').addEventListener('click',()=>on?stop():start());
$('vol').addEventListener('input',e=>setVol(+e.target.value));
function showBuf(){const b=$('buf');if(!b)return;if(!on){b.textContent='';return}const n=TL[ci+1];const ok=n&&blobs.get(urlOf(n))?.ok;b.textContent=ok?'● scorta per le gallerie pronta':'○ sto preparando la scorta per le gallerie…'}
/* scaletta: le fasce del giorno come schede, sotto i pezzi dell'ora scelta */
function dayHours(){const d=romeDate(Date.now());const j=DAYS.get(d);return j?j.hours:[]}
function renderTabs(curProg){const hs=dayHours();const seen=[];hs.forEach(H=>{if(!seen.find(s=>s.p===H.prog&&s.last===H.h-1)){seen.push({p:H.prog,t:H.t,h:H.h,last:H.h})}else seen.find(s=>s.p===H.prog&&s.last===H.h-1).last=H.h});
 $('tabs').innerHTML=seen.map(s=>`<button data-t="${s.t}" aria-pressed="${selH===null?(s.p===curProg&&Date.now()>=s.t&&Date.now()<s.t+(s.last-s.h+1)*3600e3):selH===s.t}"><img src="img/prog/${s.p}.jpg" alt="">${String(s.h).padStart(2,'0')}–${String((s.last+1)%24).padStart(2,'0')} ${esc(progName(s.p))}</button>`).join('')}
$('tabs').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const t=+b.dataset.t;selH=selH===t?null:t;lastKey='';renderAll(true)});
function renderList(force){const now=Date.now(),i=idxAt(now),cur=TL[i];const ht=selH??(cur?cur.ht:null);if(ht===null)return;const key=ht+':'+i;if(!force&&key===lastKey)return;lastKey=key;
 const rows=TL.map((x,k)=>[x,k]).filter(([x])=>x.ht===ht);
 $('list').innerHTML=rows.map(([x,k])=>`<li class="${k===i?'on':k<i?'past':''}"><span class="t">${hhmm(x.st)}</span><span>${esc(x.title)}</span><span class="k">${KIND[x.kind]||''}</span></li>`).join('')}
function renderAll(force){const i=idxAt(Date.now());renderTabs(TL[i]?.prog);renderList(force)}
function marquee(w,s,t){if(s.textContent===t)return;s.textContent=t;const sw=s.offsetWidth,cw=w.clientWidth;w.classList.remove('scroll');if(sw>cw){w.style.setProperty('--d',(cw-sw)+'px');void w.offsetWidth;w.classList.add('scroll')}}
function tick(){const now=Date.now();if(!TL.length||idxAt(now)<0){ensure(now).then(()=>{if(TL.length&&idxAt(Date.now())>=0)tick()});return}
 const i=on&&ci>=0?ci:idxAt(now),c=TL[i],n=TL[i+1];const clock=hhmm(now);
 const lbl=progName(c.prog).toUpperCase();$('hourLbl').textContent=lbl;$('clock').textContent=clock;
 marquee($('now'),$('nowT'),c.title);const nx=on?(n?'Dopo: '+n.title:''):'In onda ora su '+progName(c.prog)+(progHosts(c.prog)?' con '+progHosts(c.prog):'')+(gArmed?' · clicca ovunque per accendere':' · premi play');$('next').textContent=nx;
 const pr=Math.min(100,Math.max(0,(now-c.st)/(c.en-c.st)*100))+'%';$('prog').style.width=pr;
 if($('car')&&!$('car').hidden){$('cClock').textContent=clock;$('cHour').textContent=progName(c.prog);$('cNow').textContent=c.title;$('cNext').textContent=nx;$('cProg').style.width=pr}
 const art=coverOf(c);if(artP!==art){artP=art;$('cover').src=art}if(lastP!==c.prog){lastP=c.prog;selH=null;renderAll(true)}
 if(on&&'mediaSession' in navigator&&navigator.mediaSession.metadata?.title!==c.title){const art=new URL(coverOf(c),location.href).href;navigator.mediaSession.metadata=new MediaMetadata({title:c.title,artist:'Radio EDT · '+progName(c.prog),album:progHosts(c.prog),artwork:[{src:art,sizes:'640x640',type:'image/jpeg'}]})}
 if(on&&!busy&&act().paused&&!act().ended&&!retry)fail();
 showBuf();renderList(false)}
if('mediaSession' in navigator){try{navigator.mediaSession.setActionHandler('play',start);navigator.mediaSession.setActionHandler('pause',stop);navigator.mediaSession.setActionHandler('stop',stop)}catch(e){}}
let lock=null;
async function wake(){try{if('wakeLock' in navigator&&!$('car').hidden&&document.visibilityState==='visible')lock=await navigator.wakeLock.request('screen')}catch(e){}}
function carOpen(){$('car').hidden=false;document.body.classList.add('carMode');wake();try{document.documentElement.requestFullscreen?.().catch(()=>{})}catch(e){}tick()}
function carClose(){$('car').hidden=true;document.body.classList.remove('carMode');try{lock&&lock.release()}catch(e){}lock=null;try{document.fullscreenElement&&document.exitFullscreen()}catch(e){}}
document.addEventListener('visibilitychange',wake);
$('carBtn').addEventListener('click',carOpen);$('cExit').addEventListener('click',carClose);
$('cPlay').addEventListener('click',()=>on?stop():start());
$('cDn').addEventListener('click',()=>setVol(vol-0.1));$('cUp').addEventListener('click',()=>setVol(vol+0.1));
window.__radio={P,get A(){return A},get ci(){return ci},TL:()=>TL,blobs};
/* parte da sola: se il browser blocca l'audio, basta un clic o un tasto qualsiasi */
let gArmed=false;function armGesture(){if(gArmed)return;gArmed=true;$('next').textContent='Clicca ovunque per accendere la radio';
 const g=ev=>{if(ev.target&&ev.target.closest&&ev.target.closest('#play,#cPlay,#vol'))return;document.removeEventListener('pointerdown',g,true);document.removeEventListener('keydown',g,true);gArmed=false;if(!on)start()};
 document.addEventListener('pointerdown',g,true);document.addEventListener('keydown',g,true)}
/* copertine e programmi aggiornati ogni 10 minuti anche con la finestra sempre aperta */
setInterval(()=>{fetch('pal/programmi.json',{cache:'no-cache'}).then(r=>r.json()).then(j=>{PROGS=j.programs||{};COVERS=new Set(j.covers||[])}).catch(()=>{})},600000);
setVol(1);ui();setInterval(tick,1000);ensure(Date.now()).then(()=>{tick();start()});

/* ogni 10 minuti rilegge il palinsesto: le aggiunte dell'ultimo momento (TG, dediche) arrivano anche a chi ascolta già */
async function refreshDays(){let ch=false;const cur=TL[ci];
 for(const d of [...DAYS.keys()]){try{const r=await fetch('pal/'+d+'.json?t='+Date.now(),{cache:'no-store'});if(!r.ok)continue;const j=await r.json();if(JSON.stringify(j)!==JSON.stringify(DAYS.get(d))){DAYS.set(d,j);ch=true}}catch(e){}}
 if(!ch)return;rebuild();if(!cur)return;const k=TL.findIndex(x=>x.st===cur.st&&x.id===cur.id);
 if(k>=0){ci=k;if(on&&!busy)arm()}else if(on)tune()}
setInterval(refreshDays,600000);
