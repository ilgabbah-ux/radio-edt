/* ===== Radio EDT v2: ore agganciate all'orologio, doppio lettore senza pause, scorta offline ===== */
const SETS={day:['A','B','C','D'],xmas:['XA','XB','XC','XD'],night:['N']};
const NAMES={A:'Giro Easy',B:'Ignoranza & Battle',C:'Festa',D:'Il GaBbAH & Deserto',N:'Notte Ignorante',XA:'Giro Easy · Natale',XB:'Ignoranza · Natale',XC:'Festa · Natale',XD:'Deserto · Natale'};
const COVER={A:'A',B:'B',C:'C',D:'D',N:'N',XA:'X',XB:'X',XC:'X',XD:'X'};
const KIND={song:'Brano',talk:'Parlato',jingle:'Jingle'};
const EPOCH=Date.UTC(2026,11,1,0,0,0);
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const mmss=x=>{x=Math.max(0,Math.floor(x));return Math.floor(x/60)+':'+String(x%60).padStart(2,'0')};
/* quale ora va in onda in un certo momento: ogni ora dell'orologio ha la sua */
function hourAt(ms){const d=new Date(ms),h=d.getHours();const start=new Date(d);start.setMinutes(0,0,0);
 if(h>=23||h<6)return{id:'N',start:+start};const ids=d.getMonth()===11?SETS.xmas:SETS.day;
 const n=Math.floor((+start-EPOCH)/3600000);return{id:ids[((n%4)+4)%4],start:+start}}
function partAt(id,off){const ps=S[id].parts;let st=0;for(let i=0;i<ps.length;i++){if(off<st+ps[i][1]||i===ps.length-1)return{pi:i,inner:Math.max(0,off-st),st};st+=ps[i][1]}}
function cueIdx(h,off){let k=0;for(let i=0;i<h.cues.length;i++)if(h.cues[i][0]<=off)k=i;return k}
/* scorta: i pezzi audio vengono scaricati interi in memoria, così in galleria si continua ad ascoltare */
const blobs=new Map();
function want(url){if(blobs.has(url))return blobs.get(url).p;const e={url:null,ok:false};
 e.p=(async()=>{for(let tries=0;tries<60&&on;tries++){try{const r=await fetch(url);if(!r.ok)throw 0;const b=await r.blob();e.url=URL.createObjectURL(b);e.ok=true;showBuf();return e.url}catch(_){await new Promise(r=>setTimeout(r,10000))}}blobs.delete(url);return null})();
 blobs.set(url,e);return e.p}
function prune(keep){for(const[u,e]of blobs)if(!keep.includes(u)){if(e.url)URL.revokeObjectURL(e.url);blobs.delete(u)}}
const urlOf=slot=>'a/'+S[slot.id].parts[slot.pi][0];
const srcOf=slot=>{const e=blobs.get(urlOf(slot));return e&&e.ok?e.url:urlOf(slot)};
function nextSlot(s){if(s.pi<S[s.id].parts.length-1)return{id:s.id,start:s.start,pi:s.pi+1};const h=hourAt(s.start+3600000+1000);return{id:h.id,start:h.start,pi:0}}
function slotStart(s){let st=0;for(let i=0;i<s.pi;i++)st+=S[s.id].parts[i][1];return s.start+st*1000}
/* due lettori: uno suona, l'altro è già pronto col pezzo dopo */
const P=[new Audio(),new Audio()];P.forEach(a=>{a.preload='auto';a.crossOrigin='anonymous'});
let busy=false,A=0,on=false,cur=null,nxt=null,vol=1,view=null,lastCue='',artId='',retry=null;
const act=()=>P[A],sb=()=>P[1-A];
function arm(){nxt=nextSlot(cur);const b=sb();b.pause();b.src=srcOf(nxt);b.load();
 want(urlOf(nxt)).then(u=>{if(u&&on&&nxt&&urlOf(nxt)&&sb().src!==u&&sb().paused&&sb().currentTime===0){sb().src=u;sb().load()}});
 prune([urlOf(cur),urlOf(nxt)])}
