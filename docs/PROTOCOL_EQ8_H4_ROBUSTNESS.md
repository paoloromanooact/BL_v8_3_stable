# Equazione (8), passo H4 — robustezza del § 9.7 della nota: bin, finestra di lisciatura, τ assunto

**Congelato il 16/12/2026** (ricevuta `results/EQ8_HMI/H4_ROBUSTNESS/FREEZE_H4.json`) con il via permanente di Gianluca
(15/12: «sì, via permanente dopo l'ACCETTO di Codex»); revisioni di Codex: MODIFICO, MODIFICO, MODIFICO, ACCETTO al quarto giro
(`reviews/REVISIONE_MUTUA_EQ8_20261216/`). Testo di Claude, 16/12/2026; rev. 2 adotta i 6 punti del primo round di Codex
(MODIFICO, `reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H4_R1.txt`), rev. 3 i 4 punti del secondo
(`RISPOSTA_CODEX_H4_R2.txt`) e il punto 1 del terzo (`RISPOSTA_CODEX_H4_R3.txt`). Passo H4 del programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md`
(§ 9–10): «prima CR contro mese civile con la stessa definizione di sorgente e un predittore comparabile; il giornaliero
SHARP come sensibilità separata del predittore, escludendo le famiglie della risposta; finestre SG confrontate in giorni;
profilo a τ fissato». Nota `docs/sharp_bl_diagnostics.pdf`, § 9.7: «Test robustness against bin size, smoothing width,
and the assumed value of τ»; anche § 9.1 (bin mensile), § 9.5–9.6 (lisciatura prima della derivata, Savitzky–Golay),
§ 10.1 (T e χ mensili). Congelamento dopo l'ACCETTO di Codex (via permanente di Gianluca, 15/12).

## 0. Stato e cecità

**Post hoc, descrittivo.** Le risposte osservate (variante A, T = √T_syn) sono già state lette (14/12), e il fit con le
finestre 3, 5, 11, 15 CR è già in `OBSERVED.json` (`windows`: fit sull'intero campione e risultati fuori blocco, con livello fisso a W = 7). H4 non introduce un nuovo
test: ripete le **stesse statistiche** di B e C1 (forma 1 e forma 2) cambiando una scelta alla volta, e dice se l'esito
cambia. Le soglie esistono solo per la configurazione primaria (W = 7 CR, bin CR): nelle varianti si riportano come
riferimento, **non calibrate**. Ogni esito porta il prefisso «post hoc, descrittivo».

## 1. Statistiche ripetute in ogni variante (R1 e C2 o il suo analogo mensile)

Con le funzioni del runner congelato (`scripts/eq8_hmi_r1.py`: `fit_models`, `heldout`, `gain`, `form2_score`,
`detection_score`, `delta_of`), stessi blocchi fuori campione di 12 CR con guardia max(3, (W − 1)/2):
- **forma 1:** G₁ = 1 − OOB(M1)/OOB(M0); â e Δ̂ = â·u_med/(1 + â·u_med) a T mediano (§ 2 di H3; T_med e u_med
  ricalcolati per la variante, perché la scala del predittore può cambiare);
- **forma 2:** `form2_score` (M2 contro M1, M3, M4, M5, robusto all'omissione di un blocco), τ̂ del profilo, τ
  definito (a > 1e-8 e τ̂ > 0), δ̂ = `delta_of`(â₂, τ̂);
- riferimento: soglie di B (forma 1, G₁ > soglia e > 0) e di C1 (detect/form2), riportate accanto senza verdetto.

## 2. Varianti (una scelta alla volta rispetto al primario)

**H4-a, finestra di lisciatura (§ 9.5–9.7).** W ∈ {3, 5, 7, 11, 15} CR, cioè 82, 136, 191, 300, 409 giorni
(W × 27,275 d). Nel runner `W` fissa insieme **livello** (SG di T₀ e dei ritardi), **tasso** (`R{W}`) e **guardia**
max(3, (W − 1)/2). Diversamente, `OBSERVED.json` (`windows`) teneva fisso il livello (W = 7) e variava la finestra della
derivata, la guardia e i quartili di |Ṫ|, salvando anche i risultati fuori blocco: i due confronti non sono la stessa cosa. Per attribuire un cambiamento alla lisciatura e non alla guardia, ogni W si calcola due
volte: con la guardia del runner (`H4a_window`) e con la guardia fissa del primario, 3 CR (`H4a_window_guard3`; per
W ≤ 7 le due righe coincidono). R1 e C2. Si riportano le
statistiche del § 1 contro la finestra in giorni. **Campione comune a tutte le finestre:** con W = 11 e 15 le colonne in
ritardo T₁–T₆ (modello M3) non sono definite ai bordi delle serie (59 e 120 righe R1); tutte le finestre, W = 7 compreso,
si calcolano sulle righe R1 definite per ogni W (1818 su 1938; C2 ricostruito da quelle righe). Il primario W = 7 sul
campione intero si riporta come riga di riferimento e deve riprodurre `OBSERVED.json` **sullo stesso modello** (tolleranza
1e-6 × max(1, |riferimento|), quindi assoluta per riferimenti di modulo < 1 come â = 0 di R1; altrimenti la corsa si ferma): â di M2 (`fit.a` è di M2), SSE di M1 sull'intero campione (`fit.sse.M1`) e
SSE fuori blocco totale di M1 (`fit.oob_total.M1`); â di M1 non è archiviato. Selezione delle righe: una riga è definita se
lo sono **tutte** le colonne della tabella dei predittori del runner (livelli e ritardi T₀–T₆, tassi `R3`–`R15`, medie di
memoria), comprese quelle non usate dal modello a quella W.

**H4-b, bin (§ 9.1, 9.7).** Celle per **mese civile × emisfero** al posto di CR × emisfero, con la regola di C2: almeno 3
regioni, efficienza = media pesata per Φ delle eᵢ della stessa risposta R1 (stessa definizione di sorgente, eq. 13);
numeratore come C2 (gruppi ciclo × emisfero, latitudine pesata per Φ, log Φ medio, età media). **Predittore
comparabile:** la stessa serie T per CR (SG, W = 7), interpolata con `interp_at` alla posizione in CR frazionaria del
centro del mese (giorno 15, 12:00 TAI): cambia il bin della risposta, non la definizione di T (le mappe sinottiche non
danno un T mensile proprio). Le celle mensili con una colonna non definita al centro del mese si escludono con le loro
regioni e si elencano (una cella, 2015-09 S, per una lacuna interna della serie Sud). Blocchi fuori campione: la cella di test è nel blocco della CR del centro del mese (stessa origine 2100 e stessa
lunghezza di 12 CR); la **guardia si applica alle CR delle regioni costituenti**: una cella entra nell'addestramento solo se
l'intervallo [CR minima, CR massima] delle sue regioni è fuori dal blocco di test allargato della guardia (3 CR). Con
intervalli di un solo punto questa regola coincide con `heldout` del runner, e la corsa lo verifica; il selftest verifica
anche un intervallo di più CR che entra nella guardia mentre il centro della cella ne è fuori (escluso dall'addestramento). **Confronto CR–mese sulle
stesse regioni:** il filtro delle 3 regioni cambia la composizione del campione. Si riportano anche C2 (celle per CR) e le
celle mensili calcolate sulle sole regioni che stanno sia in una cella CR valida sia in una cella mensile valida (≥ 3 regioni
in entrambe, iterato fino a punto fisso). **Riferimenti di T:** nelle righe mensili T_med e i quartili di |Ṫ| (per u_med,
Δ̂ e δ̂) restano quelli del primario R1, perché il predittore è la stessa serie per CR. Controllo di coerenza, solo riportato: correlazione di Spearman fra le efficienze mensili così
costruite e `epsilon_flux_mm` di `results/EQ8_HMI/SOURCES/EFFICIENCIES_BY_MONTH.csv` sui mesi comuni (il file usa tutte le
regioni, non il campione comune mascherato).

**H4-c, predittore giornaliero SHARP (sensibilità separata del predittore).** T_d(h, giorno) = Σ USFLUX delle HARP
dell'emisfero h con |LON_FWT| ≤ 60°, |LAT_FWT| ≤ 40°, record delle 12:00 (definizione del pilota P0,
`scripts/eq8_hmi_daily_sharp_T.py`; metadati `/storage/shared/gianluca/SHARP_BL/metadata/sharp_meta_*.csv`).
**Famiglie della risposta escluse:** per ogni regione i, la serie è ricostruita **senza le HARP della famiglia di i**
(`family_id`), per evitare che la regione entri nel proprio predittore; **giorno presente** = un giorno con almeno un record
delle 12:00 di una qualsiasi HARP **prima** dei filtri di posizione (regola fissata; 165 giorni più di P0 nel conteggio di Codex,
che contava solo i giorni con HARP dopo i filtri); in un giorno presente un emisfero senza HARP che passa i filtri vale 0.
Media per CR dei giorni presenti; CR con meno di **14** giorni presenti: mancante. **Riscalatura:** un solo fattore lineare,
**comune ai due emisferi** (un fattore per emisfero cambierebbe il fit, che ha un solo a), tale che la mediana della serie per
CR completa (tutte le HARP, N e S insieme) coincida con quella di T_syn sulle CR comuni. Il fattore si calcola prima delle
esclusioni e quindi dipende anche dalle famiglie poi escluse (dichiarato). La scala di T entra in a, non in Δ. Poi √, SG
(W = 7) e `interp_at` come nel runner.
Le righe R1 con predittore giornaliero non definito (una qualsiasi colonna della tabella del runner, comprese le derivate
non usate a W = 7: con le sole colonne usate resterebbero 1894 righe invece di 1882, conteggio di Codex) si escludono e i livelli si
ricostruiscono sulle restanti (n riportato; 1882 su 1938 nella prova a secco). Celle C2: dalle righe restanti, escludendo
dal predittore le famiglie presenti nella cella. Statistiche del § 1, R1 e C2. **Controllo sulle stesse righe e celle:**
le stesse statistiche con T_syn (predittore primario) sulle righe R1 e sulle celle C2 del giornaliero (`H4c_same_rows_Tsyn`),
per separare l'effetto del predittore da quello del campione ridotto. Nelle righe del giornaliero T_med e i quartili di
|Ṫ| si ricalcolano sul predittore giornaliero; nelle righe T_syn sono quelli del primario.

**H4-d, τ assunto (§ 9.7, eq. 17).** Per ogni τ della griglia del runner (0–3000 giorni, 17 valori), M2 con τ **fissato**:
â₂(τ), SSE sull'intero campione, δ(τ) = `delta_of`(â₂(τ), τ), guadagno fuori blocco G₂(τ) = 1 − OOB(M2(τ))/OOB(M1) e
la sua versione robusta all'omissione di un blocco (minimo sulle omissioni). Primario (W = 7, bin CR), R1 e C2. Il
calcolo fuori blocco a τ fissato usa un helper proprio: la corsa verifica che per M1 coincida con `heldout` del runner, e il
selftest verifica su un caso sintetico che coincida anche per M2 a τ > 0 (`heldout` con griglia di un solo τ).

## 3. Lettura (fissata prima del calcolo)

Le soglie di B e di C1 sono **riferimenti descrittivi** calibrati solo per il primario: nessun verdetto di B o di C1 si
dichiara «invariato». In particolare «dinamica non rilevata» di C1 dipende da `detect`, mentre `form2` è la specificità.
- **Forma 1 (G₁):** si elencano le varianti con G₁ > soglia di riferimento di B e G₁ > 0, oppure «nessuna variante supera il
  riferimento di G1 (non calibrato)»; accanto, Δ̂ di M1 per ogni variante.
- **Forma 2 (`detect`):** elenco separato delle varianti con `detect` > soglia di riferimento di C1, oppure «nessuna».
- **Forma 2 (`form2`):** elenco separato delle varianti con `form2_score` > soglia di riferimento di C1, oppure «nessuna».
- **τ assunto:** due letture separate. Robusta: τ della griglia con G₂(τ) robusto > 0; se nessuno, «nessun guadagno robusto
  all'omissione di un blocco a nessun τ fissato». Complessiva: τ con G₂(τ) > 0 (può essere positivo anche senza guadagno
  robusto). δ(τ) e â₂(τ) restano descrittivi. Nessuna stima di τ (non identificabile: C1, E-b).
- Ogni riga riporta la variante in giorni (finestra) o il bin; nessun intervallo nuovo (H3 copre la forma 1).

## 4. Codice, prodotti, ordine

- Script `scripts/eq8_h4_robustness.py`: `selftest` sintetico (finestra in giorni, celle mensili con ≥ 3 regioni,
  esclusione della famiglia nel predittore giornaliero, τ fissato uguale al profilo del runner su un caso sintetico),
  `freeze --approval`, `run` (una corsa), `dryrun --out` (risposta casuale, fuori da `results/`). Ricevuta: impronte di
  protocollo, codice, runner, `OBSERVED.json`, catalogo, efficienze mensili, impronta cumulativa dei metadati SHARP, e dei
  riepiloghi di riferimento con la loro **provenienza**: `B_SUMMARY.json` dev'essere il prodotto della corsa B legata alla sua
  ricevuta (`RUN_RECEIPT_B.json`); `SUMMARY_C1.json`, `META.json` e `REPLICATES.jsonl` di C1 devono avere gli hash fissati nella ricevuta di B, e la
  corsa C1 dev'essere legata alla ricevuta C1 (`META.json`, 7991 repliche, riepilogo completo per R1 e C2). Tutte
  le impronte si calcolano **prima** di aprire il file della ricevuta, così un errore di lettura non lascia una ricevuta vuota.
  Prodotti in `results/EQ8_HMI/H4_ROBUSTNESS/`: `H4_SUMMARY.json`, `H4_TABLE.csv` (una riga per
  variante e livello), ricevuta di corsa. Nessun seme (nessuna simulazione).
- Costo: circa 3 minuti. Prova a secco con una **risposta casuale sintetica** (nessuna risposta osservata letta; non legge
  `OBSERVED.json` né le efficienze mensili osservate, salta quindi il controllo di riproduzione e la correlazione mensile;
  prodotti marcati `PROVA A SECCO` e colonna `synthetic_dry_run`): percorso
  completo, 29 righe di tabella, controlli interni superati (OOB di M1 a τ fissato uguale a `heldout`, `heldout_span` uguale a
  `heldout` sul primario), comando `dryrun --out` fuori da `results/`.
- Ordine: revisione di Codex (protocollo, poi codice) → congelamento dopo ACCETTO → corsa → riconteggio di Codex.
