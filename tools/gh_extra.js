/* ascoltatori e richieste via Firebase (versione pubblica) */
const FB='https://radio-edt-default-rtdb.europe-west1.firebasedatabase.app';
let myId='';try{myId=localStorage.getItem('edtId')||'';if(!myId){myId='l'+Math.random().toString(36).slice(2,12);localStorage.setItem('edtId',myId)}}catch(e){myId='l'+Math.random().toString(36).slice(2,12)}
const fbx=(p,o)=>fetch(FB+p,o).then(r=>{if(!r.ok)throw new Error(r.status);return r.json()});
const stamp=()=>{try{const f=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Rome',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',hourCycle:'h23'}).format(new Date());fetch(FB+'/ascolti/'+f.slice(0,10)+'/'+myId+'/h'+f.slice(11,13)+'.json',{method:'PUT',body:'"w"'}).catch(()=>{})}catch(e){}};
presFn=()=>{const u='/presence/'+myId+'.json';if(on)stamp();(on?fbx(u,{method:'PUT',body:JSON.stringify({t:{'.sv':'timestamp'}})}):fbx(u,{method:'DELETE'})).then(count).catch(()=>{})};
function count(){fbx('/presence.json').then(d=>{const lim=Date.now()-150000;const n=Object.values(d||{}).filter(v=>v&&v.t>lim).length;
 if(!n){$('live').hidden=true;return}$('liveN').textContent=n===1?'1 persona in ascolto':n+' persone in ascolto';$('live').hidden=false}).catch(()=>{})}
setInterval(()=>{if(on)presFn();else count()},60000);count();
const list=$('msgs'),form=$('form'),send=$('send'),note=$('fNote');
try{const n=localStorage.getItem('edtName');if(n)$('fName').value=n}catch(e){}
/* filtro dediche: scarta link, lettere a caso e insulti pesanti (stesso filtro in app e in tools/ok_dedica.py) */
const BAD=/\b(negr[oaie]|frocio|froci|ricchion[ei]|terrone|zingar[oaie])\b/i;
const weirdTok=w=>{w=w.toLowerCase().replace(/[^a-zàèéìòù]/g,'');if(w.length<4)return false;return /[jkwxy]/.test(w)||/q(?!u)/.test(w)||/[^aeiouàèéìòù]{4,}/.test(w)||/([^aeiou])\1[^aeiouàèéìòù]/.test(w)};
const okDed=d=>{if(!d||!d.msg||!d.name)return false;const t=d.name+' '+d.msg;if(/https?:|www\.|\.(com|it|net|org|ru)\b/i.test(t)||BAD.test(t))return false;const toks=t.split(/\s+/).filter(x=>x.replace(/[^a-zA-Zàèéìòù]/g,'').length>=4);return !(toks.length&&toks.every(weirdTok))};
function loadReq(){fbx('/richieste.json?orderBy=%22ts%22&limitToLast=30').then(d=>{const a=Object.values(d||{}).filter(okDed).sort((x,y)=>(y.ts||0)-(x.ts||0));
 if(!a.length){list.innerHTML='<li class="note">Ancora nessuna richiesta: sii il primo.</li>';return}
 list.innerHTML=a.map(v=>{const t=new Date(+v.ts||0);return`<li><b>${esc(v.name||'Anonimo')}</b>${esc(v.msg||'')}<br><small>${t.toLocaleDateString('it-IT',{day:'numeric',month:'short'})} ${t.toLocaleTimeString('it-IT',{hour:'2-digit',minute:'2-digit'})}</small></li>`}).join('')})
 .catch(()=>{list.innerHTML='<li class="note">Le richieste non si caricano ora, riprova tra poco.</li>'})}
