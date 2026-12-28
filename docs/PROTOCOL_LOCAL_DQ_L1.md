<!-- CONGELATO il 28/12/2026 (programma L, passo L-2): copia della bozza docs/PROTOCOL_LOCAL_DQ_L1_DRAFT.md rev. 2 (SHA-256
     01de84923be27484834c259c6850f2d4657b9c76e2113f28f62e167d236ef291), ACCETTO di Codex (giro 2 di L1, confermato al giro FREEZE_R1).
     Ricevuta: docs/PROTOCOL_LOCAL_DQ_L1L2_FREEZE.json. Via permanente di Gianluca dopo l'ACCETTO di Codex (15/12/2026).
     Stato dichiarato: post hoc rispetto agli esiti già visti sul tilt dentro la regione (3a–3g, test Bmax statico del 7/12) e
     non cieco rispetto ai prodotti predittivi di L0; nessuna risposta giornaliera del campione L letta. -->
# Protocollo L1 — definizioni e modello del quenching dinamico locale (bozza rev. 2, 28/12/2026)

Stato: **bozza, non congelata**. Rev. 1 di Claude; rev. 2 con le modifiche di Codex al giro 1 (`reviews/QUENCHING_LOCALE_20261228/codex/
RISPOSTA_L1_R1.txt`: ACCETTO con modifiche ai §§ 1–4, 6, 7), trascritte qui. Programma L, dopo l'esito di L0 (`ESITO_L0.md`).
Ordine: L1 (Claude) → L2 (`docs/PROTOCOL_LOCAL_DQ_L2_DRAFT.md`, prima bozza di Codex) → congelamento congiunto L1+L2 dopo
revisione reciproca → superamento dei criteri sintetici → apertura della risposta (L4). Nessuna efficienza, tilt o separazione è
stata letta finora nel programma L; lo studio non è cieco rispetto ai risultati già visti sul tilt dentro la regione (3a–3g, test
Bmax statico del 7/12).
Domanda: nella stessa HARP, a parità di campo locale T, una variazione più rapida del campo si associa a un contributo BL
istantaneo per unità di flusso più debole? Verifica locale delle eq. (1)–(2), delle due forme dell'eq. (8) e della previsione 3
del § 11 della nota. L1–L4 usano HMI giornaliero; le mappe a 3 ore in scaricamento (decisione di Gianluca del 28/12) restano
separate.

## 1. Campione
1. Epoche **primarie** di L0 per il proxy T (`results/LOCAL_DQ_L0/TDOT_BY_EPOCH.csv`, colonne `primary`, `has_centred`; SHA-256 dei
   prodotti L0 registrati): derivata centrata su ~48 h, finestra interamente da un lato di t_max, HARP con t_max non al bordo,
   emisfero N o S (equatoriali esclusi).
2. (Codex) «Dopo il congelamento L1+L2 e il superamento dei criteri sintetici, applicare alla sola epoca di risposta `status == ok`,
   `valid_bl == 1`, `npos ≥ 20`, `nneg ≥ 20`, `d_cm > 0` finito, latitudine e `sintilt` finiti e `hale_sign ∈ {−1,+1}`. Conservare
   tilt nulli o negativi e regioni anti-Hale. La derivata resta quella di L0, anche se una mappa agli estremi della finestra non
   supera i filtri della risposta.
3. Richiedere almeno due epoche valide per coppia HARP–ramo. Riportare le perdite per ramo, emisfero, longitudine, T e |Ṫ|.»
   I filtri di W sono appropriati per la misura; L2 deve riprodurli, perché la selezione può dipendere dalla morfologia.

## 2. Risposta
- **Primaria**: e_it = d cos λ sin γ H (Mm) = sign(λ)·s_bl/Φ per epoca, dalle misure `measure_v84` già in `EPOCHS.csv`
  (d_cm, lat_mean_deg, sintilt, hale_sign), con le convenzioni di `docs/PROTOCOL_EQ8_HMI_R1_C2.md:105-107`.
- **Confronto dai pixel** (Codex): «Usare gli stessi pixel `strong` di `measure_v84`, lo stesso R⊙ e le stesse aree. Posti
  s = sign(λ_mean) e L_Hale il segno *atteso* della polarità leading secondo P1c, definire
  e_pix = −s · L_Hale · 2R⊙ · Σ_k B_r,k A_k sin λ_k / Σ_k |B_r,k| A_k.
  Esprimere il risultato in Mm. Nel bipolo puntiforme bilanciato l'accordo con e vale al primo ordine nella separazione. Nel
  selftest verificare segno e fattore due in entrambi gli emisferi, nei cicli pari e dispari, per Hale e anti-Hale. Riportare anche
  la variante bilanciata, sostituendo il rapporto con metà della differenza delle medie di sin λ pesate per flusso nelle due
  polarità.» La variante bilanciata diagnostica il contributo dello sbilanciamento di flusso.
- **Scomposizione (descrittiva, L4)**: stesse analisi su d (Mm) e su sin γ·H, e cos λ come controllo.

## 3. Predittori e controlli
- T = Bmax (G) e Ṫ (G/giorno) di L0; robustezza con T′ (p99,9). Scale: T̃ = T/2000 G, Ṫ̃ = Ṫ/(2000 G/giorno).
- (Codex) «Profilare un livello e_ir per HARP e ramo, con a, b comuni nel test primario. Raggruppare l'incertezza per HARP,
  conservando insieme entrambi i rami. Usare x = LON/50°, x² e B0/7,25°.» Così un salto di livello fra rami non identifica b.
  B0 = CRLT_OBS dai metadati orari all'ora dell'epoca.

