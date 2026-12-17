# Equazione (8), passo B1 — studio di potenza e regole del fit sul catalogo magnetico Mount Wilson 1974–2012 (BOZZA)

Bozza di Claude del 17/12/2026, scritta prima di leggere qualunque efficienza del campione MWO in relazione a (T, Ṫ).
Programma: `docs/PROGRAMMA_EQ8_NOTA_20261215.md` § 16, concordato con Codex (REV. 2) e approvato da Gianluca il 17/12.
Audit preliminare: `results/EQ8_B0_AUDIT/README.md`. Codice: `scripts/eq8_b1_mwo.py` (da scrivere dopo l'ACCETTO su
questa bozza). Il runner congelato `scripts/eq8_hmi_r1.py` fornisce modelli e procedura e si importa senza modifiche.

## 0. Domanda, obiettivi, cecità

- **Domanda (nota, eq. 8).** A parità di ampiezza dell'attività T, l'efficienza della sorgente BL cala quando T cambia in
  fretta? Si confrontano due forme:
  - **forma 1 (M1):** ε ∝ 1/(1 + aT²);
  - **forma 2 (M2):** ε ∝ 1/(1 + a(T² + τ²Ṫ²)).
- **Obiettivi** (§ 16), con criteri quantitativi fissati qui, prima delle simulazioni:
  - **O1.** Rilevazione fuori blocco calibrata: M2 o M4 battono M1, M3 e M5, anche omettendo a turno ogni blocco.
  - **O2.** Calo dinamico δ: limite superiore calibrato, per inversione dei test ai margini 5, 10, 20 e 30%.
  - **O3.** τ con intervallo affidabile.
- **Cecità.**
  - Il catalogo MWO è stato costruito per T3. Il suo tilt è stato usato per confronti fra cicli (legge di Joy per ciclo,
    `JOY_BY_CYCLE.csv`) e per i confronti con DPD.
  - Non è mai stato messo in relazione con T e Ṫ dalle aree. La relazione efficienza–(T, Ṫ) è quindi **cieca** fino al
    congelamento, mentre la legge di Joy per ciclo è nota. Lo si dichiara.
  - L'audit B0 ha letto solo metadati e presenza della polarità.

## 1. Dati e risposta

- **Campione primario.** Catalogo MWO tabella `ALL` (5942 regioni), dal 1976-03 (inizio del ciclo 21) al 2012-12. Le 162
  regioni del ciclo 20 (1974–1976) sono escluse dal primario: coprono una sola fase.
- **Sensibilità:** tabella `ISOLATED` (5223 regioni).
- **Risposta per regione (R1), eq. (9)/(13) della nota:**
  - eᵢ = dᵢ cos λᵢ sin γᵢ Hᵢ, in Mm;
  - dᵢ = `separation_deg` × π R☉ / 180, con R☉ = 696 Mm;
  - λᵢ = `lat_flux_weighted_deg`;
  - γᵢ = `joy_gamma_deg`;
  - Hᵢ = `leading_polarity_sign` × `hale_expected_sign`;
  - peso Φᵢ = `flux_window_mx` / media.

  «H mancante» resta separato da H = +1: le righe senza H sono escluse dal primario e contate (nel catalogo sono zero).
- **Celle (C2):** CR × emisfero con almeno 3 regioni valide; εcella = Σ Φᵢ eᵢ / Σ Φᵢ, con pari peso per cella.
- **Riscontri:**
  - proxy in area (12)/(14), Σ Aᵢ cos λᵢ sin γᵢ Hᵢ / Σ Aᵢ, con l'area DPD;
  - tilt in luce bianca DPD (`WL_TILTS.csv`) sul campione isolato abbinato. È descrittivo e non entra nelle decisioni.
- **Modifica rispetto al § 16:** la risposta primaria è l'efficienza magnetica (9)/(13), non il proxy in area (12)/(14),
  che resta un riscontro. Il catalogo magnetico ha flusso e polarità per ogni regione.

## 2. Predittori e composizione

