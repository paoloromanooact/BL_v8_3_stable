# Equazione (8), passo S2 — le due forme con T = ±√SSN mensile sull'efficienza HMI per mese civile

**CONGELATO il 21/12/2026, rev. 3** (Claude e Codex; ACCETTO registrato in `reviews/AUTONOMA_20261221/RISPOSTA_CODEX_S2_R3.txt`, dopo MODIFICO ai round 1 e 2). Testo identico alla bozza rev. 3 (`docs/PROTOCOL_EQ8_S2_SSN_FORMS_DRAFT.md`), salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo protocollo. Semi registrati in `docs/SEED_REGISTRY.md`.

**BOZZA rev. 3** (Claude, sessione autonoma del 21/12/2026), da rivedere con Codex fino ad ACCETTO. Rev. 3: recepito il MODIFICO di Codex sulla rev. 2 (`RISPOSTA_CODEX_S2_R2.txt`): l'accesso al fit di un emisfero richiede anche la verifica preliminare del generatore superata (prestazioni sintetiche conservate a parte); limite delle famiglie nella sensibilità sul file mensile; τ diagnostico interno distinto dalla stima pubblicabile. Rev. 2: recepiti i
punti del MODIFICO di Codex (`reviews/AUTONOMA_20261221/RISPOSTA_CODEX_S2_R1.txt`): sensibilità sul file mensile
completo subordinata al fit; chiavi mese × emisfero nel generatore e nelle autocorrelazioni; verifica che l'aggregazione
riproduca i nulli mensili; campione comune effettivo fissato (solo le colonne usate); guardia sulle CR delle regioni
costituenti e rango per blocco; segno temporale di S1 nelle eq. (18)–(19). Compito:
`reviews/AUTONOMA_20261221/COMPITO.md`, passo S2; programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` §§ 16 e 23.
Congelamento e corsa solo dopo `reviews/AUTONOMA_20261221/C_LUNGO_CHIUSO`, con S1 congelato e eseguito.

**Riuso.** Tutto ciò che qui non è detto diversamente è identico al protocollo congelato B1
(`docs/PROTOCOL_EQ8_B1_MWO.md`, rev. 7 con la deviazione registrata `docs/EQ8_B1_DEVIAZIONE_INVOLUCRO_20261220.md`):
modelli M0–M5, M2b, Mχ; statistiche; scenari e slot; griglia del rumore a 9 nodi; generatore; criteri O1–O3;
specificità della forma 2; accesso al fit; precedenza del runner nel fit. Lo script `scripts/eq8_s2_ssn_forms.py` importa
**senza modificarli** `scripts/eq8_b1_mwo.py`, il runner `scripts/eq8_hmi_r1.py`, `scripts/eq8_fast.py` e
`scripts/eq8_s1_ssn_monthly.py`, e sostituisce solo dati, livelli, predittori, semi e percorsi.

## 0. Punti della nota, domanda, stato

- **Punti:** § 3, eq. (8) nelle due forme, ε ∼ f(T) contro ε ∼ f(T, τṪ), e la stima di τ; § 2, eq. (4); § 7.1, test 1,
  eq. (18) contro (19); § 10.4, regressioni con solo T contro (T, χ); § 10.5, Nord e Sud separati; § 11, previsione 1
  (Mχ); § 12, eq. (24), efficienza mensile. Con **T = ±√SSN mensile**, come scrive la nota (§§ 6 e 10.1).
- **SSN: eccezione dichiarata** alla regola «nessuna SSN», autorizzata da Gianluca il 21/12. `SIGNED_CR_FINAL` non è usato.
- **Distinto da H6 SSN** (già fatto: cadenza CR, risposta ARISE, tutti i 18 verdetti «non calibrato»): qui cadenza
  mensile, risposta HMI, definizione letterale della nota.
- **Post hoc.** La risposta HMI è già stata messa in relazione con il proxy magnetico (B, C1, H3, H4, H8, A) e, a cadenza
  CR, con la SSN (H6 SSN, disegno `r1_ours`). Nessun esito di S2 è confermativo.
- **Obiettivi** (§ 16): O1 (la derivata migliora la previsione a pari T, contro M1, ritardo M3 e memoria M5), O2 (limite
  sul calo dinamico δ), O3 (τ con intervallo); accesso al fit con O1 o O2; τ pubblicato solo con O3.

## 1. Risposta e livelli

- **Regioni:** il campione R1 congelato (1938 HARP, cicli 24–25, `E.load_design()`), con la risposta eᵢ del runner (export
  della tappa B allineato con `C1.observed_response`, come H4) e le famiglie `family_id`. Il **mese** di una regione è il
  mese civile di `T_REC` (stessa regola di `EFFICIENCIES_BY_MONTH.csv`).
- **Livelli primari: MONTH_N e MONTH_S**, celle mese civile × emisfero con almeno 3 regioni (regola C2), ε_cella =
  Σ Φᵢ eᵢ / Σ Φᵢ (eq. 13/24), pesi uguali per cella. Conteggi dai soli metadati (21/12): **140 celle al Nord, 92 al Sud**
  (1882 regioni), mesi 2011-02…2026-03. **Ciascun emisfero ha verdetti propri** (§ 10.5), con la griglia completa dei 9
  nodi, soglie, verifiche e criteri O1–O3 propri. Composizione per emisfero: intercette per ciclo (24, 25), pendenza di
  Joy per ciclo su |λ| − 15, log Φ medio, età media (come la cella mensile di H4 e il C2 del runner); ciclo della cella =
  quello col Φ totale maggiore (parità al più vecchio, regola di B1; si contano le celle in cui differisce dalla regola
  «first» del runner).
- **Corrispondenza con `EFFICIENCIES_BY_MONTH.csv`** (campione SOURCES, celle con almeno una regione: 181 al Nord, 174 al
  Sud): si riportano celle comuni e Spearman fra le due efficienze, come H4-b. La scelta del campione R1 con almeno 3
  regioni serve al generatore (regioni, famiglie, componente entro cella) e si dichiara: al Sud restano 92 celle su 174.
- **Sensibilità sul file mensile completo, subordinata all'accesso al fit:** se un emisfero ha accesso al fit (§ 5), lo
  stesso fit osservato (M0–M5, profilo di τ, δ, guadagni fuori blocco) si ripete sulle celle di `EFFICIENCIES_BY_MONTH.csv`
  di quell'emisfero (`epsilon_flux_mm`, pesi uguali), con composizione ridotta (intercette per ciclo, log del flusso medio
  per regione: il file non ha latitudine media né età), **solo descrittivo** (le soglie del primario non valgono lì).
  **Limite della verifica fuori blocco su questo campione:** il file non elenca le regioni di ogni mese, quindi la
  separazione delle famiglie non si applica (insiemi di famiglie vuoti); resta la guardia di 3 CR sull'intervallo di CR
  del mese civile. I guadagni fuori blocco di questa sensibilità sono descrittivi e possono essere ottimistici.
- **Livelli secondari** (soglie al solo nodo centrale, 99 repliche per nullo e margine, verifica 100 repliche negli slot
  0–8, come R1 in B1; nessun criterio O1–O3, solo tabelle): **MONTH** (Nord e Sud insieme, intercette ciclo × emisfero,
  232 celle), **C2** (celle CR × emisfero del runner, 254 su 255; nel codice `CR_CELLS`) e **R1** (1938 regioni).

## 2. Predittori dalla SSN mensile (S1)

- Serie e regole del protocollo S1 (`docs/PROTOCOL_EQ8_S1_SSN_MONTHLY.md`, funzioni importate da
  `scripts/eq8_s1_ssn_monthly.py`, stesse impronte dei file SILSO): mensile emisferico SILSO V2.0, provvisori esclusi.
- **Ampiezza senza segno** A(m) = SG₇(√SSN_h) e Ȧ(m) = SG₇′(√SSN_h) al giorno (Savitzky–Golay quadratico su 7 mesi, passo
  30,436875 d): è la serie «segno dopo la lisciatura» di S1 senza il segno, definita anche nei mesi delle finestre al
  minimo. Nei modelli entrano T² = A², Ṫ² = Ȧ² e il segno di Ȧ (M4: salita se Ȧ > 0). Fuori dalle finestre al minimo
  |A| = |T_SG7| e |Ȧ| = |Ṫ_SG7| di S1 (verificato dallo script).
- **Colonne firmate delle eq. (18)–(19):** T_s = s(m)·A(m), χ_s = s(m)·Ȧ(m) con s(m) il **segno temporale di S1** (minimi
  SILSO ufficiali, +1 nei cicli pari) del mese della riga (per le celle C2, del mese che contiene il centro della CR).
  **Finestre al minimo:** si usa la versione «segno dopo la lisciatura», quindi nessun mese è escluso; nei 6 mesi attorno
  al minimo del 2019-12 il segno segue il calendario, anche dove la regione appartiene al ciclo precedente (dichiarato;
  si contano le righe in cui s(m) differisce dal segno del ciclo della riga).
- **Colonne del runner** a cadenza mensile, **solo quelle usate dai modelli**: T{ℓ} = A(m − ℓ), ℓ = 0–6 **mesi** (M3);
  R7 = Ȧ(m); M{κ} = media esponenziale causale di √SSN_h con κ = 1, 2, 3, 5, 8 **mesi** (regola `memory` del runner). Le
  derivate su altre finestre (R3, R5, R11, R15) non si calcolano: nessun modello le usa, e R15 non sarebbe definita da
  dicembre 2025 (SSN definitiva fino a giugno 2026). Ritardi e memorie in mesi invece che in CR (dichiarato; 1 mese ≈ 1,12
  CR). τ in giorni.
- **Campione comune effettivo**, fissato prima del congelamento e verificato dallo script (nessuna riga persa per
  predittori mancanti): MONTH_N 140 e MONTH_S 92 celle, MONTH 232, C2 **254** celle, R1 1938 regioni. La cella C2 della
  CR 2309 al Nord (centro il 31/03/2026) è esclusa: l'interpolazione richiede A di aprile 2026, la cui finestra SG include
  luglio 2026, provvisorio.
- **Valore per riga:** celle mensili e regioni: il valore del mese (la nota è mensile); celle C2: interpolazione lineare
  fra i centri dei mesi al centro della CR.
- **Scale fisse** del runner (`set_scale("sqrt")`): T/√10 e tasso/0,01 al giorno. T = √SSN, quindi (T/√10)² = SSN/10.
- **Riferimento** di δ (T mediano, quartili di |Ṫ|): `E.reference` sulle celle mese × emisfero del livello R1, comune ai
  due emisferi.

## 3. Blocchi, famiglie, generatore

- **Indice temporale mensile.** Per MONTH_N, MONTH_S, MONTH e R1 l'indice di tempo delle righe è il **mese** (12·anno +
  mese − 1), non la CR: chiavi mese × emisfero per la scomposizione dei residui, il ricentramento entro cella, la
  dispersione e l'AR(1) dei residui di cella (mesi consecutivi) e l'autocorrelazione a 2 passi; nessuna lacuna
  artificiale da conversione in CR. Per C2 resta la CR.
- **Blocchi:** per i livelli mensili e R1, 12 mesi con origine a gennaio 2010 (anni civili); per C2, 12 CR con origine
  alla CR 2100 (runner HMI). **Guardia di 3 CR sulle CR delle regioni costituenti**, come H4: una riga entra
  nell'addestramento solo se l'intero intervallo [CR minima, CR massima] delle sue regioni è fuori dall'intervallo di CR
  delle righe del blocco di verifica allargato di 3 CR. **Famiglie separate** (regola di B1, `family_id` del catalogo).
  **Rango e supporto** di ogni insieme di addestramento (composizione e matrici (18)–(19) di rango pieno, ogni intercetta
  con almeno una riga) si verificano sui soli metadati e predittori prima del congelamento; i blocchi a rango incompleto
  si riportano.
- **Generatore** (correzione (i) del § 16): residui di M1 sulle regioni, scomposti in componente di cella **mensile**
  (media pesata per Φ nel mese × emisfero) e componente entro cella; bootstrap selvaggio dipendente con nucleo di Bartlett
  (banda di 3, 6, 12 **mesi** sul calendario dei mesi), Rademacher per famiglia, componente entro cella ricentrata per
  mese × emisfero: identico a B1 con l'indice mensile. Variante «errore di T»: AR(1) sulla SSN mensile grezza, deviazione standard 5% della mediana e φ = 0,25
  per mese (regola di B1 sulle aree, trasposta).
- **Verifica preliminare del generatore (prima della corsa lunga).** Dopo il congelamento si calcolano i residui di M1
  osservati e si eseguono per primi gli slot 1 di verifica (nullo M1, 200 repliche, nodo centrale) per MONTH_N e MONTH_S.
  Se per un emisfero una delle quattro statistiche d'adeguatezza (dispersione e AR(1) dei residui di cella, curtosi entro
  cella, autocorrelazione a 2 passi) cade fuori dagli intervalli 2,5–97,5%, quell'emisfero è **«non calibrato»** e non
  emette verdetti. Se lo sono entrambi, la corsa lunga non parte (esito registrato come in H6). È la stessa regola di B1,
  anticipata. Le statistiche dinamiche (O1, margini, profilo di τ) non si leggono in questa fase.
- **Esito della verifica preliminare nei riepiloghi e nel fit.** Per MONTH_N e MONTH_S il riepilogo conserva
  l'accesso sintetico (O1 o O2 dalle repliche, `fit_access_synthetic`) e l'esito della verifica preliminare
  (`precheck_calibrated`); l'**accesso effettivo** al fit è il loro «e» logico. Il fit lo ricalcola dal file della
  verifica preliminare prima di leggere la risposta osservata: un emisfero non calibrato non ha fit né verdetti anche
  se le sue prestazioni sintetiche superano O1 o O2. Se entrambi gli emisferi falliscono, la verifica è conclusiva e
  la corsa lunga non parte. Il selftest lo verifica (N non calibrato con O1 superato, S calibrato con O2 superato:
  accede solo S).
- **Aggregazione dei nulli** (nella stessa verifica preliminare): per ogni verità nulla (M0, M1, M3 ℓ = 3, M5 κ = 3 e 8) la
  media regionale senza rumore μ_K, aggregata con i pesi di flusso a MONTH_N e MONTH_S, si adatta col modello K del
  livello mensile (composizione mensile: flusso medio, età, Joy, intercette). Si riporta per emisfero il rapporto fra la
  SSE di questo adattamento e la SSE dei residui osservati di M1 del livello. Descrittivo: se l'aggregazione non
  riproducesse i nulli, i falsi positivi di O1 nella verifica dei cinque nulli lo misurerebbero, e O1 non passerebbe.

## 4. Scenari, soglie, criteri

- Scenari e slot di B1 (nulli M0, M1, M3 ℓ = 3, M5 κ = 3 e 8; δ = 5, 10, 20, 30%; τ = 0,25–5 anni con ampiezza 10%, poi 5%
  e 20%; M4 di sola crescita; Mχ; varianti a blocchi ed errore di T; angoli; calibrazione 100 + 10k + j ai 9 nodi). Le
  repliche di calibrazione e verifica valutano insieme MONTH_N e MONTH_S (e i secondari dove previsto) sulla stessa
  risposta sintetica.
- Soglie, involucro e nodo come nel **codice** congelato di B1 (involucro = rettangolo dei quantili 2,5–97,5% su tutti i
  nodi; è la lettura del codice, dichiarata nella deviazione di B1), margini al quantile 99%, O1 = minimo sulle
  omissioni di min(gain(M2, M1), gain(M2, M3), gain(M2, M5)); O1 superato se falsi positivi con Wilson superiore ≤ 10% nei
  cinque nulli e nei quattro angoli e potenza a δ = 20% con Wilson inferiore ≥ 80%; O2 per margine dichiarabile; O3 per
  scenario (Wilson inferiore ≥ 80% congiunto, copertura ≥ 90%, precisione ≤ 3, vincolo d'intervallo); specificità della
  forma 2 sotto M4 di sola crescita (Wilson superiore ≤ 10%).
- **Esiti distinti:** O1, O2, O3 e accesso al fit si decidono **separatamente per MONTH_N e MONTH_S**. «Non calibrato»,
  «insensibile» (potenza insufficiente) e «nessun limite dichiarabile» restano distinti.

## 5. Fit osservato

- Un solo fit per emisfero, solo se quell'emisfero ha accesso effettivo (§ 3: verifica preliminare superata e O1 o
  O2); τ solo con O3. **τ diagnostico e τ pubblicabile:** il valore al minimo numerico del profilo è registrato come
  `tau_internal_diagnostic_days` con la nota che non è una stima di τ (anche nei secondari e nella sensibilità sul file
  mensile); la sola stima pubblicabile è `O3.tau_days`, presente solo se O3 è superato e la decisione lo consente
  (regola di B1). Se O3 non passa, nessun valore di τ si riporta come stima fisica. Calcolo col codice veloce e col runner;
  se una parte dichiarata differisce vale il runner (regola di B1).
- Senza accesso al fit, l'esito dell'emisfero è quello degli obiettivi («insensibile», «nessun margine dichiarabile», τ
  non pubblicato) senza statistiche osservate dinamiche. I secondari non danno verdetti.
- Riconteggio indipendente di Codex obbligatorio.

## 6. Semi, costi, prodotti, ordine

- **Semi:** intervallo `44_200_000–44_299_999` (verificato libero il 21/12 con grep su `scripts/` e `docs/`; da
  registrare al congelamento). Seme = 44_200_000 + 400·indice dello slot (regola di B1) + (0 calibrazione | 200 verifica)
  + r; bootstrap della stabilità di O2 44_299_000. Prova a secco e risposta sintetica: 90_420_000 + scarti (fuori
  registro, solo /tmp).
- **Costo:** da misurare con `timing` (stima ≈ 25 000 repliche × 2 livelli primari a ~1,5 s, più i secondari al centro:
  2–4 ore su 14 processi), unità systemd fra le 18:00 e le 09:00, `MemoryMax=12G`, `MemorySwapMax=0`.
- **Prodotti** in `results/EQ8_SSN/S2_FORMS/`: `GENERATOR_S2.npz`, `PRECHECK_S2.json`, `REPLICATES_S2.jsonl`,
  `SUMMARY_S2_<livello>.json`, eventuale `FIT_S2.json`, ricevute.
- **Ordine:** revisione di Codex fino ad ACCETTO → codice con selftest (sostituzioni nel modulo importato, colonne
  mensili, livelli, generatore a componente mensile), prova a secco su risposta sintetica fuori da `results/` e timing →
  revisione del codice → (dopo `C_LUNGO_CHIUSO` e S1) congelamento → verifica preliminare del generatore → potenza →
  riepiloghi → fit se ammesso → riconteggio di Codex → sezione del programma e righe D riviste da Codex.

## 7. Limiti dichiarati

Poche celle per emisfero (140 e 92) su un ciclo e mezzo; nessuna verità nota per τ; la SSN misura numero di macchie e
gruppi, non il campo toroidale; ritardi e memorie in mesi; il campione R1 con almeno 3 regioni per mese non coincide con
quello di `EFFICIENCIES_BY_MONTH.csv`; un esito «insensibile» o «non calibrato» non è una prova di assenza dell'effetto.