## 4. Modello
(Codex) «Mantenere come primario y_it = e_ir · q(T, Ṫ) · G(x, B0) + ε_it, con G e il denominatore di q positivi sul supporto del
fit e ai riferimenti.» q⁻¹ = 1 + a T̃² + b Ṫ̃²; G = 1 + c₁x + c₂x² + c₃B0/7,25°.
- M0: a = b = 0; M1: b = 0 (a di segno libero); M2: a, b liberi. Nel caso fisico M2 della nota: a = (2000 G/T_q)²,
  b = a·(τ_loc/giorno)², τ_loc = √(b/a) giorni.
- Stima: minimi quadrati non lineari con e_ir profilati analiticamente; incertezza raggruppata per HARP, calibrata in L2.
- (Codex) «Confrontare M2 e M1 con (SSE_M1 − SSE_M2)/SSE_M1, calibrato in L2. Un favore per il quenching richiede anche b̂ > 0.
  Affiancare un controllo additivo con intercette HARP–ramo, gli stessi controlli geometrici additivi e termini T̃², Ṫ̃², con
  contrasto in Mm.» Il moltiplicativo resta primario per le eq. (1)–(2): i livelli vicini a zero danno poca leva e quelli negativi
  si attenuano verso zero; l'additivo imporrebbe lo stesso spostamento firmato a tutte le HARP e misura un'associazione diversa,
  senza attribuirle un τ_loc.
- **Riferimenti e stima primaria** (Codex): «Fissare T_ref alla mediana di T sugli estremi distinti delle coppie primarie di
  intensità di L0. Entro |ln(T/T_ref)| ≤ 0,10, usare l'intersezione degli intervalli P10–P90 di |Ṫ| dei rami confrontati e calcolare
  P25/P75 sulle epoche distinte nel supporto risultante. Per N–S richiedere il supporto di entrambi gli emisferi agli stessi
  riferimenti. Verificare che gli estremi abbiano appoggio entro HARP–ramo in fasce di longitudine comuni e ricontrollare dopo i
  filtri, senza spostare i riferimenti. Senza appoggio, il contrasto è non decidibile. Riportare Δ in percentuale e la mediana dei
  contrasti firmati e_ir(q_alto − q_basso) a G = 1, dando lo stesso peso totale a ogni HARP. Riportare τ_loc solo con una regione
  congiunta calibrata per (a, b) compatibile con a, b > 0 e con un intervallo finito del rapporto.»
  Δ = 100·(1 − q(T_ref, Ṫ_P75)/q(T_ref, Ṫ_P25)). Intervalli al 95 % da bootstrap a blocchi per HARP (2000 ricampionamenti),
  calibrati in L2.

## 5. Contrasti secondari (stesso modello, parametri per gruppo)
1. **Simmetria**: b_crescita e b_decadimento (a comune); Δ_crescita − Δ_decadimento sul supporto comune di T, |Ṫ| e longitudine.
   Intervallo interamente in ±10 punti → equivalenza; interamente oltre un limite → asimmetria; altrimenti o senza supporto → non
   decidibile. Una simmetria verificata resta compatibile con geometria comune ai due rami. (Codex) «La differenza fra rami
   confronta due contrasti entro ramo sullo stesso supporto. La rarità delle coppie dirette +Ṫ/−Ṫ limita la verifica a parità di
   modulo e segno opposto. Applicare separatamente i criteri L2 al contrasto fra rami e a N–S.»
2. **Nord–Sud**: b_N, b_S (a e controlli comuni, sensibilità con a per emisfero); Δ_N, Δ_S e **Δ_N − Δ_S** con intervallo.
3. **Robustezza** (non decisionali): T′ al posto di T; scala alternativa del rumore di L0; |ΔLON| ≤ 30°; età aggiunta come
   covariata; differenze unilaterali; e_pix (e variante bilanciata) al posto di e; controllo additivo.

## 6. Richieste a L2
(Codex) «Adottare i criteri della bozza L2. Distinguere il nullo statistico dal nullo fisico con geometria in evoluzione. A a = 0
misurare la potenza in funzione di b o Δ, poiché il rapporto b/a è indefinito. Distinguere la rilevabilità di b dalla precisione su
τ_loc.» Il τ_loc minimo rilevabile alle mappe giornaliere (richiesta di Gianluca del 28/12) è nel § 4 di L2.

## 7. Prodotti, semi, codice
`results/LOCAL_DQ_L1L4/` (dopo il congelamento di L1+L2); semi in un addendum dedicato (fascia da riservare, distinta da 961 M).
Codice `scripts/local_dq_l14.py` con `--selftest`: bipoli sintetici per e ed e_pix (segno e fattore due in entrambi gli emisferi,
cicli pari e dispari, Hale e anti-Hale), flusso sbilanciato, recupero di a, b, τ su dati simulati, profilazione di e_ir, due rami
con livelli diversi e b = 0, propagazione di una perturbazione di mappa a tutte le finestre che la condividono; rivisto da Codex
prima di qualsiasi apertura della risposta.
