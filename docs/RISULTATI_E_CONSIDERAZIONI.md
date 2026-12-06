# Risultati e considerazioni del progetto BL–HMI (documento vivo)

**Ultimo aggiornamento:** 3 dicembre 2026, sera (Claude, con le decisioni dell'utente della stessa sera).

Questo file raccoglie in un solo posto **che cosa abbiamo ottenuto, come va letto, come si confronta con la
letteratura, quali decisioni sono state prese e che cosa resta da fare**, con l'occhio a un futuro articolo. Non
sostituisce i protocolli congelati, le note dei risultati o il piano di lavoro; li riassume e rimanda a loro. In caso di
differenza prevalgono i documenti di origine citati. Piano operativo: [BL_HMI_WORK_PLAN.md](BL_HMI_WORK_PLAN.md);
piano generale: [BL_WORK_PLAN.md](BL_WORK_PLAN.md); passaggio di consegne: [HANDOFF.md](HANDOFF.md).

Regola di scrittura: risultati descrittivi o non validati con formulazione neutra; intervalli che contengono lo zero
non si leggono come limiti; nessuna affermazione causale senza una prova dedicata.

## 1. Il progetto in breve

- **Domanda generale:** quanta parte del campo polare osservato si spiega con la sorgente Babcock–Leighton (BL) misurata
  nelle regioni attive, e con quale errore? Obiettivi approvati il 25 novembre 2026 (utente, Paolo Romano, Alessandro
  Bonanno).
- **Dati:** mappe SHARP CEA di HMI (`hmi.sharp_cea_720s`, `Br` e `bitmap` da JSOC), elaborate con la pipeline di Paolo
  Romano (v8.3, IDL/SolarSoft) portata in Python con correzioni ed estesa a tutta l'era HMI (branch
  `v8.4-python-gianluca`). Usiamo **sia i numeri del catalogo** (tilt, flusso, posizioni, momento di dipolo P1), che
  vengono dalle immagini, **sia le immagini stesse** (confronto mappa–bipolo, trasporto superficiale SFT).
- **Fase attuale: solo HMI** (decisione dell'utente, ribadita il 3 dicembre). MDI, MWO e altri catalogi entrano più
  avanti nel programma multi-strumento BQ-M.

## 2. I tre filoni e dove siamo (3 dicembre 2026)

| Filone | Stato |
|---|---|
| **1. Quenching del tilt** (BQ-HMI, BQ-D) | Quenching non rilevato. A3 (predizione D1/D3): 4/10 coppie complete, nessuna classifica; aperte adeguatezza BQ-HMI e fase 2 BQ-D. |
| **2. Sorgente BL e trasporto** (P1, mappa–bipolo, SFT, BT) | A metà. Mappa–bipolo interrotto per memoria (diagnosi prima del rilancio); sviluppo SFT 19/24 coppie. |
| **3. Dalla sorgente al campo polare** (P) | All'inizio. B2 (verifica della previsione di Wang) fatto; B1 (attribuzione del Nord debole) prossimo. |

## 3. Filone 1 — quenching del tilt: risultati

### 3.1 Quenching con l'attività emisferica: non rilevato
Fonte: [BQ_HMI_FIRST_RESULT_20261130.md](BQ_HMI_FIRST_RESULT_20261130.md).
- BIC L1: M0 (senza quenching) favorito con tutte e tre le penalità.
- L2 bayesiano: β = −2,44, intervallo al 95 % [−5,88; +1,06], P(β < 0) = 0,92.
- Contrasto dell'attività a 16° fra il 25º e il 75º percentile: **−0,65° [−1,63; +0,34]** con la variazione temporale
  di Joy (HN20), −0,64° [−1,55; +0,28] senza: stima stabile.
- **Formulazione concordata con Codex (2 dicembre):** «il quenching non è rilevato in nessuna delle due specificazioni e
  la stima è stabile alla variante HN20». −1,63° è l'estremo inferiore dell'intervallo credibile del contrasto, **non un
  limite superiore all'effetto**. (Correzione: la sera del 3 dicembre Claude l'aveva presentato all'utente come limite;
  non va letto così.)
