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
  si rilevano bene solo effetti grandi; effetti dell'ordine di 1–2° (≈10–13 % del tilt di Joy), che nel modello di
  Karak & Miesch 2017 bastano a limitare la crescita, restano compatibili con i dati.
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
  (non la stessa ampiezza, vedi A4) di Sreedevi et al. 2024 (+3,19 ± 0,75° di ⟨γ⟩/⟨sin λ⟩ ogni 10²² Mx, ≈ 0,9° di tilt a 16°) e Nogueira et al. 2026 (circa 1σ secondo gli autori); nessuna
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
2. **Confronto della legge di Joy fra cicli**: con i soli dati HMI è **24 contro 25** (Will et al. 2024 confrontano 23, 24 e 25, con MDI per il 23); il ciclo 23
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

## 10. Aggiornamento del 7 dicembre 2026 (Claude; dal pomeriggio Codex senza token, revisioni di Claude da solo)

Tutti i numeri qui sotto sono stati verificati sui file delle corse; le letture seguono le regole fissate prima.

### 10.1 Filone 1 — tilt
- **Tilt–flusso, epoche giornaliere (2.217 HARP, ±40°, 16°):** pendenza entro la regione +5,47° per decade, fra regioni
  +1,65° (descrittive); contrasto entro − fra **+3,81° [+1,30; +6,33]**, l'unica stima calibrata. A ±50° (2.229 HARP)
  +1,55° [−1,24; +4,34]; sulle stesse 2.217 HARP lo spostamento appaiato aggiungendo le epoche 40–50° è −2,17° [−4,01; −0,32],
  causa aperta (3a-a). Prima/dopo di pendenza sulle stesse 104 HARP: +17,20° [−19,47; +53,87], inconclusivo.
- **Joy 24–25 (protocollo congelato, fit unico):** sulla finestra di fase comune (2.187 HARP) il contrasto 25 − 24 a 16° è
  **+1,78° [−1,27; +4,61]** (97,5 %), non distinguibile da zero; T2 uguale (+1,75°). Sensibilità bassa: cali di 0,66° e
  1,32° rilevati nel 2,2 % e nell'8,6 % delle simulazioni contro l'1,1 % sotto il nullo. Concordanza L2 (M0, 4 catene,
  convergenza raggiunta): **+0,32° [−1,66; +2,62]**, P(Δ<0) = 0,37: stesso segno, intervallo più stretto, stima più
  piccola (le code pesanti pesano meno le regioni anomale). MQ: +0,50° [−1,48; +2,79], P(Δ<0) = 0,29, attività β = −2,25
  [−6,6; +2,1]. Tutte le varianti concordano. Lettura:
  `reviews/JOY_24_25_OBSERVED_20261207/LETTURA_CONCORDATA.md`.
- **3e, tilt dopo meno prima del massimo a parità di flusso (emendamento E1 congelato, fit unico):** sulle 65 HARP
  appaiabili **−5,32° [−11,91; +1,27]**, contiene lo zero (copertura calibrata 93,8 %, esclusione dello zero sotto il nullo
  6,2 %). Geometria simulata ≈ ±0,8°, non sottratta; l'epoca «dopo» è in media 35° più a ovest. Sensibilità calibrate:
  cluster −5,32° [−10,39; −0,25], supporto largo (19 HARP) −9,46° [−16,51; −2,41]; pesi di flusso +3,09° [−6,68; +12,86].
  Esplorazione a posteriori: il valore negativo viene dalle fasce di flusso bassa e media con code pesanti, la media pesata
  da pochissime regioni intense. Segnale suggestivo, dipendente dalle scelte di analisi.
