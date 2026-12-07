# Risultati, confronto con la letteratura e novità — base per gli articoli (7 dicembre 2026)

Claude, con la revisione di Codex dove indicato. Letteratura: solo quella già letta per intero e verificata
(`docs/LITERATURE_SYNTHESIS_20261202.md`, `docs/LITERATURE_UPDATE_TILT_FLUX_20261202.md`, Jha et al. 2020 letto il 7/12).
«Non trovato nei lavori letti» non equivale a «nuovo»: ogni affermazione di novità va ricontrollata prima di un testo.
Etichette: **ottenuto** (risultato con regola fissata prima), **indeciso** (misura fatta, intervallo che contiene lo zero o
segnale dipendente dalle scelte), **da ottenere** (protocollo o corsa in preparazione).

## 1. Tabella

| # | Misura | Stato | Risultato | Letteratura | Che cosa aggiungiamo |
|---|---|---|---|---|---|
| 1 | Quenching con l'attività emisferica, dentro il ciclo, regione per regione (BQ-HMI; MQ) | **ottenuto: non rilevato** | −0,65° [−1,63; +0,34] a 16°; MQ β = −2,25 [−6,6; +2,1]; potenza dichiarata bassa | Fra cicli: Dasi-Espuig 2010 (r = −0,95/−0,79), Jiao et al. 2021 (r = −0,85); deboli Işık 2018, Yeates 2024. Dentro il ciclo regione per regione: non trovato nei lavori letti | Primo test pre-registrato dentro il ciclo sui tilt magnetici HMI, con potenza dichiarata |
| 2 | Tilt contro flusso: entro la regione meno fra regioni (epoche giornaliere) | **ottenuto** | +3,81° [+1,30; +6,33] entro ±40° (calibrato); a ±50° +1,55° [−1,24; +4,34], causa aperta | Stesso segno: Sreedevi 2024 (+3,19 ± 0,75° per 10²² Mx), Nogueira 2026; nessuna dipendenza: Stenflo & Kosovichev 2012, Will 2024, Schunker 2020; Sreedevi 2025 senza crescita dopo l'emersione | Separazione entro/fra regioni sulla stessa HARP, non trovata nei lavori letti |
| 3 | Pendenza di Joy contro flusso a parità di attività (BQ-D) | **indeciso** (preliminare) | β_l = 9,48 ± 3,34 per unità di sin λ per decade; margine BIC stretto; previsione fuori campione da fare | Come sopra | Stima a parità di attività con covarianza completa (AR(1) per rotazione, famiglie) |
| 4 | Joy ciclo 25 meno ciclo 24, stessa fase | **ottenuto: non distinguibile da zero** | +1,78° [−1,27; +4,61] (97,5 %); concordanza L2 +0,32° e +0,50°; sensibilità bassa (2,2 % contro 1,1 % sotto il nullo) | Will et al. 2024 (SHARP): ciclo 25 parziale più ripido (0,60 ± 0,15); Zeng et al. 2024 dipendente dall'intercetta | Confronto sulla stessa finestra di fase con procedura validata e tre fit concordi |
| 5 | Tilt dopo meno prima del massimo di flusso, a parità di flusso (3e) | **indeciso** | −5,32° [−11,91; +1,27]; cluster e supporto largo escludono lo zero ma sono più permissivi; pesi di flusso +3,09° | Kosovichev & Stenflo 2008 (tilt da ~0 a 6° durante l'emersione, verifica parziale); Sreedevi 2025 (regioni ricondotte all'emersione) | Contrasto entro la regione a parità di flusso, calibrato su geometria del disco e fase incerta |
| 6 | Quenching con il campo locale (proxy radiale ispirata a Jha) | **da ottenere** (test pronto, revisione Codex) | Calibrazione: test lineare 61,8 % contro l'effetto di Jha, nullo 3,8 % | Jha et al. 2020: pendenza in calo di ~15° sopra ~2 kG (LOS MDI/HMI, f = 1/(1+(B/2,9 kG)^5,8)); non ritrovato da Qin et al. 2025; Jha 2024 preliminare | Test pre-registrato a flusso comparabile, con il campo separato dal flusso |
| 7 | Vantaggio predittivo del flusso fuori campione (D3 contro D1) | **da ottenere** | Potenza a 5 blocchi: 65 % sopra 2 nat con l'effetto stimato; collaudo B4 a 20 blocchi in corso | Non trovato nei lavori letti | Validazione incrociata temporale con potenza misurata |
| 8 | Mappa contro bipolo per il dipolo a tre anni | **ottenuto** (descrittivo) | Mediana −0,7 % [q10 −26 %, q90 +13 %]; flusso basso −0,9/+4,4 %, medio −6,6/+12,3 %, alto −27/+36 %, complesse oltre ±100 % | Yeates 2020: bipoli +24 % sulla variazione del dipolo (1090 regioni HMI); Luo, Jiang & Wang 2026: +54–96 % con bipoli simmetrici | Replica con il ciclo 25 e scomposizione per tipo di regione → regola sulla sorgente per il bilancio polare |
| 9 | Trasporto superficiale contro mappe HMI successive a 1–4,5 giorni (verifica cieca su 48 coppie; BT bayesiano) | **da ottenere** (corsa dal 7/12 sera, 4–5 notti) | Sviluppo: bordo 72/72; sulle posizioni il trasporto sbaglia più della sola rotazione (0,47° contro 0,32° per √giorno), effetto atteso della diffusione | Confronto con l'evoluzione osservata con errore dalla ripetibilità: non trovato nei lavori letti (assimilazione ADAPT non letta) | Verifica cieca pre-registrata e confronto bayesiano MP/MR/MS sulle stesse coppie |
| 10 | Verifica della previsione di Wang et al. 2026 per il campo polare (B2) | **ottenuto** (un punto per emisfero) | Nord: HMI −0,65 G contro −0,72 ± 0,21 G previsti; al Nord più vicina della persistenza, al Sud il contrario | Wang, Jiang & Luo 2026 | Verifica indipendente di una previsione pubblicata |
| 11 | Attribuzione del campo polare Nord 2025–26 alle regioni HMI (B1) | **da ottenere** (bozza avanzata, dopo la verifica SFT) | Regole: 1.380 sorgenti comuni, mappa primaria, confronto mappa/bipolo nella fascia 60–75° N (tolleranza 0,03 G), regioni a polarità singola escluse (3 % del flusso) | Gruppo di Beihang (ARISE, SFT 2010–2024, r = 0,98 sul dipolo, flussi HMI × 1,36) | Errore propagato regione per regione e attribuzione con/senza coorte |
| 12 | Ponte fra strumenti MWO–MDI–HMI (terne quasi simultanee) | **ottenuto** (descrittivo, 13 terne del 2010) | MDI − HMI: mediana d_γ −0,52°, |d_ax| 0,92°; MWO − HMI: −1,24°, |d_ax| 7,83° | Da cercare in letteratura (confronti di tilt fra strumenti) | Base per il quenching fra cicli con MWO 1974–2012 + MDI + HMI (BQ-M) |