let lastDed=0;const ban=document.createElement('div');ban.style.cssText='position:fixed;left:50%;top:14px;transform:translate(-50%,-140%);z-index:9999;max-width:min(560px,92vw);background:#e0262bf2;color:#fff;padding:12px 18px;border-radius:14px;font:15px/1.35 system-ui,sans-serif;box-shadow:0 8px 24px #0008;transition:transform .35s;cursor:pointer';ban.onclick=()=>ban.style.transform='translate(-50%,-140%)';document.body.appendChild(ban);
const escD=t=>String(t||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function showDed(d){ban.innerHTML='📩 <b>Nuova dedica da '+escD(String(d.name).slice(0,40))+'</b><br>'+escD(String(d.msg).slice(0,160));ban.style.transform='translate(-50%,0)';clearTimeout(ban._t);ban._t=setTimeout(()=>ban.style.transform='translate(-50%,-140%)',8000)}
function checkNew(){fbx('/richieste.json?orderBy=%22ts%22&limitToLast=5').then(d=>{const a=Object.values(d||{}).filter(x=>x&&x.ts).sort((x,y)=>x.ts-y.ts);if(!a.length)return;const nw=lastDed?a.filter(x=>x.ts>lastDed):[];lastDed=Math.max(lastDed,a[a.length-1].ts);nw.filter(okDed).forEach((x,i)=>setTimeout(()=>showDed(x),i*9000));if(nw.length)loadReq()}).catch(()=>{})}
loadReq();setInterval(loadReq,60000);checkNew();setInterval(checkNew,20000);
form.addEventListener('submit',e=>{e.preventDefault();const name=$('fName').value.trim().slice(0,40),msg=$('fMsg').value.trim().slice(0,280);if(!name||!msg)return;try{const l=+localStorage.getItem('edtLast')||0;if(Date.now()-l<60000){note.textContent='Aspetta un minuto prima di mandarne un\'altra.';return}localStorage.setItem('edtLast',Date.now())}catch(e){}if(!okDed({name,msg})){note.textContent='Messaggio non valido (niente link o lettere a caso).';return}send.disabled=true;
 try{localStorage.setItem('edtName',name)}catch(e){}
 fbx('/richieste.json',{method:'POST',body:JSON.stringify({name,msg,ts:{'.sv':'timestamp'}})}).then(()=>{$('fMsg').value='';note.textContent='Mandata! Grazie.';loadReq()})
 .catch(()=>{note.textContent='Non sono riuscito a mandarla, riprova.'}).finally(()=>{send.disabled=false})});

/* banner "Installa l'app" per chi apre il sito da Android */
try{if(/Android/i.test(navigator.userAgent)&&!matchMedia('(display-mode: standalone)').matches&&!sessionStorage.getItem('appBannerX')){const d=document.createElement('div');d.id='appBanner';d.style.cssText='position:fixed;left:10px;right:10px;bottom:12px;z-index:50;display:flex;align-items:center;gap:10px;background:#111;border:1px solid #e0262b;border-radius:14px;padding:10px 12px;box-shadow:0 6px 24px rgba(0,0,0,.6);color:#fff;font:600 14px system-ui';d.innerHTML='<img src="app/icona.png" style="width:40px;height:40px;border-radius:10px"><span style="flex:1">Radio EDT anche in macchina: installa l’app</span><a href="app/" style="background:#e0262b;color:#fff;padding:8px 12px;border-radius:10px;text-decoration:none">Installa</a><button aria-label="Chiudi" style="background:none;border:0;color:#999;font-size:20px">×</button>';d.querySelector('button').onclick=()=>{d.remove();try{sessionStorage.setItem('appBannerX','1')}catch(e){}};document.body.appendChild(d)}}catch(e){}

/* reazioni 🔥🍺😂🤘 (come nell'app): finiscono nella Classifica EDT e volano a tutti quelli in ascolto */
{const seen=new Set();let since=Date.now()-5000,lastR=0;
 const fly=e=>{const L=$('rlayer');if(!L)return;const i=document.createElement('i');i.textContent=e;i.style.left=(10+Math.random()*80)+'%';i.style.setProperty('--dx',((Math.random()-.5)*120)+'px');L.appendChild(i);setTimeout(()=>i.remove(),3100)};
 document.querySelectorAll('#reacts button[data-e]').forEach(b=>b.onclick=()=>{const e=b.dataset.e;fly(e);b.classList.add('sent');setTimeout(()=>b.classList.remove('sent'),400);if(Date.now()-lastR<1500)return;lastR=Date.now();
  fbx('/reazioni.json',{method:'POST',body:JSON.stringify({e,ts:{'.sv':'timestamp'}})}).then(r=>r&&seen.add(r.name)).catch(()=>{})});
 const poll=()=>fbx('/reazioni.json?orderBy=%22ts%22&startAt='+since).then(o=>{if(!o)return;let k=0;for(const [id,r] of Object.entries(o)){if(r.ts>since)since=r.ts;if(seen.has(id))continue;seen.add(id);if(k<12)setTimeout(()=>fly(r.e),180*k++)}}).catch(()=>{});
 setInterval(()=>{if(!document.hidden)poll()},8000);}

/* vocali degli ascoltatori: 10 s registrati qui o nell'app, vanno in onda subito a tutti (musica abbassata) */
{const VB=$('vocBtn'),VN=$('vocNote');let rec=null,ch=[],tm=null;
 const mime=window.MediaRecorder?['audio/mp4','audio/webm;codecs=opus','audio/webm'].find(m=>MediaRecorder.isTypeSupported(m))||'':'';
 if(VB&&(!window.MediaRecorder||!navigator.mediaDevices)){VB.disabled=true;VN.textContent="Questo browser non registra: usa l'app Radio EDT."}
 if(VB)VB.onclick=async()=>{if(rec&&rec.state==='recording'){rec.stop();return}
  let last=0;try{last=+localStorage.getItem('edtVoc')||0}catch(e){}if(Date.now()-last<300000){VN.textContent='Un vocale ogni 5 minuti: riprova tra poco.';return}
  const name=($('fName').value||'').trim().slice(0,30);if(!name||!okDed({name,msg:'vocale'})){VN.textContent='Scrivi prima il tuo nome nel campo qui sopra.';return}
  try{const st=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true}});if(window.edtDuck)edtDuck(0);ch=[];rec=new MediaRecorder(st,mime?{mimeType:mime,audioBitsPerSecond:32000}:{});
   rec.ondataavailable=e=>{if(e.data.size)ch.push(e.data)};
   rec.onstop=async()=>{clearTimeout(tm);st.getTracks().forEach(t=>t.stop());if(window.edtDuck)edtDuck(1);VB.textContent='🎙 Manda un vocale (10 s)';const blob=new Blob(ch,{type:rec.mimeType||mime||'audio/webm'});
    if(blob.size<3000){VN.textContent='Troppo corto, riprova.';return}
    const b64=await new Promise(r=>{const fr=new FileReader();fr.onload=()=>r(String(fr.result).split(',')[1]);fr.readAsDataURL(blob)});
    if(b64.length>=200000){VN.textContent='Troppo lungo, riprova.';return}
    VN.textContent='Invio…';fbx('/vocali.json',{method:'POST',body:JSON.stringify({n:name,a:b64,m:(blob.type||'audio/webm').split(';')[0].slice(0,39),ts:{'.sv':'timestamp'}})})
     .then(()=>{try{localStorage.setItem('edtVoc',Date.now())}catch(e){}VN.textContent='Inviato! Va in onda subito a tutti quelli che ascoltano.'}).catch(()=>{VN.textContent='Invio non riuscito, riprova.'})};
   rec.start();VB.textContent='⏹ Sto registrando… tocca per finire';tm=setTimeout(()=>{if(rec.state==='recording')rec.stop()},10000)}catch(e){if(window.edtDuck)edtDuck(1);VN.textContent='Serve il permesso del microfono.'}};
 const showVoc=n=>{ban.innerHTML='🎙 <b>Vocale in onda da '+escD(String(n).slice(0,30))+'</b>';ban.style.transform='translate(-50%,0)';clearTimeout(ban._t);ban._t=setTimeout(()=>ban.style.transform='translate(-50%,-140%)',12000)};
 let since=Date.now()-60000,busyV=false;const seen=new Set(),q=[],intro=new Audio('lib/v-vocale-intro.m4a'),pl=new Audio();
 const playNext=()=>{if(busyV||!q.length)return;if(!(window.edtOn&&edtOn())){q.length=0;return}const v=q.shift();busyV=true;showVoc(v.n);if(window.edtDuck)edtDuck(0.18);
  let ok=true;const done=()=>{if(!ok)return;ok=false;busyV=false;if(window.edtDuck)edtDuck(1);setTimeout(playNext,1500)};
  const go=()=>{intro.onended=null;pl.src='data:'+v.m+';base64,'+v.a;pl.onended=done;pl.onerror=done;pl.play().catch(done)};
  intro.currentTime=0;intro.onended=go;intro.onerror=go;intro.play().catch(go);setTimeout(()=>{pl.pause();done()},25000)};
 const pollV=()=>fbx('/vocali.json?orderBy=%22ts%22&startAt='+since).then(o=>{if(!o)return;for(const[id,v]of Object.entries(o)){if(v.ts>=since)since=v.ts+1;if(seen.has(id)||!v.a||String(v.n).startsWith('ztest')||!okDed({name:v.n,msg:'vocale'}))continue;seen.add(id);q.push(v)}playNext()}).catch(()=>{});
 setInterval(()=>{if(!document.hidden||(window.edtOn&&edtOn()))pollV()},15000);}

