# Equazione (8), C lungo — resa polare su scala secolare, 1907–2016 (BOZZA rev. 1)

Bozza di Claude, 21/12/2026. Programma § 22 (Gianluca, 21/12: «sì, ferma il timer e parti con C lungo»). Da rivedere con
Codex fino ad ACCETTO, poi congelamento (via permanente), corsa unica, riconteggio di Codex, riga D.

**Quando arriva la risposta:** il calcolo richiede pochi minuti, quindi l'esito arriva entro uno o due giorni dall'ACCETTO.

## 0. Domanda e stato

- **Punto della nota:** test 5 (§ 7.5, prima forma dell'eq. 23; previsione 5 del § 11). La resa polare per unità di
  sorgente cala quando l'attività cambia in fretta, a parità di ampiezza?
- **Perché su un secolo.** Su HMI (C) e su MDI (C esteso) ci sono uno o due cicli; il test 5 ricalibrato resta indeciso
  (HMI, potenza 69% al −20%) o non decidibile per potenza (MDI, 26%). Qui i cicli sono 14–24, cioè 11 cicli per
  emisfero, con fasi di salita molto diverse.
- **Cecità.** Parziale, da dichiarare:
  - la resa YP in funzione di |Ṫ| non è mai stata calcolata su queste serie;
  - T dalle aree è già stato usato in H6, come predittore dell'efficienza regionale;
  - la serie poloidale emisferica è già stata usata nel repository MWO (SINDy, H1);
  - prima del congelamento si leggono solo grandezze di disegno: celle, T, |Ṫ|, ΣA, segni di ciclo, mai la resa osservata.
- **Nessuna SSN.** La serie toroidale H1 del repository MWO non si usa, perché la conversione aree → SSN è stimata contro
  SSN. T e Ṫ vengono direttamente dalle aree emisferiche. Neppure `SIGNED_CR_FINAL` si usa: i segni di ciclo seguono
  dalla parità del ciclo.

## 1. Dati (sola lettura, impronte registrate al congelamento)

- **Risposta polare:** `MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/results/calibration/HEMISPHERIC_SERIES_BY_CR.csv`,
  colonne `a_N_1e22Mx`, `a_S_1e22Mx` con incertezze e fonti. Flusso della calotta polare a 60° per emisfero, convenzione
  nord (a_S = −Φ_S), scala HMI.
  - 1907–1966: facole polari MWO, valori annuali interpolati sulla griglia CR (`faculae_annual`);
  - 1967–2026: composito MWO, MDI e HMI, con `WSO_fill_local` (1979–80) e 10 CR `interpolated`.
- **Sorgente e toroidale:** `…/data/external/SUNSPOT_AREA_HEMI/daily_area.txt` (NASA MSFC; Greenwich 1874–1976,
  USAF/NOAA 1977–2016; fino al 31/10/2016), la stessa di H6 aree con la stessa impronta.

## 2. Griglia annuale e grandezze

La risoluzione delle facole è annuale, perciò la griglia è l'anno civile y. A ogni CR si assegna l'anno del suo punto
medio.

- **Aree per CR:** come H6 aree (`area_by_cr`, CR valida con almeno l'80% dei giorni), a partire dalla CR 275 (1874).
- **T e Ṫ per CR:** come H6 aree, con T_raw = √(Ā/100 μHem), filtro SG quadratico su 7 CR con valore e derivata per
  giorno, T negativo posto a 0.
- **Per anno ed emisfero (cella (h, y)):**
  - Ā_h(y): media delle aree delle CR valide dell'anno; la cella vale con almeno 10 CR valide su 13;
  - T_h(y) e |Ṫ|_h(y): medie delle CR dell'anno pesate con l'area, perché la resa integra l'efficienza sulle regioni
    emerse;
  - P_h(y): media di a_h sulle CR dell'anno.
- **Resa (prima forma dell'eq. 23, forma in area):**
  YP_h(y; Δ) = s_c [P_h(y+Δ) − P_h(y)] / Ā_h(y).
  - Il denominatore è l'area, non ΣΦ, perché prima del 1996 non esiste un flusso per regione. È la forma in area
    (eq. 14 della nota), da dichiarare.
  - Ritardo primario Δ = 1 anno; controllo Δ = 2 anni.
- **Segno di ciclo:** s_c = +1 per i cicli pari, −1 per i dispari (come C: s₂₃ = −1, s₂₄ = +1). Controllo di disegno: nei
  minimi, il segno di a_h deve concordare con quello costruito dal ciclo appena finito.
- **Assegnazione ai cicli, senza SSN:**
  - minimi emisferici dalle aree, come minimo di Ā_h liscia (media mobile su 13 CR) entro una finestra di ± 2 anni dai
    minimi standard;
  - l'anno che contiene il minimo dell'emisfero si esclude, perché vi si mescolano due cicli.
- **Celle valide:**
  - y da 1907 a 2016, con P_h(y+Δ) disponibile;
  - Ā_h(y) ≥ 20% della mediana emisferica di Ā_h sugli anni validi, per evitare rese instabili vicino ai minimi;
  - l'anno 2016 vale solo se rispetta la regola delle 10 CR.

## 3. Modelli e statistiche (come C)

- **M0:** YP = α_{c,h} + β₁T + β₂T², con un'intercetta per ciclo ed emisfero (22).
- **M5:** M0 + γ |Ṫ|, con |Ṫ| standardizzato (deviazione standard sulle celle valide) e γ espresso come frazione della
  resa media pesata.
- **Stima:** minimi quadrati pesati con w = Ā / media(Ā); accanto, descrittivo, il fit a pesi uguali.
- **Statistiche:** γ₁ (Δ = 1, primaria) e γ₂ (Δ = 2, controllo).

L'intercetta per ciclo assorbe la calibrazione di ciascuna era e le differenze di trasporto fra cicli. Il confronto è
quindi dentro ogni ciclo, fra le fasi a |Ṫ| diverso a T simile.

## 4. Generatore nullo, calibrazione, decisione (correzione (ii) del § 16 fin dall'inizio)

- **Generatore:** YP_syn = predizione di M0 + residuo di M0 della stessa cella × m_y, con m_y = Σ_{a=0}^{L−1} z_{y−a}/√L e
  L = 3 anni (sensibilità 2 e 5). Lo stesso m_y vale per N, S e per entrambi i ritardi, come in C.
- **Regola direzionale con soglie simulate** (come il test 5 ricalibrato):
  - «resa minore associata a |Ṫ|» se γ₁ < c₁⁻ e γ₂ < c₂⁻;
  - «resa maggiore associata a |Ṫ|» se γ₁ > c₁⁺;
  - altrimenti «indeciso».
- **Soglie:** da 1000 repliche nulle di calibrazione.
  - c₁⁺ è il quantile 97,5% (`method="higher"`).
  - La coppia (c₁⁻, c₂⁻) è il primo indice comune delle serie ordinate che dà esattamente 25 verdetti congiunti su 1000;
    se 25 è irraggiungibile, la calibrazione fallisce.
- **Verifica:** 1000 repliche nulle distinte. Calibrato se i verdetti direzionali sono ≤ 62 su 1000.
- **Potenza:** γ* = −20% con 1000 repliche (adeguata se il limite inferiore di Wilson è ≥ 80%); −10, −30 e −50% con 400
  repliche, descrittive. La stessa pendenza è iniettata a entrambi i ritardi, solo se la resa media pesata a Δ = 1 ha
  intervallo interamente positivo.
- **Lettura:**
  - «resa minore/maggiore associata a |Ṫ|» solo se calibrato;
  - «indeciso» con potenza adeguata: nessuna associazione al livello rilevabile (riportato con la potenza);
  - «indeciso» con potenza non adeguata: «non decidibile per potenza»;
  - non calibrato: «non decidibile per mancata calibrazione».

## 5. Analisi secondarie (dichiarate, non decisive)

1. **Ere separate:** facole 1907–1966 e magnetografi 1967–2016, stessa regola con soglie proprie.
2. **Fra cicli:** intercette per emisfero ed era (facole, MWO, MDI, HMI) invece che per ciclo. Usa anche la variazione
   fra cicli (l'effetto Waldmeier: i cicli forti salgono più in fretta), ma è esposta agli errori di scala delle ere.
3. **Forme dell'eq. (8):** YP = α_{c,h} / (1 + a(T² + τ²Ṫ²)) contro τ = 0, con profilo su τ ∈ {0,25, 0,5, 1, 2, 3, 5}
   anni. Soglia per ΔSSE dalle repliche nulle generate da M1 (τ = 0). τ si pubblica solo se l'insieme del profilo sta
   dentro la griglia. Sotto l'anno la risoluzione annuale non distingue τ: va dichiarato.
4. Pesi uguali; L = 2 e 5; soglia delle celle al 10% e al 30%.

## 6. Semi, codice, ordine

- **Semi:** 39_000_000–39_099_999 (grep senza usi il 21/12; da registrare al congelamento).

  | Uso | Seme |
  |---|---|
  | calibrazione | 39_000_000 + r, r = 0–999 |
  | verifica | 39_001_000 + r |
  | potenza −20% | 39_002_000 + r, r = 0–999 |
  | potenza −10, −30, −50% | 39_003_000–39_004_199, blocchi da 400 |
  | secondarie | 39_010_000 + 1000·j + r |

- **Codice:** `scripts/eq8_c_long.py`. Importa senza modificarle le funzioni di `eq8_h6_areas.py` (aree, SG) e di
  `eq8_c_test5.py` / `eq8_test5_recal.py` (WLS, γ, soglie simulate, Wilson). Ha selftest e prova a secco su risposta
  sintetica, senza mai leggere la resa osservata.
- **Ordine:** revisione con Codex fino ad ACCETTO → congelamento → corsa unica → riconteggio indipendente di Codex →
  riga D → poi D (fit di dinamo).

## 7. Domande per Codex

1. La griglia annuale e la forma in area del denominatore sono accettabili come prima forma dell'eq. (23)?
2. Intercetta per ciclo nel primario (confronto dentro i cicli) o fra cicli? Io propongo dentro i cicli, fra cicli come
   secondaria.
3. Il periodo primario 1907–2016 (limite delle aree) va bene, oppure va aggiunto il ciclo 25 con un raccordo aree → T
   magnetico E-a2 (1996–2016)? Io propongo di no nel primario.
4. Le facole sono interpolate da valori annuali, con finestre di conteggio diverse fra nord e sud (y + 0,67 e y + 0,17):
   basta l'era separata come controllo?
