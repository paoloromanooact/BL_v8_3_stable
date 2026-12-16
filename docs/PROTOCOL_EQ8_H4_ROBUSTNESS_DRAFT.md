# Equazione (8), passo H4 — robustezza del § 9.7 della nota: bin, finestra di lisciatura, τ assunto

**BOZZA, non congelata.** Testo di Claude, 16/12/2026. Passo H4 del programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md`
(§ 9–10): «prima CR contro mese civile con la stessa definizione di sorgente e un predittore comparabile; il giornaliero
SHARP come sensibilità separata del predittore, escludendo le famiglie della risposta; finestre SG confrontate in giorni;
profilo a τ fissato». Nota `docs/sharp_bl_diagnostics.pdf`, § 9.7: «Test robustness against bin size, smoothing width,
and the assumed value of τ»; anche § 9.1 (bin mensile), § 9.5–9.6 (lisciatura prima della derivata, Savitzky–Golay),
§ 10.1 (T e χ mensili). Congelamento dopo l'ACCETTO di Codex (via permanente di Gianluca, 15/12).

## 0. Stato e cecità

**Post hoc, descrittivo.** Le risposte osservate (variante A, T = √T_syn) sono già state lette (14/12), e il fit con le
finestre 3, 5, 11, 15 CR è già in `OBSERVED.json` (`windows`, solo fit sull'intero campione). H4 non introduce un nuovo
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

**H4-a, finestra di lisciatura (§ 9.5–9.7).** W ∈ {3, 5, 7, 11, 15} CR per livello e tasso (nel runner la finestra SG di
T₀ e quella di Ṫ coincidono, `R{W}`), cioè 82, 136, 191, 300, 409 giorni (W × 27,275 d). R1 e C2. Si riportano le
statistiche del § 1 contro la finestra in giorni. **Campione comune a tutte le finestre:** con W = 11 e 15 le colonne in
ritardo T₁–T₆ (modello M3) non sono definite ai bordi delle serie (59 e 120 righe R1); tutte le finestre, W = 7 compreso,
si calcolano sulle righe R1 definite per ogni W (1818 su 1938; C2 ricostruito da quelle righe). Il primario W = 7 sul
campione intero si riporta come riga di riferimento e deve riprodurre â di `OBSERVED.json` (altrimenti la corsa si ferma).

**H4-b, bin (§ 9.1, 9.7).** Celle per **mese civile × emisfero** al posto di CR × emisfero, con la regola di C2: almeno 3
regioni, efficienza = media pesata per Φ delle eᵢ della stessa risposta R1 (stessa definizione di sorgente, eq. 13);
numeratore come C2 (gruppi ciclo × emisfero, latitudine pesata per Φ, log Φ medio, età media). **Predittore
comparabile:** la stessa serie T per CR (SG, W = 7), interpolata con `interp_at` alla posizione in CR frazionaria del
centro del mese (giorno 15, 12:00 TAI): cambia il bin della risposta, non la definizione di T (le mappe sinottiche non
danno un T mensile proprio). Le celle mensili con una colonna non definita al centro del mese si escludono con le loro
regioni e si elencano (una cella, 2015-09 S, per una lacuna interna della serie Sud). Blocchi fuori campione: blocco della CR del centro del mese (stessa origine 2100 e stessa
lunghezza di 12 CR). Controllo di coerenza, solo riportato: correlazione di Spearman fra le efficienze mensili così
costruite e `epsilon_flux_mm` di `results/EQ8_HMI/SOURCES/EFFICIENCIES_BY_MONTH.csv` sui mesi comuni (il file usa tutte le
regioni, non il campione comune mascherato).

**H4-c, predittore giornaliero SHARP (sensibilità separata del predittore).** T_d(h, giorno) = Σ USFLUX delle HARP
dell'emisfero h con |LON_FWT| ≤ 60°, |LAT_FWT| ≤ 40°, record delle 12:00 (definizione del pilota P0,
`scripts/eq8_hmi_daily_sharp_T.py`; metadati `/storage/shared/gianluca/SHARP_BL/metadata/sharp_meta_*.csv`).
**Famiglie della risposta escluse:** per ogni regione i, la serie è ricostruita **senza le HARP della famiglia di i**
(`family_id`), per evitare che la regione entri nel proprio predittore; media per CR dei giorni presenti (CR con meno di
14 giorni: mancante); riscalatura lineare unica per emisfero in modo che la mediana della serie per CR completa coincida
con quella di T_syn sulle CR comuni (la scala di T entra in a, non in Δ); poi √, SG (W = 7) e `interp_at` come nel runner.
Le righe R1 con predittore giornaliero non definito (CR con meno di 14 giorni nella finestra) si escludono e i livelli si
ricostruiscono sulle restanti (n riportato; 1882 su 1938 nella prova a secco). Celle C2: dalle righe restanti, escludendo
dal predittore le famiglie presenti nella cella. Statistiche del § 1, R1 e C2.

**H4-d, τ assunto (§ 9.7, eq. 17).** Per ogni τ della griglia del runner (0–3000 giorni, 17 valori), M2 con τ **fissato**:
â₂(τ), SSE sull'intero campione, δ(τ) = `delta_of`(â₂(τ), τ), guadagno fuori blocco G₂(τ) = 1 − OOB(M2(τ))/OOB(M1) e
la sua versione robusta all'omissione di un blocco (minimo sulle omissioni). Primario (W = 7, bin CR), R1 e C2.

## 3. Lettura (fissata prima del calcolo)

- **Forma 1:** «esito di B invariato» se in tutte le varianti di H4-a, H4-b, H4-c vale G₁ ≤ soglia di B o G₁ ≤ 0; altrimenti
  si elencano le varianti in cui G₁ supera la soglia di riferimento (non calibrata) e il segno di Δ̂.
- **Forma 2:** «esito di C1 invariato (dinamica non rilevata)» se in tutte le varianti `form2_score` ≤ soglia di C1;
  altrimenti si elencano.
- **τ assunto:** si riporta per quali τ della griglia G₂(τ) robusto è > 0; se nessuno: «a nessun τ fissato M2 migliora M1
  fuori blocco». δ(τ) e â₂(τ) restano descrittivi. Nessuna stima di τ (non identificabile: C1, E-b).
- Ogni riga riporta la variante in giorni (finestra) o il bin; nessun intervallo nuovo (H3 copre la forma 1).

## 4. Codice, prodotti, ordine

- Script `scripts/eq8_h4_robustness.py`: `selftest` sintetico (finestra in giorni, celle mensili con ≥ 3 regioni,
  esclusione della famiglia nel predittore giornaliero, τ fissato uguale al profilo del runner su un caso sintetico),
  `freeze --approval`, `run` (una corsa). Verifica le impronte contro la ricevuta C1 e quella della tappa A per i file
  riletti da `E.setup()`. Prodotti in `results/EQ8_HMI/H4_ROBUSTNESS/`: `H4_SUMMARY.json`, `H4_TABLE.csv` (una riga per
  variante e livello), ricevuta di corsa. Nessun seme (nessuna simulazione).
- Costo: circa 3 minuti. Prova a secco con una **risposta casuale sintetica** (nessuna risposta osservata letta): percorso
  completo, 15 righe di tabella, controlli interni superati (OOB di M1 a τ fissato uguale a `heldout`).
- Ordine: revisione di Codex (protocollo, poi codice) → congelamento dopo ACCETTO → corsa → riconteggio di Codex.
