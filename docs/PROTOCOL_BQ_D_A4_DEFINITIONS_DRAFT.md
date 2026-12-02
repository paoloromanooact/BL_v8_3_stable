# BQ-D A4 — confronto di definizioni con Will et al. 2024 e Sreedevi et al. 2024 (BOZZA, non congelata)

2 dicembre 2026, Claude. Analisi **descrittiva**, fuori dal verdetto di BQ-D e dell'appendice A (nota di partenza:
`docs/BQ_D_A4_LITERATURE_COMPARISON_NOTE.md`). Si congela con una ricevuta propria prima di qualunque fit sui tilt
osservati. Nessun tilt è stato letto per scrivere questa bozza: sono state lette solo le intestazioni del catalogo P1.

**Non cieca, dichiarato:** scritta dopo BQ-D fase 1 (β̂_ℓ = +9,48 ± 3,34 gradi per decade), dopo A1 (+5,56,
IC 95 % [+0,64; +10,49]), A2a (+9,19 ± 2,85) e A2b (+6,95 ± 4,55; D1 favorito), e dopo la lettura dai metadati di A2b
(HARP con più numeri NOAA = 58 % del quartile di flusso più alto). Le pendenze di Joy per classe di flusso nel nostro
campione non sono state calcolate finora (i controlli per terzile di flusso del 30 novembre riguardavano le code dei
residui, non le pendenze).

## Domanda

Con le definizioni di Will 2024 e di Sreedevi 2024 applicate ai nostri record SHARP, la pendenza di Joy cambia con
il flusso? Serve a capire se la differenza fra il nostro risultato (dipendenza positiva a parità di attività) e
l'assenza di tendenza riportata da Will dipende dal **metodo** (modello con attività, tutti i record, errori GLS) o dal
**campione e dalle definizioni**. Non conferma né smentisce BQ-D.

## Campione di partenza

Lo stesso di BQ-D: `bq_design.design_frame()` (2485 record, 394 regioni, cicli 24 e 25), con la stessa risposta γ di
BQ (P2), letta solo dopo la ricevuta con la funzione di lettura consueta.

## C1. Definizioni di Will et al. 2024 (riproduzione parziale)

- **Una misura per regione:** per ogni HARP il record con USFLUX massimo fra i nostri record. È un'approssimazione
  della «fase al 100 % del flusso emerso» di Will: i nostri record sono campionati, e il massimo fra essi può precedere
  o seguire il massimo vero.
- **Esclusione delle patch con più numeri NOAA:** NOAA_NUM ≥ 2 esclusi, come in Will (e in A2b).
- **Classi di flusso:** USFLUX del record scelto; soglie a 2/3 e 4/3 della mediana di USFLUX del sottocampione, come
  in Will (piccole, medie, grandi).
