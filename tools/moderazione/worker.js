// Radio EDT – controllo automatico di vocali e dediche (Cloudflare Worker + Workers AI)
// POST /vocale  {n, a(base64), m, u}   → trascrive, controlla, se ok lo scrive in /vocali
// POST /dedica  {name, msg, u}         → controlla, se ok la scrive in /richieste
// POST /segnala {t:'vocali'|'richieste', id, u} → 2 segnalazioni da persone diverse = tolto + mittente bloccato
// Livello scelto dal Gabbah (A): parolacce e bestemmie passano; si bloccano insulti pesanti
// a persone, razzismo/odio, contenuti sessuali, minacce, dati personali, pubblicità/link.

const ALLOW_ORIGIN = 'https://ilgabbah-ux.github.io';
const SOGLIA_SEGNALAZIONI = 2;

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
    const old = (await fb.get('moderazione', `&orderBy=%22ts%22&endAt=${Date.now() - 30 * 864e5}`).catch(() => null)) || {};
    for (const k of Object.keys(old)) await fb.del(`moderazione/${k}`).catch(() => { });
  },
  async fetch(req, env, ctx) {
    const cors = {
      'Access-Control-Allow-Origin': ALLOW_ORIGIN,
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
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
        else if (v.tipo === 'vocale') v.ok ? r.vocali_ok++ : r.vocali_bloccati++;
        else if (v.tipo === 'dedica') v.ok ? r.dediche_ok++ : r.dediche_bloccate++;
        if (!v.ok && v.motivo) r.motivi[v.motivo] = (r.motivi[v.motivo] || 0) + 1;
      }
      r.bloccati_totali = Object.keys(((await fb.get('bloccati/u', '&shallow=true')) || {})).length;
      return out(r);
    }
    if (req.method !== 'POST') return out({ ok: false, motivo: 'solo POST' }, 405);

    let body;
    try { body = await req.json(); } catch { return out({ ok: false, motivo: 'richiesta non valida' }, 400); }
    const ip = await hash((env.SALT || '') + (req.headers.get('CF-Connecting-IP') || ''));
    const u = String(body.u || '').replace(/[^a-z0-9]/gi, '').slice(0, 24) || 'x' + ip.slice(0, 10);
    const fb = new FB(env);

    try {
      if (url.pathname === '/segnala') return out(await segnala(fb, body, u, ip));

      // mittente bloccato (per id o per rete)
      const [bu, bi] = await Promise.all([fb.get(`bloccati/u/${u}`), fb.get(`bloccati/ip/${ip}`)]);
      if (bu || bi) return out({ ok: false, motivo: 'Non puoi più mandare messaggi alla radio.' });

      const prova = body.prova === true;   // solo verdetto: niente scrittura, niente limiti, niente log
      if (prova) fb.log = async () => { };
      // un invio ogni 60 s per id e per rete
      const now = Date.now();
      const last = prova ? 0 : Math.max(+(await fb.get(`limiti/${ip}`)) || 0, +(await fb.get(`limiti/${u}`)) || 0);
      if (now - last < 60_000) return out({ ok: false, motivo: 'Aspetta un minuto prima di mandarne un altro.' });

      if (url.pathname === '/dedica') {
        const name = clean(body.name, 40), msg = clean(body.msg, 280);
        if (!name || !msg) return out({ ok: false, motivo: 'Scrivi nome e messaggio.' });
        if (/(https?:|www\.|\.(com|it|net|org)\b|@)/i.test(name + ' ' + msg)) return out({ ok: false, motivo: 'Niente link o contatti, grazie.' });
        const v = await giudica(env, `Nome: ${name}\nDedica: ${msg}`);
        await fb.log({ tipo: 'dedica', nome: name, testo: msg, ok: v.ok, motivo: v.motivo || '', u, ip });
        if (!v.ok) return out({ ok: false, motivo: 'Dedica non accettata: ' + v.motivo });
        if (prova) return out({ ok: true, prova: true });
        await fb.put(`limiti/${u}`, now); await fb.put(`limiti/${ip}`, now);
        await fb.post('richieste', { name, msg, u, ts: { '.sv': 'timestamp' } });
        ctx.waitUntil(avvisa(env, `💌 Dedica da ${name}`, msg));
        return out({ ok: true });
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
        await fb.put(`limiti/${u}`, now); await fb.put(`limiti/${ip}`, now);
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

// notifica al Gabbah sul telefono (app ntfy, canale segreto NTFY_TOPIC); se manca il segreto non fa niente
async function avvisa(env, titolo, testo) {
  if (!env.NTFY_TOPIC) return;
  await fetch('https://ntfy.sh/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ topic: env.NTFY_TOPIC, title: titolo, message: String(testo).slice(0, 400), tags: ['radio'], click: 'https://ilgabbah-ux.github.io/radio-edt/' }),
  }).catch(() => { });
}

async function segnala(fb, body, u, ip) {
  const t = body.t === 'vocali' ? 'vocali' : body.t === 'richieste' ? 'richieste' : null;
  const id = String(body.id || '').replace(/[.#$\[\]\/]/g, '').slice(0, 40);
  if (!t || !id) return { ok: false, motivo: 'segnalazione non valida' };
  const item = await fb.get(`${t}/${id}`);
  if (!item) return { ok: true, tolto: true };
  // una persona = una rete: chi segnala due volte da telefono e PC conta una volta
  await fb.put(`segnalazioni/${t}/${id}/${ip}`, { u, ts: { '.sv': 'timestamp' } });
  const all = (await fb.get(`segnalazioni/${t}/${id}`)) || {};
  if (Object.keys(all).length < SOGLIA_SEGNALAZIONI) return { ok: true, tolto: false };
  await fb.del(`${t}/${id}`);
  if (item.u) await fb.put(`bloccati/u/${String(item.u).replace(/[^a-z0-9]/gi, '')}`, { ts: { '.sv': 'timestamp' }, per: t });
  await fb.log({ tipo: 'segnalato', nome: item.name || item.n || '', testo: item.msg || '(vocale)', ok: false, motivo: `tolto dopo ${Object.keys(all).length} segnalazioni`, u: item.u || '' });
  return { ok: true, tolto: true };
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
  put(p, d) { return this.req(p, 'PUT', d); }
  post(p, d) { return this.req(p, 'POST', d); }
  del(p) { return this.req(p, 'DELETE'); }
  log(o) { return this.post('moderazione', { ...o, ts: { '.sv': 'timestamp' } }).catch(() => { }); }
}
