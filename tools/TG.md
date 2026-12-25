# Radio EDT – TG del Gabbah (ogni mattina)

Obiettivo: il TG del giorno, letto dal Gabbah, va in onda alle 7:30, 12:30, 16:30 e 19:30 (stesso file).

1. Clona il repo `ilgabbah-ux/radio-edt` (add_repo, accesso push) e lavora nella copia.
2. Cerca le notizie VERE di oggi (data di oggi, fuso Europe/Rome) con WebSearch (modalità extended se i risultati sono vecchi):
   Italia, Piemonte, moto/motori/enduro, una curiosità, il meteo in Piemonte. Usa solo notizie con data di oggi o di ieri sera,
   controllate su fonti affidabili (ANSA, Sole 24 Ore, LaPresse, Rai, Corriere, La Stampa, Arpa Piemonte per il meteo).
3. Scrivi 4–5 notizie (in tutto ~1 minuto e mezzo, max ~1.300 caratteri): ogni notizia riscritta con parole tue, poi un commento goliardico EDT
   di una riga. BATTUTE: segui `tools/BATTUTE.md` (temi nuovi dei personaggi, tormentoni storici max 1 volta a settimana,
   controlla e aggiorna `tools/battute_usate.txt`).
   REGOLE: niente battute su morti, incidenti, crimini, disastri, vittime o malattie (quelle notizie si saltano);
   sulla politica solo fatti, senza prendere parte e senza battute su politici; niente battute sulla moglie di Angelo;
   non inventare nulla che non sia nelle fonti. "EDT" si scrive "E di ti". Numeri scritti in lettere se ambigui.
   Separa le notizie con "[pause]" dopo la notizia e prima del commento.
4. Genera la voce con ElevenLabs (creative_generate_speech, model_id eleven_v4, voice_id eZvVH4Fw9PHd2RmA5XnA, generations_count 1),
   scarica l'mp3 (creative_get_generations → full_res_url) in /tmp/tg_news.mp3.
5. Salva il testo del TG in `tg/AAAA-MM-GG.txt` (serve per il clip social settimanale). Poi `python3 tools/tg.py AAAA-MM-GG /tmp/tg_news.mp3` (monta sigla + notizie + chiusura con la base e lo inserisce nel palinsesto di oggi).
6. (il commit lo fai alla fine, al punto 9)
7. PARLATI NUOVI DEL GIORNO (dopo il TG, stessa sessione). Scrivi 3 battute nuove e diverse da quelle dei giorni prima
   (guarda `giorno/*/titoli.txt` degli ultimi 7 giorni e `tools/battute_usate.txt`, regole in `tools/BATTUTE.md`), per 3 programmi diversi di OGGI che non sono ancora iniziati
   (dopo le 9:00): una battuta da 10–20 secondi, voce del conduttore del programma (voice_id in tools/SETTIMANALE.md), stesse regole dei testi.
   Una generazione ElevenLabs per voce (generations_count 1); se un parlato ha due voci, due generazioni e passi i due mp3 in fila.
   Poi per ognuna: `python3 tools/clip.py AAAA-MM-GG ORA MINUTO "Titolo breve" voce1.mp3 [voce2.mp3]` (minuto tra 15 e 45).