- **Fit:** per classe, γ = m·|λ| + b (con intercetta, come la Tab. 2 di Will) e γ = m·|λ| (forzato per l'origine),
  minimi quadrati ordinari, λ in gradi, segno di γ come in BQ; errore standard OLS. Emisferi uniti, cicli 24 e 25
  uniti; poi per ciclo, solo descrittivo e senza lettura se una classe ha meno di 30 regioni.
- **Prodotto:** m ± errore per classe, e la differenza m(grandi) − m(piccole) con il suo errore.

## C2. Definizioni di Sreedevi et al. 2024 (riproduzione parziale)

- **Valori per regione:** per ogni HARP, media di γ e di sin|λ| sui record con flusso P1 ≥ 80 % del massimo della
  stessa HARP (Sreedevi media i parametri quando il flusso supera l'80 % del massimo). Flusso della regione = massimo
  del flusso P1 fra i suoi record.
- **Fig. 6 (rapporto delle medie):** in bin di flusso larghi 10²² Mx fino a 7×10²² Mx, γ0 = ⟨γ⟩/⟨sin|λ|⟩, con errore
  dal metodo delta (varianze e covarianza campionarie per bin); bin con meno di 10 regioni non usati. Fit pesato
  γ0 = a·Φ + b sui bin, Φ in unità di 10²² Mx: **a ± errore** è il termine di confronto con (3,19 ± 0,75)°.
- **Fig. 7 (Joy per classi):** tre classi di uguale numerosità per flusso, γ = γ0·sin|λ| (forzato) per classe,
  errore OLS. Va tenuto distinto dal rapporto delle medie.

## C1bis. Passaggi in sequenza da BQ-D a Will (attribuzione delle differenze)

Suggerimento di Codex (2 dicembre): cambiare un fattore alla volta, nello stesso ordine e con la stessa risposta, e
riportare la stima della dipendenza dal flusso a ogni passo.
- **S0:** BQ-D D3 in L1 (riferimento, già noto).
- **S1, campione:** come S0, senza HARP con più numeri NOAA (coincide con A2b, già noto).
- **S2, misura per regione:** come S1, un solo record per HARP (USFLUX massimo); stesso modello D3, errori OLS
  robusti per famiglia al posto della GLS se il modello di covarianza non è stimabile con un record per regione.
- **S3, raggruppamento:** come S2, ma pendenza di Joy per classi di flusso (C1), senza termine di attività.
- A ogni passo si riportano stima, errore e numero di regioni; la differenza fra passi successivi è descrittiva e
  non viene attribuita a una causa oltre al fattore cambiato.

## C3. Collegamento con BQ-D (solo conversione di unità)

Per confronto si riportano, accanto a C1 e C2, β̂_ℓ di BQ-D e di A1/A2 convertiti nelle unità di ciascun lavoro (gradi
per unità di sin λ per decade di flusso → differenza di pendenza fra le mediane di due classi). La conversione è
aritmetica e non è una nuova stima.

## Lettura fissata ora (descrittiva)

- Si riportano tutte le stime con il loro errore; nessuna soglia di significatività decide un esito.
- **Formulazione:** «con le definizioni di Will, la differenza di pendenza fra regioni grandi e piccole è X ± Y»; idem
  per Sreedevi. Se l'intervallo ±2 errori comprende lo zero: «tendenza non distinguibile da zero con queste definizioni
  e questo campione», non «assente».
- **Forma del confronto:** le selezioni temporali di Will (fase di emersione) e di Sreedevi (tracciamento AutoTAB) non
  sono riproducibili con i nostri record campionati; il risultato si presenta come **confronto di definizioni**, non
  come replica.
- Le differenze fra C1, C2 e BQ-D si descrivono; non si attribuiscono a una causa senza un'analisi dedicata.

## Punti da decidere (revisione di Codex)

1. **Regioni β:** il catalogo SHARP/P1 non contiene la classe magnetica di Mount Wilson usata da Will. Opzioni:
   (a) rinunciare alla selezione β e dichiararlo; (b) recuperare la classe dai rapporti NOAA/SWPC (SRS) per i numeri
   NOAA_AR, con un input esterno da registrare con la sua impronta. Proposta: (a) ora, (b) solo se il confronto lo
   richiede.
2. **Anti-Hale:** Will li esclude. La colonna `hale_sign` deriva dalla stessa geometria delle polarità usata per il
   tilt; usarla come selezione è una selezione legata alla risposta. Proposta: nessuna esclusione nel caso principale;
   variante con esclusione solo descrittiva, dichiarata come tale.
3. **Misura del flusso:** USFLUX per Will (la sua grandezza), flusso P1 per Sreedevi (più vicino al flusso del bipolo
   tracciato). Proposta: invertire le due misure in una variante di ciascun confronto.
4. **Nessun seme:** i fit sono OLS con errori analitici; nessuna estrazione casuale.

## Costo e calendario

Secondi di calcolo; si possono eseguire di giorno dopo la ricevuta (come A1/A2). Prima: revisione di Codex, scelta
sui punti 1–3, codice con selftest su dati sintetici, manifest, via dell'utente.
