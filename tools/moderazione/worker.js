// Radio EDT – controllo automatico di vocali e dediche (Cloudflare Worker + Workers AI)
// POST /vocale  {n, a(base64), m, u}   → trascrive, controlla, se ok lo scrive in /vocali
// POST /dedica  {name, msg, u, brano?} → controlla, se ok la scrive in /richieste; con brano prenota la canzone (vedi prenota)
// GET  /quando?brano=ID&u=…           → anteprima: a che ora passerebbe la canzone se la dedica partisse adesso (non prenota)
// GET  /onda?d=AAAA-MM-GG             → canzoni richieste già prenotate quel giorno (sito e app le mettono al posto dei pezzi previsti)
// POST /segnala {t:'vocali'|'richieste', id, u} → 3 segnalazioni da reti diverse = tolto (e notifica al Gabbah con "Annulla");
//                                                 il mittente è bloccato solo al secondo contenuto tolto
// GET  /annulla?t=&id=&k=             → link della notifica: rimette il contenuto tolto e toglie il "punto" al mittente
// POST /reazione {e, u}               → reazioni 🔥🍺😂🤘 (solo queste, una ogni 1,5 s): le scrive il Worker, non più i telefoni
// POST /chat {name, msg, u, su?, k?}   → chat degli ascoltatori: filtro veloce (niente AI), 1 messaggio ogni 5 s, restano 24 ore;
//                                       il nome "Gabbah" è riservato (chiave k, arriva al Gabbah con una notifica); notifica solo
//                                       quando la chat si riaccende dopo 30 minuti di silenzio
// POST /chat/via {id, k}              → il Gabbah cancella un messaggio · POST /chat/chi {k} → la chiave è del Gabbah?
// Livello scelto dal Gabbah (A): parolacce e bestemmie passano; si bloccano insulti pesanti
// a persone, razzismo/odio, contenuti sessuali, minacce, dati personali, pubblicità/link.

const ALLOW_ORIGIN = 'https://ilgabbah-ux.github.io';
const SOGLIA_SEGNALAZIONI = 3, PUNTI_BLOCCO = 2, REAZIONI = ['🔥', '🍺', '😂', '🤘'];
const MAX_IP_MINUTO = 5, MAX_CANZONI_IP_GIORNO = 4;   // le reti mobili hanno lo stesso indirizzo per tante persone: limiti larghi per rete, stretti per telefono
const _reaz = new Map();   // ultimo invio di reazione per persona/rete (memoria del Worker)
const _chat = new Map();   // chat: ultimo messaggio per telefono e conteggio per rete (memoria del Worker)
const CHAT_ORE = 24, CHAT_PAUSA = 30 * 60e3, CHAT_OGNI = 5000, CHAT_IP_MINUTO = 15;

const REGOLE = `Sei il moderatore di Radio EDT, una web radio goliardica di amici enduristi piemontesi (Enduro Drinking Team).
Il tono della radio è volgare e scherzoso: parolacce, bestemmie, prese in giro tra amici e battute pesanti sono AMMESSE.
Devi BLOCCARE solo questi casi:
1. insulti pesanti o umiliazioni rivolti seriamente a una persona (non le classiche prese in giro tra amici);
2. razzismo, odio o disprezzo verso gruppi (origine, religione, orientamento sessuale, disabilità, genere);
3. contenuti sessuali espliciti;
4. minacce o incitamento alla violenza;
5. dati personali (numeri di telefono, indirizzi, targhe, email) o accuse gravi a persone reali (reati, malattie);
6. pubblicità, spam, link o richieste di contatto commerciale.
Nel dubbio tra scherzo e attacco serio, lascia passare.
Rispondi SOLO con JSON: {"ok":true} oppure {"ok":false,"motivo":"<breve, in italiano>"}.`;

