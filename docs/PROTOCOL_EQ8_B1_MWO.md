# Equazione (8), passo B1 — studio di potenza e regole del fit sul catalogo magnetico Mount Wilson 1974–2012

**CONGELATO il 20/12/2026** con il via permanente di Gianluca (programma § 10), dopo l'ACCETTO di Codex sulla rev. 7
(`reviews/REVISIONE_MUTUA_EQ8_20261217/RISPOSTA_CODEX_B1_REV7.txt`). Copia della bozza; valgono le revisioni in testa
(REV. 7 → REV. 2), che prevalgono sul testo originale sotto.

Bozza di Claude del 17/12/2026, scritta prima di leggere qualunque efficienza del campione MWO in relazione a (T, Ṫ).
Programma: `docs/PROGRAMMA_EQ8_NOTA_20261215.md` § 16, concordato con Codex (REV. 2) e approvato da Gianluca il 17/12.
Audit preliminare: `results/EQ8_B0_AUDIT/README.md`. Codice: `scripts/eq8_b1_mwo.py` (da scrivere dopo l'ACCETTO su
questa bozza). Il runner congelato `scripts/eq8_hmi_r1.py` fornisce modelli e procedura e si importa senza modifiche.

## REV. 7 (20/12) — MODIFICO di Codex sulla rev. 6 (precedenza del runner su tutto l'esito)

- La precedenza del runner vale per **tutto ciò che il fit dichiara**: verdetti, adeguatezza, limite di O2, decisione O3
  finale (vincolo d'intervallo compreso), τ riportato e insieme di confidenza. `outcome()` calcola l'esito completo
  dalle statistiche del codice veloce e da quelle del runner; se la parte dichiarata differisce in qualunque voce, vale
  quella del runner.
- Equivalenza: aggiunti casi sintetici con O3 pubblicabile (sommario sintetico con scenari superati, involucro aperto,
  rumore × 0,25). In 2 casi su 3 τ è pubblicato: τ = 600 giorni e insieme [400; 1000] giorni, identici fra codice
  veloce e runner. Nei 3 casi O1, O2, O3 e forma 2 coincidono (log, blocco «outcome»).

## REV. 6 (17/12 sera) — MODIFICO di Codex sulla rev. 5 (tre punti)

1. **Curtosi entro cella anche in C2.**
   - In C2 si calcola sulle risposte regionali dei membri delle celle, togliendo la media di cella pesata per Φ, sia nelle
     repliche sia nel fit.
   - Il fit è calibrato solo se **tutti e quattro** i controlli sono presenti e dentro gli intervalli.
   - La precedenza del runner vale anche per l'esito di adeguatezza.
2. **O3, vincolo d'intervallo.**
   - τ si pubblica solo se il τ osservato cade fra il minimo e il massimo dei τ veri degli scenari che superano O3, oltre
     alle condizioni già fissate.
   - Si riporta l'insieme di confidenza di τ (tratti della griglia sotto soglia, in giorni).
3. **Equivalenza degli esiti positivi.** Si aggiungono casi sintetici a rumore ridotto (× 0,25, dichiarato e usato solo
   per questa prova), perché pubblicabilità di τ e forma 2 risultino positive e se ne verifichi la concordanza.

## REV. 5 (17/12 sera) — MODIFICO di Codex sul pacchetto (quattro punti)

1. **Adeguatezza indipendente dalla taratura.**
   - Ogni replica registra la curtosi dei residui entro cella di M1 e l'autocorrelazione a 2 CR delle medie di cella,
     oltre a dispersione e AR(1).
   - Gli intervalli 2,5–97,5% vengono dalla verifica centrale del nullo M1.
   - Se una delle quattro statistiche osservate cade fuori, il fit è «non calibrato» e non dà verdetti.
2. **O3 e percorso osservato.**
   - O3 comprende anche i sei scenari con quenching d'ampiezza al 5% e al 20% (slot 15–20).
   - Il comando `fit` applica `decide()` al fit osservato, sceglie il limite di O2 con la regola monotona
     (`o2_limit`) e pubblica τ solo se almeno uno scenario supera O3 e la decisione osservata è «pubblicabile».
   - Ogni statistica osservata si calcola sia con il codice veloce sia con quello del runner; se una decisione differisce,
     vale quella del runner.
   - Le epoche entrano solo come sensibilità descrittiva.
3. **Equivalenza delle decisioni.** Si aggiungono casi con effetti forti, perché O1, la pubblicabilità di τ e la forma 2
   (che usa M4) siano effettivamente in gioco: δ = 50%, τ = 5 e 2 anni con ampiezza al 20%, M4 di sola crescita al 30%.
   Esito nel log.
4. **Semi.**
   - Intervallo **37_900_000–37_999_999**, verificato libero il 17/12.
   - Seme = 37_900_000 + 400·indice dello slot + (0 per la calibrazione | 200 per la verifica) + r.
   - L'indice dello slot è lo slot stesso per gli slot < 100, altrimenti 60 + (slot − 100); il massimo è 148, quindi il
     seme più alto è 37_959_599.
   - Bootstrap della stabilità di O2: 37_999_000.
   - Sostituisce lo schema 37_800_000 + 1000·slot della rev. 2, che usciva dall'intervallo.

## REV. 4 (17/12 sera) — MODIFICO di Codex sulla rev. 3 (tre punti)

Dove contrasta con le revisioni precedenti, vale questa sezione.

1. **Rumore entro cella ricentrato.** Dopo i segni di Rademacher per famiglia, la componente regionale si ricentra per
   cella con i pesi di flusso. Così non rientra nella media di cella, che è già simulata dalla componente di cella: è la
   stessa correzione di C1. Il selftest verifica che, con componente di cella nulla, la media pesata di ogni cella sia
   zero entro 10⁻⁹.
2. **Griglia e verdetti.**
   - **Regola di bordo operativa:** O1 passa solo se, oltre ai criteri centrali, nei quattro nodi d'angolo il limite
     superiore di Wilson dei falsi positivi di M1 è ≤ 10%.
   - **Margini tarati all'1%:** soglia al quantile 99% (`method="higher"`) su 199 repliche per margine e per nodo. È
     coerente con la regola di al più 3 false esclusioni su 200: con il 5% nominale passerebbe solo nello 0,9% dei casi.
   - **Stabilità di O2:** si riporta l'intervallo bootstrap 5–95% delle soglie centrali (500 ricampionamenti, seme
     37_849_000).
