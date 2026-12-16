# Equazione (8), passo H6 con le aree — § 8.3 della nota: T dalle aree emisferiche, risposta ARISE su MDI e HMI

**Congelato il 16/12/2026 sera (sessione autonoma) con la via permanente di Gianluca, dopo l'ACCETTO di Codex al terzo giro
(`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H6A_R1..R3.txt`: MODIFICO, MODIFICO, ACCETTO). Testo identico alla bozza
rev. 3 (`docs/PROTOCOL_EQ8_H6_AREAS_DRAFT.md`), salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo
protocollo.**

**Bozza di Claude (sessione autonoma del 16/12/2026 sera), rev. 2 dopo il MODIFICO del primo giro di Codex
(`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H6A_R1.txt`, sei punti recepiti; sul punto 3 il disegno `mdi` è
ristretto al ciclo 23, § 3) e rev. 3 dopo il MODIFICO del secondo giro (`RISPOSTA_CODEX_H6A_R2.txt`, tre punti recepiti); nessun calcolo sulla risposta prima del congelamento.** Decisioni di Gianluca: programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` § 9 (riga H6:
«attenerci alla nota pdf sempre»; «usa solo le aree, poi dopo anche SSN») e § 14 (16/12 sera: risposta = efficienza ARISE
su MDI e HMI, CR 1909 → ottobre 2016, cicli 23 e 24; R1 HMI 2010–2016 come controllo fedele alla nota). Compito:
`reviews/AUTONOMA_20261216_SERA/COMPITO.md`, punto 1. Codice: `scripts/eq8_h6_areas.py`.

## 0. Punto della nota, domanda, cecità

- **Punto della nota.** § 8.3 («hemispheric sunspot number or area series», T_N e T_S a bassa fedeltà) applicato al
  test 1 (§ 7.1, eq. 18 contro 19) e alle due forme dell'eq. (8) (§ 3: ε = f(T) contro ε = f(T, τṪ)); § 6, eq. (15)–(16)
  con T dalle aree. Nessuna SSN (la versione con SSN è il passo successivo, separato).
- **Domanda.** Con T dalle aree emisferiche, l'efficienza ARISE è descritta meglio da un modello di sola ampiezza (M1)
  che dal modello senza quenching (M0)? E da ampiezza + derivata (M2, forma 2) meglio che dalla sola ampiezza (M1)?
  L'eq. (19) migliora sull'eq. (18)?
- **Cecità (dichiarazioni obbligatorie).**
  - La relazione fra l'efficienza ARISE dell'**era MDI** (CR ≤ 2096) e (T, Ṫ) non è mai stata guardata (E-c ed E-d non
    fatti): H6 aree è il **primo confronto confermativo** su quella risposta. È vista una sola riga di valori MDI (CR 1909,
    prima riga del file, durante la lettura delle intestazioni di E1, 15/12).
  - **Disegno e denominatore sono già informati:** E-a2 ha prodotto i predittori magnetici MDI+HMI; E-b ha letto i
    flussi ARISE (Φ, latitudini, CR) e costruito il generatore usato qui; il campione e i pesi derivano da quei metadati.
  - **Era HMI già informata:** la nostra eᵢ HMI (ρ 0,90 con ARISE, E1) è stata analizzata in B, C1, H3, H4, H8: il
    combinato MDI+HMI è **solo secondario**, il disegno sola era HMI e il controllo R1 sono post hoc.
  - Le aree emisferiche non sono mai state messe in relazione con eᵢ o con l'efficienza ARISE nel progetto BL; sono
    state usate nel repository MWO (contesto, calibrazioni), quindi la serie dei predittori è nota.
- **Che cosa H6 non fa.** Il segno è assegnato per ciclo della regione (σ₂₃ = −1, σ₂₄ = +1), anche dove i cicli si
  sovrappongono; H6 non verifica la quadratura di T col dipolo polare (§ 6: H7, su HMI). Nell'eq. (19) un τ fisso si
  assorbe nei coefficienti lineari (non si stima). τ non si stima in H6: il profilo di M2, τ̂ e δ̂ sono solo descrittivi.

## 1. Predittori dalle aree (§ 8.3)

- **File:** `/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/data/external/SUNSPOT_AREA_HEMI/daily_area.txt` (sola
  lettura; NASA MSFC, Greenwich 1874–1976 e USAF/NOAA 1977–2016), SHA-256 `e2079e76…ba865` verificato da `SHA256.txt`
  (16/12: OK) e dallo script. Colonne `North`, `South` in milionesimi di emisfero; −1 = mancante (altri negativi:
  fermo).
- **Giorno → CR:** il giorno civile appartiene alla CR che contiene il suo mezzogiorno UT, con le costanti del runner
  (JD = 2 398 140,2270 + 27,2752316·X; la CR k copre X ∈ [k, k + 1)).
- **Validità della CR:** per emisfero, CR valida se almeno l'80 % dei suoi giorni ha un valore e il file copre tutti i suoi
  giorni; altrimenti «lacuna». Verificato il 16/12 (solo predittori): nessun giorno mancante fra il 1995 e il 2016,
  nessuna lacuna nelle CR 1895–2182.
- **Inizio effettivo:** la prima CR del campione ARISE dopo i tagli (data ≥ 1996-08-01) è la **1912**.
- **Fine della serie:** solo CR interamente prima del 1° novembre 2016 (fine del file al 31/10/2016). Ultima CR completa
  **2182**; la 2183 (11 giorni) è esclusa.
- **T e Ṫ:** Ā = media dei valori giornalieri validi della CR; T_raw = √(Ā / 100 μHem) (adimensionale: con questa unità
  si usano le scale fisse del runner, T/√10 e τ in giorni; scala `sqrt` bloccata nel codice); Savitzky–Golay quadratico su
  **7 CR** per T e Ṫ (derivata per giorno, 27,2753 d per CR), come E-a, solo su finestre di 7 CR consecutive tutte valide.
  Centri validi 1898–2179.
- **Valori negativi del filtro:** un valore SG di T negativo (artefatto della lisciatura vicino a un minimo profondo) si
  pone a 0; Ṫ non cambia. Dai soli predittori (16/12): un centro, Sud CR 2088 (−0,0483), una regione ARISE interessata. I
  centri corretti si riportano nel riepilogo.
- **Posizione della regione:** T0 e Ṫ (colonna R7) interpolati linearmente fra i centri delle CR alla posizione
  frazionaria X (passaggio al meridiano centrale), con la funzione del runner `interp_at`. Le regioni con X > 2179,5 non
  hanno predittore e si contano (95 regioni nel campione ARISE).
- **Niente ritardi né memorie** (M3, M5 non fanno parte di H6).

## 2. Risposta

- **ARISE v4.0** `database_remove_repeat_ARs.xlsx`: al congelamento lo script verifica che il suo SHA-256 (e quello del
  generatore) coincida con la ricevuta E-b (`FREEZE_E_B.json`). Metadati col lettore di E-b (CR, Label,
  Lat(whole), Lon(whole), Flux(pos), Flux(neg); data dal passaggio al meridiano centrale; esclusione delle date
  < 1996-08-01; Φ_A = Flux(pos) + |Flux(neg)| sulla scala HMI, cioè /1,36 nell'era MDI, per pesi e mappa per quantili).
- **Cicli:** regola P1/P1c di E-b rifatta sull'intero catalogo (identica a E-b); si tengono i cicli 23 e 24 (le regioni
  del ciclo 25 e le ambigue escono e si contano).
- **Efficienza firmata (lettore E1, solo dopo il congelamento e dopo le soglie):** e^A = σ_c · 8π R_A² R_rif · Dᵢ / (3 Φ_A),
  in Mm, con Dᵢ = `Di (G)` (mappa, primaria) e Φ_A **nella scala nativa dello strumento** (Flux(pos) + |Flux(neg)| senza
  1,36: il fattore ARISE vale per flussi e dipoli, quindi si elide nel rapporto), R_A = 695,5 Mm, R_rif = 696 Mm,
  σ₂₃ = −1, σ₂₄ = +1 (stessa formula e lettore di `scripts/eq8_arise_efficiency_e1.py`). Sensibilità descrittiva:
  `Di_bmr(G)` (bipolo), solo R1.
- **Discontinuità MDI–HMI (CR 2097).** E-c (omogeneità della risposta al cambio di strumento) non è stato fatto: l'omogeneità
  dell'efficienza ARISE fra le ere **non è verificata**. Per questo il primario è la sola era MDI. Nel combinato
  (secondario) la composizione non ha un termine d'era; sensibilità descrittiva con un'intercetta per CR ≥ 2097 (confusa in
  parte con T, perché l'era HMI comincia dopo il minimo).
- **Controllo fedele alla nota (r1_ours):** la nostra eᵢ HMI (`response_e_mm` di `ROWS_R1_sqrt_masked.csv`, ciclo 24, regioni
  con predittore areale finito, CR ≤ 2179), stessa T areale; composizione del runner (colonne C0–C7 non nulle: intercette
  24N/24S, Joy, log Φ, età), pesi Φ.

## 3. Disegni e livelli (conteggi dai soli metadati e predittori, 16/12)

| Disegno | Ruolo | Righe R1 | Celle C2 |
|---|---|---|---|
| `mdi` (ARISE, CR ≤ 2096, **solo ciclo 23**) | **primario, confermativo** | 1184 | 186 |
| `both` (ARISE MDI + HMI, CR ≤ 2179) | secondario | 2013 | 328 |
| `hmi_arise` (ARISE, CR 2097–2179) | descrittivo, post hoc | 794 | 138 |
| `r1_ours` (nostra eᵢ HMI, ciclo 24) | controllo fedele alla nota, post hoc | 920 | 124 |

- **Perché `mdi` è il solo ciclo 23 (rev. 2–3).** Nell'era MDI il ciclo 24 ha 35 regioni (24 Nord, 11 Sud, CR 2065–2096) in
  tre blocchi, 24 nello stesso blocco; in C2 due sole celle (2093 e 2094 Nord) nello stesso blocco, e nel training di quel
  blocco la composizione perde rango (4/6, rilievo di Codex). In R1 il training più fragile manteneva rango pieno (7/7), ma
  con sole 9 regioni 24N e una 24S per stimare intercette e pendenza di Joy del ciclo 24. Con il solo ciclo 23 tutti i
  training hanno rango pieno (verifica di Codex). Le 35 regioni restano nel combinato `both`, dove il ciclo 24 è coperto da
  HMI.
- **R1** (regione) primario in ogni disegno; **C2** (celle CR × emisfero con ≥ 3 regioni, risposta = media pesata per Φ,
  ciclo della cella = quello con il Φ totale maggiore, parità al più vecchio; eseguito solo con ≥ 100 celle) come in E-b.
- **Composizione** (ARISE, come E-b): intercette ciclo × emisfero, pendenza di Joy per ciclo ((|λ| − 15) per ciclo), log Φ_A;
  colonne assenti dal disegno eliminate; pesi Φ_A / media. Blocchi di 12 CR con origine 2100, guardia 3 CR.

## 4. Modelli e statistiche (test 1 e due forme dell'eq. 8)

- **M0:** ε = C β (nessun quenching). **M1 (forma 1):** ε = C β / (1 + a (T/√10)²). **M2 (forma 2):** ε = C β /
  (1 + a [(T/√10)² + (τṪ/√10)²]), τ profilato sulla griglia del runner 0–3000 d (parità al τ minore). Funzioni del runner
  (`fit_denominator`, `tau_u`, `sse_for`), 0 ≤ a ≤ 100.
- **Eq. (18)/(19)** del runner (`eq_design`): composizione + T_s + T_s², e in più χ_s + χ_s² + T_s χ_s, con segno di ciclo
  s = −1 per il 23, +1 per il 24.
- **Gerarchia (rev. 2):** **G₂ è la statistica primaria** (le due forme dell'eq. 8, ampiezza contro ampiezza +
  derivata); G₁₉ (test 1 della nota, forma lineare) e G₁ (forma 1 contro nessun quenching) sono secondarie. Nessuna
  correzione per molteplicità: le secondarie si leggono come tali.
- **Statistiche fuori blocco** (tutti e due gli emisferi fuori insieme):
  - **G₁** = 1 − OOB(M1)/OOB(M0) (forma 1, come B);
  - **G₂** = min sulle omissioni di un blocco (e sul totale) di 1 − OOB(M2)/OOB(M1) (forma 2 contro forma 1, regola di
    omissione di C1);
  - **G₁₉** = min sulle omissioni di 1 − OOB(E19)/OOB(E18) (test 1, `eq19_score` di C1).
- **Ambito della calibrazione:** G₂ e G₁₉ sono calibrate solo contro le nulle simulate M0 e M1; a differenza di C1 il
  confronto non include i concorrenti con ritardo o memoria (M3, M5), che H6 non stima.
- **Descrittive** (fit sul campione intero): a di M1 e calo a T mediano 1 − 1/(1 + a T_med²/10); a, τ̂ e δ̂ di M2
  (`delta_of`), profilo di τ; statistiche dei residui di M1: sd delle medie di cella pesate, AR(1) fra CR consecutive e,
  in R1, dispersione regionale entro cella (scarti dalla media pesata della cella, celle con ≥ 2 regioni; radice dello
  scarto quadratico medio) per terzili di Φ. SSE fuori blocco **per blocco** salvate per l'osservato (riconteggio).

## 5. Generatore per calibrazione e potenza (prima del fit; nessuna risposta osservata)

- **Generatore di E-b congelato** (`GENERATOR_E_B.json`, impronta della ricevuta E-b, controllata dallo script):
  yᵢ = μ₀ᵢ / D_verità,i + σ(Φ̃ᵢ) εᵢ (ricentrato entro cella con i pesi Φ, come C1/E-b) + u_h,CR (AR(1) per emisfero sulla
  griglia CR completa, v = 194,9 Mm², φ = 0,18); μ₀ = b₀ + b_J(|λ| − 15) + b_Φ log(Φ̃/Φ_med); σ(Φ̃) = s₀ (Φ̃/Φ_med)^q.
  Φ̃ = Φ_A tradotto nel nostro Φ per quantili entro l'era, sul campione ARISE di H6 (regola di E-b); per `r1_ours` Φ̃ = Φ.
- **Verità:** M0; M1 con calo del 10 % a T mediano (a₁ = (1/0,9 − 1)/(T_med/√10)²); M2 a δ = 20 % (potenza della forma 2) e
  30 % (descrittiva), τ dalla formula del runner (`tau_for`) con il riferimento di ciascun disegno (`reference`: T_med,
  quartili di |Ṫ| sulle medie di cella R1). τ veri: `mdi` 637/839 d, `both` 563/742 d, `hmi_arise` 505/665 d, `r1_ours`
  522/688 d; tutti nella griglia.
- Verità e fit usano gli **stessi predittori areali** (nessun errore dei predittori: potenza ottimistica, dichiarata).
- **Rumore ×1 e ×2** (entrambe le componenti, come la sensibilità obbligatoria di E-b): la scala del rumore di ARISE nell'era
  MDI non è nota prima del fit; le soglie coprono le due ipotesi.
- **Estrazioni:** per replica, normali regionali sul campione ARISE di H6 (ogni disegno ARISE ne seleziona le righe) e
  sulle righe `r1_ours`, innovazioni di cella sulla griglia CR 1895–2190 per emisfero; verità e livelli di rumore usano le
  stesse estrazioni della replica.

## 6. Soglie, calibrazione, potenza, verdetti (regole scritte con la probabilità al tasso nominale)

- **Repliche:** 500 di calibrazione (verità M0 e M1) e 1000 di verifica (M0, M1, M2 20 %, M2 30 %), per ogni disegno e
  livello, ciascuna a rumore ×1 e ×2.
- **Soglia** di ciascuna statistica, per disegno e livello: quantile 95 % (`higher`) delle repliche di calibrazione sotto
  le nulle della statistica (G₁: M0; G₂ e G₁₉: M0 e M1), massimo fra nulle e livelli di rumore, con pavimento 0.
- **Regola di rilevazione** (osservato, falsi positivi, potenza): statistica > soglia e > 0.
- **Calibrazione (falsi positivi):** per ogni nulla e livello di rumore, nelle 1000 repliche di verifica, al più
  **62 rilevazioni su 1000**; Wilson 95 % riportato. Se fallisce per una statistica, quella statistica è **«non calibrata»**
  (nessun verdetto). **Probabilità della regola (rev. 2, calcolo di Codex):** per una singola verifica con tasso vero
  fissato, la regola passa nel 96,2 % dei casi se il tasso è 5 % e nel 6,4 % se è 7,5 %; tenendo conto che la soglia è un
  q95 stimato su 500 repliche, per un singolo scenario continuo la probabilità complessiva di passare è circa 85,5 %, prima
  del massimo fra scenari e del pavimento a 0 (che la alzano).
- **Riproduzione del rumore (rev. 2):** per ogni statistica dei residui di M1 (sd delle medie di cella, AR(1), e in R1 la
  dispersione entro cella per terzile di Φ), banda 2,5–97,5 % delle repliche di verifica M1 a ciascun livello di rumore;
  l'osservato deve cadere nell'**inviluppo** delle bande dei due livelli (per l'AR(1) l'inviluppo perché il fattore di rumore
  non ordina l'autocorrelazione); altrimenti tutte le statistiche di quel disegno e livello sono **«non calibrate
  (generatore non riproduce i residui)»**. Controllo a posteriori del generatore, fissato prima.
- **Potenza:** frazione di rilevazioni nelle repliche di verifica con verità M1 (G₁) o M2 al 20 % (G₂, G₁₉), con Wilson
  95 %, a ciascun livello di rumore. Un livello è **compatibile** con l'osservato se tutte le statistiche di scala (sd delle
  medie di cella e dispersioni entro cella) cadono nella sua banda 2,5–97,5 %. La potenza è **adeguata** se il limite
  inferiore di Wilson è ≥ 80 % a **ogni** livello compatibile (a entrambi se nessuno lo è): se ×2 è compatibile coi residui
  e la potenza è adeguata solo a ×1, una mancata rilevazione resta non decidibile per potenza.
- **Verdetti** (per statistica, disegno, livello): «non calibrato»; «M1 migliora su M0» / «M2 migliora su M1» /
  «(19) migliora su (18)» se vale la regola; altrimenti «miglioramento di … non rilevato», con l'aggiunta **«; non
  decidibile per potenza»** se la potenza non è adeguata. «Non calibrato» e «non decidibile per potenza» restano distinti.
- **Lettura primaria:** `mdi`, R1, statistica G₂. `mdi` C2 è la replica a livello di cella; `both` secondario; `hmi_arise` e `r1_ours`
  post hoc. Nessuna affermazione causale; τ̂ e δ̂ solo descrittivi (τ non si stima in H6: E-b ha mostrato che non è
  identificabile con questi dati).

## 7. Sensibilità descrittive (dopo il primario, soglie del disegno corrispondente come riferimento)

- `Di_bmr` al posto di `Di` (R1 dei tre disegni ARISE).
- Combinato con intercetta d'era (CR ≥ 2097), R1 e C2.

## 8. Semi

`37_740_000–37_749_999` (verificati liberi il 16/12; da registrare in `docs/SEED_REGISTRY.md` al congelamento):
default_rng(37_740_000 + r) in calibrazione (r = 0–499) e default_rng(37_741_000 + r) in verifica (r = 0–999). Prova a secco,
`timing` e risposta sintetica della prova a secco: 90_740_000 + gli stessi scarti (+ 9000 per la risposta), fuori
registro, solo in `/tmp`. Al congelamento si annota a parte nel registro la sovrapposizione già avvenuta fra i semi di
E-b (37_520_000 + 100·k, non registrati; taratura k = 100–199 → 37_530_000–37_539_900) e quelli di H3
(37_530_000–37_539_999): stessi interi in usi diversi, nessun risultato cambia.

## 9. Codice, controlli, prodotti, ordine

- `scripts/eq8_h6_areas.py`: `selftest` (CR del giorno, SG esatto su una quadratica, lacune e fine file su un file
  sintetico, segno dell'efficienza, guadagno robusto, recupero di M1 su dati sintetici, logica dei verdetti); `timing`;
  `freeze --approval`; `run` (repliche → `THRESHOLDS_H6.json` scritto e impronta stampata **prima** di leggere Dᵢ → un solo
  fit osservato → `SUMMARY_H6.json` e ricevuta di corsa); `run --dry-synthetic --out /tmp/...` (stessa catena con una risposta
  sintetica M0, fuori da `results/`).
- La risposta osservata si legge solo in `run`, dopo la verifica della ricevuta (elenco completo delle impronte uguale a
  quello del codice: protocollo, codice, aree, generatore E-b, ARISE, righe R1, catalogo e campione di E-b,
  `cycle_boundary.py`; base dei semi), dopo il controllo che l'insieme delle chiavi delle repliche (fase, replica, rumore,
  disegno, livello, verità) coincida esattamente con quello atteso, senza duplicati, e dopo la
  scrittura delle soglie. Prima di quel punto le righe R1 si leggono solo nelle colonne di metadati (la colonna della
  risposta si apre in `observed_response`). Ricevuta, `RUN_STARTED` e ricevuta di corsa si creano in modo esclusivo (una
  sola corsa). Una risposta non finita ferma il disegno, e anche le sensibilità (`Di_bmr`, intercetta d'era).
- **Costo:** ≈ 29 s per replica di calibrazione e ≈ 58 s per replica di verifica su un processo → ≈ 20 h CPU, ≈ 1,5 h su
  14 processi: unità systemd (`MemoryMax=12G`, `MemorySwapMax=0`), controllo `free -g` prima.
- **Ordine:** revisione di Codex (protocollo e codice) fino ad ACCETTO → selftest e prova a secco → congelamento (ricevuta
  con SHA-256, semi registrati) → una corsa → riconteggio indipendente di Codex → sezione nel programma e riga § 8.3 della
  tabella D riviste da Codex.
- Prodotti in `results/EQ8_HMI/H6_AREAS/`: `FREEZE_H6_AREAS.json`, `REPLICATES_H6.jsonl`, `THRESHOLDS_H6.json`,
  `SUMMARY_H6.json`, `RUN_RECEIPT_H6.json`.