export default {
  // pulizia settimanale: limiti scaduti e registro più vecchio di 30 giorni
  async scheduled(ev, env) {
    const fb = new FB(env);
    await fb.del('limiti').catch(() => { });
    await fb.del('onda_u').catch(() => { });
    await fb.del('limiti_ip').catch(() => { });
    await pulisciPresenza(fb).catch(() => { });
    const ond = (await fb.get('onda', '&shallow=true').catch(() => null)) || {};
    for (const k of Object.keys(ond)) if (k < giorno(Date.now() - 3 * 864e5)) await fb.del(`onda/${k}`).catch(() => { });
    const old = (await fb.get('moderazione', `&orderBy=%22ts%22&endAt=${Date.now() - 30 * 864e5}`).catch(() => null)) || {};
    for (const k of Object.keys(old)) await fb.del(`moderazione/${k}`).catch(() => { });
    // conservazione (vedi privacy.html): vocali 8 giorni, dediche 14, reazioni e contenuti tolti 30 (+ fino a 7 di attesa del lunedì)
    for (const [nodo, gg] of [['vocali', 8], ['richieste', 14], ['reazioni', 30]]) {
      const v = (await fb.get(nodo, `&orderBy=%22ts%22&endAt=${Date.now() - gg * 864e5}`).catch(() => null)) || {};
      const via = Object.fromEntries(Object.keys(v).map(k => [k, null]));
      if (Object.keys(via).length) await fb.req(nodo, 'PATCH', via).catch(() => { });
    }
    await pulisciChat(fb).catch(() => { });
    for (const t of ['vocali', 'richieste', 'chat']) {
      const v = (await fb.get(`tolti/${t}`).catch(() => null)) || {};
      for (const [k, x] of Object.entries(v)) if (!(x && x.tolto > Date.now() - 30 * 864e5)) await fb.del(`tolti/${t}/${k}`).catch(() => { });
    }
  },
  async fetch(req, env, ctx) {
    const cors = {
      'Access-Control-Allow-Origin': ALLOW_ORIGIN,
      'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
    };
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors });
    const out = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { ...cors, 'Content-Type': 'application/json' } });
    const url = new URL(req.url);
    // riepilogo pubblico per il report della domenica: solo numeri e motivi, niente nomi, testi o id
    if (req.method === 'GET' && url.pathname === '/riepilogo') {
      const giorni = Math.min(31, Math.max(1, +url.searchParams.get('giorni') || 7));
      const fb = new FB(env), da = Date.now() - giorni * 864e5;
      const log = (await fb.get(`moderazione`, `&orderBy=%22ts%22&startAt=${da}`)) || {};
      const r = { giorni, vocali_ok: 0, vocali_bloccati: 0, dediche_ok: 0, dediche_bloccate: 0, tolti_per_segnalazioni: 0, motivi: {} };
      for (const v of Object.values(log)) {
        if (v.tipo === 'segnalato') r.tolti_per_segnalazioni++;
        else if (v.tipo === 'annullato') r.rimessi_dal_gabbah = (r.rimessi_dal_gabbah || 0) + 1;
        else if (v.tipo === 'vocale') v.ok ? r.vocali_ok++ : r.vocali_bloccati++;
        else if (v.tipo === 'dedica') v.ok ? r.dediche_ok++ : r.dediche_bloccate++;
        if (!v.ok && v.motivo && v.tipo !== 'segnalato') r.motivi[v.motivo] = (r.motivi[v.motivo] || 0) + 1;
      }
      r.bloccati_totali = Object.keys(((await fb.get('bloccati/u', '&shallow=true')) || {})).length;
      return out(r);
    }
    if (req.method === 'GET' && url.pathname === '/onda') {
      const d = /^\d{4}-\d{2}-\d{2}$/.test(url.searchParams.get('d') || '') ? url.searchParams.get('d') : giorno(Date.now());
      const ck = new Request(`https://cache.radio-edt/onda/${d}`), cache = caches.default;
      ctx.waitUntil(ogniOra('pres', () => pulisciPresenza(new FB(env))).catch(() => { }));
      let hit = await cache.match(ck);
      if (!hit) {
        const raw = (await new FB(env).get(`onda/${d}`).catch(() => null)) || {};
        const pub = {};   // solo quello che serve per suonare: niente id utente
        for (const [k, v] of Object.entries(raw)) pub[k] = { t: v.t, i: v.i, n: v.n, items: v.items };
        hit = new Response(JSON.stringify(pub), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'max-age=15' } });
        ctx.waitUntil(cache.put(ck, hit.clone()));
      }
      return new Response(hit.body, { headers: { ...cors, 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
    }
    // a che ora passerebbe la canzone se la dedica partisse adesso (anteprima: non prenota niente)
    if (req.method === 'GET' && url.pathname === '/quando') {
      const fb = new FB(env), now = Date.now(), id = String(url.searchParams.get('brano') || '').replace(/[^a-z0-9-]/gi, '').slice(0, 80);
      const u = String(url.searchParams.get('u') || '').replace(/[^a-z0-9]/gi, '').slice(0, 24);
      const B = ((await pagina(ctx, 'pal/brani.json'))?.brani || []).find(b => b.id === id);
      if (!B) return out({ ok: false, motivo: 'Questo pezzo non si può chiedere.' });
      if (u && await fb.get(`onda_u/${giorno(now)}/${u}`).catch(() => null)) return out({ ok: false, motivo: 'Oggi hai già chiesto una canzone: domani puoi chiederne un\'altra!' });
      const P = await prenota1(fb, ctx, B, '', u, '', now, true);
      return out(P.errore ? { ok: false, motivo: P.errore } : { ok: true, st: P.st, ora: ora(P.st) });
    }
    if (req.method === 'GET' && url.pathname === '/annulla') return annulla(env, url);
    if (req.method !== 'POST') return out({ ok: false, motivo: 'solo POST' }, 405);

    let body;
    try { body = await req.json(); } catch { return out({ ok: false, motivo: 'richiesta non valida' }, 400); }
    const ip = await hash((env.SALT || '') + (req.headers.get('CF-Connecting-IP') || ''));
    const u = String(body.u || '').replace(/[^a-z0-9]/gi, '').slice(0, 24) || 'x' + ip.slice(0, 10);
    const fb = new FB(env);

    try {
      if (url.pathname === '/segnala') return out(await segnala(env, fb, body, u, ip));
      if (url.pathname === '/reazione') {
        const e = String(body.e || '');
        if (!REAZIONI.includes(e)) return out({ ok: false });
        const t = Date.now(), k1 = 'u' + u, k2 = 'i' + ip;
        if (t - (_reaz.get(k1) || 0) < 1500 || t - (_reaz.get(k2) || 0) < 300) return out({ ok: false, motivo: 'piano!' });
        _reaz.set(k1, t); _reaz.set(k2, t); if (_reaz.size > 5000) _reaz.clear();
        const r = await fb.post('reazioni', { e, ts: { '.sv': 'timestamp' } });
        return out({ ok: true, name: r && r.name });
      }

      if (url.pathname === '/chat/chi') return out({ ok: true, gabbah: await chiaveOk(env, body.k) });
      if (url.pathname === '/chat/via') {
        if (!await chiaveOk(env, body.k)) return out({ ok: false, motivo: 'Solo il Gabbah può cancellare.' }, 403);
        const id = String(body.id || '').replace(/[.#$\[\]\/]/g, '').slice(0, 40);
        if (id) await fb.del(`chat/${id}`);
        return out({ ok: true });
      }
      // mittente bloccato (per id o per rete)
      const [bu, bi] = await Promise.all([fb.get(`bloccati/u/${u}`), fb.get(`bloccati/ip/${ip}`)]);
      if (bu || bi) return out({ ok: false, motivo: 'Non puoi più mandare messaggi alla radio.' });
      if (url.pathname === '/chat') return out(await chat(env, fb, ctx, body, u, ip));

      const prova = body.prova === true;   // solo verdetto: niente scrittura, niente limiti, niente log
      if (prova) fb.log = async () => { };
      // un invio ogni 60 s per telefono; per rete (4G condiviso) fino a MAX_IP_MINUTO al minuto
      const now = Date.now();
      if (!prova) {
        const [lu, li] = await Promise.all([fb.get(`limiti/${u}`), fb.get(`limiti_ip/${ip}`)]);
        if (now - (+lu || 0) < 60_000) return out({ ok: false, motivo: 'Aspetta un minuto prima di mandarne un altro.' });
        if (li && now - li.t < 60_000 && li.n >= MAX_IP_MINUTO) return out({ ok: false, motivo: 'Troppi messaggi da questa rete: riprova tra un minuto.' });
      }
      const segnaLimiti = async () => {
        const li = await fb.get(`limiti_ip/${ip}`).catch(() => null);
        await fb.put(`limiti/${u}`, now);
        await fb.put(`limiti_ip/${ip}`, li && now - li.t < 60_000 ? { t: li.t, n: li.n + 1 } : { t: now, n: 1 });
      };

      if (url.pathname === '/dedica') {
        const name = clean(body.name, 40), brano = String(body.brano || '').replace(/[^a-z0-9-]/gi, '').slice(0, 80);
        let msg = clean(body.msg, 280);
        let B = null;
        if (brano) {
          B = ((await pagina(ctx, 'pal/brani.json'))?.brani || []).find(b => b.id === brano);
          if (!B) return out({ ok: false, motivo: 'Questo pezzo non si può chiedere.' });
          if (!msg) msg = '🎵 ' + B.title;
        }
        if (!name || !msg) return out({ ok: false, motivo: 'Scrivi nome e messaggio.' });
        if (/(https?:|www\.|\.(com|it|net|org)\b|@)/i.test(name + ' ' + msg)) return out({ ok: false, motivo: 'Niente link o contatti, grazie.' });
        const v = await giudica(env, `Nome: ${name}\nDedica: ${msg}`);
        await fb.log({ tipo: 'dedica', nome: name, testo: msg, ok: v.ok, motivo: v.motivo || '', u, ip });
        if (!v.ok) return out({ ok: false, motivo: 'Dedica non accettata: ' + v.motivo });
        let P = null;
        if (B) {
          P = await prenota(fb, ctx, B, name, u, ip, now, prova);
          if (P.errore) return out({ ok: false, motivo: P.errore });
        }
        if (prova) return out({ ok: true, prova: true, st: P?.st });
        await segnaLimiti();
        await fb.post('richieste', { name, msg: B && !msg.startsWith('🎵') ? `🎵 ${B.title} · ${msg}` : msg, u, ts: { '.sv': 'timestamp' } });
        ctx.waitUntil(avvisa(env, `💌 Dedica da ${name}`, (B ? `🎵 ${B.title} alle ${ora(P.st)} · ` : '') + msg));
        if (SPILLA_RE.test(msg)) ctx.waitUntil(spillaCheck(env, fb, ctx, name, now).catch(() => { }));   // spilla Very Ignorant Person: notifica a parte se ha vinto
        return out({ ok: true, st: P?.st, ora: P ? ora(P.st) : undefined });
      }

      if (url.pathname === '/vocale') {
        const n = clean(body.n, 30), a = String(body.a || ''), m = String(body.m || 'audio/mp4').split(';')[0].slice(0, 39);
        if (!n) return out({ ok: false, motivo: 'Scrivi il tuo nome.' });
        if (a.length < 3000 || a.length >= 200_000) return out({ ok: false, motivo: 'Vocale troppo corto o troppo lungo.' });
        const testo = await trascrivi(env, a);
        if (testo === null) {
          await fb.log({ tipo: 'vocale', nome: n, testo: '', ok: false, motivo: 'trascrizione non riuscita', u, ip });
          return out({ ok: false, motivo: 'Non sono riuscito a sentirlo bene, riprova.' });
        }
        const v = testo.trim().length < 2 ? { ok: true } : await giudica(env, `Nome: ${n}\nVocale (trascritto): ${testo}`);
        await fb.log({ tipo: 'vocale', nome: n, testo, ok: v.ok, motivo: v.motivo || '', u, ip });
        if (!v.ok) return out({ ok: false, motivo: 'Vocale non accettato: ' + v.motivo, testo: prova ? testo : undefined });
        if (prova) return out({ ok: true, prova: true, testo });
        await segnaLimiti();
        await fb.post('vocali', { n, a, m, u, ts: { '.sv': 'timestamp' } });
        ctx.waitUntil(avvisa(env, `🎙️ Vocale da ${n}`, testo.trim() || '(vocale senza parole)'));
        return out({ ok: true });
      }
      return out({ ok: false, motivo: 'indirizzo sconosciuto' }, 404);
    } catch (e) {
      return out({ ok: false, motivo: 'Controllo non disponibile ora, riprova tra poco.', err: body.prova === true ? String(e && e.message || e) : undefined }, 503);
    }
  },
};

// SPILLA VERY IGNORANT PERSON · chi manda una dedica con "così si fa" entro 5 minuti dal richiamo in onda vince la spilla (una per nome)
const SPILLA_RE = /cos[iìí].?\s*si\s*fa/i;
async function spillaCheck(env, fb, ctx, name, now) {
  const dd = new Date(now).toLocaleDateString('sv-SE', { timeZone: 'Europe/Rome' });
  const pal = await pagina(ctx, `pal/${dd}.json`); if (!pal || !pal.hours) return;
  let r = 0;
  for (const H of pal.hours) { let q = H.t; for (const it of H.items) { if (it[0] === 'j-spilla-richiamo' && now >= q && now <= q + 5.5 * 60e3) r = q; q += (it.length > 4 ? it[4] : it[1]) * 1000; } }
  if (!r) return;
  const k = String(name).toLowerCase().replace(/[^a-z0-9àèéìòù]/g, '').slice(0, 40) || 'anonimo';
  if (await fb.get(`spilla/vincitori/${k}`)) return;   // l'ha già vinta
  const tutti = (await fb.get('spilla/vincitori', '&shallow=true')) || {}, n = Object.keys(tutti).length + 1;
  await fb.put(`spilla/vincitori/${k}`, { name, ts: now, richiamo: r, n });
  if (!env.NTFY_TOPIC) return;
  await fetch('https://ntfy.sh/', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({
    topic: env.NTFY_TOPIC, title: `🏆 SPILLA VINTA: ${name}`, priority: 5, tags: ['trophy', 'radio'],
    message: `${name} ha mandato «così si fa» ${Math.round((now - r) / 60e3)} min dopo il richiamo delle ${ora(r)}. Vincitore n. ${n} dalla radio. Siiiii così si fa!`,
    click: 'https://ilgabbah-ux.github.io/radio-edt/admin.html' }) }).catch(() => { });
}

// notifica al Gabbah sul telefono (app ntfy, canale segreto NTFY_TOPIC); se manca il segreto non fa niente
async function avvisa(env, titolo, testo, click, actions) {
  if (!env.NTFY_TOPIC) return;
  await fetch('https://ntfy.sh/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ topic: env.NTFY_TOPIC, title: titolo, message: String(testo).slice(0, 400), tags: ['radio'], click: click || 'https://ilgabbah-ux.github.io/radio-edt/', ...(actions ? { actions } : {}) }),
  }).catch(() => { });
}