- **Quenching con il campo locale (congelato, fit l'8/12):** campo massimo misurato su tutte le 2.485 mappe; sulla scala di
  Jha et al. 2020 (lisciatura 3 px, × 1,4) 1.528 regioni sopra 2 kG, in tutti i quartili di flusso. Calibrazione A4 v2 sul
  disegno reale (1.603 regioni): test lineare R3 con falsi positivi 3,8 % sotto il nullo e potenza 61,8 % contro l'effetto
  di Jha (20,8 % a metà effetto); la sola flessione oltre 2 kG 7 %. Protocollo congelato il 7/12 dopo tre giri di revisione
  mutua con Codex (testo 934207e, ricevuta 76aa0ee: impronte di 21 moduli, catalogo P1, SILSO, tabelle del campo, vettore
  iniziale D3, disegno); verdetti solo sul fit principale, sensibilità descrittive. Grandezza riportata: c e il cambio di
  tilt a 16° fra 2 e 3,5 kG con il suo intervallo. Fit unico programmato l'8/12 alle 9:10.
- **Vantaggio predittivo del flusso (D3 contro D1):** la simulazione di potenza L1 mostra che il confronto può dare un
  verdetto (a cinque blocchi: falsi positivi 2,5 % sopra 2 nat, potenza 65 % con l'effetto stimato, 100 % con il doppio).
  Il punteggio SMC di A3 non regge blocchi di verifica oltre circa 336 record: si passa a 20 blocchi (B4, collaudo in corso:
  tappa 1 superata, tappa 2 il 7/12 fino alle 17:40, tappa 3 l'8/12; B4 passa solo con 20/20 coppie complete).
- **3a-a e 3a-b (codice pronto, 7/12):** prova sintetica flusso × longitudine sul calo del contrasto fra ±40° e ±50°
  (`scripts/tilt_flux_lon_synth.py`, selftest 12/12: N0 uguale al 3a allo stesso seme; ampiezze tarate sulle famiglie
  riservate, a₁ = 60,2 e 37,6 gradi per dex; T38 pulito +3,810 a ±50° e +3,846 a ±40°) e descrittivo per fasce di |LON|
  (`scripts/tilt_contrast_lon_bands.py`, selftest 9/9 su tilt sintetici). Anche nel caso sintetico le stime per fascia
  variano da 4,3 a 6,8 contro 5,5 veri: le fasce da sole non isolano una causa. **Esito (9/12, protocollo congelato
  3a19f21):** nessuna delle distorsioni provate riproduce insieme il contrasto a ±40° e il suo calo a ±50° (P(entrambi) =
  0/500 negli scenari ancorati); con contrasto costante, T38 da solo non dà il calo (0/500) e i due scenari con distorsione
  negativa lo riproducono (100 % e 6,8 %) ma quasi mai il contrasto a ±40° (0 % e 0,6 %). Per fasce sui dati la pendenza
  entro regione è +7,15 / +3,53 / +2,04 (0–20°, 20–40°, 40–50°); il calo viene da C_w che scende (5,47 → 4,08) e da C_b che
  sale (1,65 → 2,43). Descrittivo; causa aperta.
- **3f, fase contro posizione sul disco (9/12, protocollo congelato f9ca387, fit unico):** nessun salto brusco rilevato al
  massimo di flusso: δ = −0,03°, intervallo calibrato [−2,05°; +1,77°], T10 0,002 contro la soglia 8,24 (potenza 94 % a −3°);
  a ±40° −1,55° [−3,57; +0,25] descrittivo. Un salto della grandezza del 3e (−5,3°) non è compatibile; evoluzione graduale
  aperta.
- **3g, evoluzione graduale del tilt (9/12, bozza non congelata, solo tilt sintetici): chiuso come non separabile, nessun
  fit osservato.** Identificabilità: l'andamento lineare nel tempo dentro la regione non è identificabile (collineare con la
  longitudine, VIF 100,5); la curvatura τ² è oltre la soglia (VIF 12,0 > 10); resta il cambio di velocità al massimo di flusso
  (VIF 4,4, 635 regioni). Calibrazione (27 scenari × 500 repliche, seme 37_100_000): i nulli di tempo lineare puro e di
  pendenze in longitudine diverse per regione sono innocui (falsi positivi 0 %), ma le distorsioni flusso × longitudine del
  3a-a all'ampiezza ancorata spostano κ di ±1,08 gradi al giorno (FLw), quanto l'alternativa centrale: soglia sul caso
  peggiore T* = 98,0, potenza 3 % a κ = −1 (100 % solo a −2). Per la regola fissata prima il cambio di velocità al massimo non
  si separa, con questo disegno, da una distorsione flusso × longitudine di quell'ampiezza; il fit osservato non si fa e il
  disegno non viene rivisto dopo aver visto la calibrazione. Senza i nulli del 3a-a la potenza sarebbe 66 % a −0,5 e 100 % a
  −1 (solo descrittivo, non è la regola). Lettura: con l'HMI giornaliero l'evoluzione graduale del tilt dentro la regione
  resta non identificabile; il salto brusco al massimo resta escluso dal 3f. Riaprirlo richiederebbe un vincolo indipendente
  sull'ampiezza della distorsione flusso × longitudine (oggi a₁ è una scala di sensibilità, non una stima).
  Documenti: `docs/PROTOCOL_TILT_3G_GRADUAL_DRAFT.md` §7–8, `reviews/TILT_3G_CALIBRATION_20261209.log`.
- **Quenching con il campo locale, esito (fit unico dell'8/12):** R3 e R4 non rilevati; stima di segno opposto, +3,48° ±
  1,39° a 16° fra 2 e 3,5 kG, stesso segno in tutte le sensibilità; direzione non pre-registrata, quindi descrittiva.
- **B4 a 20 blocchi (7/12): non superato**, 19/20 coppie (blocco 16: punteggio SMC instabile); proposta a 30 blocchi
  (blocco di verifica massimo 145) concordata in linea di principio, codice e semi pronti, in attesa.
- **B4 a 30 blocchi, pilota (9/12, solo risposte sintetiche): 4/4 coppie established** (blocchi 7, 23, 25, 27; verifica
  124–145 record; 46–51 minuti per job); MCSE del punteggio 0,056–0,079 (soglia 0,1), ESS dei pesi 107–144 (soglia 100,
  margine sottile). Notte 9→10: collaudo completo (solo con il pilota 4/4) e poi la potenza a 30 blocchi
  (`scripts/bq_d_cv5_power.py --blocks 30`, semi 37_110_000–37_120_999), solo dopo un collaudo 30/30; i due lanciatori
  leggono il riepilogo e controllano ogni job (controlli più severi di Codex). Riconteggio indipendente della potenza e
  soglia T candidata: `reviews/BQ_D_CV30_B4_TOOLS/verifica_potenza.py` (Codex; senza le 800 repliche la soglia resta
  sospesa). Il confronto osservato D3–D1 viene solo dopo la soglia T, la revisione e il congelamento (obiettivo: notte
  10→11).

### 10.2 Filone 2 — sorgente e trasporto
- **Mappa–bipolo (72 HARP, riconteggio 24/24):** per il bipolo puntiforme a 100 G, trasporto di riferimento, a tre anni
  differenza mediana pesata −0,71 %, quantili 10–90 % da −26,2 % a +13,4 % (59 rapporti definiti).
- **SFT:** 24/24 coppie di sviluppo salvate; rapporto tecnico e registro delle scelte congelati; protocollo BT congelato.
  **Verifica cieca sulle 48 coppie dal 7/12 sera, automatica ogni notte** (timer alle 18:00 fino a completamento; soglia di
  memoria effettiva 16 GiB perché i 30 GiB del registro non sono raggiungibili su questa macchina, nota scritta prima di ogni
  risultato). Appena la verifica è completa parte da solo il calcolo BT; il riepilogo SFT si apre solo dopo il commit del
  risultato BT.
- **Verifica SFT completa e BT (9/12):** la coppia 4920 è stata calcolata con l'emendamento congelato (variante seriale,
  2 h 18 min, picco 4,2 GB con il desktop aperto): verifica 48/48. **BT (calcolo unico, protocollo congelato 11c857a), posizioni
  dei baricentri** (44 coppie con punteggio; 4 non definite, tutte perse da MS): ΔS(MS − MP) = −66,8 [−109,1; −27,2] → **MP
  preferito**; ΔS(MS − MR) = −69,5 [−107,8; −36,3] → **MR preferito**; ΔS(MR − MP) = +2,7 [−19,2; +25,9], non distinguibili.
  Dipolo locale D (secondario, 48 coppie): stessi verdetti (−12,0; −8,0; MR − MP −4,0 [−9,6; +1,3]). Invariato con varianza
  ∝ Δt⁰ e ∝ Δt²; anche gli altri tre trasporti della griglia 2 × 2 sono battuti da MP. Lettura: a 1–4,5 giorni, sui
  baricentri delle regioni, il trasporto di riferimento prevede peggio della sola rotazione e della persistenza, come atteso
  dalle scale viste sullo sviluppo e dichiarate prima del congelamento (MS 0,47°, MR 0,32°, MP 0,36° per √giorno). Vale per la
  previsione locale a breve su questa popolazione selezionata; non dice nulla sul trasporto globale fino ai poli.
  Riepilogo SFT descrittivo (dopo il commit di BT, `reviews/SFT_VERIFY_SUMMARY_20261209/`, trasporto di riferimento, tutte le
  coppie, frazione pesata delle coppie migliorate rispetto a persistenza / rotazione, tipo raw): L² 1,00 / 1,00; flussi per
  polarità 0,00–0,04 (controllo a posteriori, `reviews/SFT_FLUX_LOSS_CHECK_20261209/`: le misure sono integrali senza soglia; il trasporto toglie in mediana il 44 % del flusso di ciascuna polarità su C conservando il netto entro l'1 %, segno di cancellazione fra polarità, già a 1,5 giorni e poco sensibile a η, mentre il flusso osservato cresce in tutte le coppie; prova di griglia su un bipolo sintetico, `reviews/SFT_GRID_TEST_20261209/`: perdita quasi invariata a 0,06°, 0,03° e 0,02°, quindi dominata dalla diffusione esplicita del modello e non dalla discretizzazione, che senza diffusione toglie il 4,1 % alla griglia di produzione; un solo caso sintetico); separazione 0,24 / 0,36; posizioni e tilt
  0,34–0,58. Errore osservativo non stimato (§7 del protocollo SFT). **Fase:** per la regola di selezione il secondo
  istante è sempre il massimo di USFLUX entro ±60° (nessuna coppia dopo il massimo; 42/48 iniziano prima del 90 % del
  picco): SFT e BT valgono per finestre che terminano al massimo di flusso, non per la fase di decadimento.
  **Errore osservativo:** non stimato; confronto delle scale con la ripetibilità C e ruolo nei confronti in
  `docs/NOTA_ERRORE_OSSERVATIVO_SFT_BT_20261209.md` (flussi e separazione: errori a 1–4,5 giorni circa 7–12 volte la
  ripetibilità a 1–2 ore; tilt più vicino; l'errore a t₀ può favorire il trasporto in L²).
- **B1 (codice pronto, 7/12):** `scripts/b1_polar_attribution.py`, selftest 26/26. Per linearità i contributi delle
  regioni alla fascia 60–75° N si ottengono con il calcolo aggiunto (trasposta esatta dei passi, stesso calendario con e
  senza W), verificato contro corse in avanti. Coorte sui soli metadati: W 303 record (286 di rango 0), 1.017 sorgenti
  comuni di rango 0; mappa iniziale CR 2283 per la regola del §3. Decisioni di Codex (a)–(h) applicate; linearità
  obbligatoria e convergenza bloccante per ΔB_W; serie descrittiva CR 2285–2312. Congelamento dopo la verifica SFT e BT,
  con il via dell'utente (non ancora dato).
- **Pilota LOS per le patch a polarità singola:** 6 magnetogrammi HMI a disco intero scaricati (manifest con SHA-256);
  controllo descrittivo degli anelli attorno al riquadro SHARP in `reviews/B1_LOS_PILOT_20261207/`.

### 10.2b Figure di sintesi (9 dicembre 2026)

`figures/RESULTS_20261209/` (script `scripts/figures_results_20261209.py`; i valori disegnati in `data/*.csv`, nessun calcolo
nuovo): `bt_verdicts.png` (ΔS di BT con gli intervalli al 95 %, posizioni e dipolo locale), `sft_improved_fraction.png`
(frazione delle coppie migliorate dal trasporto, per grandezza, contro persistenza e sola rotazione; descrittivo),
`tilt_intervals.png` (3f, 3e, Joy 25 − 24 principale e L2, campo locale, attività emisferica, con il tipo di intervallo per
riga).

### 10.3 BQ-M (fra cicli, ripreso)
- Prima terna MWO–MDI–HMI (NOAA 11068, 8/5/2010): MDI − HMI −1,40°, MWO − HMI −9,25°; MWO vede il 14 % del flusso HMI con
  polarità sbilanciate (0,39). Altre 18 terne candidate (tre esposizioni entro un'ora) da acquisire; regole da fissare prima.