3. **Codice veloce e segni.**
   - **Equivalenza delle decisioni** sul percorso B1, con le soglie applicate (`reviews/EQ8_B1_EQUIVALENZA_DECISIONI.py`
     e il suo log): nodo scelto, O1, margini, τ identificato e pubblicabile devono coincidere fra codice veloce e
     runner.
   - **Segno per ciclo nelle eq. (18)–(19):** +1 per i cicli pari (22, 24), −1 per i dispari (21, 23). La funzione del
     runner, che dà +1 solo al 24, è sostituita nel modulo importato.
- **Costo aggiornato:** calibrazione 9 nodi × 9 verità × 199 ≈ 16 100 repliche C2; verifica ≈ 8 600; R1 centrale ≈ 1 800
  (99 per soglia, 100 per verifica). Circa 6–7 ore su 14 processi.

## REV. 3 (17/12) — MODIFICO di Codex sulla rev. 2 (tre punti)

Dove contrasta con la rev. 2 o con il testo sotto, vale questa sezione.

1. **Composizione senza intercette d'epoca nel primario.**
   - Con guardia e famiglie separate, C2 scende a rango 18/19 nei blocchi CR 1892–1903 e 1904–1915.
   - Senza epoche il rango è pieno (13/13) in tutti i 37 blocchi C2 e i 41 R1.
   - Le epoche E2–E8 restano solo come sensibilità descrittiva sul fit osservato.
2. **Equivalenza delle decisioni.** Prima del congelamento si confrontano codice veloce e runner sul percorso B1 completo
   (famiglie separate, statistiche O1–O3), su repliche mirate vicine alle soglie. Le decisioni devono coincidere. Esito
   in `reviews/EQ8_B1_EQUIVALENZA_DECISIONI.log`. `scripts/eq8_fast.py` entra nella ricevuta di congelamento.