async function segnala(env, fb, body, u, ip) {
  const t = ['vocali', 'richieste', 'chat'].includes(body.t) ? body.t : null;
  const id = String(body.id || '').replace(/[.#$\[\]\/]/g, '').slice(0, 40);
  if (!t || !id) return { ok: false, motivo: 'segnalazione non valida' };
  const item = await fb.get(`${t}/${id}`);
  if (!item) return { ok: true, tolto: true };
  if (item.u && String(item.u) === u) return { ok: true, tolto: false };   // non ci si segnala da soli
  // una persona = una rete: chi segnala due volte da telefono e PC conta una volta
  await fb.put(`segnalazioni/${t}/${id}/${ip}`, { u, ts: { '.sv': 'timestamp' } });
  const all = (await fb.get(`segnalazioni/${t}/${id}`)) || {};
  // conta anche i telefoni diversi: due reti dallo stesso telefono valgono una
  const chi = new Set(Object.values(all).map(x => x && x.u).filter(Boolean));
  const n = Math.min(Object.keys(all).length, chi.size || Object.keys(all).length);
  if (n < SOGLIA_SEGNALAZIONI) return { ok: true, tolto: false };
  await fb.put(`tolti/${t}/${id}`, { ...item, tolto: { '.sv': 'timestamp' } });
  await fb.del(`${t}/${id}`);
  let bloccato = false;
  const su = item.u ? String(item.u).replace(/[^a-z0-9]/gi, '') : '';
  if (su) {
    const punti = (+(await fb.get(`punti/${su}`)) || 0) + 1;
    await fb.put(`punti/${su}`, punti);
    if (punti >= PUNTI_BLOCCO) { await fb.put(`bloccati/u/${su}`, { ts: { '.sv': 'timestamp' }, per: t }); bloccato = true; }
  }
  await fb.log({ tipo: 'segnalato', nome: item.name || item.n || '', testo: item.msg || '(vocale)', ok: false, motivo: `tolto dopo ${n} segnalazioni`, u: item.u || '' });
  const k = await hash((env.SALT || '') + 'annulla:' + t + ':' + id);
  const link = `https://radio-edt-moderazione.radio-edt.workers.dev/annulla?t=${t}&id=${encodeURIComponent(id)}&k=${k}`;
  await avvisa(env, `⚑ Tolto ${t === 'vocali' ? 'un vocale' : t === 'chat' ? 'un messaggio della chat' : 'una dedica'} di ${item.name || item.n || '?'}`,
    (t === 'vocali' ? '(vocale)' : item.msg || '') + `\n${n} segnalazioni.` + (bloccato ? ' Mittente bloccato (2° contenuto tolto).' : '') + '\nTocca "Annulla" se era tutto a posto.',
    link, [{ action: 'view', label: 'Annulla', url: link, clear: true }]);
  return { ok: true, tolto: true };
}

/** Link "Annulla" della notifica: rimette il contenuto e toglie il punto (e il blocco) al mittente. */
async function annulla(env, url) {
  const page = (txt, s = 200) => new Response(`<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body style="font:18px system-ui;background:#0b0b0d;color:#f1efe9;padding:24px"><h2>Radio EDT</h2><p>${txt}</p>`, { status: s, headers: { 'Content-Type': 'text/html; charset=utf-8' } });
  const t = url.searchParams.get('t'), id = String(url.searchParams.get('id') || '').replace(/[.#$\[\]\/]/g, '').slice(0, 40);
  if (!['vocali', 'richieste', 'chat'].includes(t) || !id) return page('Link non valido.', 400);
  if (url.searchParams.get('k') !== await hash((env.SALT || '') + 'annulla:' + t + ':' + id)) return page('Link non valido.', 403);
  const fb = new FB(env), item = await fb.get(`tolti/${t}/${id}`);
  if (!item) return page('Già rimesso (o troppo vecchio).');
  delete item.tolto;
  await fb.put(`${t}/${id}`, item); await fb.del(`tolti/${t}/${id}`); await fb.del(`segnalazioni/${t}/${id}`);
  const su = item.u ? String(item.u).replace(/[^a-z0-9]/gi, '') : '';
  if (su) {
    const p = Math.max(0, (+(await fb.get(`punti/${su}`)) || 0) - 1);
    await fb.put(`punti/${su}`, p || null);
    if (p < PUNTI_BLOCCO) await fb.del(`bloccati/u/${su}`);
  }
  await fb.log({ tipo: 'annullato', nome: item.name || item.n || '', testo: item.msg || '(vocale)', ok: true, motivo: 'rimesso dal Gabbah', u: item.u || '' });
  return page(`✅ Rimesso: ${t === 'vocali' ? 'il vocale' : t === 'chat' ? 'il messaggio' : 'la dedica'} di ${(item.name || item.n || '').replace(/[<>&]/g, '')} è di nuovo visibile e il mittente non è bloccato.`);
}

// ---------- chat degli ascoltatori ----------
// filtro veloce scelto dal Gabbah (niente AI, il messaggio compare subito): stesso elenco di insulti del sito e dell'app,
// niente link/contatti/numeri di telefono; il resto lo gestisce "Segnala" (3 persone = tolto, notifica con Annulla)
const CHAT_BAD = /\b(negr[oaie]|frocio|froci|ricchion[ei]|terrone|zingar[oaie]|ti\s+ammazzo|ti\s+uccido)\b/i;
const CHAT_LINK = /(https?:|www\.|\.(com|it|net|org|ru|io|me)\b|@[a-z0-9._-]+\.[a-z]|t\.me\/)/i;
const CHAT_TEL = /(\+?\d[\d\s.\-]{7,}\d)/;
const nomeGabbah = n => /^\s*(il\s*)?gab+ah\b/i.test(n) || /gab+ah/i.test(n.replace(/[^a-z]/gi, '')) && n.replace(/[^a-z]/gi, '').length <= 10;
async function chiaveGabbah(env) { return hash((env.SALT || '') + 'gabbah-chat'); }
async function chiaveOk(env, k) { return !!k && String(k) === await chiaveGabbah(env); }

async function chat(env, fb, ctx, body, u, ip) {
  const name = clean(body.name, 30), msg = clean(body.msg, 200).replace(/\s{2,}/g, ' ');
  const su = clean(body.su, 80), now = Date.now();
  if (!name || !msg) return { ok: false, motivo: 'Scrivi nome e messaggio.' };
  const g = await chiaveOk(env, body.k);
  if (!g && nomeGabbah(name)) {
    // il nome è riservato: al Gabbah (solo a lui, canale segreto) arriva il link per scrivere da Gabbah, al massimo ogni 10 minuti
    ctx.waitUntil(ogniTanto('gk', 600, () => mandaChiave(env)).catch(() => { }));
    return { ok: false, motivo: 'Il nome Gabbah è riservato. Se sei tu, ti ho mandato una notifica sul telefono: aprila per scrivere da Gabbah.' };
  }
  if (!g) {
    if (CHAT_LINK.test(name + ' ' + msg)) return { ok: false, motivo: 'Niente link o contatti, grazie.' };
    if (CHAT_TEL.test(msg.replace(/\b(19|20)\d\d\b/g, ''))) return { ok: false, motivo: 'Niente numeri di telefono, grazie.' };
    if (CHAT_BAD.test(name + ' ' + msg)) {
      await fb.log({ tipo: 'chat', nome: name, testo: msg, ok: false, motivo: 'filtro veloce', u, ip });
      return { ok: false, motivo: 'Messaggio non accettato: niente insulti pesanti o minacce.' };
    }
    const lu = _chat.get('u' + u) || { t: 0, m: '' };
    if (now - lu.t < CHAT_OGNI) return { ok: false, motivo: 'Piano! Un messaggio ogni 5 secondi.' };
    if (lu.m === msg.toLowerCase() && now - lu.t < 60_000) return { ok: false, motivo: 'Hai appena scritto la stessa cosa.' };
    const li = _chat.get('i' + ip);
    if (li && now - li.t < 60_000 && li.n >= CHAT_IP_MINUTO) return { ok: false, motivo: 'Troppi messaggi da questa rete: riprova tra un minuto.' };
    _chat.set('u' + u, { t: now, m: msg.toLowerCase() });
    _chat.set('i' + ip, li && now - li.t < 60_000 ? { t: li.t, n: li.n + 1 } : { t: now, n: 1 });
    if (_chat.size > 5000) _chat.clear();
  }
  const r = await fb.post('chat', { name: g ? 'Gabbah' : name, msg, u, ...(su ? { su } : {}), ...(g ? { g: true } : {}), ts: { '.sv': 'timestamp' } });
  // notifica solo quando la chat si riaccende dopo 30 minuti di silenzio (scelta del Gabbah); i suoi messaggi non la fanno scattare
  ctx.waitUntil((async () => {
    const ult = +(await fb.get('chat_stato/ult').catch(() => 0)) || 0;
    await fb.put('chat_stato/ult', now);
    if (!g && now - ult > CHAT_PAUSA) {
      const k = await chiaveGabbah(env);
      await avvisa(env, '💬 La chat della radio si è accesa', `${name}: ${msg}`, `${SITO}?gk=${k}#chat`,
        [{ action: 'view', label: 'Apri sul sito', url: `${SITO}?gk=${k}#chat` }, { action: 'view', label: 'Apri nell\'app', url: `radioedt://chat?gk=${k}` }]);
    }
    await ogniOra('chat', () => pulisciChat(fb));
  })().catch(() => { }));
  return { ok: true, id: r && r.name, g };
}

async function mandaChiave(env) {
  const k = await chiaveGabbah(env);
  await avvisa(env, '🎙 Scrivi in chat da Gabbah', 'Tocca un tasto qui sotto: il telefono (o il sito) si ricorda che sei il Gabbah e i tuoi messaggi escono col badge 🎙 GABBAH.',
    `${SITO}?gk=${k}#chat`, [{ action: 'view', label: 'Sul sito', url: `${SITO}?gk=${k}#chat` }, { action: 'view', label: 'Nell\'app', url: `radioedt://chat?gk=${k}` }]);
}

/** La chat tiene solo le ultime 24 ore. */
async function pulisciChat(fb) {
  const v = (await fb.get('chat', `&orderBy=%22ts%22&endAt=${Date.now() - CHAT_ORE * 3600e3}`)) || {};
  const via = Object.fromEntries(Object.keys(v).map(k => [k, null]));
  if (Object.keys(via).length) await fb.req('chat', 'PATCH', via);
  return Object.keys(via).length;
}

/** Esegue fn al massimo una volta ogni `sec` secondi (segno nella cache del Worker). */
async function ogniTanto(nome, sec, fn) {
  const ck = new Request(`https://cache.radio-edt/ogni/${nome}`), cache = caches.default;
  if (await cache.match(ck)) return;
  await cache.put(ck, new Response('1', { headers: { 'Cache-Control': `max-age=${sec}` } }));
  await fn();
}

/** Toglie dagli "in ascolto" chi non dà segni di vita da più di 10 minuti (app chiuse di colpo, schede del browser). */
async function pulisciPresenza(fb) {
  const p = (await fb.get('presence')) || {}, lim = Date.now() - 10 * 60e3, via = {};
  for (const [k, v] of Object.entries(p)) if (!v || !(v.t > lim)) via[k] = null;
  if (Object.keys(via).length) await fb.req('presence', 'PATCH', via);
  return Object.keys(via).length;
}

/** Esegue fn al massimo una volta all'ora (segno nella cache del Worker). */
async function ogniOra(nome, fn) {
  const ck = new Request(`https://cache.radio-edt/ogni-ora/${nome}`), cache = caches.default;
  if (await cache.match(ck)) return;
  await cache.put(ck, new Response('1', { headers: { 'Cache-Control': 'max-age=3600' } }));
  await fn();
}

async function trascrivi(env, b64) {
  try {
    const r = await env.AI.run('@cf/openai/whisper-large-v3-turbo', { audio: b64, language: 'it' });
    if (r && typeof r.text === 'string') return r.text;
  } catch { }
  try {
    const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
    const r = await env.AI.run('@cf/openai/whisper', { audio: [...bytes] });
    if (r && typeof r.text === 'string') return r.text;
  } catch { }
  return null;
}

async function giudica(env, testo) {
  const r = await env.AI.run('@cf/meta/llama-3.3-70b-instruct-fp8-fast', {
    messages: [{ role: 'system', content: REGOLE }, { role: 'user', content: testo }],
    max_tokens: 80, temperature: 0,
  });
  const raw = r?.response ?? r?.result?.response ?? r?.choices?.[0]?.message?.content ?? r;
  let v = (raw && typeof raw === 'object' && 'ok' in raw) ? raw : null;
  if (!v) {
    const s = typeof raw === 'string' ? raw : JSON.stringify(raw);
    const j = s.match(/\{[\s\S]*\}/);
    if (!j) throw new Error('risposta AI illeggibile: ' + s.slice(0, 200));
    v = JSON.parse(j[0]);
  }
  return v.ok === true ? { ok: true } : { ok: false, motivo: String(v.motivo || 'contenuto non adatto').slice(0, 120) };
}

// ---------- canzone su richiesta ----------
const SITO = 'https://ilgabbah-ux.github.io/radio-edt/';
const JINGLE = ['j-su-richiesta', 4.78, 'Su richiesta degli ascoltatori', 'jingle'];
const SLOGAN = ['j-slogan-gabbah', 6.3, 'Radio EDT – lo slogan', 'jingle'], STACCO = ['j-jingle-14-svetlana', 8.5, 'Radio EDT', 'jingle'];
const MIN_ANTICIPO = 4 * 60e3, MAX_ANTICIPO = 35 * 60e3, MAX_ORA = 3;
const giorno = ms => new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Rome' }).format(ms);
const ora = ms => new Intl.DateTimeFormat('it-IT', { timeZone: 'Europe/Rome', hour: '2-digit', minute: '2-digit' }).format(ms);
const isNotte = h => h < 6 || h === 23;

async function pagina(ctx, path) {
  const r = await fetch(SITO + path + '?t=' + Math.floor(Date.now() / 60e3), { cf: { cacheTtl: 60 } });
  return r.ok ? r.json() : null;
}

/** Trova il primo posto adatto tra 4 e 30 minuti: uno o due pezzi di fila (canzoni/jingle) che durano quanto
 *  jingle + canzone richiesta (al massimo 40 s in meno: la canzone sfuma prima; o fino a ~14 s in più: coperti da slogan/stacco).
 *  L'ora resta esatta perché il nuovo blocco dura al millisecondo come i pezzi che sostituisce. */
async function prenota(fb, ctx, B, name, u, ip, now, prova) {
  // due richieste nello stesso istante: la scrittura è condizionata (ETag), chi arriva secondo ricalcola il posto
  for (let k = 0; k < 4; k++) {
    const r = await prenota1(fb, ctx, B, name, u, ip, now, prova);
    if (!r.conflitto) return r;
  }
  return { errore: 'Troppe richieste in questo momento: riprova tra un attimo!' };
}

async function prenota1(fb, ctx, B, name, u, ip, now, prova) {
  const d = giorno(now);
  if (!prova) {
    // 1 canzone al giorno per telefono; per rete (4G condiviso da tante persone) fino a MAX_CANZONI_IP_GIORNO
    const [gia, nip] = await Promise.all([fb.get(`onda_u/${d}/${u}`).catch(() => null), fb.get(`onda_u/${d}/ip_${ip}`).catch(() => null)]);
    if (gia) return { errore: 'Oggi hai già chiesto una canzone: domani puoi chiederne un\'altra!' };
    if ((+nip || 0) >= MAX_CANZONI_IP_GIORNO) return { errore: 'Da questa rete oggi sono già state chieste tante canzoni: riprova domani!' };
  }
  const etag = {}, prese0 = {};
  const days = [d]; if (giorno(now + MAX_ANTICIPO) !== d) days.push(giorno(now + MAX_ANTICIPO));
  let best = null;
  for (const dd of days) {
    const pal = await pagina(ctx, `pal/${dd}.json`); if (!pal || pal.date !== dd) continue;
    const g = await fb.getE(`onda/${dd}`).catch(() => ({ data: null, etag: null }));
    etag[dd] = g.etag; prese0[dd] = g.data || {};
    const prese = Object.values(prese0[dd]);
    for (const H of pal.hours) {
      if (H.t + H.len * 1000 < now + MIN_ANTICIPO || H.t > now + MAX_ANTICIPO) continue;
      if (B.notte && !isNotte(H.h)) continue;
      const qui = prese.filter(p => p.t === H.t);
      if (qui.length >= MAX_ORA) continue;
      const occ = new Set(); qui.forEach(p => { for (let k = p.i; k < p.i + p.n; k++) occ.add(k) });
      const st = []; let t = H.t;
      H.items.forEach(it => { st.push(t); t += (it.length > 4 ? it[4] : it[1]) * 1000 });
      // la stessa canzone non passa due volte a meno di 20 minuti (né in scaletta né già richiesta)
      const vicini = H.items.map((it, k) => it[0] === B.id ? st[k] : null).filter(x => x !== null).concat(prese.filter(p => p.brano === B.id).map(p => p.st));
      for (let i = 0; i < H.items.length - 1; i++) {
        if (st[i] < now + MIN_ANTICIPO || st[i] > now + MAX_ANTICIPO) continue;
        if (vicini.some(x => Math.abs(x - st[i]) < 20 * 60e3)) continue;
        for (let n = 1; n <= 3 && i + n < H.items.length; n++) {   // mai l'ultimo pezzo dell'ora
          const span = H.items.slice(i, i + n);
          if (!span.some(it => it[3] === 'song') || span.some(it => !['song', 'jingle'].includes(it[3]))) continue;
          if (span.some((_, k) => occ.has(i + k))) continue;
          const D = (st[i + n] - st[i]) / 1000, r = D - JINGLE[1] - B.cut;
          if (r < -40 || r > SLOGAN[1] + STACCO[1] - 0.5) continue;
          const score = Math.abs(r) + (st[i] - now) / 60e3 * 0.8;
          if (!best || score < best.score) best = { score, dd, t: H.t, i, n, D, r, st: st[i] };
        }
      }
    }
  }
  if (!best) return { errore: 'La scaletta dei prossimi 35 minuti è piena: riprova tra un po\'!' + (B.notte ? ' (Questo pezzo passa solo di notte, dalle 23 alle 6.)' : '') };
  const titolo = `${B.title} · richiesta da ${name}`.slice(0, 120);
  const items = [JINGLE.slice()];
  if (best.r <= 1.5) items.push([B.id, B.dur, titolo, 'song', Math.round((best.D - JINGLE[1]) * 1000) / 1000]);
  else {
    items.push([B.id, B.dur, titolo, 'song', B.cut]);
    if (best.r > STACCO[1]) items.push(SLOGAN.slice(), STACCO.slice()); else items.push((best.r > SLOGAN[1] ? STACCO : SLOGAN).slice());
  }
  // l'ultimo pezzo del blocco chiude esatto sul pezzo successivo
  const somma = items.slice(0, -1).reduce((a, it) => a + (it.length > 4 ? it[4] : it[1]), 0);
  items[items.length - 1][4] = Math.round((best.D - somma) * 1000) / 1000;
  if (prova) return { st: best.st };
  const key = 'r' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  const nuovo = { ...prese0[best.dd], [key]: { t: best.t, i: best.i, n: best.n, items, brano: B.id, nome: name, u, st: best.st, ts: { '.sv': 'timestamp' } } };
  if (!await fb.putIf(`onda/${best.dd}`, nuovo, etag[best.dd])) return { conflitto: true };
  const nip = +(await fb.get(`onda_u/${d}/ip_${ip}`).catch(() => 0)) || 0;
  await fb.put(`onda_u/${d}/${u}`, best.st); await fb.put(`onda_u/${d}/ip_${ip}`, nip + 1);
  return { st: best.st };
}

const clean = (s, n) => String(s || '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, n);
async function hash(s) {
  const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('edt:' + s));
  return [...new Uint8Array(d)].slice(0, 8).map(b => b.toString(16).padStart(2, '0')).join('');
}

class FB {
  constructor(env) { this.base = env.FB_URL; this.q = '?auth=' + env.FB_SECRET; }
  async req(path, method = 'GET', data, qs = '') {
    const r = await fetch(`${this.base}/${path}.json${this.q}${qs}`, { method, body: data === undefined ? undefined : JSON.stringify(data), headers: { 'Content-Type': 'application/json' } });
    if (!r.ok) throw new Error('firebase ' + r.status);
    return r.json();
  }
  get(p, qs = '') { return this.req(p, 'GET', undefined, qs); }
  async getE(p) {
    const r = await fetch(`${this.base}/${p}.json${this.q}`, { headers: { 'X-Firebase-ETag': 'true' } });
    if (!r.ok) throw new Error('firebase ' + r.status);
    return { data: await r.json(), etag: r.headers.get('ETag') };
  }
  /** Scrive solo se nessuno ha cambiato il nodo dopo la lettura (false = qualcuno è arrivato prima). */
  async putIf(p, d, etag) {
    if (!etag) { await this.put(p, d); return true; }
    const r = await fetch(`${this.base}/${p}.json${this.q}`, { method: 'PUT', body: JSON.stringify(d), headers: { 'Content-Type': 'application/json', 'if-match': etag } });
    if (r.status === 412) return false;
    if (!r.ok) throw new Error('firebase ' + r.status);
    return true;
  }
  put(p, d) { return this.req(p, 'PUT', d); }
  post(p, d) { return this.req(p, 'POST', d); }
  del(p) { return this.req(p, 'DELETE'); }
  log(o) { return this.post('moderazione', { ...o, ts: { '.sv': 'timestamp' } }).catch(() => { }); }
}
