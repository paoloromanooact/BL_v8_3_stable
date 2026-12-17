# Equazione (8), passo H6 con SSN — § 8.3 della nota: T dai numeri di macchie emisferici, risposta ARISE su MDI e HMI

**CONGELATO il 17/12/2026** con il via di Gianluca (17/12: «se la prova passa, si congela il protocollo e si avvia la
corsa unica»), dopo l'ACCETTO di Codex (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H6S_R3.txt`, subordinato alla
prova a secco) e la prova a secco superata dopo H6 aree (`reviews/EQ8_H6_SSN_DRY_20261217.log`: 144 chiavi attese, disegni
SSN applicati dai worker). Copia invariata della bozza rev. 3.

**Bozza di Claude (sessione autonoma del 16/12/2026 sera), rev. 2 dopo il MODIFICO del primo giro di Codex
(`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H6S_R1.txt`, cinque punti recepiti) e rev. 3 dopo il MODIFICO del
secondo giro (`RISPOSTA_CODEX_H6S_R2.txt`: sensibilità d'era solo sul campione intero; τ 1316).** Passo separato e
dichiarato: **eccezione alla regola «nessuna SSN» autorizzata da Gianluca** (programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md`
§ 9 riga H6, «usa solo le aree, poi dopo anche SSN», e § 14: «H6, versione con SSN: da fare dopo, come passo separato e
dichiarato … con T_N e T_S del repository MWO (sola lettura), stessa risposta ARISE, periodo ARISE completo»). Compito:
`reviews/AUTONOMA_20261216_SERA/COMPITO.md`, punto 2. Codice: `scripts/eq8_h6_ssn.py`, che importa **senza modificarlo** il
codice congelato di H6 aree (`scripts/eq8_h6_areas.py`, impronta nella ricevuta `FREEZE_H6_AREAS.json`) e ne sostituisce solo
la serie di attività, i disegni, i semi, i percorsi e gli input della ricevuta. **Tutto ciò che qui non è detto
diversamente è identico a `docs/PROTOCOL_EQ8_H6_AREAS.md`** (modelli, statistiche e gerarchia, generatore E-b, verità,
rumore ×1 e ×2, repliche 500 + 1000, soglie, regola ≤ 62/1000, riproduzione, potenza, verdetti, sensibilità `Di_bmr` e
intercetta d'era, blocchi della lettura della risposta, una sola corsa).

## 0. Punto della nota, domanda, stato

- **Punto della nota.** § 8.3 («hemispheric sunspot number or area series»): la nota definisce T = ±√SSN (§ 10.1); qui
  T_N, T_S vengono dai numeri di macchie emisferici. Stessa domanda di H6 aree (test 1, eq. 18–19; due forme dell'eq. 8).
- **Post hoc, dichiarato.** La risposta ARISE dell'era MDI sarà già stata aperta in H6 aree (stesso campione del ciclo 23);
  l'era HMI è informata (B, C1, H3, H4, H8); il ciclo 25 ARISE non è mai stato messo in relazione con (T, Ṫ), ma la nostra
  eᵢ HMI dei cicli 24–25 sì. Nessun esito di H6 SSN è confermativo. Generatore, modelli e regole sono quelli di H6 aree,
  fissati quando dell'era MDI era vista una sola riga (CR 1909, E1); la **gerarchia cambia in questo passo**: il primario
  è il combinato `both`, non la sola era MDI. La sensibilità con intercetta d'era resta descrittiva finché manca E-c.
- **Che cosa non fa.** Come H6 aree: segno per ciclo della regione (σ₂₃ = −1, σ₂₄ = +1, σ₂₅ = −1), nessuna verifica della
  quadratura, τ non stimato (profilo, τ̂, δ̂ descrittivi).

## 1. Predittori dai numeri di macchie emisferici

- **File:** `/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/results/calibration/HEMISPHERIC_SERIES_BY_CR.csv` (sola
  lettura; prodotto dal protocollo H1 del repository MWO, `src/calibration/H1_HEMISPHERIC.py`), SHA-256
  `6a1fc63f…aadb` verificato dallo script. Si leggono **solo** le colonne `cr`, `b_N`, `b_N_source`, `b_S`, `b_S_source`.
- **Definizione nel file:** b_h = s · √SN_h, con SN_h la media per CR dei numeri di macchie emisferici giornalieri SILSO
  V2.0 (giorni con −1 esclusi) dalla CR 1850 (sorgente `SILSO_hemispheric`) e aree scalate prima (`sunspot_area_scaled`,
  non usate qui); s = segno di ciclo del repository MWO. Qui si usa |b_h| (il segno per ciclo è quello delle regioni, § 0).
  La CR del file segue la convenzione MWO (JD₀ = 2 398 167,329, periodo 27,2753 d, CR del mezzogiorno UT): differisce da
  quella del runner di 22–63 minuti sui confini (i confini MWO anticipano quelli del runner; verifica di Codex); si usa
  l'indice di CR del file così com'è (dichiarato). Nel file MWO un giorno è scartato se uno dei due emisferi ha un valore
  negativo (−1), anche se l'altro è valido.
- **Righe valide:** CR con sorgente `SILSO_hemispheric` e valore finito per quell'emisfero, CR 1895–2312 (fine del file);
  verificato il 16/12: nessuna lacuna.
- **T e Ṫ:** T_raw = |b_h| / √10 = √(SN_h / 10) (adimensionale); nella parametrizzazione ereditata dal runner T entra
  ancora diviso per √10 (D = 1 + a (T/√10)² …): la scala si riflette solo su a. Savitzky–Golay quadratico su 7 CR per T e Ṫ
  su finestre complete di 7 CR SILSO consecutive (come E-a e H6 aree): centri validi **1898–2309**; valori SG negativi di T
  posti a 0 (nessuno nel file, verificato il 16/12); interpolazione del runner alla posizione X. Il segno per ciclo entra
  solo nelle eq. (18)–(19) (T_s, χ_s); M1 e M2 usano i quadrati.

## 2. Risposta e disegni

- **Risposta:** efficienza ARISE firmata col lettore di E1, come H6 aree, con σ₂₅ = −1 per il ciclo 25; dopo il
  congelamento e dopo le soglie. Periodo ARISE completo: CR del catalogo 1909–2303; campione dopo il taglio di data
  (≥ 1996-08-01) CR 1912–2303; cicli 23, 24, 25 (regola di E-b; nessuna ambigua).
- **Disegni** (conteggi dai soli metadati e predittori, 16/12):

| Disegno | Ruolo | Righe R1 | Celle C2 |
|---|---|---|---|
| `both` (ARISE MDI + HMI, cicli 23–25, CR ≤ 2303) | **primario di questo passo** (post hoc) | 2851 | 456 |
| `mdi` (ARISE, CR ≤ 2096, solo ciclo 23) | confronto con il primario di H6 aree (stesse regioni, T da SSN invece che da aree) | 1184 | 186 |
| `r1_ours` (nostra eᵢ HMI, righe R1 filtrate ai cicli 24–25) | controllo fedele alla nota (T = √SSN come nel § 10.1), post hoc | 1938 | 255 |

- Composizione ARISE come E-b (intercette ciclo × emisfero, Joy per ciclo, log Φ_A). Per `r1_ours` R1 colonne C0–C7 del
  runner; in C2 intercette ciclo × emisfero (24, 25), Joy per ciclo, log Φ, età; ciclo della cella = quello con il Φ totale
  maggiore (parità al più vecchio), come E-b.
- **Verifiche sui soli metadati (16/12, rev. 2):** nessun training fuori blocco ha composizione o matrici (18)–(19) di rango
  deficiente in nessun disegno e livello; le chiavi (CR, Label) di `mdi` coincidono con quelle di H6 aree (1184).
- La discontinuità MDI–HMI (CR 2097) resta non verificata (E-c non fatto): sensibilità con intercetta d'era sul combinato,
  **solo come fit descrittivo sul campione intero** (a, calo, τ̂, δ̂, SSE e coefficiente d'era di M0), **senza metriche fuori
  blocco**: tenendo fuori le CR 2088–2099 il training C2 perde le sole due celle del ciclo 24 dell'era MDI e l'intercetta
  d'era diventa indistinguibile dalle intercette di ciclo (rilievo di Codex, H6S_R2). Unica differenza di regola rispetto a
  H6 aree, dove la stessa sensibilità congelata include metriche fuori blocco: lì `both_era/C2` fuori blocco si dichiara
  non interpretabile nella lettura.
- τ veri (M2 al 20 % / 30 %, formula del runner sul riferimento di ciascun disegno): `mdi` 996/1316 d, `both` 891/1176 d,
  `r1_ours` 951/1257 d; tutti nella griglia 0–3000 d.

## 3. Lettura

- Primario di questo passo: `both`, R1, statistica G₂; tutto **post hoc**. Il confronto `mdi` SSN contro `mdi` aree è
  descrittivo (stesso campione e stessa risposta, T diverso): differenze di verdetto si riportano senza preferire una serie.
- Nessuna affermazione causale; «non decidibile per potenza» e «non calibrato» restano distinti come in H6 aree.

## 4. Semi

`37_750_000–37_759_999` (verificati liberi il 16/12; da registrare al congelamento): default_rng(37_750_000 + r)
calibrazione (r = 0–499), default_rng(37_751_000 + r) verifica (r = 0–999); prova a secco, timing e risposta sintetica
90_750_000 + scarti (fuori registro, solo /tmp).

## 5. Codice, controlli, ordine

- `scripts/eq8_h6_ssn.py`: `selftest` (composizione C2 a due cicli di rango pieno, serie SSN sintetica con passaggio di
  sorgente e finestre SG, semi, sostituzioni nel modulo congelato); il selftest congelato di H6 aree resta in
  `scripts/eq8_h6_areas.py selftest`; `freeze` (verifica che `eq8_h6_areas.py` **e** `docs/PROTOCOL_EQ8_H6_AREAS.md`
  coincidano con la ricevuta di H6 aree, e ARISE/generatore con la ricevuta E-b; entrambi i file di H6 aree sono fra gli input
  della ricevuta `FREEZE_H6_SSN.json`, creata in modo esclusivo); `run` e `run --dry-synthetic` come H6 aree. Prima di
  creare `RUN_STARTED` il wrapper verifica anche stage «H6 SSN», approvazione, SHA atteso del CSV e ricevuta di H6 aree, poi
  i controlli congelati. Prodotti in `results/EQ8_HMI/H6_SSN/`.
- **Prova a secco** (dopo H6 aree) con lo stesso interprete, comando e metodo di avvio dei worker (fork) della corsa: lo
  script verifica che i worker abbiano applicato le sostituzioni SSN (nomi dei disegni) e che le chiavi prodotte coincidano
  con quelle attese per il limite di prova.
- **Costo** ≈ 1,75 h su 14 processi (unità systemd); si lancia **dopo** la fine della corsa di H6 aree (mai due calcoli
  pesanti insieme).
- **Ordine:** revisione di Codex fino ad ACCETTO → prova a secco (dopo H6 aree) → congelamento → una corsa → riconteggio di
  Codex → sezione nel programma e seconda riga § 8.3 della tabella D, riviste da Codex.