function tune(){clearTimeout(retry);retry=null;busy=true;const now=Date.now(),h=hourAt(now),p=partAt(h.id,(now-h.start)/1000);cur={id:h.id,start:h.start,pi:p.pi};
 const a=act();a.src=srcOf(cur);a.volume=vol;const go=()=>{const t=(Date.now()-slotStart(cur))/1000;try{a.currentTime=Math.max(0,t)}catch(e){}a.play().then(()=>{busy=false;want(urlOf(cur));arm()}).catch(err=>{busy=false;if(err&&err.name==='NotAllowedError')stop();else fail()})};
 a.addEventListener('loadedmetadata',go,{once:true});a.load();const me=cur;setTimeout(()=>{if(on&&busy&&cur===me){busy=false;fail()}},20000)}
function fail(){if(!on)return;$('nowT').textContent='Segnale perso… riprovo';retry=setTimeout(()=>{retry=null;on&&tune()},5000)}
function onEnded(e){if(!on||e.target!==act())return;cur=nxt;const b=sb();A=1-A;b.volume=vol;
 const drift=(Date.now()-slotStart(cur))/1000;if(drift>4){try{b.currentTime=drift}catch(_){}}
 busy=true;b.play().then(()=>{busy=false;arm()}).catch(()=>tune())}
P.forEach(a=>{a.addEventListener('ended',onEnded);a.addEventListener('error',e=>{if(e.target===act())fail()})});
function prime(){P.forEach(a=>{if(a.paused&&!a.src){a.src='data:audio/mp3;base64,SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjU4Ljc2LjEwMAAAAAAAAAAAAAAA//tQxAADB8AhSmxhIIEVCSiJrDCQBTcu3UrAIwUdkRgQbFAZC1CQEwTJ9mjRvBA4UOLD8nKVOWfh+UlK3z/177OXrfOdKl7pyn3Xf//WreyTRUoAWgBgkOAGbZHBgG1OF6zM82DWbZaUmMBptgQhGjsyYqc9ae9XFz280948NMBWInljyzsNRFLPWdnZGWrddDsjK1unuSrVN9jJsK8KuQtQCtMBjCEtImISdNKJOopIpBFpNSMbIHCSRpRR5iakjTiyzLhchUUBwCgyKiweBv/7UsQbg8isVNoMPMjAAAA0gAAABEVFGmgqK////9bP/6XCykxBTUUzLjEwMKqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq';a.volume=0;a.play().then(()=>{a.pause();a.volume=vol}).catch(()=>{})}})}
function ui(){document.body.classList.toggle('isOn',on);$('unit').classList.toggle('playing',on);const lbl=on?'Spegni la radio':'Accendi la radio',ico=on?'<path d="M7 5h4v14H7zM13 5h4v14h-4z"/>':'<path d="M8 5v14l11-7z"/>';
 for(const k of ['play','cPlay']){const b=$(k);if(b){b.setAttribute('aria-label',lbl);b.querySelector('svg').innerHTML=ico}}}
function start(){if(on)return;on=true;prime();ui();pres();tune()}
function stop(){on=false;busy=false;clearTimeout(retry);retry=null;P.forEach(a=>a.pause());prune([]);ui();pres();showBuf()}
function setVol(v){vol=Math.min(1,Math.max(0,v));P.forEach(a=>a.volume=vol);$('vol').value=vol;if($('cVolN'))$('cVolN').textContent=Math.round(vol*10)}
$('play').addEventListener('click',()=>on?stop():start());
$('vol').addEventListener('input',e=>setVol(+e.target.value));
function showBuf(){const b=$('buf');if(!b)return;if(!on){b.textContent='';return}const ok=nxt&&blobs.get(urlOf(nxt))?.ok;b.textContent=ok?'● scorta per le gallerie pronta':'○ sto preparando la scorta per le gallerie…'}
/* stato per lo schermo */
function liveSlot(){if(on&&cur)return{id:cur.id,off:(slotStart(cur)-cur.start)/1000+(act().currentTime||0)};const now=Date.now(),h=hourAt(now);return{id:h.id,off:(now-h.start)/1000}}
function renderTabs(id){const ids=id==='N'?['N']:id.startsWith('X')?SETS.xmas:SETS.day;$('tabs').innerHTML=ids.map(i=>`<button data-i="${i}" aria-pressed="${i===(view??id)}"><img src="img/${COVER[i]}.jpg" alt="">${esc(NAMES[i])}</button>`).join('')}
$('tabs').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const i=b.dataset.i;view=i===artId?null:i;renderTabs(artId);renderList(true)});
function renderList(force){const L=liveSlot(),id=view??L.id,h=S[id];const k=id===L.id?cueIdx(h,L.off):-1;const key=id+k;if(!force&&key===lastCue)return;lastCue=key;
 const hs=new Date(hourAt(Date.now()).start).getHours();const lbl=t=>id===L.id?String(hs).padStart(2,'0')+':'+String(Math.floor(t/60)).padStart(2,'0'):mmss(t);
 $('list').innerHTML=h.cues.map((c,i)=>`<li class="${i===k?'on':i<k?'past':''}"><span class="t">${lbl(c[0])}</span><span>${esc(c[1])}</span><span class="k">${KIND[c[2]]}</span></li>`).join('')}
