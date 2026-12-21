# Equazione (8), passo S1 — §§ 3, 6 e 10.1 della nota: T = ±√SSN mensile, Ṫ, χ condizionato a τ e quadratura col dipolo polare

**CONGELATO il 21/12/2026, rev. 3** (Claude e Codex; ACCETTO registrato in `reviews/AUTONOMA_20261221/RISPOSTA_CODEX_S1_R3.txt`). Rev. 2: recepiti i
cinque punti del MODIFICO di Codex (`reviews/AUTONOMA_20261221/RISPOSTA_CODEX_S1_R1.txt`): minimo del totale 1996
documentato, t_max univoco, ρ_τ vicino a T = 0, lettura di ρ_τ ≥ 1, bordo effettivo della griglia dei ritardi. Rev. 3: i
due punti del secondo giro (`RISPOSTA_CODEX_S1_R2.txt`): fasi dalla media a 13 mesi di √SSN_h, come t_max; χ mensile per
ogni τ dichiarato in `S1_SERIES.csv`. Compito:
`reviews/AUTONOMA_20261221/COMPITO.md`, passo S1. Programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` § 23, primo punto.
Congelamento e corsa solo dopo `reviews/AUTONOMA_20261221/C_LUNGO_CHIUSO`.

## 0. Punti della nota, stato, che cosa non fa

- **§ 3, eq. (5)**: T(t) ∼ ±√SSN(t). **§ 6, eq. (15)**: T = s(t)√SSN, s = ±1 per ciclo, segno scelto «so that T is
  approximately in quadrature with the polar dipole-like variable». **Eq. (16)**: Ṫ = d/dt[s√SSN]. **Eq. (17)** e **§ 2,
  eq. (4)**: χ = τṪ, regimi |χ| ≪ 1 e |χ| ≳ 1. **§ 10.1**: «Build monthly T(t) = ±√SSN and χ(t) = τṪ(t)». **§ 9.5–9.6**:
  lisciatura prima della derivata, Savitzky–Golay. **§ 8.3–8.4**: serie emisferiche e campo polare.
- **SSN: eccezione dichiarata** alla regola «nessuna SSN», autorizzata da Gianluca il 21/12 («sì, finisci C lungo e poi i
  punti con SSN»): qui la SSN è la definizione letterale della nota. `SIGNED_CR_FINAL` del repository MWO non è usato.
  Le colonne b_N, b_S del repository MWO (che prendono il segno da SIGNED) non sono lette.
- **Post hoc, descrittivo.** Il momento polare HMI è già stato visto (C, H2, H1/H7); il polo composito H1 del repository
  MWO è stato costruito e guardato nelle calibrazioni MWO; la SSN emisferica è già stata usata in H6 SSN (cadenza CR) e
  nel lavoro di novembre. Pochi eventi indipendenti (una inversione per emisfero nel 1992–2010, due su HMI): **nessuna
  inferenza, nessun intervallo, nessuna simulazione, nessun seme.** τ resta indeterminato: χ si mostra solo
  condizionato a τ dichiarati.
- H7 ha già verificato la quadratura col proxy magnetico (variante A). Questo passo la ripete con la definizione della
  nota (√SSN mensile) e prepara i predittori mensili di S2 e S3.

## 1. Serie SILSO mensile (revisione della consegna di Codex del 21/12)

Lo script ricostruisce la serie da zero (implementazione indipendente da `prepara_silso.py` di Codex) e confronta il
risultato con `reviews/REVISIONE_MUTUA_EQ8_20261221/SILSO_MENSILE/SILSO_MENSILE_T_TDOT.csv` (scarto massimo riportato per
ogni colonna comune; differenze attese solo nelle regole cambiate qui sotto).

- **Fonti** (repository MWO, sola lettura; impronte verificate contro `SHA256.txt` della cartella e fissate nella ricevuta):
  `data/external/SILSO_HEMI/SN_m_hem_V2.0.csv` (mensile emisferico V2.0), `SN_d_hem_V2.0.csv` (giornaliero emisferico),
  `results/sindy/external_checks/S34_minima/MINIMI_SILSO.csv` (minimi SILSO dei cicli 22–25: 1986-09, 1996-08, 2008-12,
  2019-12).
- **Mesi**: 1992-01 … 2026-09 (417), canali N, S e totale. Controlli riportati: N + S = totale nel mensile; scarto fra
  mensile ufficiale e media dei giornalieri; giorni mancanti (valori < 0) per canale; mesi con SSN = 0.
- **Valori provvisori** (`definitivo = 0`, attesi 2026-07…09): **esclusi** nel primario (T non definito); inclusi in una
  sensibilità.
- **Segno per ciclo** s(m): mese m nel ciclo c se mese(min_c) ≤ m < mese(min_{c+1}) (il mese del minimo apre il nuovo
  ciclo); s = +1 nei cicli pari, −1 nei dispari, uguale per N, S e totale (un solo s(t), come nella nota). Con il dipolo
  nella convenzione comune dei due emisferi (positivo dopo l'inversione del ciclo 24, come in C e H7, e come a_N, a_S del
  composito H1) questa scelta fa precedere T al dipolo di un quarto di ciclo; il § 3 lo verifica.
- **T e Ṫ** (eq. 15–16): T_raw(m) = s(m)√SSN_h(m) con il mensile ufficiale; Savitzky–Golay quadratico su **7 mesi**
  centrati, passo Δ = 365,2425/12 = 30,436875 d: T_SG7 e Ṫ_SG7 (per giorno; si riporta anche per anno, × 365,25).
  Finestre con un mese non definito → valori non definiti.
- **Finestre che attraversano un minimo** (mesi di due cicli nella finestra): la serie con segno ha un salto di 2√SSN(min)
  al cambio di ciclo, quindi **nel primario T_SG7 e Ṫ_SG7 non sono definiti** in quei mesi (6 per minimo, 18 nel
  1992–2026). Sensibilità «segno dopo la lisciatura»: T^u = s(m)·SG₇(√SSN), Ṫ^u = s(m)·SG₇′(√SSN), definite in tutti i
  mesi. Fuori dai mesi esclusi le due versioni coincidono per costruzione (s costante nella finestra): lo script lo
  verifica.
- **Sensibilità: minimi emisferici.** Per N e S, minimo emisferico = primo mese di minimo della media mobile SILSO a
  13 mesi (pesi 1/24 agli estremi, 1/12 all'interno) di SSN_h entro ±24 mesi dal minimo globale; il segno e le finestre
  escluse seguono quel calendario. Per il totale si usa sempre il calendario ufficiale: ricalcolata con la stessa regola,
  la media a 13 mesi del totale ha il minimo del 1996 a maggio (11,17) e non ad agosto (rilievo di Codex); la discrepanza
  si documenta nel riepilogo (`total_13month_minimum_equals_global`) e non cambia il primario.
- **Integrale giornaliero** (serve a S3, che integrerà sui confini esatti delle proprie finestre): qui solo il
  controllo di completezza dei giornalieri 1992-01-01…2026-09-30 per canale.

## 2. Ṫ e χ condizionato a τ (eq. 4, 16, 17)

- Si riportano T_SG7 e Ṫ_SG7 mensili per N, S e totale (`S1_SERIES.csv`), con χ mensile per ciascun τ dichiarato
  (colonne `chi_tau_<τ>yr`) e la fase del mese.
- χ = τṪ **solo per τ dichiarati** ∈ {0,25; 0,5; 1; 2; 3; 5} anni (griglia di B1), in unità di √SSN. Poiché la scala di
  B_φ rispetto al campo di quenching non è nota, si riporta anche il rapporto adimensionale fra termine dinamico e
  termine d'ampiezza nel denominatore dell'eq. (2), ρ_τ = (τṪ/T)², che non dipende da quella scala (B_φ ∝ T).
- **Fasi** (descrittive, per mese, emisfero e ciclo), dalla media mobile SILSO a 13 mesi di √SSN_h (la stessa di t_max,
  § 3): massimo = mese del massimo
  nel ciclo (primo in caso di parità); «minimo» = entro 12 mesi dal minimo globale che apre o chiude il ciclo; «massimo» =
  entro 12 mesi dal massimo; «salita» e «declino» = il resto prima e dopo il massimo. Le fasi a cavallo dei bordi del
  1992–2026 si segnalano incomplete.
- Tabella `S1_PHASES.csv`: per fase × emisfero × ciclo, numero di mesi definiti, mediana di |T|, di |Ṫ| (per anno) e,
  per ogni τ, mediane di |χ| e di ρ_τ, e frazione di mesi con ρ_τ ≥ 1.
- **ρ_τ vicino a T = 0**: ρ_τ si calcola solo nei mesi con s·T_SG7 ≥ 1 (ampiezza lisciata di almeno 1 √SSN e segno del
  ciclo; per esempio al Sud, maggio 2019, SG7 dà T = −0,00174 in un ciclo positivo: escluso). I mesi esclusi si contano
  per fase (`n_rho_excluded`); |χ| usa tutti i mesi definiti.
- **Lettura di ρ_τ ≥ 1**: indica che, a quel τ, il termine dinamico τ²Ṫ² prevale su quello d'ampiezza T² nel denominatore
  dell'eq. (2). **Non** è la soglia fisica |χ| ≳ 1 dell'eq. (4), che richiede la scala di B_φ rispetto al campo di
  quenching (calibrazione magnetica non disponibile). Nessuna regola di lettura: è la mappa dei regimi **condizionata** a τ.

## 3. Quadratura di T col dipolo polare (eq. 15), regole fissate prima

**Riferimenti polari**, riportati separatamente:
- **HMI** (2010–2026): `results/EQ8_HMI/C_TEST5/POLAR_MOMENT_BY_CR.csv` (D_g, fascia 60–75°, convenzione del dipolo
  comune ai due emisferi), con le verifiche di provenienza di H1/H7 (ricevute di C). CR del runner (centro della mappa k:
  JD = 2 398 140,2270 + 27,2752316·(k + 0,5)). Totale D_tot = (D_N + D_S)/2.
- **Composito H1 del repository MWO** (1992–2010): `results/calibration/HEMISPHERIC_SERIES_BY_CR.csv`, solo le colonne
  `cr`, `a_N_1e22Mx`, `a_N_source`, `a_S_1e22Mx`, `a_S_source` (flusso polare emisferico sopra 60° su scala HMI, a_S = −Φ_S:
  stessa convenzione di dipolo comune); sorgenti `composite` e `interpolated` accettate (nel 1992–2010 non ci sono
  `WSO_fill_local`; verificato dallo script). CR MWO: centro JD = 2 398 167,329 + 27,2753·(k − 0,5). Totale (a_N + a_S)/2.
  **Primario**: CR con centro in [1992-01-01, 2010-05-01) (prima del periodo HMI). Sensibilità: tutto il 1992-01…2026-09
  (cicli 23 e 24 completi; nel periodo HMI il composito è costruito anche da HMI, quindi non è indipendente: dichiarato).
- **Lisciatura del dipolo**: media centrata su w = 13 CR con almeno 10 valori (primario, come H1/H7; toglie la modulazione
  annuale di B₀), calcolata sulla serie intera della fonte e poi ristretta al periodo; sensibilità w = 7 (≥ 5).

**Inversioni** (regola di H1/H7 invariata, funzioni importate senza modifiche da `scripts/eq8_h1_h7_reversal_quadrature.py`):
x = s_c·D con s_c = +1 nei cicli pari e −1 nei dispari (ogni inversione è un passaggio da negativo a positivo); persistenza
P = 13 CR (primario; sensibilità 7 e 26), buco interpolabile ≤ 3 CR, stessi esiti distinti. **Finestre per ciclo** dai
minimi SILSO (non dal confine magnetico di H2 usato in H7: differenza dichiarata): ciclo c = [prima CR con centro ≥ mese
del minimo c, ultima CR con centro < minimo c + 1], troncata alla copertura; la finestra dell'ultimo ciclo coperto è
chiusa dalla fine dei dati (`data_end`). Nel primario H1 (1992–2010) il ciclo 22 inizia prima della copertura (atteso
«invertita prima della copertura»), il 23 è completo, il 24 parziale (fino a 2010-04).

**Diagnostica primaria (fase inversione–massimo)**, per N, S e totale e per ogni ciclo valutabile:
t_max = mese del massimo della media mobile SILSO a 13 mesi di **√SSN_h** (cioè di |T| lisciata; non di SSN_h: le due
medie possono dare massimi diversi), nella finestra del ciclo, primo mese in caso di parità; «al bordo» se dista meno di 6 mesi dal bordo più
restrittivo fra finestra e copertura valida; «massimi multipli» se un altro massimo locale ≥ 90 % del primo dista almeno
12 mesi. Δ_q = t_r − t_max in anni (date dei centri delle CR e dei mesi) e in gradi (360°·Δ_q/22 anni).
**Regola di lettura**: «approssimativamente in quadratura» se |Δ_q| ≤ 2,75 anni (entro 45° dalla quadratura, come la
soglia di 36,75 CR di H7) e il massimo non è al bordo; «n.d.» se t_r o t_max mancano o il massimo è al bordo; altrimenti
«non in quadratura secondo la regola fissata». In un oscillatore in quadratura il dipolo passa per lo zero al massimo di
|T| (Δ_q = 0).

**Controllo descrittivo (correlazione ritardata, cadenza mensile)**: D interpolato linearmente ai centri dei mesi fra
CR consecutive definite (buco ≤ 3 CR) della serie lisciata; r(L) = corr(T_SG7(m), D(m + L)) per L = −120…+120 mesi su
almeno 100 coppie; L*, r(L*), r(0), fase 360°·L*/264. Atteso con questo segno: L* > 0 (T precede D), un quarto di ciclo
= 66 mesi. Periodi distinti: HMI e H1 primario. Si riportano il **bordo effettivo** della griglia (ritardi minimo e massimo
con almeno 100 coppie) e se L* cade sul bordo nominale (±120) o su quello effettivo.

**Sensibilità della quadratura** (ciascuna ricalcola le grandezze dichiarate): minimi emisferici per il segno di T;
t_max da |T_SG7| invece che dalla media a 13 mesi; t_max dalla media a 13 mesi di SSN_h; P = 7 e 26; w = 7; segno dopo la lisciatura (riempie i mesi esclusi
nella correlazione); valori provvisori inclusi; composito H1 sul 1992–2026. Si riportano stabilità ed eventuali cambi di
lettura. Controllo di coerenza: nel 2010–2026 correlazione fra D HMI e composito H1 lisciati (non indipendenti).

## 4. Limiti dichiarati

Una sola inversione per emisfero nel 1992–2010 e due su HMI; fascia 60–75° (HMI) e flusso sopra 60° (composito) non sono
il dipolo assiale; il composito dopo il 2010 usa anche HMI; un solo s(t) per N e S (i cicli emisferici si sovrappongono
vicino ai minimi); il segno della SSN non porta informazione magnetica; nessuna inferenza su quenching o τ.

## 5. Codice, prodotti, ordine

- Script `scripts/eq8_s1_ssn_monthly.py`: `selftest` (sintetico: SG con polinomio quadratico esatto e derivata nota;
  esclusione delle finestre al minimo e coincidenza col «segno dopo la lisciatura» fuori di esse; minimo emisferico
  della media a 13 mesi; massimo al bordo e massimi multipli; caso interamente sintetico a 22 anni in cui T precede D di un
  quarto: Δ_q ≈ 0, L* ≈ 66, lettura «in quadratura»; conversione CR → data nelle due convenzioni; JSON senza valori non
  finiti; ricevuta assente, ricevuta esclusiva, input alterato, tentativo interrotto e corsa conclusa rifiutati),
  `freeze --approval`, `run` (una corsa), `dryrun --out` (cartella nuova fuori da `results/`; dipoli HMI e H1 sintetici;
  SSN osservata, lato predittore; i file polari osservati letti solo come byte per le impronte).
- Prodotti in `results/EQ8_SSN/S1_MONTHLY/`: `S1_SERIES.csv` (predittori mensili con segni, flag e sensibilità: è
  l'input di S2 e S3, con impronta), `S1_PHASES.csv`, `S1_REVERSALS.csv`, `S1_QUADRATURE.csv`, `S1_LAGGED.csv`,
  `S1_SUMMARY.json` (confronto con la consegna di Codex, controlli SILSO, letture), ricevute. Costo: secondi.
- Ordine: revisione di Codex fino ad ACCETTO → selftest e prova a secco → (dopo `C_LUNGO_CHIUSO`) congelamento → corsa →
  riconteggio di Codex → sezione del programma e righe D (§ 3 eq. 5; § 6 eq. 15–17; § 10.1) riviste da Codex.