- **T e Ṫ dalle aree emisferiche giornaliere** (nessuna SSN), come in H6 aree:
  - T = √(A/100), con A in microemisferi;
  - Savitzky–Golay quadratico su 7 CR complete;
  - Ṫ al giorno;
  - valore all'istante della regione per interpolazione fra centri di CR (funzione `predictors` di H6).
- **τ** in giorni nel fit, riportato in anni (÷ 365,25).
- **Segno di ciclo:** s = +1 per i cicli pari e −1 per i dispari. Serve solo per le colonne firmate del test 1 della nota
  (eq. 18–19), come in R1.
- **Composizione:**
  - intercette ciclo × emisfero (cicli 21–24);
  - **intercette di epoca strumentale MWO** E2–E8. Sui soli predittori il rango è pieno (19 colonne) e la leva residua
    di Ṫ² resta 0,911 contro 0,916, cioè 13,3 contro 13,2 blocchi equivalenti;
  - pendenza di Joy per ciclo, su |λ| − 15;
  - log Φ.

  Non c'è un termine di età, perché il catalogo non la fornisce.
- **Sensibilità:** senza le intercette di epoca; tabella `ISOLATED`.

## 3. Modelli, statistiche, griglie

- **Modelli e statistiche** come nella tappa A di R1: M0, M1, M2 (τ profilato), M2b, M3 (ritardo ℓ = 0–6), M4 (salita
  e discesa separate, controllo di asimmetria), M5 (memoria κ = 1, 2, 3, 5, 8) e Mχ. Le statistiche sono rilevazione,
  forma (2), s₀, test 1 (eq. 19 contro 18), previsione 1, margini, profilo di τ.
- **Blocchi:** 12 CR con origine alla CR 1640 (inizio 1976). La guardia è di 3 CR.
- **Famiglie per l'esclusione in addestramento:** catene di ricomparsa ricostruite con la regola di B0: stessa emisfero,
  CR consecutive, |Δlat| ≤ 5°, |ΔL| ≤ 15°.
- **Griglia di stima di τ** più ampia degli scenari fisici simulati: 0, 25, 50, 75, 100, 150, 200, 300, 400, 600, 800,
  1000, 1200, 1600, 2000, 2400, 3000, 3650, 4400 e 5500 giorni, cioè fino a circa 15 anni.
- **Scale fisse:** T/√10 e tasso/0,01 per giorno, come la variante A di R1.
- **δ:** riduzione relativa fra il 1° e il 3° quartile di |Ṫ| a T mediano, con quartili e mediana dalla serie
  CR × emisfero del campione primario.

## 4. Generatore (correzione (i) del § 16)

- **Media sotto la verità K:**
  - D_K è il denominatore del runner (`truth_denominator`), valutato sui predittori osservati;
  - β_K si stima sui dati osservati con D_K fissato;
  - μ_K = C β_K / D_K.
- **Rumore:** residui di M1 sui dati osservati, calcolati dopo il congelamento e prima di qualunque statistica.
  - Si scompongono in componente di cella u_c (media pesata per Φ) e componente entro cella εᵢ.
  - **Primario: bootstrap selvaggio dipendente.** u*_c = u_c · W_h(t), con un processo gaussiano per emisfero con nucleo
    di Bartlett di banda 6 CR. ε*ᵢ = εᵢ · vᵢ, con Rademacher condivisi per famiglia.
  - **Varianti:** blocchi mobili di 6 CR (ricentrati); bande 3 e 12; errore di T (AR(1) sull'area, ampiezza dal rumore
    giornaliero delle aree); **selezione**.
- **Variante di selezione:**
  - P(misura | area, T, periodo) si stima con una regressione logistica su tutti i gruppi DPD 1976–2012;
  - in ogni replica si ricampiona l'insieme misurato con quelle probabilità, una sola volta, e poi si applica la soglia di
    C2;
  - frazioni misurate e celle superstiti si verificano su blocchi riservati.