function marquee(w,s,t){if(s.textContent===t)return;s.textContent=t;const sw=s.offsetWidth,cw=w.clientWidth;w.classList.remove('scroll');if(sw>cw){w.style.setProperty('--d',(cw-sw)+'px');void w.offsetWidth;w.classList.add('scroll')}}
function tick(){const L=liveSlot(),h=S[L.id],k=cueIdx(h,L.off),c=h.cues[k];
 const nh=S[hourAt(Date.now()+3600000).id],n=h.cues[k+1]||nh.cues[0],end=h.cues[k+1]?h.cues[k+1][0]:h.total;
 const clock=new Date().toLocaleTimeString('it-IT',{hour:'2-digit',minute:'2-digit'});
 $('hourLbl').textContent=NAMES[L.id].toUpperCase();$('clock').textContent=clock;
 marquee($('now'),$('nowT'),c[1]);const nx=on?'Dopo: '+n[1]:'In onda ora · premi play per ascoltare';$('next').textContent=nx;
 const pr=Math.min(100,Math.max(0,(L.off-c[0])/(end-c[0])*100))+'%';$('prog').style.width=pr;
 if($('car')&&!$('car').hidden){$('cClock').textContent=clock;$('cHour').textContent=NAMES[L.id];$('cNow').textContent=c[1];$('cNext').textContent=nx;$('cProg').style.width=pr}
 if(artId!==L.id){artId=L.id;$('cover').src='img/'+COVER[L.id]+'.jpg';view=null;renderTabs(L.id);renderList(true)}
 if(on&&'mediaSession' in navigator&&navigator.mediaSession.metadata?.title!==c[1]){const art=new URL('img/'+COVER[L.id]+'.jpg',location.href).href;navigator.mediaSession.metadata=new MediaMetadata({title:c[1],artist:'Radio EDT',album:NAMES[L.id],artwork:[{src:art,sizes:'640x640',type:'image/jpeg'}]})}
 /* se si è fermato per la rete (es. galleria lunga), rientra in diretta */
 if(on&&!busy&&act().paused&&!act().ended&&!retry)fail();
 showBuf();renderList(false)}
if('mediaSession' in navigator){try{navigator.mediaSession.setActionHandler('play',start);navigator.mediaSession.setActionHandler('pause',stop);navigator.mediaSession.setActionHandler('stop',stop)}catch(e){}}
/* modalità auto */
let lock=null;
async function wake(){try{if('wakeLock' in navigator&&!$('car').hidden&&document.visibilityState==='visible')lock=await navigator.wakeLock.request('screen')}catch(e){}}
function carOpen(){$('car').hidden=false;document.body.classList.add('carMode');wake();try{document.documentElement.requestFullscreen?.().catch(()=>{})}catch(e){}tick()}
function carClose(){$('car').hidden=true;document.body.classList.remove('carMode');try{lock&&lock.release()}catch(e){}lock=null;try{document.fullscreenElement&&document.exitFullscreen()}catch(e){}}
document.addEventListener('visibilitychange',wake);
$('carBtn').addEventListener('click',carOpen);$('cExit').addEventListener('click',carClose);
$('cPlay').addEventListener('click',()=>on?stop():start());
$('cDn').addEventListener('click',()=>setVol(vol-0.1));$('cUp').addEventListener('click',()=>setVol(vol+0.1));
window.__radio={P,get A(){return A},get cur(){return cur},get nxt(){return nxt},blobs};
setVol(1);ui();setInterval(tick,1000);tick();
