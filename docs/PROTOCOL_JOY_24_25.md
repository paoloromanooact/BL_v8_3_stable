# Filone 1 — legge di Joy nei cicli 24 e 25 con HMI

Stato: **congelato** (commit di congelamento e SHA di questo testo nella ricevuta `docs/PROTOCOL_JOY_24_25_FREEZE.json`).
Scritto da Claude il 4 dicembre 2026 dalla traccia di Codex (`reviews/JOY_24_25_PREP_20261204/BOZZA_JOY_24_25.md`) e dalle sue
revisioni della validazione e del codice (via tecnico di Codex sul codice SHA b10dc3c8…, via dell'utente al congelamento).
Codice: `scripts/joy_24_25.py`. Il fit osservato si esegue solo se il nullo critico (§4, punto 1) supera i criteri.

**Non cieca, dichiarato:** sono noti Q1 (+3,27 per unità di sin λ, [−6,40; +12,94], pesi di flusso, validazione fallita
con AR(1) φ = 0,9: falsi verdetti 4,57 % contro 3,0 %) e la lettura descrittiva di Codex del 4/12 dai fit L1 archiviati
sull'intero campione (2485 HARP, parametri di covarianza fissati): contrasto a peso uguale +5,69 ± 4,56 per unità di
sin λ, cioè +1,57° a 16° [−0,90; +4,03] (M0) e +1,69° [−0,67; +4,04] (MQ). La verifica predittiva del fit L2 del 30/11
segnala persistenza e code (p 0,003 e 0,0015).

## 1. Grandezza

Contrasto medio delle pendenze di Joy fra i cicli 25 e 24 sulla **stessa finestra di fase**, con peso uguale ai due
emisferi: Δ = [(k₂₅,N − k₂₄,N) + (k₂₅,S − k₂₄,S)]/2 (k = pendenze per cella del modello BQ, per unità di sin|λ|), riportato
anche in gradi a 16° (Δ · sin 16°) e per emisfero. È un contrasto **medio sulle finestre osservate**, non un salto al
confine fra i cicli: una dichiarazione sul salto richiederebbe un termine temporale esplicito e una misura distinta.

## 2. Campione

Campione S di BQ ristretto alla **finestra simmetrica** di fase 0,12892788–0,61999876 (minimi e convenzione di 11 anni
di P2): 2187 HARP, 1883 famiglie; celle 24N 503, 24S 508, 25N 590, 25S 586; 73 CR con record in ogni cella
(censimento `census.py`, soli metadati). Sensibilità: finestra T2/Q1 (2238 HARP).

## 3. Procedura principale (quella validata)

- Modello di lavoro BQ L1 (gaussiano) M0: pendenze per cella, componente temporale AR(1) bivariata u, famiglie, varianza
  dipendente dal flusso. ψ al massimo a posteriori (`bq_core.log_post`, L-BFGS-B, partenza fissata), k | ψ̂ gaussiana
  analitica con il prior di BQ rev. 4, k ~ N(0, 40²) (quello del codice collaudato; la lettura descrittiva L1 del
  4/12 usava invece un prior piatto, differenza dichiarata).
- **Intervallo: bootstrap-t parametrico** con **B = 399** repliche interne simulate da ψ̂ e k̂, ψ ristimato in ogni replica
  (partenza da ψ̂), statistica t* = (Δ* − Δ̂)/se*, se* dalla gaussiana analitica. Regola di calcolo (revisione Codex 4/12):
  t* ordinati, t*(5) e t*(395) (regola (B+1)·0,0125 = 5 valori per coda); intervallo [Δ̂ − t*(395)·se, Δ̂ − t*(5)·se].
- **Repliche valide e intervalli non validi** (revisione Codex 4/12): una replica è valida se il fit converge (L-BFGS-B
  riuscito, ψ̂ finito) e se* è finito e positivo; se no, fino a 2 nuovi tentativi da partenze fissate (ψ di riferimento,
  poi ψ̂ perturbato con seme fisso). Una replica ancora fallita è un **fallimento definitivo** ed è sostituita da una
  **nuova estrazione** (seme successivo della sequenza della replica esterna). Si raccolgono **399 statistiche valide**;
  al **nono** fallimento definitivo l'intervallo è non valido. È non valido anche se fallisce il fit sui dati. Un
  intervallo non valido conta come mancata copertura e non dà verdetto. Regole identiche in dati e simulazioni.
- Verdetto: intervallo bilaterale al 97,5 % come Q1 (1,25 % per verso): «supportato» (ciclo 25 meno ripido) se l'estremo
  superiore è < 0, «opposto» se l'estremo inferiore è > 0, altrimenti «non distinguibile da zero».
- Concordanza: fit bayesiano completo (L2, 4 catene) sugli stessi dati; MQ come sensibilità.

## 4. Validazione (prima del fit osservato, in quest'ordine, con arresto)

1. **Nullo critico = lo scenario 2 di Q1 per intero** (revisione Codex 4/12): generatore `hmi_followups.gen_q1(d, 2, rng)`
   → `p2f_validation.responses` (componente per rotazione AR(1) φ = 0,9, κ = 0, rumore individuale normale, γ₀ = 24°),
   applicato al disegno della finestra simmetrica, Δ = 0. Su **1000** repliche esterne: falsi verdetti ≤ 30 in totale e
   ≤ 17 per verso; almeno 965 intervalli validi che coprono il valore vero. Si riporta l'incertezza Monte Carlo.
   **Se fallisce, ci si ferma** e la procedura si rivede prima di qualunque altro scenario.
2. Poi: code t₄; dispersione dipendente dal flusso; effetti noti Δ = −2,4 e −4,8 (come Q1) per copertura e potenza.
3. Deriva lenta della pendenza senza salto: scenario di interpretazione; il **vero contrasto medio** sul disegno si calcola
   prima di valutare la copertura (una deriva continua può dare un contrasto medio non nullo con salto zero).
- **Costo misurato (4/12, sintetico, `joy_boot_cost.py`):** 0,33 s per fit, nessun fallimento in 400 fit, φ̂ 0,88–0,90.
  Con B = 399: 400 fit ≈ 132 s per replica esterna; 1000 repliche ≈ 37 ore-core (≈ 6 h con 6 processi su 16 core,
  scalatura da misurare nel collaudo). **Notte 5→6: solo il nullo critico** (1000 repliche), dopo collaudo e congelamento;
  gli scenari successivi (500 repliche ciascuno) solo se il nullo critico passa. Ripresa per replica esterna; la stima di
  tempo non prenota la notte.
- Semi: base 36_700_000 + 10 000 · indice dello scenario + replica esterna (da registrare in `docs/SEED_REGISTRY.md`).
- **Ripresa vincolata da un manifest** (scenario, numero e prima replica, finestra, B, regole, semi, SHA-256 del codice):
  una ripresa con manifest diverso è rifiutata; il verdetto conta esattamente gli ID previsti, senza duplicati né righe
  con altra configurazione (revisione Codex del codice, 4/12).

## 5. Confronti

Will et al. 2024 (cicli HMI, finestre relative dichiarate); Jiao et al. 2021 (forza del ciclo su più cicli) come
riferimento esterno; Q1 (pesi di flusso, finestra T2) e la lettura descrittiva L1 del 4/12, con le differenze di
definizione esplicitate.

## 6. Da fare prima del congelamento

Codice della procedura con selftest sintetico; lotto breve end-to-end con il parallelismo previsto; semi; revisione Codex;
via dell'utente; notte libera (la 4→5 è di SFT e scaricamento).
