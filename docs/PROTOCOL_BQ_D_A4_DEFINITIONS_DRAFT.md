# BQ-D A4 — confronto di definizioni con Will et al. 2024 e Sreedevi et al. 2024 (BOZZA rev. 3, non congelata)

2 dicembre 2026, Claude. Rev. 3 dopo il secondo giro di Codex (passaggi S2–S5, finestra ±55° di Sreedevi, errori
dei contrasti). Rev. 2 dopo la revisione di Codex dello stesso giorno (tre punti: Will, Sreedevi, confronto con
BQ-D) e dopo un controllo dei soli metadati del catalogo P1 (ruoli dei record, distanza dal meridiano, latitudini).
Analisi **descrittiva**, fuori dal verdetto di BQ-D e dell'appendice A (nota di partenza:
`docs/BQ_D_A4_LITERATURE_COMPARISON_NOTE.md`). Si congela con una ricevuta propria prima di qualunque fit sui tilt
osservati. Nessun tilt è stato letto per scrivere questa bozza.

**Non cieca, dichiarato:** scritta dopo BQ-D fase 1 (β̂_ℓ = +9,48 ± 3,34 gradi per decade; D2 senza attività
+8,12 ± 3,24), dopo A1 (+5,56, IC 95 % [+0,64; +10,49]), A2a (+9,19 ± 2,85) e A2b (+6,95 ± 4,55; D1 favorito), e dopo
la lettura dai metadati di A2b. Le pendenze di Joy per classe di flusso nel nostro campione non sono mai state
calcolate. Nessun tilt dei record di controllo è stato usato finora in BQ.

## Domanda

Con le definizioni di Will 2024 e di Sreedevi 2024 applicate ai nostri record SHARP, la pendenza di Joy cambia con il
flusso? Serve a capire se la differenza fra il nostro risultato (dipendenza positiva a parità di attività) e l'assenza
di tendenza riportata da Will dipende dal **metodo** (modello con attività, errori GLS) o dal **campione e dalle
definizioni**. Non conferma né smentisce BQ-D.

## Record disponibili (metadati, 2 dicembre)

- Il catalogo P1 ha per ogni HARP due record: **primario**, il più vicino al meridiano centrale (|LON_FWT| ≤ 30°), e
  **controllo**, USFLUX massimo entro ±60° (`docs/CATALOGUE_DICTIONARY.md`); 71 HARP hanno un solo record con ruolo
  `both`.
- Il campione BQ-D usa i record primari: **2485 HARP, una per record**, in 2149 famiglie di ricorrenza (il numero 394
  usato nelle penalità BIC conta le celle CR × emisfero, non le regioni).
- Latitudine assoluta mediana dei record primari: 16,09° (ciclo 24: 15,24°; ciclo 25: 17,22°).

Ne segue che:
- il **record di controllo** è l'analogo più vicino della misura di Will («100 % del flusso emerso») e del picco di
  Sreedevi (cercato entro ±55° dal meridiano: in C2 si applica la stessa finestra, vedi sotto);
- la risposta sui record di controllo è γ calcolata come in BQ (P2) sul record di controllo. È una **nuova lettura** di
  tilt, da autorizzare con la ricevuta di A4; le selezioni (`valid_bl`, pixel per polarità, Φ ≥ 10²¹ Mx, ciclo non
  ambiguo, attività finita) si applicano al record usato, come in BQ.

## C0. Passaggi in sequenza da BQ-D a Will (attribuzione delle differenze)

Si cambia un fattore alla volta, con la stessa risposta definita sopra, e a ogni passo si riportano stima, errore e
numero di HARP (suggerimento di Codex).
- **S0:** BQ-D D3 in L1, record primari (riferimento, noto).
- **S1, campione:** S0 senza HARP con più numeri NOAA (= A2b, noto).
- **S2, attività:** S1 con D2 (flusso senza termine di attività), L1 come in BQ-D.
- **S2c, insieme comune:** S2 ristretto alle HARP ammissibili sia come primario sia come controllo (stesse selezioni
  di BQ applicate a ciascun record, senza HARP con più numeri NOAA); si riporta quante HARP si perdono.
- **S3, record:** S2c sui record di controllo delle stesse HARP (flusso P1).
- **S4, misura del flusso:** S3 con ℓ da USFLUX del record di controllo; σ_i resta funzione del flusso P1, come in A2a.
- **S5, passaggio alla definizione di Will:** sulle stesse HARP, pendenza di Joy per classi di USFLUX con intercetta e
  minimi quadrati ordinari (C1, cicli 24 e 25 uniti, soglie per ciclo ed emisfero). Cambia insieme forma della legge,
  metodo di stima e raggruppamento: è dichiarato come un unico passaggio.
- Le differenze fra passi successivi sono descrittive e si attribuiscono solo al fattore cambiato.

## C1. Definizioni di Will et al. 2024 (riproduzione parziale)

- **Classe magnetica β:** non disponibile nel catalogo SHARP/P1. Si procede **senza** il filtro e lo si dichiara; un
  solo numero NOAA non identifica una regione β.
- **Record:** il record di controllo (USFLUX massimo entro ±60°).
- **Patch con più numeri NOAA:** escluse (NOAA_NUM ≥ 2), come in Will.
- **Polarità:** tutte nel caso principale, compresi anti-Hale e anti-Joy. **Sensibilità:** esclusione degli anti-Hale
  (`hale_sign`), conservando i casi anti-Joy; è una selezione legata alla geometria del tilt, dichiarata come tale.
- **Classi di flusso:** USFLUX del record di controllo; soglie a 2/3 e 4/3 della mediana, **calcolate per ciclo ed
  emisfero** (piccole, medie, grandi).