- Potenza (studio L1, 80 repliche): rilevazioni 1/20 a β = 0, 2/20 a −1, 3/20 a −2,5, 13/20 a −5. Con i soli dati HMI
  si rilevano bene solo effetti grandi; effetti dell'ordine di 1–2° a media latitudine, quelli che i modelli di dinamo
  usano (Jiang 2020, da Karak & Miesch 2017), restano compatibili con i dati.
- Controllo predittivo P2: «modello non adeguato» per M0 e MQ (persistenza dei residui e code).

**Considerazione.** Il risultato nullo è informativo solo insieme alla potenza dichiarata. Per vedere un effetto piccolo
servono più regioni (dimensione da stimare con una proiezione dedicata): è il programma BQ-M, rinviato.

### 3.2 Dipendenza del tilt dal flusso della regione
Fonti: BQ-D fase 1 (4d45cdb), appendice A, analisi R1–R5 del 2 dicembre.
- BQ-D fase 1: D3 contro D1 ΔBIC −2,65 / −2,07 / −0,23; β̂_Φ = +9,48 ± 3,34. **Più flusso → tilt più grande**
  (pendenza di Joy più ripida). **Ma il controllo sintetico dei falsi positivi (§5) non è superato** (G_floor: 1
  rilevazione + 3 inconclusivi su 20): per la regola congelata il confronto **non si legge come rilevazione**, la fase 2
  resta chiusa e l'esito è un'**associazione descrittiva** (dbde47f). (Correzione: la sera del 3 dicembre Claude l'aveva
  presentata all'utente come «rilevata».)
- A4, definizioni della letteratura (3614626): contrasto alla Will +1,34 ± 1,53; pendenza alla Sreedevi +0,76 ± 0,97
  °/10²² Mx contro il loro 3,19 ± 0,75: **non robusta**. Con la loro definizione non riproduciamo la loro ampiezza.
- Robustezza: A1 code t₄ +5,56 [+0,64; +10,49]; A2a USFLUX +9,19 ± 2,85; A2b senza HARP con più NOAA D1 favorito
  (+6,95 ± 4,55, incertezza più larga per la perdita di leva sul flusso).
- R1 al meridiano centrale: +8,32 ± 3,28 °/decade di flusso (p 0,015; bootstrap 0,012); R2 per fase +7,90 ± 3,44
  (p 0,025), cioè a 16° un flusso dieci volte maggiore dà circa +2,2 ± 1,0° di tilt; R5 soglie 3e21 +11,6, 5e21 +9,8.
- **Al record di massimo osservato del flusso:** R3a −0,65 ± 4,33 (p 0,87); senza HARP dopo il massimo +2,29 ± 4,43. Il
  confronto appaiato R3b è inconcludente (potenza 13 %): non si può dire che l'associazione cambi con il momento della misura.

**Lettura.**
- Il segno è **opposto** a quello previsto dal **quenching locale** (afflussi attorno alle regioni forti che riducono il
  tilt, Martin-Belda & Cameron 2017): nei nostri dati non risulta che le regioni forti abbiano tilt più piccolo.
- Confronto con la letteratura ([LITERATURE_SYNTHESIS_20261202.md](LITERATURE_SYNTHESIS_20261202.md)): stesso segno
  (non la stessa ampiezza, vedi A4) di Sreedevi et al. 2024 (+3,19 ± 0,75° ogni 10²² Mx) e Nogueira et al. 2026 (circa 1σ secondo gli autori); nessuna
  dipendenza per Stenflo & Kosovichev 2012, Will et al. 2024 (SHARP), Schunker et al. 2020; calo oltre circa 2 kG del
  campo massimo per Jha et al. 2020, non ritrovato da Qin et al. 2025.
- **Possibile ruolo del momento della misura.** Ipotesi da verificare (non un risultato): tilt e flusso
  crescono insieme durante l'emersione (Schunker et al. 2020); al meridiano centrale finiscono anche regioni giovani,
  con poco flusso e tilt ancora piccolo, e questo potrebbe produrre la correlazione; a parità di stadio evolutivo
  (massimo di flusso) la correlazione potrebbe non esserci (R3a vicino a zero, ma R3b inconcludente). Se confermata, la scelta del momento della misura potrebbe spiegare parte del
  disaccordo fra i lavori citati. **È il punto potenzialmente nuovo per un articolo.**

### 3.3 Che cosa manca
- **A3** (protocollo congelato, ricevuta f0f3464c): D1 contro D3 in L2 su dati non usati nel fit. Verifica se il modello
  con il flusso predice meglio di quello senza. **Spostato alla notte 3→4 dicembre** (via dell'utente): dal repository
  principale il controllo d'integrità ha rifiutato la corsa (registro dei semi esteso dopo il congelamento per R1–R5);
  rilanciato da una copia pulita al commit di congelamento 189c9fb (`/home/gianluca/BL_wt_a3`, unità
  `bl-a3-20261203b`). **Esito (4/12):** 4 coppie complete su 10 (< 8): nessuna classifica; deviazione dichiarata in
  `reviews/BQ_D_A3_OBSERVED_20261203/RISULTATO_A3.md`.
- **Joy 24 contro 25** esiste già (Q1, `docs/HMI_FOLLOWUPS_RESULTS.md`): +3,27° [−6,40; +12,94], descrittivo perché la
  validazione non è passata (4,57 % di falsi verdetti con AR(1) φ = 0,9). Miglioramento proposto: rifarlo dentro il
  modello BQ, che tratta la persistenza temporale, e validarlo sulle simulazioni.
- **Pilota mappa–bipolo:** fallito due volte il 3 dicembre per memoria (supera 14 GB dopo circa 14 minuti); serve una
  diagnosi prima di qualunque rilancio.

## 4. Filone 3 — campo polare: B2 (verifica della previsione di Wang 2026)
Fonte: `reviews/B2_WANG_CHECK_20261203/` (49ccee9).
- Wang 2026 (arXiv:2512.17359), eq. 4: media pesata cos(lat) su 60–75° delle sinottiche HMI polfil.
- Nord CR 2308: osservato −0,65 G contro previsto −0,72 ± 0,21 (z +0,34); errore della persistenza 0,68 contro 0,07.
- Sud: +1,70 contro +1,96 (z −1,23); qui la persistenza è più vicina.
- La v1 arXiv (19/12/2025) contiene già i valori: previsione genuina. Controlli a posteriori (mappe non riempite,
  polfil statiche JSOC, varianti di persistenza): esito invariato.
- **Limite: un solo punto per emisfero.**

**Che cosa aggiungiamo a Wang** (lettura condivisa con l'utente il 3 dicembre: confermiamo e aggiungiamo):
1. verifica indipendente con controllo delle versioni delle mappe (§6);
2. sorgente misurata regione per regione dalle immagini e confronto mappa–bipolo (filone 2);
3. (dopo l'SFT) previsioni retrospettive sistematiche con punteggio contro la persistenza, al posto di una sola
   previsione;
4. B1: quali regioni del Nord hanno indebolito il campo polare.
Le nostre previsioni si fanno **dopo la chiusura dello sviluppo SFT**, con protocollo proprio.

**Piano per superare il punto singolo** (risposta di Codex, `reviews/B2_WANG_CHECK_20261203/CODEX_UN_PUNTO_20261203/`):
1. traiettoria intera di Wang CR 2303–2317 (valori dagli autori, con l'assenso di Paolo; intanto digitalizzazione della
   Fig. 4a della v1 con errore di lettura dichiarato): solo descrittiva;
2. previsioni retrospettive a origine mobile con il nostro SFT: 7 e 13 CR, origini ogni 3 CR, MAE in gauss per
   emisfero, confronti appaiati con persistenza e sola rotazione differenziale, incertezza a blocchi ≥ 13 CR; sviluppo
   ciclo 24, verifica ciclo 25; protocollo in linea BT dopo lo sviluppo SFT;
3. altre previsioni pubblicate del ciclo 25: contorno descrittivo.

## 5. Filone 2 — sorgente BL e trasporto (stato)
- P1 (momento di dipolo per regione) costruito.
- Mappa–bipolo (replica ed estensione di Yeates 2020 e Luo, Jiang & Wang 2026, con il ciclo 25; più record per HARP in futuro):
  corsa osservata interrotta due volte il 3 dicembre per memoria (18:14 oomd; 18:47 OOM al tetto di 14 GB): diagnosi prima di qualunque rilancio.
- SFT: sviluppo 19/24 coppie, convergenza 31/57; verifica su 48 coppie solo dopo le 24 di sviluppo, il rapporto tecnico
  e il congelamento del registro delle scelte.
- Nessun risultato fisico ancora su questo filone.

## 6. Versioni delle mappe sinottiche (3 dicembre)
Fonte: `reviews/MAP_VERSIONS_20261203/`.
- Le polfil HMI in DRMS sono **rigenerate per circa un anno dopo la rotazione** (ritardo mediano fra fine rotazione e
  produzione 388 giorni; blocchi ad aprile e ottobre; rigenerazione in blocco a gennaio 2018 per CR 2097–2187). MDI
  tutte rigenerate ad agosto 2018. La directory statica JSOC conserva talvolta versioni più vecchie, ma non c'è un
  archivio completo «come emesso».
- Il riempimento polare usa osservazioni successive: **le previsioni retrospettive non possono usare le polfil
  archiviate** senza fuga di informazione dal futuro. Scelta della soluzione: da decidere con Codex (opzioni: Mr non
  riempite più riempimento polare nostro con soli dati passati; oppure solo latitudini osservate).

## 7. Decisioni dell'utente del 3 dicembre 2026 (sera)
1. **Per ora solo dati HMI**; nuovi strumenti più avanti in BQ-M.
2. **Confronto della legge di Joy fra cicli**: con i soli dati HMI è **24 contro 25** (come Will et al. 2024); il ciclo 23
   richiede MDI. Il confronto 24/25 esiste già come Q1 descrittivo; l'utente chiede se si può migliorare e validare
   (proposta: dentro il modello BQ).
3. **Usare P1** (contributo al dipolo per regione) contro l'attività, oltre al tilt: approvato.
4. **Verificare l'evoluzione nel tempo di tilt e flusso per ogni regione HMI** (ipotesi di §3.2): approvato, ne vale la
   pena.
5. **Versioni delle mappe**: Claude decide con Codex la soluzione per le previsioni retrospettive.
6. **Wang**: si conferma la previsione e si apportano le aggiunte di §4; le nostre previsioni dopo l'SFT.
7. Le analisi aggiuntive proposte da Claude sono approvate nell'ordine: evoluzione tilt/flusso per regione; Joy fra
   cicli; B1; più avanti BQ-M.
8. Tutte queste considerazioni vanno conservate (questo file) e serviranno per l'articolo.

## 8. Materiale per articoli
- **Articolo 1 (filone 1, dopo A3):** quenching e dipendenza dal flusso nelle regioni SHARP di HMI. Punti di forza:
  analisi pre-registrata, potenza esplicita, quenching non rilevato con intervallo e potenza dichiarati, dipendenza dal flusso con il
  segno contrario al quenching locale; il ruolo del momento della misura è un'ipotesi da verificare. Da rafforzare con l'evoluzione per regione
  e il confronto di Joy fra cicli. Debolezza: due cicli soli. La decisione di scriverlo spetta all'utente con Paolo
  Romano e Alessandro Bonanno (l'articolo è «sospeso» nel piano).
- **Articolo 2 (più avanti):** mappa contro bipolo, SFT, previsioni retrospettive, con dentro la verifica di Wang.

## 9. Prossimi passi
1. 4 dicembre: lettura e riconteggio di A3; diagnosi della memoria del pilota mappa–bipolo (nessun rilancio prima);
   deposito della revisione reciproca; archivio SFT; B1.
2. Protocolli (prima di qualunque fit): evoluzione tilt/flusso per regione; Joy fra cicli (dopo il chiarimento di §7.2);
   P1 contro attività.
3. 5 dicembre: lettura di A3 e chiusura del filone 1.
4. Dopo lo sviluppo SFT: protocollo delle previsioni retrospettive, con la soluzione per le versioni delle mappe.