8. DEDICHE DEL GIORNO: leggi le richieste arrivate nelle ultime 24 ore:
   GET https://radio-edt-default-rtdb.europe-west1.firebasedatabase.app/richieste.json?orderBy=%22ts%22&startAt=<ms di 24h fa>
   (ogni richiesta: name, msg, ts). Se ce ne sono: Svetlana (h9lZ6idL2GeKKarend4L) le legge in un unico parlato (max 5, salta insulti,
   volgarità pesanti, dati personali, numeri di telefono, nomi di persone esterne all'EDT prese in giro) →
   `python3 tools/clip.py AAAA-MM-GG 17 30 "Le dediche di oggi" voce.mp3`. Se non ce ne sono, niente. Prima scarta le dediche che non passano il filtro: `from ok_dedica import ok` (tools/ok_dedica.py: niente link, lettere a caso, insulti).
9. Commit normale di tg (m4a e txt), giorno e pal, `git push origin main`.
10. Se le notizie non si trovano o qualcosa va storto: NON pubblicare un TG vecchio. Il palinsesto va avanti con la musica.


## Barzellette di Maggie (solo giorni di scuola, lun–ven non festivi: calendario Piemonte in `tools/controllo.py`, funzione giorno_di_scuola)
Ogni mattina 3 barzellette NUOVE per bambini (pulite, brevi, 15–25 s l'una), mai ripetute: prima leggi `tools/maggie_usate.txt` e scegline di diverse, poi aggiungi una riga per ognuna (data + battuta finale).
Voce Maggie m8F8F2jyrUFZrIlGrm0e (eleven_v4, generations_count 1). Poi, per ognuna:
`python3 tools/clip.py AAAA-MM-GG 7 15 "Le Barzellette di Maggie" b1.mp3 --al-posto-di v-maggie-1`
`python3 tools/clip.py AAAA-MM-GG 7 45 "Le Barzellette di Maggie" b2.mp3 --al-posto-di v-maggie-2`
`python3 tools/clip.py AAAA-MM-GG 8 5 "Le Barzellette di Maggie" b3.mp3 --al-posto-di v-maggie-3`
(fai prima le barzellette e poi gli altri parlati: devono essere pronte entro le 7:10).

## Le Stelle di Katiusha – l'oroscopo del giorno (ogni giorno, rubrica approvata dal Gabbah il 12/12)
Se `giorno/AAAA-MM-GG/oroscopo.m4a` esiste già, salta. Altrimenti scrivi un oroscopo NUOVO per tutti i 12 segni (~1:40 di voce, ~280 parole):
parodia dell'astrologo da TV, Katiusha seria e drammatica ma con previsioni assurde (pianeti che trovano parcheggio, spritz, capi, messaggi non letti…).
Apertura «Buongiorno, anime inquiete. Sono Katiusha, e le stelle oggi mi hanno parlato…» con una battuta diversa ogni giorno; chiusura
«Le stelle hanno parlato…» + battuta + «Radio E di ti, se non la ascolti sei gheiòver!». Una frase (max due) per segno, battute mai ripetute:
leggi e aggiorna `tools/oroscopo_usate.txt` (una riga per battuta). NIENTE battute sugli amici EDT (scelta del Gabbah: così il testo non va approvato ogni giorno),
niente malattie, morti, politica. Tag ElevenLabs ammessi: [mysterious] [dramatic] [pause] [whispering] [softly] [excited].
Voce Katiusha 6Q6pz5rSDEoPiYWAGxZb (eleven_v4, generations_count 1) → /tmp/oroscopo.mp3, poi `python3 tools/oroscopo.py AAAA-MM-GG /tmp/oroscopo.mp3`
(va in onda 8:40, 12:50, 16:40, 21:40 e finisce in Riascolta). Salva il testo in `giorno/AAAA-MM-GG/oroscopo.txt`. Committa anche lib/x-giorno-*-oroscopo.m4a e img/song/.

## Pronuncia
Nei testi per la voce scrivi sempre "E di ti" (mai EDT) e "gev" in minuscolo (mai GEV, altrimenti la legge lettera per lettera; in inglese, es. "Fuck the GEV", scrivi "Fuck the jev").

## Il meteo del pilota (ogni giorno alle 8:15; il venerdì anche alle 18:15 con le previsioni del weekend)
Cerca sul web il meteo VERO di oggi per Torino e Cuneo (temperature, pioggia/neve, vento; il venerdì sera: sabato e domenica).
Svetlana (h9lZ6idL2GeKKarend4L, eleven_v4, generations_count 1) legge ~25 secondi: dati veri e poi una battuta da enduristi
(fango, gomme tassellate, giro easy), mai inventare dati; se non trovi previsioni affidabili salta il meteo.
`python3 tools/clip.py AAAA-MM-GG 8 15 "Il meteo del pilota" meteo.mp3`
il venerdì anche `python3 tools/clip.py AAAA-MM-GG 18 15 "Il meteo del weekend" meteo_we.mp3`.