- **Fit (caso principale):** **ciclo 24**, emisferi separati e uniti, γ = m·|λ| + b (con intercetta, come la Tab. 2 di
  Will), λ in gradi, minimi quadrati ordinari con errore standard OLS.
- **Supplementari:** ciclo 25; cicli 24–25 aggregati; fit forzato per l'origine. Nessuna lettura per classi con meno
  di 30 HARP.
- **Prodotto:** m ± errore per classe; contrasto fra grandi e piccole come in C3.

## C2. Definizioni di Sreedevi et al. 2024 (riproduzione parziale)

- **Misura del flusso:** flusso P1 (`phi_mx`) come approssimazione dichiarata del flusso del bipolo tracciato;
  **sensibilità** con USFLUX. La misura scelta si usa sia per la finestra sia per la media.
- **Finestra in longitudine:** come Sreedevi (§3), il picco si cerca solo fra i record con |LON_FWT| ≤ 55°; il record
  di controllo del catalogo (scelto entro ±60°) può cadere fuori (1172 record di controllo del catalogo oltre 55°).
- **Valori per regione:** il **picco** è il record valido entro ±55° (fra primario e controllo) con la misura scelta più
  alta. Entrano
  nella media i record con misura ≥ 80 % del picco (il picco sempre; l'altro record se supera la soglia). Flusso,
  γ e sin|λ| della regione sono le **medie** su quei record. Con al più due record per HARP, l'approssimazione della
  finestra di Sreedevi è grossolana e va dichiarata; si conta quante HARP restano con un solo record valido.
- **Fig. 6 (rapporto delle medie), risultato separato:** in bin di flusso larghi 10²² Mx fino a 7×10²² Mx,
  γ0 = ⟨γ⟩/⟨sin|λ|⟩ con errore dal metodo delta; bin con meno di 10 HARP non usati; fit pesato γ0 = a·Φ + b,
  Φ in unità di 10²² Mx. Termine di confronto: a = (3,19 ± 0,75)°.
- **Fig. 7 (Joy per classi):** tre classi di uguale numerosità per flusso; γ = γ0·sin|λ| + c **con intercetta**,
  errore OLS. Non va confuso con il rapporto delle medie.

## C3. Confronto con BQ-D a una latitudine comune

- **Latitudine fissata ora, prima dei fit:** |λ_c| = 16° (mediana dei record primari, arrotondata).
- **Contrasto di tilt previsto da BQ-D** fra le classi grandi e piccole di C1: Δγ = β̂_ℓ · Δℓ · sin 16°, con Δℓ la
  differenza fra i log₁₀ delle mediane delle due classi **nella stessa misura di flusso e sullo stesso tipo di record
  del coefficiente** (flusso P1 dei record primari per S0, S1, S2 e A1; USFLUX dei primari per A2a; flusso P1 o USFLUX
  dei controlli per S3 e S4); errore = errore di β̂_ℓ × Δℓ × sin 16°.
- **Contrasto alla Will:** Δγ = (m_grandi − m_piccole)·16° + (b_grandi − b_piccole), stimato in un'unica regressione
  con le classi come interazioni. **Errore per la lettura rispetto a zero: raggruppato per famiglia** (CR1), perché una
  famiglia di ricorrenza può comparire in più classi; l'errore OLS a classi indipendenti si riporta accanto, dichiarato
  come tale.
- **Contrasto alla Sreedevi (Fig. 7):** Δγ = (γ0_III − γ0_I)·sin 16° + (c_III − c_I), con lo stesso errore raggruppato
  per famiglia e quello OLS accanto.
- Tutti i contrasti sono in gradi di tilt alla stessa latitudine; il confronto è descrittivo.

## Lettura fissata ora (descrittiva)

- Si riportano tutte le stime con il loro errore; nessuna soglia di significatività decide un esito.
- **Formulazione:** «con le definizioni di Will, il contrasto di tilt fra regioni grandi e piccole a 16° è X ± Y»;
  idem per Sreedevi e per i passi S0–S4. Se l'intervallo ±2 errori comprende lo zero: «tendenza non distinguibile da
  zero con queste definizioni e questo campione», non «assente».
- **Forma del confronto:** le selezioni temporali di Will (fase di emersione) e di Sreedevi (tracciamento AutoTAB) non
  sono riproducibili con i nostri record; il risultato si presenta come **confronto di definizioni**, non come replica.

## Decisioni prese nella revisione (Codex, 2 dicembre)

1. Classe β: assente, dichiarata. 2. Anti-Hale: solo sensibilità, anti-Joy conservati. 3. Will: USFLUX al massimo
disponibile, soglie per ciclo ed emisfero, ciclo 24 di riferimento, fit con intercetta. 4. Sreedevi: finestra all'80 %
del picco e flusso medio, P1 principale e USFLUX di sensibilità, Fig. 7 con intercetta, Fig. 6 separata. 5. Confronto
con BQ-D tramite il contrasto di tilt a una latitudine fissata prima dei fit. Secondo giro: S2c/S3/S4/S5 separati;
finestra ±55° per il picco di Sreedevi; Δℓ nella misura del coefficiente; errore dei contrasti raggruppato per famiglia.

## Da fare prima della ricevuta

- Codice con selftest su dati sintetici; nuova lettura dei tilt dei record di controllo solo dopo la ricevuta.
- Manifest (input, codice, righe dei lavori) e ricevuta propria; via dell'utente.
- Nessun seme: fit OLS e GLS deterministici, nessuna estrazione casuale.

## Costo e calendario

Secondi di calcolo; si possono eseguire di giorno dopo la ricevuta (come A1/A2).
