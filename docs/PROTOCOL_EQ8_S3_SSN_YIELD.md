# Equazione (8), passo S3 — test 5, seconda forma dell'eq. (23): resa polare con l'integrale di SSN al denominatore

**CONGELATO il 21/12/2026, rev. 2** (Claude e Codex; ACCETTO registrato in `reviews/AUTONOMA_20261221/RISPOSTA_CODEX_S3_R2.txt`). Rev. 2: recepiti i
quattro punti del MODIFICO di Codex (`reviews/AUTONOMA_20261221/RISPOSTA_CODEX_S3_R1.txt`): verifica V3 con resa per
flusso dipendente dalla sola ampiezza magnetica; numeratore firmato e coefficienti per ritardo in V1–V3; confronto con
la prima forma ricalcolato sulle stesse celle; potenza dichiarata condizionata al generatore standard. Compito:
`reviews/AUTONOMA_20261221/COMPITO.md`, passo S3; programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` § 23.
Congelamento e corsa solo dopo `reviews/AUTONOMA_20261221/C_LUNGO_CHIUSO`.

## 0. Punti della nota, domanda, stato

- **§ 7.5, eq. (23), seconda forma:** YP(t_k; Δ) = ΔD_polar(t_k + Δ) / ∫_{Δt_k} SSN(t) dt. **§ 11, previsione 5:** la resa
  polare cala quando |χ| è grande, a pari ampiezza. La prima forma (denominatore Σ Φᵢ) è già stata trattata da C, C esteso
  e dal test 5 ricalibrato (programma §§ 15, 18, 20); C lungo la estende su scala di ciclo.
- **SSN: eccezione dichiarata** alla regola «nessuna SSN», autorizzata da Gianluca il 21/12 («sì, finisci C lungo e poi i
  punti con SSN»). `SIGNED_CR_FINAL` del repository MWO non è usato.
- **Post hoc.** Celle, momenti polari e numeratori ΔD̄ sono quelli congelati di C (HMI) e del primario di C esteso (MDI,
  ciclo 23), già letti con la prima forma. La resa normalizzata con la SSN non è mai stata calcolata. Nessun esito è
  confermativo. τ resta indeterminato: la variabile veloce è |Ṫ|, non |χ|.
- **Che cosa cambia** rispetto al test 5 ricalibrato (`docs/PROTOCOL_EQ8_TEST5_RECAL.md`): il denominatore, i predittori
  (dalla SSN, come scrive la nota; i predittori magnetici restano come confronto a parità di T), il peso d'analisi e
  due verifiche in più sul numeratore. Regola di decisione, generatore, statistiche e soglie simulate sono quelli del
  test 5 ricalibrato, con il codice congelato `scripts/eq8_test5_recal.py`, `scripts/eq8_c_test5.py` e
  `scripts/eq8_c_extended.py` importati **senza modifiche** (celle e numeratori dai rispettivi disegni, con le verifiche
  delle loro ricevute).

## 1. Disegni, celle, denominatore

- **Disegni:** C (HMI, cicli 24–25) e C esteso primario (MDI, ciclo 23), ritardi Δ = 13 CR (primario) e 26 CR
  (controllo): stesse celle (k, emisfero), stessi D̄ e stesso segno s_c dei protocolli congelati.
- **Integrale di SSN** sulla finestra sorgente esatta di ogni cella, le 7 CR [k − 3, k + 3]: intervallo
  [JD₀ + P·(k − 3), JD₀ + P·(k + 4)), con JD₀ = 2 398 140,2270 e P = 27,2752316 d (convenzione delle CR del runner, comune a C
  e C esteso). I_{k,h} = Σ_giorni SSN_h(giorno) × (frazione di giorno UT dentro la finestra), dai giornalieri emisferici
  SILSO V2.0 grezzi (`SN_d_hem_V2.0.csv`, impronta verificata contro `SHA256.txt`), in SSN·giorni. Un valore mancante
  (< 0) nella finestra esclude la cella (contata; attesi zero dal 1992).
- **Resa:** YP₂_{k,h} = s_c · [D̄_h(k + Δ) − D̄_h(k)] / I_{k,h} × 10³ (G per 10³ SSN·giorni).
- **Copertura comune:** SILSO giornaliero dal 1992-01-01; tutte le celle (C: k 2099–2300 circa; C esteso: k 1916–2093)
  ricadono nella copertura (verificato dallo script).
- **Rapporti instabili vicino ai minimi** (controllo preliminare sui soli denominatori, 21/12): la media di SSN_h nella
  finestra, I/(7P), va da 0,64 a 125 in C (23 celle sotto 5 sull'unione dei ritardi) e da 0,58 a 104 in C esteso (10
  celle sotto 5). **Primario:** si escludono le celle con media di SSN_h nella finestra < 5 (contate per disegno ed
  emisfero). **Sensibilità:** tutte le celle.
- **Peso d'analisi:** w = I / media(I), l'esposizione del denominatore, come ΣΦ nella prima forma. Accanto, il fit a pesi
  uguali.

## 2. Predittori

- **Primari (SSN, come la nota):** A_k = SG₇(√SSN_h) e |Ȧ_k| (al giorno) dalla serie mensile di S1 (ampiezza senza segno,
  provvisori esclusi; funzioni importate da `scripts/eq8_s1_ssn_monthly.py`), interpolati linearmente fra i centri dei
  mesi alla data del centro della CR k. È la stessa SSN del denominatore: il possibile legame indotto si controlla con le
  verifiche V1 e V2 (§ 3).
- **Secondari (magnetici, confronto a parità di T con la prima forma):** T e |Ṫ| dei protocolli congelati (variante A per
  C, E-a2 per C esteso), cioè le colonne `T` e `abs_rate` delle celle.

## 3. Modello, regola, calibrazione, verifiche, potenza

- **Modelli** (minimi quadrati pesati): M0 = α_{c,h} + β₁T + β₂T²; M5 = M0 + γ|Ṫ|. Statistiche γ₁₃ (primaria) e γ₂₆
  (controllo).
- **Regola del test 5 ricalibrato:** «resa minore associata a |Ṫ|» se γ₁₃ < c₁₃⁻ e γ₂₆ < c₂₆⁻; «resa maggiore» se
  γ₁₃ > c₁₃⁺; altrimenti «indeciso». c₁₃⁺ = quantile 97,5% (`higher`); (c₁₃⁻, c₂₆⁻) = stesso indice delle due serie ordinate
  che dà esattamente 25 verdetti congiunti su 1000, altrimenti «calibrazione fallita».
- **Calibrazione:** 1000 repliche nulle col generatore congelato del test 5 (predizione di M0 + residuo osservato di M0 ×
  moltiplicatore di Bartlett su 26 CR, lo stesso per i due emisferi e i due ritardi), ricalcolato sulla nuova resa.
- **Numeratore firmato** in tutte le verifiche: ΔD_{k,h,Δ} = s_c · [D̄_h(k + Δ) − D̄_h(k)] (G), lo stesso della resa.
  Coefficienti (κ, κ′, M0) e residui si calcolano **separatamente per ciascun ritardo** Δ = 13 e 26, sulle celle tenute;
  il moltiplicatore m è condiviso fra emisferi e ritardi come nel generatore standard.
- **Verifiche (tutte con 1000 repliche nulle distinte; calibrato solo se tutte e quattro danno ≤ 62 verdetti
  direzionali):**
  - **V0**, generatore standard (come il test 5 ricalibrato);
  - **V1, numeratore a resa costante per unità di SSN:** ΔD* = κ_{c,h} · I + e · m, con κ_{c,h} = Σ ΔD / Σ I per ciclo ×
    emisfero, e = ΔD − κ I osservato e m il moltiplicatore di Bartlett condiviso; YP₂* = ΔD*/I × 10³;
  - **V2, numeratore a resa costante per unità di flusso emerso** (nessuna soppressione dinamica nel senso BL):
    ΔD* = κ′_{c,h} · ΣΦ + e′ · m, κ′ = Σ ΔD / Σ ΣΦ, con la **stessa SSN** al denominatore e nei predittori. È il controllo
    dell'associazione che la SSN usata due volte può indurre (per esempio l'isteresi fra flusso e numero di macchie fra
    salita e declino), come K3 di C lungo;
  - **V3, numeratore con resa per flusso dipendente dalla sola ampiezza magnetica** (quenching di sola ampiezza, eq. 1):
    YP₁ = ΔD/ΣΦ · 10²² si adatta con M0 sui predittori **magnetici** congelati (T, T², α_{c,h}; peso ΣΦ, come la prima
    forma); ΔD* = ŶP₁ · ΣΦ / 10²² + e″ · m, con e″ = ΔD − ŶP₁ · ΣΦ / 10²² osservato; poi YP₂* = ΔD*/I × 10³ con la stessa
    SSN al denominatore e nei predittori.
- **Potenza**, **condizionata al generatore standard** (dichiarato: non vale sotto i generatori V1–V3), con pendenza iniettata γ*·ȲP_w / DS(|Ṫ|) a entrambi i ritardi: γ* = −10, −20, −30, −50%;
  C 400 repliche ciascuna; C esteso −20% con 1000, le altre 400; solo se l'intervallo bootstrap della resa media pesata a
  Δ = 13 è interamente positivo (blocchi mobili di calendario dei disegni congelati, 2000 ricampionamenti, rifatti sulle
  celle tenute). Frequenze dei tre verdetti con Wilson.
- **Lettura** (per disegno): non calibrato → «non decidibile per mancata calibrazione» (si riporta quale verifica fallisce);
  calibrato con verdetto direzionale → «resa minore (maggiore) associata a |Ṫ| (post hoc)»; calibrato e «indeciso» con
  potenza al −20% di Wilson inferiore ≥ 80% → «nessuna associazione al livello rilevabile»; altrimenti «non decidibile per
  potenza». γ₁₃, γ₂₆ e la resa media con intervalli si riportano sempre (descrittivi).
- **Analisi:** 2 disegni × 2 insiemi di predittori × (primario con esclusione; sensibilità senza) = 8, ciascuna con
  calibrazione, verifiche e potenza proprie. **Primari:** predittori SSN con esclusione, un esito per C e uno per C esteso.
  Semi: V3 usa l'offset 4000 e la potenza 5000 (§ 5).

## 4. Descrittivi accanto (lato predittori e denominatori)

- Quantili di I e della media di SSN nella finestra; correlazione fra ΣΦ e I sulle celle.
- **Isteresi flusso–SSN:** coefficiente di |Ṫ| nella regressione pesata di ΣΦ/I su α_{c,h} + β₁T + β₂T² (predittori SSN),
  con l'intervallo bootstrap a blocchi: indica quanto il cambio di denominatore può da solo spostare γ.
- **Confronto con la prima forma ricalcolato sulle stesse celle tenute**, a parità di predittori e di pesi: γ₁₃ e γ₂₆ di
  YP₁ = ΔD/ΣΦ · 10²² con gli stessi predittori e lo stesso peso w = I/media(I) di YP₂, e anche col peso ΣΦ della prima
  forma; descrittivo (i coefficienti pubblicati del test 5 hanno campioni e unità diversi e non si confrontano
  direttamente).

## 5. Semi, codice, prodotti, ordine

- **Semi:** intervallo `44_300_000–44_399_999` (verificato libero il 21/12; da registrare al congelamento). Analisi
  a = 0–7: seme = 44_300_000 + 10 000·a + (0 calibrazione | 1000 V0 | 2000 V1 | 3000 V2 | 4000 V3 | 5000 potenza) + r
  (potenza fino a 2200 repliche: offset massimo 7199); bootstrap
  della resa media 44_390_000 + a. Prova a secco 90_430_000 + scarti (solo /tmp).
- **Codice:** `scripts/eq8_s3_ssn_yield.py` con `selftest` (integrale con frazioni di giorno su una serie nota;
  esclusione; sostituzione di denominatore, peso e predittori su celle sintetiche; V1–V3 senza effetto danno γ centrata
  quando ΣΦ ∝ I; regola e soglie del test 5; ricevute), `dry --out` (numeratori sintetici a resa costante per flusso,
  nessun ΔD̄ osservato usato, cartella fuori da `results/`), `freeze --approval`, `run`. Costo: minuti.
- **Prodotti** in `results/EQ8_SSN/S3_YIELD/`: `YIELD2_CELLS.csv`, `S3_RESULTS.json`, ricevute.
- **Ordine:** revisione di Codex fino ad ACCETTO → selftest e prova a secco → (dopo `C_LUNGO_CHIUSO`) congelamento → corsa →
  riconteggio di Codex → sezione del programma e riga D del § 7.5 (seconda forma) e § 11.5 riviste da Codex.

## 6. Limiti dichiarati

La SSN conta macchie e gruppi, non flusso: la seconda forma misura la resa per «attività contata», non per flusso emerso;
la variazione polare include trasporto e contributi di altre finestre; celle sovrapposte (poche unità indipendenti);
esito post hoc; un «indeciso» vale per questo disegno e questi ritardi e non esclude l'effetto.