- **Controllo di adeguatezza prefissato (correzione (ii)):**
  - nelle repliche di verifica della nulla M1, deviazione standard e AR(1) dei residui medi di cella devono contenere i
    valori osservati fra il 2,5° e il 97,5° percentile (`numpy.quantile`, lower e higher);
  - si verificano anche due statistiche **non** usate per tarare il generatore: la curtosi dei residui entro cella e
    l'autocorrelazione a 2 CR;
  - se un controllo fallisce, il livello è «non calibrato» e non emette verdetti, distinto da «potenza insufficiente».

## 5. Scenari (due serie distinte)

| Slot | Verità | Fasi |
|---|---|---|
| 0–4 | nulle M0, M1, M3 ℓ = 3, M5 κ = 3, M5 κ = 8 | calibrazione 199 + verifica 200 |
| 5–8 | serie δ: M2 con δ = 5, 10, 20, 30% (a₁ dà il 10% a T mediano) | calibrazione 199 + verifica 200 |
| 9–14 | serie τ: M2 con τ = 0,25, 0,5, 1, 2, 3, 5 anni (a₁ al 10%) | verifica 200 |
| 15 | M4 di sola crescita, δ = 20% (specificità della forma 2) | verifica 200 |
| 16 | Mχ di solo tasso, δ = 20% | verifica 200 |
| 17–19 | serie τ con a₁ al 5% e al 20%: τ = 1, 3 e 5 anni | verifica 200 |
| 20– | varianti del generatore (blocchi, bande 3 e 12, errore di T, selezione): M1 più M2 ai 4 margini | verifica 200 |

Soglie: massimo dei quantili 95% dei cinque nulli; soglie dei margini sotto δ = m; soglia di τ dalle verità dinamiche
calibrate. Sono le regole del runner.

## 6. Criteri degli obiettivi e accesso al fit (§ 16)

- **O1 superato** se:
  - nella verifica dei cinque nulli il limite superiore di Wilson dei falsi positivi è ≤ 10% in ciascuno;
  - a δ = 20% il limite inferiore di Wilson della potenza di rilevazione è ≥ 80% al centro.

  Altrimenti O1 è «insensibile».
- **O2 superato** se almeno un margine è dichiarabile. La regola della tappa A vale al centro e in ogni variante: limite
  superiore di Wilson della falsa esclusione ≤ 5% ed esclusione a δ = 0 ≥ 80%.
- **O3 superato per uno scenario** se:
  - il limite inferiore di Wilson al 95% della probabilità congiunta di rilevazione e τ identificato è ≥ 80%;
  - la copertura del τ vero è ≥ 90%.

  τ si riporta solo nell'intervallo di scenari che superano O3; il valore osservato deve dare un insieme chiuso lontano
  dai bordi della griglia con a > 0 e b = aτ² vincolati.
- **Specificità:** la forma (2) è dichiarabile solo se il limite superiore di Wilson di P(forma 2 | M4 di sola crescita)
  è ≤ 10%.
- **Accesso al fit:** un solo fit, se passa almeno uno fra O1 e O2. Si riportano solo gli esiti degli obiettivi superati.
  La stima di τ è subordinata separatamente a O3. Il riconteggio indipendente di Codex è obbligatorio.

## 7. Semi, costi, prodotti, ordine

- **Semi:** intervallo `37_800_000–37_849_999`, da verificare libero e registrare al congelamento. Seme =
  37_800_000 + 1000·slot + r (calibrazione) oppure + 200 + r (verifica); r = 0–199; varianti dallo slot 20.
- **Costo stimato:** circa 15 s per replica R1 + C2 su 5942 regioni (da misurare con `timing`). Con circa 7000 repliche
  e 14 processi servono circa 2–2,5 ore, nella notte 18→19.
- **Prodotti:** `results/EQ8_B1_MWO/` (repliche, META, riepiloghi R1 e C2, ricevuta).
- **Ordine:**
  1. revisione di Codex della bozza fino ad ACCETTO;
  2. codice con selftest e prova a secco (risposta sintetica, fuori da `results/`);
  3. revisione del codice;
  4. prova dei tempi, congelamento (via di Gianluca) e potenza di notte;
  5. riepilogo e lettura dei criteri O1–O3;
  6. se O1 o O2 passa, fit unico il 19 e riconteggio di Codex.
