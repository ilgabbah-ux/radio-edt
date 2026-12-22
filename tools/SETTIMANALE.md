# Radio EDT – lavoro settimanale (domenica sera) · motore v3

Dal 1 dicembre 2026 la radio è a pezzi singoli: `lib/*.m4a` (brani, jingle, pubblicità, parlati) e il palinsesto di ogni giorno in
`pal/AAAA-MM-GG.json` (lo leggono sito e app). I programmi, i conduttori e le regole sono in `tools/palinsesto.py`.
Il TG del Gabbah è giornaliero: vedi `tools/TG.md`.

## Ogni settimana (domenica sera, nel cloud)
1. Clona il repo `ilgabbah-ux/radio-edt` (accesso push).
2. CLASSIFICA EDT (va in onda sabato e domenica 10–11):
   `python3 tools/classifica.py conta` → top 5 dei brani più votati con le reazioni dell'app negli ultimi 7 giorni
   (se i voti non bastano completa la redazione: dillo nell'intro). Scrivi 7 battute: intro (Costa), annuncio n.5 (Costa), n.4 (Svetlana),
   n.3 (Costa), n.2 (Svetlana), n.1 (Costa), chiusura (Svetlana, ricorda di votare con le reazioni 🔥🍺😂🤘).
   Genera UNA voce per personaggio con tutte le sue battute separate da "[long pause] [long pause]", poi taglia sui silenzi:
   `python3 tools/split.py voce.mp3 N prefisso_` (N = numero di battute). Poi
   `python3 tools/classifica.py monta intro n5 n4 n3 n2 n1 chiusura` (i 7 mp3 in quest'ordine).
3. PARLATI DELLA SETTIMANA rinnovati (stesse fasce, testi nuovi): almeno v-maggie-1, v-maggie-2, v-maggie-3 (barzellette per bambini,
   pulite, 2 a clip), v-edt-news (Svetlana), almeno 1 di Officina Rock (ex Rock+) con Renard (v-rock-volume, v-rock-playlist o v-rock-assolo: battute rock/officina/moto, mai le solite su Renard), e 4 a scelta fra gli altri slot (elenco in tools/settimana.py), voce del conduttore giusto.
   OPOSSUM (L'Ora degli Opossum, sempre): rinnova ogni settimana i 3 sketch degli opossum andati in onda da più tempo senza essere rinnovati
   (guarda tools/settimana.json; slot: v-opossum-nav quiz mutua riunione meteo spesa protettore meccanica foto ritrovo gara salvataggio).
   Sketch nuovi e diversi, 10–16 s, con Sergione, Mirco e Miti; temi da `tools/BATTUTE.md` (Mirco cacciatore, Sergione e il concorso dei pompieri, Miti papà; la mutua al massimo in 1 sketch su 3); chiudono SEMPRE col coro
   «Siamo molto... molto stupidi!» detto dai tre insieme (genera la frase in fondo alla voce di ognuno e mixa le tre: amix).
   Una generazione per voce con tutte le battute separate da "[long pause] [long pause]"; taglia con i tempi delle parole (words) o split.py.
   Per ognuno: `python3 tools/settimana.py SLOT voce1.mp3 [voce2.mp3 ...]` (se il parlato è un dialogo, una generazione per voce e i file in fila).
4. `python3 tools/palinsesto.py 14 --from <domani>` (NON rigenerare oggi: ha già TG e parlati del giorno), poi `python3 tools/pulizia.py`.
5. Commit normale e `git push origin main`.
6. Riassumi in poche righe la classifica e i parlati nuovi.

Voci ElevenLabs (model_id eleven_v4, generations_count 1): Costa d5aq7SPPlFdLuBivODyV, Miti ehDo2S3O4QrHlbEmoaoA, Linus pmEPcOoVpj60IczsK1Mt,
Angelo P6fExca9aUjiGSYEmuvr, Gusta FU3Z2wRTFlYUCtPTYooS, Erika A0fYvjG1BzKZpMZH7Orb, Sergione 9TAAE2PIfUmJnOyCPFQu, Mirco zOKyCJJpDxRyDqKSdptk,
Svetlana h9lZ6idL2GeKKarend4L, Katiusha 6Q6pz5rSDEoPiYWAGxZb, Irina pg6wvUIFOFVwycShHpZP, Purcello gjPPpOqtyRozWhl7Loww, Renard Y1h2sg7p1f4pG3xQNkL0 (Officina Rock 19–21, base tools/beds/rock.m4a),
Gabbah eZvVH4Fw9PHd2RmA5XnA, Casco Parlante s2wvuS7SwITYg8dqsJdn, Maggie m8F8F2jyrUFZrIlGrm0e.

Regole testi: PRIMA leggi `tools/BATTUTE.md` e `tools/battute_usate.txt` e aggiornalo dopo (vale per tutti i parlati, anche quelli di metà settimana); italiano, goliardico EDT; "EDT" si scrive "E di ti"; niente battute sulla moglie di Angelo; battute su Renard e Linus
sempre diverse; non inventare fatti reali. Il repo cresce poco (pezzi singoli): GitHub consiglia di stare sotto 1 GB: se `git count-objects -vH` supera ~800 MB avvisa il Gabbah (il 2/12/2026 la storia è stata azzerata a 180 MB).
I file `*.tpl.html` in tools/ sono i modelli puliti. La pagina si rigenera con `python3 tools/make_pages3.py <versione> index.html`.

## App di prova (APK)
Ogni nuova versione dell'app di prova va pubblicata in `app/RadioEDT-prova.apk` con `app/latest.json` ({"code": versionCode, "name", "apk"}):
le app di prova installate la scaricano da sole all'apertura. L'APK va firmato sempre con la stessa chiave di debug
(copia sul Mac in "Radio EDT/app/firma (NON PERDERE)/debug.keystore"), altrimenti l'aggiornamento non si installa.

- Pronto Purcello (11–12): blocco fisso alle 11:30 con v-tsm-intro-1..4 (Purcello presenta) + 2 cover s-tsm-* di fila, chiusura fissa 11:54 con s-gusta-ranch-purcello-chitarra (gira solo lì). È nel codice di palinsesto.py.
- Spot The Sound Machine (v-spot-tsm-1..4, concerto 22/1/2027 al Paddock Kafe di Poirino): voci in lib_extra.json con campi from/to, si spengono da sole dal 23/1; non toglierli prima.
- Spot pubblicitari fissi in tools/lib_extra.json (non toglierli): Visionottica Testa (v-spot-visionottica, Svetlana/Katiusha/Irina) alle ~8:50, 13:50, 18:50 tutti i giorni.
- Ascoltatori: `python3 tools/ascolti.py 7` (dati anonimi Firebase /ascolti) → riporta nel riepilogo della domenica ascoltatori al giorno e programmi più seguiti.
- Dopo ogni `make_pages3.py` controlla la sintassi prima del push: `python3 -c "import re;open('/tmp/all.js','w').write('\n;\n'.join(re.findall(r'<script>(.*?)</script>',open('index.html').read(),re.S)))" && node --check /tmp/all.js` (un errore blocca tutta la radio sul sito).
- Visionottica: 4 spot a rotazione (v-spot-visionottica, -2 navigatore Costa/Svetlana, -3 occhiali da sole Katiusha, -4 lavagna del bar Gabbah/Irina) con indirizzo Corso Telesio 90, Torino; la rotazione è in lib_extra.json (campo rot).

## Ricambio di metà settimana (mercoledì sera)
Solo il punto 3 (parlati), con 6 slot diversi da quelli rifatti domenica (guarda `git log` di lib/v-*), poi punto 4 e commit. Niente classifica.

## Pulizia
`python3 tools/pulizia.py` toglie TG audio, clip del giorno e palinsesti con più di 14 giorni e i file lib/w non più usati (i testi tg/*.txt restano).
- Rotazione: NOVITA in palinsesto.py (brani nuovi, peso 3, max 6/giorno; gli altri max 5). La scelta favorisce i brani passati meno oggi e non sentiti da più tempo: quasi tutto il catalogo gira ~5 volte al giorno. Dicembre: XMAS (4 brani natalizi, ~1 per ora di giorno, di più dal 15) + jingle di Natale tra i jingle. Ogni ora 7-22 (non Rock+) ha un parlato "jolly" in più verso :40 preso dagli altri programmi (lista JOLLY); togli i brani da NOVITA dopo 3-4 settimane. Dopo aver aggiunto brani lancia `python3 tools/code_brani.py` (calcola la coda per le dissolvenze).
- Pubblicità in blocchi a :20 (60% delle ore) e :50 (Visionottica), con jingle j-pub-in / j-pub-out se esistono.
- Spot delle maglie: la copertina è img/song/<id spot>.jpg (640x640, foto della maglia dal sito EDT); per uno spot nuovo di una maglia aggiungi la sua immagine, poi rigenera il palinsesto.
- Rotazione v2 (3/12/2026): stesso brano mai entro 2 ore (GAP in palinsesto.py; in Officina Rock può scendere a 75 min per restare nel genere), versioni dello stesso brano (II, III, Irish, ska, Edition) a 2 ore; tetto 6 passaggi/giorno, 7 per NOVITA (tenere al massimo ~8 novità, le più recenti). L'ultimo brano dell'ora non viene più troncato: il generatore incastra 1–2 brani interi e chiude con jingle/spot. 75% dei brani pescati dal genere del programma; i brani di un programma in arrivo nelle 3 ore successive vengono tenuti da parte. I brani in classifica non passano nelle ore attorno alla Classifica.
- Nomi dei programmi dal 3/12/2026: Notte Ignorante, Sveglia Easy, Prima Marcia (ex Giro Easy, Linus 9–11), Officina Rock (ex Rock+, Renard 19–21 dal 11/12), Trattoria Gusta Ranch (ex Pranzo Ignorante), L'Ora degli Opossum, Donne & Spritz (ex Aperitivo EDT), Pronto Purcello (ex Soccorso Purcello, 11–12 dal 11/12), Gabbah Night (ex Battle & Festa), Classifica EDT. Le chiavi interne (giro, rock, pranzo, aperitivo, purcello, battle) e gli id dei parlati (v-giro-*, v-rock-* ...) restano uguali. "Giro Easy" resta il nome dei brani e del gioco.

## Moderazione automatica (dal 4/12/2026)
Vocali e dediche NON si scrivono più direttamente su Firebase: passano dal Worker Cloudflare `radio-edt-moderazione`
(https://radio-edt-moderazione.radio-edt.workers.dev, codice in `tools/moderazione/`, account Cloudflare di ilgabbah@gmail.com via GitHub).
Il Worker trascrive i vocali (Whisper), controlla i testi con l'AI (livello A scelto dal Gabbah: parolacce e bestemmie passano;
bloccati insulti pesanti seri, razzismo/odio, sesso esplicito, minacce, dati personali/accuse gravi, pubblicità) e solo se ok scrive in /vocali o /richieste.
Tasto "⚑ Segnala" su sito e app: 2 segnalazioni da reti diverse = tolto per tutti + mittente bloccato (/bloccati).
Nel riepilogo della domenica aggiungi una riga "Moderazione" dai numeri di `curl https://radio-edt-moderazione.radio-edt.workers.dev/riepilogo?giorni=7`
(vocali/dediche passati e bloccati, tolti per segnalazioni, motivi). Il Gabbah non deve moderare a mano; admin.html resta solo per emergenze.

## Canzoni richieste e streaming (dall'11/12/2026)
Nel riepilogo della domenica aggiungi la sezione "Richieste" con `python3 tools/richieste.py 7`: brani più richiesti con le dediche,
divisi tra già usciti su Spotify (pal/streaming.json) e NON ancora usciti = candidati da pubblicare con Ditto (li sceglie il Gabbah).
`pal/streaming.json` = {id brano: {u: smart link ditto.fm, t: titolo}}: sito e app mostrano «Ti piace? Salvala su Spotify» sul brano in onda
e dopo una canzone richiesta. Quando un brano nuovo esce su Ditto, aggiungi qui il suo smart link (dashboard Ditto › uscita › Get Your SmartLink).
Parlati Spotify fissi (lib/v-stm-*.m4a, testi approvati dal Gabbah l'11/12, `tools/stm_parlati.py`): Linus 9:20, Costa 12:20, Katiusha 14:35, Angelo 16:20, Svetlana 17:20;
Irina (anteprima e pre-save Christmas Madness Irish) 22:20 fino al 21/12. Sono in lib_extra.json: non toglierli.
- Spot Cattive Marce (22/12/2026, ok del Gabbah): 17 spot v-spot-cattive-* in lib_extra.json, 4 al giorno (~10:40, nel weekend 9:40; 14:50, 19:50, 22:40). Auguri fino al 26/12 (quello di tutte solo 24-25/12), dal 27/12 al 6/1 completo EDT + presentazione + bikini, dal 7/1 solo i 4 bikini. Si spengono da soli (from/to): non toglierli. Mai nelle ore delle barzellette di Maggie (7-8).
- Spot Cattive Marce "Canti di Natale" (22/12/2026, ok del Gabbah): v-spot-cattive-canti (audio del video + firma di Svetlana) in lib_extra.json, 12:45 / 18:30 / 21:45 dal 23 al 26/12; si spegne da solo.
- Spot Christmas Madness 2 (22/12/2026): v-spot-madness-ponpin in lib_extra.json, 13:35 / 17:40 / 20:40 fino al 26/12 e 9:20 il 27/12; si spegne da solo.
