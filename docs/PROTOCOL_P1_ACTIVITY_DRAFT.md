# Filone 1 — dipolo assiale iniziale P1 e attività emisferica HMI (BOZZA, non congelata)

Bozza di Claude, 4 dicembre 2026, che prende in carico il lavoro di Codex (rimasto senza crediti) sulla sua preparazione
(`reviews/P1_ACTIVITY_PREP_20261204/`: bozza, controllo del segno, pilota a blocchi, pilota con ristima, bootstrap,
calibrazione diretta, generatori tenuti fuori) e sulle revisioni di Claude (`REVISIONE_CLAUDE.md`, `_2`, `_3`). Decisione
del 3/12: bersaglio D* = s_c · D_bal per HARP. Nessun dipolo osservato letto. Si congela con ricevuta e via dell'utente
prima di leggere i dipoli.

**Non cieca, dichiarato:** sono noti i risultati BQ sul tilt (quenching non rilevato; R1/R2 sul flusso).

## 1. Domanda e grandezze

Quanto cambia il contributo medio di una regione al dipolo assiale iniziale passando da attività emisferica bassa ad alta?

- **Principale (pertinente al quenching):** r = 1000 · s_c · D_bal / D_scale (per mille), D_scale = 3 Φ̄ / (4πR²),
  s_c = −expected_leading_sign(ciclo, +16°) (+1 nel ciclo 24, −1 nel ciclo 25, in entrambi gli emisferi; verificato da
  Codex su 16 bipoli sintetici e coerente con il segno fisico: Hale–Joy del ciclo 24 → D > 0, del 25 → D < 0). È una
  separazione con segno delle medie di sin λ pesate per flusso (∝ tilt × separazione × cos λ), non un tilt in gradi.
- **Secondaria (bilancio della sorgente):** s_c · D_bal in gauss per regione, descrittiva (contiene la composizione: D_bal ∝ Φ̄).
- **Contrasto:** Δ = media sulle 4 celle ciclo × emisfero di (pendenza di attività × IQR dell'attività nella cella); si
  riportano anche i 4 contrasti di cella e gli intervalli di attività. Nel 24N la coda alta occupa 8 CR: contrasto di
  cella poco sostenuto (dichiarato).
- **Interpretazione:** il dipolo iniziale contiene solo la parte geometrica del «latitude quenching», che in Jiang 2020
  nasce da emersione e trasporto; la parte dovuta al trasporto agisce dopo (B1, P). Il numero di regioni per rotazione non entra (contributo medio per regione).

## 2. Campione e modello

Campione S di BQ (2485 record primari, cicli 24/25). Media: 4 intercette di cella + 4 pendenze di sin|λ| per cella + 4
pendenze di attività per cella (A_monthly centrata sul punto medio dell'IQR della cella). Rumore: covarianza di `bq_core`
(AR(1) bivariata per CR ed emisfero, famiglie, σ_i = σ0 exp(q log10(Φ/10²¹))), REML per ψ **da tre partenze fissate
(φ = 0; 0,5; 0,97), si tiene il REML minimo** (revisione 3: in un caso con pavimento di dispersione la sola partenza
φ = 0,5 si fermava in un massimo locale con componente temporale quasi nulla ed errore troppo stretto); Δ e SE GLS dato ψ̂;
φ̂ al bordo segnalato.

## 3. Intervallo e verdetti

Pivot studentizzato t = (Δ̂ − Δ)/SE con **valori critici separati per le due code**, calibrati su sintetici: per ogni
scenario di calibrazione la statistica d'ordine floor((n+1) · 0,0125) di ciascuna coda, poi l'inviluppo (minimo inferiore,
massimo superiore). Intervallo [Δ̂ − c_sup · SE, Δ̂ − c_inf · SE], 97,5 % bilaterale (come Q1, P2f, Joy). Verdetti:
«supportato» (quenching, estremo superiore < 0), «opposto» (inferiore > 0), «non distinguibile»; «non valido» se tutte le
partenze falliscono (conta come mancata copertura).

## 4. Calibrazione e verifica (prima del fit osservato; solo sintetici)

Generatori sul disegno reale (struttura dei generatori di Codex): X θ + 6 · x(t, emisfero) + 4 · famiglia + σ_i · rumore,
σ_i = 28 exp(−0,25 ln(Φ/mediana)) oppure con pavimento 14; effetto ripartito in modo uguale fra le celle.
- **Calibrazione** (1000 repliche ciascuno, semi 36_770_000 + 1000 · scenario + replica): AR(1) 0,5 normale; AR(1) 0,9
  normale; AR(1) 0,9 t₄. Tutte le repliche devono essere valide.
- **Verifica** con semi nuovi (36_785_000 + …), 1000 repliche per scenario, criteri come Joy: ≤ 30 falsi verdetti in
  totale e ≤ 17 per verso, ≥ 965 intervalli validi che coprono il valore vero. Scenari: i tre di calibrazione e **sei
  tenuti fuori** (AR(2) 0,5/0,3; salti di 20 CR indipendenti; salti di 13 CR condivisi; AR(2) con κ −0,8; pavimento di
  dispersione; AR(2) con rumore normale). La procedura è validata solo se passano tutti; altrimenti il risultato
  osservato è descrittivo.
- **Potenza** (500 repliche): Δ = −2, −4, +4 per mille su AR(1) 0,9 t₄; −4 sui salti di 20 CR.
- Costo misurato: ~1–2,4 s per partenza, ~5 s per fit; calibrazione e verifica ≈ 19 ore-core: da eseguire quando Joy
  libera i processi (con 7 processi ≈ 3 h).

## 5. Dopo la verifica

Ricevuta (SHA del protocollo, del codice `scripts/p1_activity.py`, del catalogo P1, di CRITICAL.json e
VERIFICATION.json, semi, via dell'utente), poi lettura dei dipoli P1 (`--observed`, bloccata dal gate; se la verifica
non è superata il gate rifiuta e il risultato potrà essere solo descrittivo con una nuova ricevuta che lo dichiari; risposte
non finite = arresto, nessuna esclusione silenziosa) e stima. Sensibilità
descrittive: d_axial_g al posto di D_bal; contrasto con l'intervallo di attività comune 0,926–1,880 (con il supporto per
cella); pendenza comune di attività; s_c · D_bal in gauss.

Codice: `scripts/p1_activity.py`, selftest sintetico 10/10 (disegno a rango pieno, allineamento di ciclo, aritmetica del
contrasto, multi-partenza mai peggiore della partenza singola, limiti critici, verdetti, un fit sintetico).
Da fare: calibrazione e verifica; revisione (Codex appena disponibile, altrimenti verifica
documentata di Claude); via dell'utente.
