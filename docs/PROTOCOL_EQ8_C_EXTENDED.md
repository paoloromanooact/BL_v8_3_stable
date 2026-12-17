# Equazione (8), passo C esteso — test 5 della nota (resa polare, eq. 23, prima forma) sui cicli 23–25, polo MDI non riempito

**CONGELATO il 17/12/2026** con il via di Gianluca («revisionati con codex e poi fai partire C») dopo l'ACCETTO di Codex sul
protocollo (rev. 3, 16/12) e sul codice (secondo giro, 17/12: `reviews/REVISIONE_MUTUA_EQ8_20261217/`). Copia della bozza
`PROTOCOL_EQ8_C_EXTENDED_DRAFT.md` con le aggiunte della revisione del codice (§§ 4, 6, 7). Le frasi della bozza sul
«non congelare in questa sessione» riguardavano la sessione autonoma del 16/12.

**Bozza di Claude (sessione autonoma del 16/12/2026 sera), rev. 2 dopo il MODIFICO del primo giro di Codex
(`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_CEXT_PROT_R1.txt`, quattro punti recepiti) e rev. 3 dopo il MODIFICO
del secondo giro (`RISPOSTA_CODEX_CEXT_PROT_R2.txt`: copertura, fattore 10²² e sensibilità MDI, diagnostica del rumore). NON si congela e NON si
esegue in questa sessione:** congelamento, calcolo della pendenza del raccordo e corsa restano alla sessione di Gianluca con
Claude (compito `reviews/AUTONOMA_20261216_SERA/COMPITO.md`, punto 4). Decisione di Gianluca (16/12, 18:40): «sì, faremo
MDI» (programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` § 14). Disegno vincolante: `reviews/NOTE_CODEX/C_ESTESO_POLO_MDI_DECISIONE_
20261216_PER_CODEX.txt`, REV. 2–3 (Codex ACCETTO). Protocollo di partenza: `docs/PROTOCOL_EQ8_C_TEST5_POLAR_YIELD.md` (C, solo
HMI, congelato il 15/12): **tutto ciò che qui non è detto diversamente è identico a C** (momento di fascia, media mobile,
finestra sorgente, resa, modelli M0 e M5, pesi, bootstrap, regole di lettura, verifiche esterne).

## 0. Punto della nota, domanda, cecità

- **Punto della nota.** § 7.5, test 5 (eq. 23, prima forma: resa polare normalizzata in flusso); § 11, previsione 5 («resa
  polare per flusso emerso minore quando |χ| è grande»); § 8.4 (serie del campo radiale delle calotte). Ramo SSN della (23)
  escluso per scelta. Finché τ resta indeterminato la variabile veloce è |Ṫ| (non |χ| = τ|Ṫ|).
- **Domanda.** A pari ampiezza T, ciclo ed emisfero, la resa YP = s_c [D̄_h(k + Δ) − D̄_h(k)] / ΣΦ_{k,h} · 10²² (G per
  10²² Mx, come in C) diminuisce quando |Ṫ| è
  grande (segno di γ in M5)?
- **Cecità (dichiarazioni obbligatorie, nota REV. 2–3, P2).**
  - Il **momento polare MDI** (CR 1909–2104, sinottiche `mdi.synoptic_Mr_96m` non riempite) **resta cieco fino al
    congelamento**: l'audit (§ 2) ha letto solo intestazioni e maschera dei pixel finiti; nessun valore di B_r è stato letto.
    Il ciclo 23 (era MDI) è quindi **confermativo**.
  - **Disegno e denominatore sono già informati:** E-a2 ha prodotto T e Ṫ MDI+HMI; E-b ha letto i flussi ARISE e aggregato ΣΦ
    per CR × emisfero; la prima riga ARISE (CR 1909) è stata vista il 15/12; le somme mobili di 7 CR specifiche di C esteso
    non risultano esaminate in E-b. L'efficienza ARISE dell'era MDI è stata aperta in H6 aree (16/12 sera): non entra in C
    esteso (che usa ΣΦ, non l'efficienza), ma si dichiara.
  - **Era HMI già vista** (C, H1, H2): ogni lettura che la include è post hoc.

## 1. Dati

- **Polo MDI:** `/storage/shared/gianluca/MDI_synoptic_Mr_unfilled/` (export JSOC `JSOC_20261216_008825_X_IN`,
  `mdi.synoptic_Mr_96m[1909-2104]{data}`, 193 record, CR 1938–1940 mancanti per la perdita di SOHO; `PROVENANCE.json`,
  `SHA256SUMS`; impronte dell'audit). Stessa griglia CEA in seno di latitudine 3600 × 1440 e stessa unità (Mx/cm²) di
  `hmi.Synoptic_Mr` usata in C.
- **Polo HMI:** come C (`hmi.Synoptic_Mr`, CR ≥ 2097 nel disegno; sovrapposizione 2097–2104 solo per il raccordo descrittivo).
- **Sorgente (P4):** ΣΦ da **ARISE v4 senza ricorrenze in entrambe le ere** (`database_remove_repeat_ARs.xlsx`, colonne di
  metadati del lettore di E-b), Φ = Φ₊ + |Φ₋|, **/1,36 nell'era MDI** come in E-b (scala HMI); data dal passaggio al meridiano
  centrale, regioni con data ≥ 1996-08-01; cicli con la regola P1/P1c di E-b (nessuna regione ambigua nel catalogo: se ce ne
  fossero, la cella che le contiene è esclusa). SHARP/R1 come confronto descrittivo sulle stesse celle HMI.
- **Predittori:** T e Ṫ di E-a2 (`results/EQ8_E/PREDICTORS_MDI_HMI.csv`) al centro k della finestra, emisfero h, come in
  E-b; mancanti dove la finestra SG di E-a2 non è completa.
- **WSO:** verifica descrittiva come in C (§ 7 di C), anche nel ciclo 23.

## 2. Audit cieco del polo MDI (eseguito il 16/12 sera, prima di questa bozza)

`scripts/c_ext_mdi_audit.py` (rivisto da Codex: MODIFICO ×3, ACCETTO), prodotti in `results/C_EXTENDED_MDI_AUDIT/`
(commit 8ec51e0):
- identità: 193 DRMS_ID univoci `mdi.synoptic_Mr_96m:<RECNUM>:data`, INSTRUME = MDI, CONTENT «Carrington Synoptic Chart Of
  Mr Field», BUNIT Mx/cm², CAR_ROT = nome del file, concordanza con PROVENANCE di CAR_ROT, T_START, T_STOP, CALVER64, BUNIT,
  CONTENT; hash 193/193; nessuna parola chiave di riempimento polare;
- **versione:** CALVER64 = 0 in tutti i record; **la versione di calibrazione non si deduce da questo valore** (P6: da
  verificare con la documentazione JSOC prima del congelamento, senza aprire valori);
- griglia unica: fascia 60–75° = 71 righe per emisfero (|μ| fra sin 60° e sin 75°);
- **copertura f_cop ≥ 95 %: 179/193 mappe per emisfero**; non valide 1909, 1910, 1937, 1941, 1944–1946, 1986, 2004, 2005, 2011,
  2015, 2052, 2086 (le stesse lacune osservative di E-a nella fascia 0–40°);
  **copertura quasi identica fra Nord e Sud** (differenze minime in due CR, 1986 e 2005, che lasciano invariate validità e ammissibilità in entrambi gli
  emisferi): le
  lacune sono temporali (giorni senza osservazioni), non selettive per emisfero nella fascia; B₀ può comunque modificare la
  visibilità effettiva e il rumore (§ 6);
- **ammissibilità per copertura polare** (tutte le mappe presenti su [k − 3, k + Δ + 3], ≥ 5 valide in ciascuna finestra di
  7 CR della differenza): 151 centri per emisfero a Δ = 13 (k 1912–2088), 128 a Δ = 26 (k 1948–2075), 128 comuni ai due
  ritardi.

## 3. Disegni

- **Primario confermativo (P3, REV. 3): sola era MDI, scala nativa, ciclo 23.** Cella primaria (k, h) se: la finestra
  sorgente [k − 3, k + 3] è tutta in ARISE-MDI e dopo il taglio di data (**1916 ≤ k**, cioè k − 3 ≥ 1913, prima CR completa
  dopo il 1996-08-01; **k + 3 ≤ 2096**); le mappe polari [k − 3, k + Δ + 3] sono tutte MDI e presenti (k ≤ 2088 a Δ = 13,
  k ≤ 2075 a Δ = 26; § 2); ≥ 3 regioni ARISE nella finestra, tutte del **ciclo 23**, Φ > 0; D̄ valido ai due estremi (5 su 7);
  T e Ṫ E-a2 finiti in k. **Segno di ciclo s₂₃ = −1** (il ciclo 23 costruisce un dipolo negativo, come il 25; s₂₄ = +1).
  Le otto CR di sovrapposizione 2097–2104 entrano nel primario solo come estremo polare successivo (D̄(k + Δ)), mai come
  finestra sorgente. **Conteggi dai soli metadati (riconteggio di Codex con k ≥ 1916): a Δ = 13 81 celle Nord e 88 Sud del
  ciclo 23; a Δ = 26 75 Nord e 82 Sud, tutte comprese fra quelle a Δ = 13** (più 7 celle Nord del ciclo 24 a Δ = 13
  nell'era MDI, escluse dal primario). I conteggi esatti si riportano nella corsa con la perdita ai bordi; **sensibilità:**
  fit sul campione comune ai due ritardi.
- **Perché solo il ciclo 23 nel primario:** le celle del ciclo 24 nell'era MDI sono 7 (Nord, a ridosso del 2088): l'intercetta
  24N di M0 sarebbe stimata quasi solo da loro (stesso problema di rango trovato in H6). Restano nel combinato.
- **Scala nativa:** YP è un rapporto; un fattore di scala costante sull'era MDI non cambia segno né decisione su γ (l'intervallo
  si riscala): nessun raccordo nel primario.
- **Era HMI (post hoc):** come C, con ΣΦ ARISE (e SHARP/R1 descrittivo sulle stesse celle), predittori E-a2 HMI.
- **Combinato 23–25: SOLO DESCRITTIVO.** Raccordo MDI → HMI del momento polare con una pendenza positiva per l'origine sui
  momenti appaiati delle CR 2097–2104 (stesse CR, f_cop ≥ 95 % in entrambi gli strumenti, per emisfero e insieme), **regola
  fissata ora, pendenza calcolata solo dopo il congelamento**. Riferimento: la **pendenza congiunta** (N e S insieme). Il
  raccordo è «instabile» se la pendenza di un emisfero o quella dopo l'omissione di una qualunque CR differisce dalla
  congiunta di più del 20 % (|kᵢ/k − 1| > 0,2); se una stima richiesta è indefinita o non positiva, il raccordo non si usa.
  Instabile o non usato → le ere si riportano separatamente. **Serie combinata:** momento MDI × k per CR ≤ 2096, HMI per
  CR ≥ 2097 (scelta delle ere prima della media mobile, come E-a); le finestre di D̄ possono contenere mappe dei due strumenti
  (raccordate); **le finestre sorgente a cavallo del cambio (k − 3 ≤ 2096 < k + 3) sono escluse** (ARISE MDI e HMI non si
  mescolano in ΣΦ). Riferimenti solo descrittivi: 0,8168 (calotta 60°, repository MWO) e
  k = 1,367 (E-a2, attività): non trasferibili.

## 4. Modelli, statistica, letture (come C, salvo la regola di calibrazione)

- M0: YP = α_h + β₁T + β₂T² (nel primario un solo ciclo: intercette per emisfero); M5: M0 + γ|Ṫ|; minimi quadrati pesati con
  w = ΣΦ / media(ΣΦ), pesi uguali accanto. **Statistica primaria: segno di γ a Δ = 13**, con il controllo a Δ = 26 (stima
  puntuale dello stesso segno). Bootstrap a blocchi mobili di L = 26 CR sul calendario completo, N e S insieme, 2000
  ricampionamenti; Δ = 7 solo descrittivo.
- **Sensibilità che si applicano al primario MDI:** blocchi L = 13 e 39; D̄ con sette mappe valide a entrambi gli estremi;
  pesi uguali; campione comune ai due ritardi. **Non si applica** la sensibilità di C con T mascherato HMI (il primario usa i
  predittori E-a2, senza maschera SHARP nell'era MDI).
- **Confronto fuori blocco M0–M5 (descrittivo, come C):** blocchi di 26 CR; esclusi dall'addestramento i centri entro
  Δ + 6 CR dai bordi del blocco; nel primario e nell'era HMI.
- **Confronto SHARP dell'era HMI (descrittivo):** ARISE e SHARP sullo stesso sottoinsieme di celle; nella finestra SHARP
  almeno 3 HARP di un solo ciclo, uguale a quello ARISE (il segno della resa viene dal ciclo).
- **WSO (descrittivo):** fit solo con almeno 20 celle appaiate e almeno 26 CR di estensione, come C; altrimenti si
  riportano numerosità ed estensione.
- **Letture** (§ 5 di C): «resa minore associata a |Ṫ|» se il limite superiore di γ a Δ = 13 < 0 **e** la stima puntuale a
  Δ = 26 < 0; «resa maggiore associata a |Ṫ|» se il limite inferiore a Δ = 13 > 0; altrimenti «indeciso».

## 5. Calibrazione e potenza (lezione di C: regole scritte con la probabilità al tasso nominale; prima della lettura di γ)

- **Generatore condizionato al disegno, come C:** YP_syn = predizione di M0 + residuo osservato di M0 della stessa cella × m_i,
  m_i = Σ_{a=0}^{25} z_{i−a} / √26 con z normali indipendenti per CR di calendario, **lo stesso m_i per entrambi gli emisferi e
  i due ritardi** (struttura di dipendenza fra CR, emisferi e ritardi fissata ora); lacune e pesi della maschera effettiva. I
  residui di M0 si calcolano **dopo il congelamento e prima di leggere γ** (REV. 3); γ non entra nel generatore.
- **Calibrazione (P5, REV. 3):** 1000 repliche nulle (γ = 0); si applica la **decisione direzionale completa** del § 4
  (compreso il controllo a Δ = 26); **calibrato se i verdetti direzionali sono ≤ 62 su 1000** (la regola passa nel 96,2 % dei
  casi se il tasso vero è 5 %, nel 6,4 % se è 7,5 %); Wilson 95 % dei falsi positivi riportato. Altrimenti «non calibrato»,
  nessun verdetto. Questa regola **sostituisce** quella di C (limite superiore di Wilson ≤ 5 %, che falliva anche a tasso
  nominale).
- **Potenza (soglia fissata ora):** se l'intervallo della media pesata della resa a Δ = 13 è interamente positivo (resa media
  identificata), potenza = frazione di verdetti «resa minore» su 1000 repliche con γ*_vero = −20 % per 1 DS di |Ṫ|
  (pendenza iniettata a entrambi i ritardi); **adeguata se il limite inferiore di Wilson è ≥ 80 %**; −10 %, −30 %, −50 % a 400
  repliche, descrittive. Se la resa media non è identificata positiva, la potenza relativa è dichiarata **«non valutabile»**.
  **La potenza qualifica gli esiti «indeciso»** (non cambia un verdetto direzionale).
- **Diagnostica del rumore (dopo il congelamento, controllo descrittivo dell'ipotesi sul rumore):** per strumento ed
  emisfero, deviazione standard delle differenze fra CR consecutive di D_h (MDI 1909–2096, HMI dal 2097, e le due serie sulle
  CR 2097–2104). Misura la variabilità a breve termine, che comprende anche l'evoluzione solare (non solo il rumore
  strumentale); non cambia regole.
- **Esiti distinti:** «non calibrato» (falsi positivi oltre la regola) ≠ «non decidibile per potenza» (indeciso con potenza
  non adeguata o non valutabile) ≠ «indeciso» con potenza adeguata.

## 6. Rischi e limiti dichiarati prima (P6, REV. 2–3)

- **B₀ e copertura selettiva per emisfero:** nell'era MDI la copertura della fascia 60–75° è quasi identica fra N e S (§ 2), ma
  l'angolo B₀ modula ogni anno la visibilità delle calotte e il rumore di proiezione; Δ = 13 e 26 CR sono quasi annuali e
  attenuano la modulazione nella differenza, non la annullano.
- **Rumore MDI 96m maggiore di HMI 720s nella fascia: ipotesi da verificare** (non assunta); la calibrazione usa i residui
  osservati di M0, che lo incorporano.
- **Offset e deriva strumentale:** un offset costante del campo si elide nella differenza D̄(k + Δ) − D̄(k) solo se le mappe
  valide delle due finestre lo condividono (la cancellazione dipende dalla maschera); una deriva no.
  **Versione di calibrazione MDI:** CALVER64 = 0 in tutti i record coincide con il valore di default della parola chiave
  nella descrizione JSOC della serie (verifica del 17/12, `reviews/C_ESTESO_20261217/CALVER64_JSOC.txt`): la versione resta
  indeterminata e si dichiara.
- **Ipotesi radiale di Mr** (Mr = Mlos / cos ρ): degrada alle alte latitudini; stessa costruzione in MDI e HMI.
- **Errori comuni fra flusso e predittori:** ΣΦ (ARISE) e T, Ṫ (E-a2) vengono dagli stessi magnetogrammi MDI: errori di
  scala o di soglia comuni possono indurre associazioni; il raccordo E-a2 (k = 1,367) va verificato a bassa e media attività.
- **Soglie e ricorrenze ARISE:** il catalogo senza ricorrenze cambia ΣΦ rispetto al flusso emerso totale.
- **Finestre sovrapposte:** ~85 celle per emisfero valgono poche unità indipendenti (≈ 1 per 20 CR); potenza attesa bassa.
  Celle vicine riusano le stesse mappe polari: il generatore (moltiplicatori comuni su 26 CR) **approssima** questa
  dipendenza, non la riproduce esattamente.
- **Limiti di attribuzione:** la variazione polare include trasporto, contributi di altre rotazioni e la coda del ciclo
  precedente; il test non attribuisce causalmente ΔD alle regioni della finestra.

## 7. Semi, codice, prodotti, ordine

- Semi: intervallo nuovo **37_780_000–37_789_999** (verificato libero il 16/12; da registrare al congelamento): bootstrap
  primario default_rng(37_780_000 + Δ) (Δ = 7, 13, 26), sensibilità L = 13 e 39 default_rng(37_780_100 + Δ) e
  default_rng(37_780_200 + Δ), WSO 37_780_300 + Δ, combinato 37_780_400 + Δ, era HMI post hoc 37_780_500 + Δ,
  confronto ARISE–SHARP sullo stesso sottoinsieme 37_780_600 + Δ (aggiunti nella revisione del codice, 17/12); calibrazione e potenza
  default_rng(37_781_000 + 1000·slot + r): slot 0 nulla (r = 0–999), slot 1 −20 % (r = 0–999), slot 2–4 −10 %, −30 %, −50 %
  (r = 0–399).
- Codice: `scripts/eq8_c_extended.py` (da scrivere sulla base di `eq8_c_test5.py`, con il momento MDI da `belt_moment` sulle
  mappe non riempite, ΣΦ ARISE, predittori E-a2 e la nuova regola di calibrazione), con selftest e prova a secco su risposta
  sintetica fuori da `results/`; rivisto da Codex prima del congelamento.
- **Ordine (sessione con Gianluca):** revisione di Codex di questa bozza e del codice fino ad ACCETTO → congelamento (via di
  Gianluca; ricevuta con SHA-256 di protocollo, codice, mappe MDI e HMI, ARISE, predittori, audit; semi registrati) → residui di
  M0 → calibrazione e potenza → una corsa (lettura di γ) → pendenza del raccordo e combinato descrittivo → riconteggio di
  Codex → testo e righe D (§ 7.5, § 11 previsione 5) rivisti da Codex.
