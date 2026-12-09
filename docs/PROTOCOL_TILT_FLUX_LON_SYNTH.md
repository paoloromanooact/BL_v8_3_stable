# Calo del contrasto tilt entro/tra regioni a ±50°: descrittivo per fasce (3a-b) e prova flusso × longitudine (3a-a)

Stato: **definitivo** (9 dicembre 2026), dalla bozza del 6/12 scritta da Claude secondo la decisione congiunta con Codex
(`reviews/NOTE_CODEX/3A_RISPOSTA_CODEX_2.txt`: prima (b), poi (a); `reviews/REVISIONE_MUTUA_20261206/RISPOSTA_CODEX.txt`,
punto 1; piano `PIANO_DECISO_6_DIC.txt`, punto 3), con i bloccanti di Codex del 6/12 recepiti e il codice dei §6–§7
(autorevisione di Claude, Codex senza token). Corsa dal 9 dicembre come concordato; congelato con il via dell'utente. Pilastro: quenching / tilt. Genitore: `docs/PROTOCOL_TILT_DISK_ARTEFACT_SYNTH.md` (3a, congelato).

## 0. Non cieco (dichiarato)

Sono noti:
- il risultato giornaliero calibrato: C_w − C_b = +3,81 [+1,30; +6,33] a ±40°;
- la sensibilità a ±50° sulle stesse 2217 regioni (+1,65) e lo spostamento appaiato −2,17 [−4,01; −0,32];
- i profili descrittivi del 3a (§0);
- tutti gli esiti del 3a: nessuno scenario riproduce R1 (massimo 5/500) né R2 (massimo 2/500); P(R1 e R2) al massimo
  1/500; nessuno scenario ancorato riproduce R1 né R2.

Le ampiezze della prova (a) si fissano qui, da ancore calcolate sulle **famiglie riservate**, prima di simulare. Non sono
tarate sull'effetto osservato.

## 1. Domande

1. **(b) Dove sta il calo?** È descrittivo e senza verdetto: come cambiano il contrasto e la sua composizione
   aggiungendo le epoche a 40–50° alle stesse regioni di ±40°, e per fasce di |LON|. Lo spostamento appaiato e il suo
  intervallo già archiviati (`reviews/BL_HANDOFF_CODEX_20261205/sensibilita_pilota/`) restano il riferimento.
2. **(a) Che cosa lo può produrre?** Una distorsione del tilt che dipende **insieme** dal flusso e dalla longitudine,
   di ampiezza plausibile, produce:
   - sotto un contrasto vero nullo, il contrasto a ±40° (R1: ≥ +3,81) e il suo calo a ±50° (R2: ≤ −2,17), anche
     insieme?
   - sotto un contrasto vero **costante** di +3,81 a tutte le longitudini, il calo osservato (R2), per attenuazione
     verso il bordo?

Unità: gradi a 16° per decade di flusso, come nel 3a.

## 2. Parte (b): descrittivo per fasce (dati reali; si legge il tilt)

- **Campioni:** come nel 3a (§2): famiglie non riservate; C = campione principale ±40° (2217 regioni); W = ±50° ristretto
  alle HARP di C. Stimatore del giornaliero (`estimate`), senza modifiche.
- **Confronto principale:** C_w − C_b su C e su W, con lo spostamento appaiato. È già noto (−2,17) e si riporta come
  riferimento, senza ricalcolarlo come nuovo esito. Bootstrap appaiato a cluster (gli stessi ricampionamenti per C e W),
  B = 999, seme da registrare.
- **Diagnostica per fasce** di |LON|, senza sovrapposizioni: [0°, 20°), [20°, 40°), [40°, 50°]. Per ciascuna fascia si riportano:
  - numero di regioni e di epoche;
  - variazione di log10 P1 entro regione (deviazione standard entro HARP; leva Σ s²(ℓ − ℓ̄_h)²);
  - quante regioni contribuiscono a più fasce;
  - C_w stimato con le sole epoche della fascia, sulle regioni con almeno 2 epoche nella fascia.
  
  C_b non si stima per fascia: le medie per HARP mescolerebbero fasce diverse. Una regressione a rango insufficiente si
  segnala come tale (NaN), senza sostituirla.
- **Contributi alla differenza fra C e W:** per le regioni che hanno epoche a 40–50°, C_w con e senza quelle epoche.
- **Lettura:** solo descrittiva. Le regressioni per fascia cambiano composizione e leva, quindi **da sole non isolano la
  causa** (Codex). Nessuna soglia e nessun verdetto.

## 3. Parte (a): prova sintetica flusso × longitudine

### 3.1 Disegno

Si riusano integralmente il disegno, lo stimatore, il generatore, le ancore e il rumore del 3a: modulo archiviato del
giornaliero, epoche e RESULT.json congelati, σ_w 17,27°, ρ 0,37, σ_h 17,10°. La risposta si genera su W e si stima su C
e su W, come nel 3a. Lo script nuovo importa senza modificarlo `scripts/tilt_disk_artefact_synth.py` (congelato) e
aggiunge le sole distorsioni di questa sezione.