3. **Griglia del rumore, regole esatte.**
   - **Nodi:** k = 3·i + j, con ampiezza s_i ∈ {0,75; 1; 1,33} e banda L_j ∈ {3; 6; 12} CR. Il nodo centrale è k = 4.
   - **Centro di un nodo:** mediana di (ln sd_cell, AR(1)_cell) dei residui di M1, ristimati nelle repliche di
     calibrazione del nullo M1 di quel nodo.
   - **Distanza:** euclidea sulle due coordinate, ciascuna divisa per la deviazione standard delle repliche di
     calibrazione M1 del nodo centrale.
   - **Involucro:** per ciascuna coordinata, fra il quantile 2,5% del nodo più basso e il 97,5% del più alto
     (`numpy.quantile`, lower e higher).
   - **Verifiche indipendenti a bordi e angoli:** nei quattro nodi d'angolo (k = 0, 2, 6, 8) si verificano M1 e δ = 20%,
     con 200 repliche ciascuno; il nodo è scelto con la stessa regola dei dati.
   - **O2:** limite superiore di Wilson della falsa esclusione ≤ 5%, cioè al più 3 false esclusioni su 200.
   - **O3:** il denominatore della copertura è il numero di repliche in cui τ sarebbe pubblicato dopo tutti i criteri:
     rilevazione O1, τ identificato, precisione e nodo nell'involucro. Si riporta.
   - **Slot:**
     - 0–8 verifica centrale (nulli e δ);
     - 9–22 come nella rev. 2;
     - 23–32 varianti (blocchi, errore di T; banda e ampiezza sono ora nella griglia);
     - 50–57 angoli;
     - 100 + 10·k + j calibrazione al nodo k.
   - **R1:** soglie calibrate al solo nodo centrale (99 repliche per nullo e per margine), verifica 100 repliche negli
     slot 0–8.

## REV. 2 (17/12 pomeriggio) — MODIFICO R1 di Codex (sei punti) e scelte del § 17

Dove contrasta con il testo sotto, vale questa sezione.

1. **Livello che governa i verdetti: C2** (celle con almeno 3 regioni; 574 nel disegno B1).
   - R1 si riporta a confronto, con 100 repliche per slot di verifica e soli scenari centrali.
   - La leva su Ṫ² a pari T si ricalcola sulle 574 celle B1, sui soli predittori, prima del congelamento.
2. **Famiglie separate nella verifica fuori blocco** (regola collaudata su HMI, § 17):
   - in C2 si esclude dall'addestramento ogni cella che contiene una famiglia presente nel blocco di verifica;
   - in R1 si escludono le regioni di quelle famiglie.

   Rango e supporto delle intercette (ciclo × emisfero, epoche, Joy, log Φ) si verificano per ogni insieme di
   addestramento sui soli predittori, prima del congelamento; i blocchi a rango incompleto si riportano.
