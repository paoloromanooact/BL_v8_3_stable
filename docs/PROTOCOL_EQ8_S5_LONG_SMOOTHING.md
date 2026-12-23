# Equazione (8), passo S5 — le due forme con T lisciato a lungo (Savitzky–Golay come nella ricostruzione SINDy)

**CONGELATO il 23/12/2026, rev. 4** (Claude e Codex; ACCETTO registrato in `reviews/AUTONOMA_20261221/RISPOSTA_CODEX_S5_R6.txt`, dopo MODIFICO ai giri 1–5). Testo identico alla bozza rev. 4 (`docs/PROTOCOL_EQ8_S5_LONG_SMOOTHING_DRAFT.md`), salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo protocollo. Semi registrati in `docs/SEED_REGISTRY.md`. Corsa solo in una notte libera, dopo D1/D1b di D3-R.

**BOZZA rev. 4** (Claude, 23/12/2026 pomeriggio), da rivedere con Codex fino ad ACCETTO. Rev. 4: recepiti i 4 punti operativi del MODIFICO di Codex sulla rev. 3 (`RISPOSTA_CODEX_S5_R3.txt`): nuovo intervallo di produzione di S5-SSN (il precedente è stato consumato dalla prima prova a secco), cartella vuota obbligatoria per le prove a secco, 900 repliche incrociate obbligatorie prima di riepiloghi e fit, verifica di slot, fase, nodo, verità, variante e livelli per ogni seme (§ 5). Rev. 3: recepiti gli 8 punti del MODIFICO di Codex sulla rev. 2 (`RISPOSTA_CODEX_S5_R2.txt`): semi di prova separati da quelli di produzione (§ 5), soglia O1 centrale fissa nella verità incrociata (§ 3), controlli di approvazione, registrazione dei semi, completezza e unicità delle repliche prima dei riepiloghi e del fit (§ 5), filtro esplicito sui centri di S5-Br (§ 4), sovrapposizione delle finestre misurata (§ 6), quantili di S5-Br e prova a secco completa di S5-Br (§ 4). Rev. 2: recepiti gli otto punti del MODIFICO di Codex sulla rev. 1 (`reviews/AUTONOMA_20261221/RISPOSTA_CODEX_S5_R1.txt`): definizione di «salita» (§ 1), chiavi congelate (§ 1), verità incrociata con le soglie di ciascun livello (§ 3), guardia e sovrapposizione delle finestre (§ 6), ordine di selezione, indice e segno di S5-Br (§ 4), semi (§ 5), precedenza di D1b (§ 5). Decisione di Gianluca del 23/12:
«sì, S5 con SSN primario e Br (no controllo)». Parere preliminare di Codex sulla proposta:
`reviews/AUTONOMA_20261221/PROPOSTA_S5_REVISIONE_CODEX_20261223.md` (MODIFICO sul metodo, ACCETTO sull'opportunità);
i suoi cinque punti sono recepiti qui (§ 7). Congelamento dopo ACCETTO di Codex (via permanente di Gianluca per i passi
dell'eq. 8 dopo ACCETTO); corsa lunga solo a macchina libera, in sequenza: **D1b di D3-R, se parte, ha la precedenza**.

## 0. Domanda, punti della nota, stato

- **Domanda.** In S2 (T = ±√SSN mensile, Ṫ da Savitzky–Golay su 7 mesi) il confronto fra le due forme dell'eq. (8) è
  risultato non decidibile per potenza (O1 al 20,5% al Nord e al 16,5% al Sud a δ = 20%) e τ indeterminato. S5 verifica se
  una lisciatura lunga di T e Ṫ, come quella della ricostruzione SINDy (SG su 49 mesi, ordine 3, sulla serie con segno;
  `docs/SINDY_PROTOCOL_S0.md` del repository MWO), cambia la capacità del disegno di separare le due forme e di stimare τ.
  Non è una promessa di stima di τ: è una verifica del motivo della mancata identificazione.
- **Punti della nota:** gli stessi di S2 (§ 3, eq. 8 nelle due forme e τ; § 7.1, eq. 18 contro 19; § 10.4–10.5; § 11,
  previsione 1; § 12, eq. 24).
- **Due versioni primarie, per decisione di Gianluca:** **S5-SSN** (T = ±√SSN mensile, SG49 ordine 3) e **S5-Br** (T dal
  campo radiale HMI mascherato, variante A, SG55 per rotazione, ordine 3). Ciascuna ha verdetti propri; nessuna è il
  controllo dell'altra.
- **Post hoc.** La risposta HMI è già stata messa in relazione con entrambe le fonti di T (B, C1, A, H6-SSN, S2) e con il
  BIC per 15 versioni di T (`results/EQ8_BIC/`). Nessun esito di S5 è confermativo. SSN: eccezione già autorizzata (21/12).
  `SIGNED_CR_FINAL` non è usato.
- **Obiettivi:** O1, O2, O3 e accesso al fit come in S2 (§§ 4–5 di S2, regole di B1), per emisfero.

## 1. S5-SSN

- **Macchina:** quella congelata di S2 (`scripts/eq8_s2_ssn_forms.py`, con B1, runner, codice veloce e S1 importati
  **senza modifiche**); lo script `scripts/eq8_s5_long_smoothing.py` sostituisce a tempo di esecuzione solo predittori,
  campione, livelli di sensibilità, semi, percorsi e ricevute. Tutto ciò che qui non è detto è S2.
- **Predittori primari:** T_s(m) = SG₄₉⁽³⁾[s(m)·√SSN_h](m), Ṫ_s = derivata dello stesso polinomio (per giorno), s(m) il
  segno temporale di S2 (minimi SILSO ufficiali, +1 nei cicli pari): **il segno si applica prima del filtro**, che quindi
  attraversa i minimi in modo continuo (come SINDy). Nelle colonne del runner A = s·T_s e Ȧ = s·Ṫ_s (così le colonne firmate
  delle eq. 18–19 di S2 sono T_s e Ṫ_s); T{ℓ} = A(m − ℓ), ℓ = 0–6 mesi; R7 = Ȧ; memorie M_κ invariate (media esponenziale
  causale di √SSN). Solo finestre complete di mesi definitivi (regola di S1), nessun riempimento.
- **«Salita» (M4 e specificità della forma 2):** come in S2, una riga è in salita se Ȧ > 0, cioè s·Ṫ_s > 0 (crescita
  dell'ampiezza nel verso del ciclo corrente). Vicino al minimo, dove T_s non ha ancora cambiato segno (A < 0), il segno di
  s·Ṫ_s può differire da quello della derivata di |T_s|: l'audit conta queste righe (0 celle mensili, 3 regioni R1 su 1668).
- **Campione comune:** le regioni R1 il cui mese ha, nel proprio emisfero, tutte le colonne definite **per il primario e
  per tutte le sensibilità** (§ 2). Conteggi dall'audit sui soli metadati e predittori (23/12,
  `/tmp/eq8_s5_audit/AUDIT_S5.json`): **1668 regioni**; **MONTH_N 119 celle** (2011-02…2024-06), **MONTH_S 86**
  (2011-02…2023-11); MONTH 205; celle CR × emisfero 223 (una cella esclusa per predittori mancanti). Tutti i blocchi annuali
  hanno rango pieno (13 al Nord, 11 al Sud). La risposta osservata è quella del campione R1 congelato, ristretta alle
  stesse regioni (posizioni registrate), letta solo dopo il congelamento.
- **Chiavi congelate:** al congelamento si scrivono le chiavi delle regioni (HARPNUM, T_REC) e delle celle (mese o CR ×
  emisfero) di ogni livello (`KEYS_S5.csv`, con impronta nella ricevuta); ogni risposta aggregata, del primario e delle
  sensibilità, si ricostruisce dagli stessi membri. La sensibilità sul file mensile completo ereditata da S2 (solo con
  accesso al fit) perde i mesi senza predittori SG49 (dopo 2024-06): si dichiara a parte con i suoi conteggi.
- **Correlazione fra T² e Ṫ² sulle celle** (descrittiva, dall'audit): −0,47 al Nord e al Sud con SG49, +0,17/+0,14 con SG7.
  Con la lisciatura lunga Ṫ² è più legato a T² (fase del ciclo): la leva per separare le due forme può diminuire. È proprio
  ciò che lo studio di potenza misura.
- **Livelli primari:** MONTH_N e MONTH_S, macchina completa di B1 (9 nodi, soglie, verifiche, O1–O3), come S2.
  **Secondari** (nodo centrale, tabelle, nessun verdetto): MONTH, CR_CELLS, R1, e le sensibilità del § 2.

## 2. Sensibilità di S5-SSN (stesse righe, nessun verdetto)

Sulle stesse celle MONTH_N e MONTH_S, con predittori da altre lisciature, valutate nelle stesse repliche dei secondari
(slot di verifica 0–8 e calibrazione al nodo centrale, 99–100 repliche, come i secondari di S2):

| Nome | Finestra | Ordine | Segno |
|---|---|---|---|
| SG13 | 13 mesi | 3 | prima del filtro |
| SG25 | 25 mesi | 3 | prima del filtro |
| SG49o2 | 49 mesi | 2 | prima del filtro (separa l'effetto dell'ordine da quello della finestra) |
| SG49after | 49 mesi | 3 | dopo il filtro (ampiezza senza segno, come S2) |
| SG7 | 7 mesi | 2 | dopo il filtro (i predittori di S2, sullo stesso campione ridotto) |

Nessuna finestra si sceglie guardando i fit osservati: il primario è fissato (SG49 ordine 3) e le sensibilità sono
prestabilite. **Verità delle simulazioni:** il denominatore vero si costruisce con i predittori del primario (SG49) sulle
regioni, come in S2 con i suoi; le sensibilità misurano quindi la perdita di un fit con una lisciatura diversa da quella
della verità. **Verità incrociata** (§ 3): per non dare al primario un vantaggio di costruzione, una seconda batteria ridotta
usa come verità i predittori SG7 di S2.

## 3. Verità incrociata (S5-SSN)

Slot aggiuntivi 300–308: le verità degli slot 0–8 (nulli M0, M1, M3 ℓ = 3, M5 κ = 3 e 8; M2 con δ = 5, 10, 20, 30%), nodo
centrale, 100 repliche, con il denominatore vero costruito dai predittori **SG7** di S2 sulle stesse regioni (δ e la
corrispondenza δ → τ calcolati con il riferimento di SG7). Campione e generatore dei residui restano quelli della batteria principale; solo la verità cambia. Si valutano tutti i livelli (primari, secondari e sensibilità), ciascuno con la **propria soglia O1 al nodo centrale già calibrata** sotto la verità SG49, applicata in modo fisso (O1 > soglia del nodo centrale, senza la scelta adattiva del nodo di `B1.decide`). Si riportano, per livello, conteggi e intervalli di Wilson di falsi positivi e potenza di O1 **per entrambe le verità** (SG49: slot 0–8 della batteria principale; SG7: slot 300–308).
Descrittivo: nessun verdetto cambia. Prodotto separato `REPLICATES_S5_CROSS.jsonl`.

## 4. S5-Br

- **Predittori:** dal campo radiale HMI mascherato del runner (`MASKED_ACTIVITY.csv`, `source_mask`, status ok,
  `raw_activity_g`, scala √ del runner), per rotazione ed emisfero. T_s(k) = SG₅₅⁽³⁾[s(k)·√T_syn](k), passo una rotazione,
  Ṫ_s per giorno; s(k) = +1 per CR < 2223 e −1 per CR ≥ 2223 (inizio del ciclo 25 nel runner, `CYCLE_START_CR`). T_s e
  Ṫ_s si interpolano alla posizione richiesta (`interp_at`: centro della CR per le celle, CR frazionaria per le regioni,
  anche per i ritardi ℓ = 0–6 rotazioni) e **poi** si moltiplicano per il segno s della posizione: A = s·T_s, Ȧ = s·Ṫ_s;
  R7 = Ȧ; memorie M_κ del runner (κ in rotazioni) invariate. Finestre complete, nessun riempimento.
- **Indice temporale:** CR intera per blocchi, componente di cella, residui e autocorrelazioni; CR frazionaria solo per i
  predittori delle regioni.
- **Livelli primari:** CR_N e CR_S, celle CR × emisfero con almeno 3 regioni (regola C2), composizione e pesi di S2; indice
  temporale la CR; blocchi di 12 CR con origine 2100; guardia di 3 CR e famiglie come S2.
- **Ordine di selezione** (fissato): (i) centri di CR validi per famiglia di colonne (T_s e Ṫ_s con finestra completa per tutte
  le lisciature, memorie secondo il runner: al Nord 111/111/211 centri, al Sud 34/34/199); (ii) regioni R1 i cui nodi di
  interpolazione (per ogni ritardo) sono centri validi, verificato contro la tabella dei predittori; (iii) celle CR × emisfero con almeno 3 di
  queste regioni. **Supporto** (conteggio di Codex con quest'ordine, 23/12): **93 celle al Nord e 17 al Sud** (686 e 96
  regioni membri). **Regola di supporto, fissata prima di ogni simulazione:** un emisfero entra nella macchina completa solo con almeno
  60 celle e tutti i blocchi di addestramento a rango pieno con ogni intercetta sostenuta; altrimenti è **«senza supporto»**:
  nessuna simulazione, nessun verdetto, conteggi registrati. Il Sud, con 17 celle, si registra «senza supporto» (nessuna simulazione).
- **Quantili** (audit, celle CR_N): |T| 1,57–2,30–3,00 (5–50–95%, scala √G), |Ṫ| 0,001–0,018–0,079 per rotazione; correlazione
  fra T² e Ṫ² −0,38.
- **Sensibilità** (stesse righe del primario, nodo centrale, nessun verdetto): SG27 ordine 3 e SG55 ordine 2 con il segno
  prima del filtro; SG7 ordine 2 con il segno prima del filtro, che è una sensibilità **distinta** dal filtro del passo B
  (SG7 sull'ampiezza senza segno).
- **Generatore e verità:** come S2 con indice temporale la CR (residui di M1 sulle regioni supportate di entrambi gli
  emisferi, componente di cella CR × emisfero, Bartlett su 3, 6, 12 rotazioni, Rademacher per famiglia); errore di T:
  AR(1) sulla serie grezza per rotazione (5% della mediana, φ = 0,25). Verifica preliminare del generatore come S2.
- **Codice:** `scripts/eq8_s5_br_long_smoothing.py`, stesse regole di importazione senza modifiche; selftest e prova a
  secco prima della revisione del codice.

## 5. Semi, costi, prodotti, ordine

- **Semi:** S5-SSN `45_200_000–45_299_999`: seme = 45_200_000 + 400·indice dello slot di B1 + (0 calibrazione | 200
  verifica) + r, r indice della replica (massimo 45_259_398); verità incrociata 45_290_000 + 100·j + r, j = 0–8, r = 0–99
  (24 319 + 900 semi, disgiunti, verificato); bootstrap della stabilità di O2 45_299_000. **L'intervallo
  `45_000_000–45_099_999` è consumato** (la prima prova a secco del 23/12, `/tmp/eq8_s5_dry`, ha usato 131 semi di
  produzione prima della separazione): si registra come occupato e non si usa. S5-Br `45_100_000–45_199_999` con
  la stessa regola (base 45_100_000, bootstrap O2 45_199_000). Prove a secco e timing: repliche 91_000_000 + …, verità
  incrociata 91_090_000 + …, bootstrap O2 91_099_000, risposta sintetica 91_099_500 (S5-SSN); 91_100_000 + …, 91_199_000,
  91_199_500 (S5-Br): mai semi di produzione (verificato nel codice). **Controlli:** riepiloghi e fit rifiutati senza
  approvazione nella ricevuta, senza gli intervalli registrati in `docs/SEED_REGISTRY.md`, o con repliche (principali e
  le 900 incrociate) incomplete, duplicate o con slot, fase, nodo, verità, variante o livelli diversi dal compito del seme.
  Le prove a secco scrivono solo in una cartella vuota (predefinita con data e ora). Intervalli verificati
  liberi con grep su `scripts/` e `docs/` (23/12); da registrare in `docs/SEED_REGISTRY.md` al congelamento.
- **Costo** (da misurare con `timing`): S2 ha richiesto 2 h 18 min su 14 processi; S5-SSN ha meno righe ma 10 livelli di
  sensibilità in più nei 1791 compiti con secondari: stima 2,5–3 h. S5-Br al Nord: stima ≈ 2 h. Unità systemd con
  `MemoryMax=12G`, `MemorySwapMax=0`, in una finestra notturna libera verificata, in sequenza: precedenza a D1b di D3-R se
  D1 procede; mai in parallelo con D3-R. Il timing include le 900 repliche incrociate (≈ 28 s ciascuna su un processo).
- **Prodotti:** `results/EQ8_SSN/S5_LONG/` e `results/EQ8_HMI/S5_BR_LONG/` (generatore, verifica preliminare, repliche,
  riepiloghi, eventuale fit, ricevute). I riepiloghi di S5-SSN conservano il nome di file di S2 (`SUMMARY_S2_<livello>.json`)
  perché la funzione di S2 è importata senza modifiche; la cartella li distingue.
- **Ordine:** revisione di Codex fino ad ACCETTO → codice (selftest, prova a secco su risposta sintetica, timing) →
  revisione del codice → congelamento → verifica preliminare del generatore → potenza → riepiloghi → fit se ammesso →
  riconteggio indipendente di Codex e di Claude → sezione del programma, righe D e resoconto.

## 6. Limiti dichiarati

**Guardia e finestre.** La guardia di 3 CR (regola di S2) separa i blocchi di risposta; i predittori sono filtri centrati
già disponibili, la cui finestra (±24 mesi per SG49, ±27 rotazioni per SG55) si sovrappone ai blocchi di verifica: la
verifica fuori blocco valuta la previsione su risposte separate con un proxy centrato, non una previsione causale. Una
guardia di ±24 mesi farebbe perdere il rango a 2 blocchi per emisfero (conteggio di Codex). Frazione media della finestra
centrata delle righe di verifica che cade nel proprio blocco: 0,23 (MONTH_N), 0,21 (MONTH_S), 0,20 (CR_N di S5-Br).

La lisciatura lunga riduce il rumore di Ṫ ma può cancellare informazione reale dentro il ciclo, e lega Ṫ² alla fase
(correlazione con T² più forte); perde i bordi (S5-SSN fino a 2024-06; S5-Br perde il Sud); la verità delle simulazioni
dipende dalla lisciatura scelta (da qui la verità incrociata del § 3); un esito «insensibile», «non calibrato» o «senza
supporto» non prova l'assenza dell'effetto. τ nell'espressione istantanea dell'eq. (8) non impone una finestra di durata τ.

## 7. Recepimento del parere di Codex (`PROPOSTA_S5_REVISIONE_CODEX_20261223.md`)

1. SSN primario con SG49 ordine 3 sul T firmato: sì (§ 1). B_r non come controllo ma come seconda versione primaria, per
   decisione di Gianluca, subordinata alla regola di supporto (§ 4).
2. SG7, SG13, SG25, SG49 e SG49 ordine 2; segno prima e dopo: § 2, sul campione comune.
3. Audit preliminare su soli predittori (celle, rango per blocco, distribuzioni, legame Ṫ²–T²): § 1 e § 4; da completare
   nell'audit del codice con i quantili di T e Ṫ e l'autocorrelazione delle risposte sintetiche.
4. Potenza prima del fit, generatore di S2, errore nel predittore (variante di B1), verità comune: § 1–3 (verità incrociata
   SG7). Nessuna selezione della finestra migliore.
5. Aggregazione trimestrale/annuale: non inclusa (riduce supporto e risoluzione); eventualmente in un passo successivo,
   verificata con simulazione.