### 3.2 Distorsioni flusso × longitudine (forme fissate qui)

g(L) = (|LON|/50)², con ℓ = log10 P1 dell'epoca:
- **FLw (entro regione):** tilt misurato = vero + a · g(L) · (ℓ − ℓ̄_h), con ℓ̄_h la media di ℓ della HARP su W.
  Aggiunge una pendenza flusso–tilt entro regione che cresce verso il bordo. Agisce soprattutto su C_w.
- **FLa (assoluta):** tilt misurato = vero + a · g(L) · (ℓ − ℓ_ref), con ℓ_ref la mediana di ℓ su W. Agisce su C_w e su
  C_b.

### 3.3 Ampiezze (ancore dalle famiglie riservate, fissate prima di simulare)

- **Riferimenti** fissati sul campione riservato a ±50° (famiglie riservate) prima di calcolare le ampiezze: ℓ̄_h (media
  di ℓ per HARP) per FLw e ℓ_ref (mediana di ℓ) per FLa. Nelle simulazioni ℓ̄_h si ricalcola per HARP su W con la stessa
  regola; ℓ_ref resta quello del campione riservato.
- **a₁ (scala di sensibilità):** la distorsione con a = 1 si residualizza **come σ_T nel 3a**: effetti fissi HARP, LON e
  LON² tolti sulle epoche riservate a ±50°. a₁ è l'ampiezza per cui la deviazione standard della distorsione
  residualizzata, sulle sole epoche riservate a 40–50°, è uguale a σ_T(45°) = 9,54°. Si calcola separatamente per FLw e
  FLa (gradi per dex).
  - È una **scala di sensibilità**, non una stima. Leggerla come "tutto l'eccesso di dispersione verso il bordo è questo
    artefatto" richiederebbe anche un'ipotesi sulla covarianza fra distorsione e rumore, che qui non si fa
    (revisione Codex del 6/12).
- **a₀,₅ = a₁/2.**
- Segni + e −.

### 3.4 Scenari (14)

- **Contrasto vero nullo** (β_entro = β_tra = 6,0, come N0 del 3a):
  - `N0` (nessuna distorsione);
  - `FLw_p1`, `FLw_m1`, `FLw_p05`, `FLw_m05`;
  - `FLa_p1`, `FLa_m1`, `FLa_p05`, `FLa_m05`.
- **Contrasto vero costante** (β_tra = 6,0 e β_entro = 6,0 + 3,81/sin 16° = 19,82; C_w − C_b vero = +3,81 a ±40° e a
  ±50°):
  - `T38` (nessuna distorsione);
  - `T38_FLw_p1`, `T38_FLw_m1`, `T38_FLa_p1`, `T38_FLa_m1`.
- Si riporta la parte strutturale di ogni scenario: stesse distorsioni deterministiche, senza rumore.
- **T38 senza rumore, verificato in tutte e due le finestre:** a ±40° lo stimatore ricalcola s e le medie per HARP,
  quindi il contrasto strutturale può scostarsi da +3,81. Si riportano C_w − C_b strutturale a ±40° e a ±50° e il suo
  spostamento strutturale Δ_T38; i confronti degli scenari T38 si fanno rispetto a questi valori, non a +3,81.

### 3.5 Repliche e semi

500 repliche per scenario, numeri casuali comuni a tutti gli scenari: la replica r usa default_rng(36_810_000 + r).
Ordine delle estrazioni come nel 3a. Zona 36_810_000–36_810_999 da registrare nell'addendum al congelamento. Il costo
atteso è di pochi minuti: il 3a ha richiesto 146 s per 19 × 500 repliche con 4 processi.

### 3.6 Uscite

Per scenario, come nel 3a:
- media, deviazione standard e quantili di C_w, C_b, C_w − C_b a ±40° e a ±50° e dello spostamento Δ;
- P(C40 ≥ 3,81), P(Δ ≤ −2,17), P(entrambi), con conteggi ed errore Monte Carlo;
- differenza appaiata da `N0`, oppure da `T38` per gli scenari T38;
- validità: anche una sola replica non finita rende lo scenario non valido.

### 3.7 Lettura (fissata qui)

- **Scenari a contrasto nullo:**
  - lo scenario "riproduce R1" se P(C40 ≥ 3,81) ≥ 0,05, e "riproduce R2" se P(Δ ≤ −2,17) ≥ 0,05;
  - "spiega insieme R1 e R2" se P(R1 e R2) ≥ 0,05;
  - lettura se nessuno scenario ancorato (p1 e p05) spiega insieme: "una distorsione flusso × longitudine di queste
    forme e ampiezze non produce insieme il contrasto e il suo calo";
  - altrimenti: "con questo disegno il contrasto e il calo non sono separabili da una distorsione di questa forma".