3. **O1 e altre statistiche**, tutte fuori blocco e calibrate come nel runner (massimo dei quantili 95% dei nulli):
   - **O1 primario:** guadagno di M2 su M1, minimo sulle omissioni di un blocco, richiesto anche contro M3 e M5:
     G_O1 = min sulle omissioni di min(gain(M2,M1), gain(M2,M3), gain(M2,M5));
   - la statistica ereditata del runner (M2 **o M4** contro M1, M3, M5) si riporta a parte, come test di dipendenza
     dinamica più generale;
   - si riporta anche il confronto M1–M0 (guadagno della forma 1 sull'efficienza costante);
   - potenza riportata a δ = 5, 10, 20 e 30%; il criterio di O1 resta a δ = 20%.

   Il codice calcola queste statistiche dalle SSE fuori blocco per blocco (funzione propria con famiglie separate, sopra
   i modelli del runner).
4. **Rumore: griglia e ristima per replica.**
   - Il generatore ha un parametro di ampiezza della componente di cella, s ∈ {0,75; 1; 1,33}, e uno di banda della sua
     dipendenza, L ∈ {3; 6; 12} CR: 9 nodi, quello centrale (1; 6) è il generatore primario.
   - Per ogni nodo si calibrano le soglie: nulli 5 × 199 repliche; margini 4 × 99 repliche.
   - Sui dati e in ogni replica di verifica si ristima il rumore: deviazione standard e AR(1) dei residui medi di cella
     di M1, con il fit M1 rifatto sulla replica. Si sceglie il nodo più vicino nello spazio (log sd, AR(1)) standardizzato
     con la dispersione delle repliche centrali, e se ne usano le soglie: è la stessa regola sui dati e nelle repliche.
   - Se il rumore osservato cade fuori dall'involucro dei nodi (oltre i quantili 2,5–97,5% dei nodi estremi), decadono
     O2 e O3. O1 resta ammissibile solo se la verifica ai nodi di bordo lo conferma.
5. **Selezione:** la variante con il ricampionamento dei gruppi DPD è **tolta**. Per i gruppi DPD non misurati non si
   possono generare flusso, geometria e risposta senza ipotesi aggiuntive, e ricampionare i soli gruppi misurati
   selezionerebbe due volte. La selezione per area, attività e periodo (B0) resta un **limite dichiarato**; si riportano
   descrittivamente le stime per quartile di T e per periodo (prima e dopo il 1988).
6. **O2 e O3, livello e regole.** Governa C2.
   - **O2:** il limite superiore è il più piccolo margine dichiarabile m* tale che la soppressione è esclusa a m* e a
     ogni margine dichiarabile più grande. Esiti discordanti, per esempio esclusa a 20% e non a 30%, si riportano senza
     limite.
   - **O3:** oltre alla regola congiunta (Wilson inferiore ≥ 80%) si chiede **precisione**: l'intervallo di τ, cioè
     l'unione dei tratti sotto soglia, deve avere rapporto estremo superiore / inferiore ≤ 3. La copertura (≥ 90%) si
     verifica fra le sole repliche in cui τ sarebbe riportato.
7. **Scenari e semi rinumerati.**

   | Slot | Contenuto |
   |---|---|
   | 0–4 | nulli |
   | 5–8 | δ = 5, 10, 20, 30% |
   | 9–14 | τ = 0,25, 0,5, 1, 2, 3, 5 anni, quenching d'ampiezza 10% |
   | 15–20 | τ = 1, 3, 5 anni con quenching 5% e 20% (sei slot) |
   | 21 | M4 di sola crescita |
   | 22 | Mχ |
   | 23–42 | varianti: blocchi, banda 3, banda 12, errore di T; ciascuna M1 + 4 margini |
   | 100 + 10·k + j | calibrazione al nodo k = 0–8; j = 0–4 nulli, 5–8 margini |

   - Semi: 37_800_000 + 1000·slot + r, con r = 0–198 per la calibrazione e 200 + r (r = 0–199) per la verifica.
   - Il selftest verifica la generazione a τ fisso con quenching al 5, 10 e 20%.
8. **Costo e codice veloce.**
   - `scripts/eq8_fast.py` sostituisce, nel modulo importato e senza toccare il runner, sse_for, fit_denominator e
     fit_models con versioni equivalenti: equazioni normali, griglie e affinamenti in blocco, stesso ottimizzatore per
     M4 e M2b.
   - Sul campione MWO: fit 5× più rapido in R1 e 1,8× in C2. Le SSE coincidono col runner entro 10⁻¹¹ e τ, ritardo e
     memoria scelti sono gli stessi. L'equivalenza sulla procedura completa è nel log `reviews/EQ8_FAST_EQUIVALENCE_20261217.log`.
   - Costo stimato (C2 circa 18 s, R1 circa 37 s per replica, 14 processi):
     - calibrazione dei 9 nodi: circa 4,5 ore;
     - verifica C2: circa 3,4 ore;
     - R1 ridotto: circa 1 ora;
     - totale circa 9 ore: notte 18→19 o 19→20.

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