/* Riascolta: ultimo TG, Classifica del weekend, ultimi vocali (la diretta si zittisce mentre riascolti) */
{const box=$('rias');if(box){const pl=new Audio();let cur=null,queue=[];
 const day=o=>new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Rome'}).format(new Date(Date.now()-o*864e5));
 const stop=()=>{pl.pause();queue=[];if(cur)cur.textContent='▶';cur=null;if(window.edtDuck)edtDuck(1)};
 const next=()=>{if(!queue.length){stop();return}pl.src=queue.shift();pl.play().catch(stop)};
 pl.onended=next;pl.onerror=next;
 const row=(t,s,files)=>{const d=document.createElement('div');d.className='ri';d.innerHTML='<button aria-label="Ascolta">▶</button><div><b>'+escD(t)+'</b><small>'+escD(s)+'</small></div>';
  const b=d.querySelector('button');b.onclick=()=>{if(cur===b){stop();return}stop();cur=b;b.textContent='⏸';if(window.edtDuck)edtDuck(0);queue=files.slice();next()};box.appendChild(d)};
 (async()=>{box.innerHTML='';
  for(let o=0;o<3;o++){const d=day(o);const r=await fetch('tg/'+d+'.m4a',{method:'HEAD'}).catch(()=>null);if(r&&r.ok){row('Il TG del Gabbah',o?'del '+d.slice(8)+'/'+d.slice(5,7):'di oggi',['tg/'+d+'.m4a']);break}}
  const c=await fetch('tools/classifica.json',{cache:'no-cache'}).then(r=>r.json()).catch(()=>null);
  if(c&&c.items)row('La Classifica EDT','del weekend · dal 5° al 1°',c.items.map(i=>String(i[0]).startsWith('lib/')?i[0]:'lib/'+i[0]+'.m4a'));
  const v=await fbx('/vocali.json?orderBy=%22ts%22&limitToLast=6').catch(()=>null);
  Object.values(v||{}).filter(x=>x&&x.a&&!String(x.n).startsWith('ztest')&&okDed({name:x.n,msg:'vocale'})).sort((a,b)=>b.ts-a.ts).slice(0,5)
   .forEach(x=>row('🎙 Vocale di '+String(x.n).slice(0,30),new Date(x.ts).toLocaleString('it-IT',{weekday:'short',hour:'2-digit',minute:'2-digit'}),['data:'+x.m+';base64,'+x.a]));
  if(!box.children.length)box.innerHTML='<p class="note">Ancora niente da riascoltare.</p>'})()}}

