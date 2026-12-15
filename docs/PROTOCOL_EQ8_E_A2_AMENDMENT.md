# Passo E, emendamento E-a2: proxy integrale senza soglia per T e Ṫ su MDI e HMI

Stato: **congelato** il 15/12/2026 (notte) con il via di Gianluca («via. fai tutto in coda, quando finisce uno avvi l altro»); Codex ACCETTO sul codice. Storia: (bozza del 15/12/2026 sera, Claude; Codex: § 2 (a)–(c) MODIFICO recepito, modifiche a E § 3 ACCETTO). Sostituisce il proxy con soglia di § 2 di
[PROTOCOL_EQ8_E_ARISE_THREE_CYCLES_DRAFT.md](PROTOCOL_EQ8_E_ARISE_THREE_CYCLES_DRAFT.md); il resto di E resta com'è salvo
quanto scritto qui. Da congelare **prima** di E-b, dopo la revisione di Codex e con il via di Gianluca.

## 1. Perché (dichiarato: scritto dopo due piloti)

- **E-a (pilota del 15/12):** con soglia 50 G (HMI) e 68 G (MDI) il raccordo d'ampiezza fallisce: rapporti A_MDI/1,36 / A_HMI
  0,56–0,73 a bassa attività (A_HMI < 1,7 G) e 0,80–0,90 sopra 2 G. È un effetto di soglia, non di scala: a bassa attività la
  soglia toglie più campo debole a MDI. Ṫ invece raccordava.
- **E-a2 (pilota del 15/12 sera, soglie fissate prima e accettate da Codex):** senza soglia passano i tre criteri. k = mediana
  dei 16 rapporti = 1,367 (ARISE: 1,36); rapporti/k fra 0,94 e 1,09; differenza fra mediane bassa/alta attività 2,7% di k
  (tolleranza 10%); Ṫ 4 confronti su 4 entro 0,25 s_Ṫ (massimo 0,18); coerenza con il proxy HMI congelato: Spearman di T
  0,999 e di Ṫ 0,99 in N e S (207 CR). File: `reviews/EQ8_E_A2_PILOTA_20261215/`.

## 2. Che cosa cambia in § 2 (E-a)

- **Proxy:** A = Σ|B| / N_pixel finiti della fascia 0–40° per emisfero, **senza soglia**, stesse mappe, stessa copertura
  (≥ 95%), stessi controlli di LAT0 e dell'audit MDI.
- **Raccordo:** A_MDI,HMI = A_MDI / k con **k = 1,367 fisso** (valore del pilota, scritto qui prima di E-b), applicato prima
  della radice. Il fattore ARISE 1,36 resta come sensibilità.
- **Serie, ere e filtro:** invariati (T = √A, SG a 7 CR entro uno strumento, MDI ≤ 2096, HMI ≥ 2097).
- **Requisiti per pubblicare i predittori** (al posto della riproduzione esatta dell'`unmasked`, che ha soglia; testo di
  Codex, MODIFICO del 15/12 sera), con k = 1,367 fisso nella corsa:
  (a) righe HMI allineate al CSV del pilota (`PREDICTORS_THRESHOLD_FREE_PILOT.csv`) per chiave univoca (CR, emisfero):
  stesse chiavi, stessi stati di validità, uguaglianza esatta di A_native nelle celle valide dopo rilettura dei CSV;
  (b) sulle CR 2097–2104: 16 rapporti grezzi r = A_MDI / A_HMI finiti, tutti con r/k ∈ [0,85; 1,15], e
  |mediana(r_basso) − mediana(r_alto)|/k ≤ 0,10, gruppi definiti con l'A_HMI con soglia di E-a (< 1,7 G e > 2 G); almeno due
  confronti validi di Ṫ con finestre SG interamente nella sovrapposizione e tutti gli scarti assoluti ≤ 0,25 s_Ṫ,HMI; la
  mediana dei rapporti grezzi si registra come diagnostica;
  (c) sulle CR HMI valide in comune con il proxy `unmasked` congelato, in ciascun emisfero ρ_T ≥ 0,95 e ρ_Ṫ ≥ 0,90 (Spearman),
  con numerosità e coefficienti registrati per emisfero.
  Il CSV primario si pubblica solo se passano tutti e tre; altrimenti si salvano solo i controlli e E si ferma prima di E-b.
- **Proxy con soglia:** resta come sensibilità dichiarata (con il fattore 1,36), non come primario.

## 3. Conseguenze per E-b, E-c, E-d (Codex, riconteggio E-a2: CONFERMO, 15/12 sera)

- **§ 3 di E:** E-a2 si usa in **entrambi** i disegni (cicli 23–25 e solo HMI), anche nell'era HMI per omogeneità. Si
  ricalcolano sulla nuova serie T, Ṫ, ritardi, memorie, campione comune, riferimento per a₁ e i τ veri, diagnostiche e soglie
  di potenza (stesse regole di § 3, nessun dato di risposta).
- **Flussi regionali ARISE:** resta il fattore 1,36 di ARISE (E-a2 riguarda solo il proxy integrale di T).
- **§ 4 di E:** si registrano versione e impronta SHA-256 di questo emendamento, del codice e del CSV E-a2.
- L'era HMI di E non usa quindi esattamente il proxy di A–D: la differenza è descritta dalle Spearman (0,999 e 0,99) e si
  scrive accanto a ogni confronto fra E e B/C1.

## 4. Limiti

- **k è stimato e verificato sulle stesse 8 CR** (2097–2104): nessuna CR riservata esiste, perché le sinottiche MDI finiscono
  alla 2104 e i magnetogrammi full-disk MDI del 2011 (circa 15 date) non bastano per sinottiche confrontabili. Il controllo
  è quindi una coerenza interna, non una verifica indipendente.
- La sovrapposizione copre solo attività bassa e media dell'inizio del ciclo 24 (A_HMI 1,1–3,4 G con soglia): l'assenza di
  dipendenza dal livello è verificata solo in quell'intervallo; il massimo del ciclo 23 è fuori.
- Senza soglia pesa di più il campo debole e il rumore di fondo dei due strumenti; la coerenza alta con il proxy congelato
  nell'era HMI indica che T e Ṫ non cambiano in modo sostanziale, ma non lo dimostra per l'era MDI.