- **Scenari T38:** si riportano lo spostamento medio Δ, P(Δ ≤ −2,17) e lo spostamento appaiato rispetto a `T38`
  (stesse repliche), con media e quantili 2,5/97,5 %. Si parla di **attenuazione** solo se lo spostamento appaiato
  rispetto a `T38` è negativo con il quantile 97,5 % sotto zero **e** P(Δ ≤ −2,17) ≥ 0,05.
  - Se `T38` da solo dà P(Δ ≤ −2,17) ≥ 0,05: il calo è compatibile con il rumore anche con un contrasto vero costante.
  - Se lo dà solo con una distorsione: "il calo è compatibile con un contrasto vero costante attenuato verso il bordo da
    una distorsione di questa forma e ampiezza".
  - Nessuno dei due casi attribuisce la causa.
- Accanto a ogni probabilità, compresa P(R1 e R2), si riportano i conteggi e l'errore Monte Carlo; l'esito di `N0` sta
  nella stessa tabella. Vicino alla soglia si riportano i conteggi con l'errore Monte Carlo. Il risultato giornaliero calibrato non cambia.

## 4. Controlli tecnici (selftest, prima del congelamento)

- Senza distorsioni, il riuso del 3a riproduce gli stessi numeri (`N0` uguale alla replica r del 3a con lo stesso
  seme base, entro 10⁻¹²).
- FLw con ℓ costante entro la HARP non cambia nulla (|Δ| < 10⁻¹²).
- FLa con g ≡ 1 e ℓ = ℓ_ref non cambia nulla.
- `T38` senza rumore dà C_w − C_b strutturale ≈ +3,81 a ±50° (verità su W).
- a₁ calcolato dalle sole famiglie riservate: la deviazione standard della distorsione a 40–50° è uguale a 9,54° entro
  10⁻⁹.
- Stessa replica → stessi numeri; tempi per replica.

## 5. Ordine e risorse

Prima (b) (secondi, un processo; si legge il tilt reale, quindi va dopo la revisione di questo testo), poi (a) (pochi
minuti). Tutti e due girano a macchina libera, mai insieme a Joy D1, al riconteggio A3 o alla calibrazione 3e.

## 6. Codice (7 dicembre 2026, Claude da solo; Codex senza token)

`scripts/tilt_flux_lon_synth.py`, selftest 12/12 (`reviews/TILT_FLUX_LON_SELFTEST_20261207.log`); importa senza modificarlo
`scripts/tilt_disk_artefact_synth.py` (3a congelato) e mantiene l'ordine delle estrazioni del 3a, quindi `N0` coincide con
la replica del 3a allo stesso seme (verificato entro 10⁻¹² sulle repliche 0 e 3). Valori calcolati dal selftest (famiglie
riservate, prima di ogni simulazione degli scenari; **ora noti, quindi dichiarati**): σ_T(45°) = 9,5417°; ℓ_ref = 21,9592;
a₁(FLw) = 60,18 gradi per dex; a₁(FLa) = 37,61 gradi per dex. T38 senza rumore: C_w − C_b strutturale +3,810 a ±50° e
+3,846 a ±40°, Δ_T38 = −0,036; N0 senza rumore: 0 a ±50°, +0,040 a ±40°. Costo: 0,19 s per scenario e replica, circa 5,5
minuti con 4 processi. Corsa dal 9 dicembre (accordo con Codex del 6/12), dopo il congelamento con il via dell'utente,
a macchina libera e di giorno (corsa breve).

## 7. Codice della parte (b) (7 dicembre 2026, Claude da solo)

`scripts/tilt_contrast_lon_bands.py`, selftest 9/9 su tilt **sintetici** (`reviews/TILT_CONTRAST_BANDS_SELFTEST_20261207.log`;
il tilt osservato non è stato letto). Campioni e stimatore del 3a e del giornaliero, invariati. Fasce senza sovrapposizioni
[0°, 20°), [20°, 40°), [40°, 50°] (50° incluso): 6.417, 6.262 e 2.985 epoche di W; 2.202 delle 2.217 regioni stanno in più di
una fascia (1.922 in tutte e tre), quindi le stime per fascia condividono quasi tutte le regioni ma con leve diverse
(Σ s²(ℓ − ℓ̄_h)² = 4,0, 11,2 e 5,9). Il confronto principale e il suo intervallo appaiato sono quelli archiviati
(−2,17 [−4,01; −0,32]), riportati come riferimento. Esempio sintetico (contrasto vero +3,81, C_w vero 5,46): le stime per
fascia vanno da 4,27 a 6,79 per il solo rumore, cioè la diagnostica per fasce da sola non isola una causa. Si esegue dopo il
congelamento del testo, insieme alla parte (a).