/* Condividi: copertina del pezzo in onda + testo con il link (WhatsApp) */
{const sb=$('shareB');if(sb)sb.onclick=async()=>{const t=($('nowT').textContent||'').trim();const url=location.origin+location.pathname;
 const txt='🎧 Sto ascoltando «'+t+'» su Radio EDT, la radio dell\'Enduro Drinking Team! Ascoltala qui: '+url;
 try{const blob=await fetch($('cover').src).then(r=>r.blob());const f=new File([blob],'radio-edt.jpg',{type:blob.type||'image/jpeg'});
  if(navigator.canShare&&navigator.canShare({files:[f]})){await navigator.share({files:[f],text:txt});return}}catch(e){if(e&&e.name==='AbortError')return}
 window.open('https://wa.me/?text='+encodeURIComponent(txt),'_blank','noopener')}}

// ---- Appena passati: gli ultimi brani andati in onda ----
(function(){const ul=document.getElementById('past');if(!ul)return;let last='';
 function hm(ms){return new Date(ms).toLocaleTimeString('it-IT',{hour:'2-digit',minute:'2-digit',timeZone:'Europe/Rome'})}
 function draw(){try{const R=window.__radio;if(!R)return;const TL=R.TL();const now=Date.now();
  const past=TL.filter(x=>x.kind==='song'&&x.en<=now).slice(-8).reverse();const k=past.map(x=>x.st).join();if(k===last)return;last=k;
  if(!past.length){ul.innerHTML='<li class="note">Ancora niente: accendi la radio.</li>';return}
  ul.innerHTML=past.map(x=>'<li><time>'+hm(x.st)+'</time><img loading="lazy" alt="" src="img/song/'+x.id+'.jpg" onerror="this.style.visibility=\'hidden\'"><span>'+x.title.replace(/</g,'&lt;')+'</span></li>').join('')}catch(e){}}
 draw();setInterval(draw,20000)})();