## 2. Che cosa c'è di nuovo (formulazione prudente)

1. **Metodo:** analisi pre-registrate con regole fissate prima dei dati, potenza misurata su simulazioni del disegno reale,
   un solo fit osservato per protocollo, revisione mutua di due agenti, riconteggi indipendenti, semi e impronte registrati.
2. **Quenching dentro il ciclo con l'attività emisferica, regione per regione,** sui tilt magnetici HMI: non rilevato, con
   l'intervallo e la potenza dichiarati.
3. **Dipendenza del tilt dal flusso scomposta entro e fra regioni** sulla stessa HARP: il contributo entro la regione è
   maggiore (+3,8°).
4. **Verifica cieca del trasporto superficiale** sull'evoluzione osservata a 1–4,5 giorni, con confronto bayesiano fra
   persistenza, sola rotazione e trasporto (in corso).
5. **Mappa contro bipolo per tipo di regione,** con il ciclo 25, tradotto in una regola per la sorgente del bilancio polare.
6. **Ponte del tilt fra MWO, MDI e HMI** su terne quasi simultanee (da confrontare con la letteratura).

## 3. Ipotesi di articoli (da decidere con Paolo Romano e Alessandro Bonanno)

- **Articolo 1 — Legge di Joy e quenching con HMI SHARP:** righe 1–7. Quasi pronto: mancano il test sul campo locale (6) e,
  se arriva in tempo, il confronto predittivo (7). Punti di forza: pre-registrazione e potenza dichiarata. Limite: 1,5 cicli.
- **Articolo 2 — Dalla sorgente BL al campo polare:** righe 8–11. Dopo la verifica SFT, BT e B1.
- **Più avanti — quenching fra cicli (BQ-M):** riga 12 come base, con MWO 1974–2012 + MDI + HMI.
