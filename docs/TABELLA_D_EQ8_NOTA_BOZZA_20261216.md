# Tabella D — una riga per ogni punto della nota di aprile (bozza, 16/12/2026)

**Bozza di Claude (sessione autonoma del 16/12/2026), rev. 3 dopo i MODIFICO del primo e del secondo giro di Codex
(`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_TABELLA_D_R1.txt`, sette punti, e `..._R2.txt`, tre punti, recepiti); le decisioni restano a Gianluca.** Riferimenti:
nota `docs/sharp_bl_diagnostics.pdf`; programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` (§§ 8–12 e sezioni H3, H4, H2,
H1 + H7, H5, H8 in fondo); elenco dei punti in cima ad `AGENTS.md`. Tutti gli esiti su dati osservati sono **post hoc**
(dati HMI già visti) salvo dove indicato; SSN usata nelle eccezioni autorizzate da Gianluca (H6 il 16/12, S1–S3 il 21/12); negli altri fit magnetici T è il proxy HMI √T_syn (variante A) al posto di √SSN,
per scelta del progetto. Colonna «Stato»: **concordato** = testo già rivisto da Codex nel passo indicato; **bozza** = testo
nuovo di questa tabella, **rivisto da Codex il 16/12 (MODIFICO, MODIFICO, ACCETTO al terzo giro,
`RISPOSTA_CODEX_TABELLA_D_R1..R3.txt`)**, in attesa della lettura di Gianluca; **aperto** = voce non ancora trattata (motivo indicato).

Esiti possibili (§ 3 del programma): rilevato (con τ e intervallo), escluso oltre un margine, oppure non decidibile con
questi dati (con la ragione).

## § 1 Motivazione

| Punto | Esito | Fonte | Stato |
|---|---|---|---|
| Eq. (1), quenching di sola ampiezza | Tradotta nella forma 1 dell'eq. (8): M1 usa il denominatore 1 + aT², con numeratore che tiene conto della composizione del campione; vedi § 3, forma 1 | B, H3, protocollo R1/C2 | bozza |
| Eq. (2), quenching dinamico con τ | Tradotta nella forma 2: M2 usa il denominatore 1 + a(T² + τ²Ṫ²), con lo stesso numeratore di composizione di M1, τ profilato su 0–3000 d; vedi § 3, forma 2 e τ | C1, E-b, H4 | bozza |

## § 2 Quadro fisico

| Punto | Esito | Fonte | Stato |
|---|---|---|---|
| Eq. (3), δDᵢ ∝ Φᵢ dᵢ cos λᵢ sin αᵢ (Joy) | Proxy dipolare calcolato per le 2485 HARP selezionate; tilt SHARP convertito in convenzione di Joy firmata, fattore Hᵢ applicato una volta; il filtro operativo richiede `valid_bl` e almeno 20 pixel per polarità | SOURCES, R1 | bozza |
| Eq. (3), (9): il bipolo come proxy del dipolo | Pilota mappa contro bipolo (72 HARP, SFT con trasporto di riferimento): sostituendo la mappa osservata con il bipolo puntiforme P1 a 100 G, il dipolo assiale a tre anni cambia in mediana del −0,71 % (quantili 10–90 % da −26,2 % a +13,4 %, 59 rapporti definiti); quantili 10–90 % [−0,9 %; +4,4 %] a flusso basso e [−27,0 %; +35,7 %] a flusso alto. Descrittivo | mappa–bipolo A2/A3 (`README.md` § 4, `reviews/SFT_MAP_BIPOLE_LETTURA_PER_TIPO_20261207.md`) | bozza (lavoro precedente) |
| Eq. (4), χ = τ ∂ₜB_φ | Ṫ misurato (SG su 7 CR). La nota distingue il regime quasi statico \|χ\| ≪ 1 dalla soppressione prevista per \|χ\| ≳ 1; il proxy HMI non consente di assegnare questi regimi, perché τ non è identificato: vedi τ | C1, E-b | bozza |

## § 3 Che cosa misurare

| Punto | Esito | Fonte | Stato |
|---|---|---|---|
| Eq. (5), T | T è la radice del proxy sinottico magnetico HMI per emisfero, in √G (variante A; variante B = T_syn, descrittiva), con segno per ciclo dove richiesto, al posto di √SSN | A | bozza |
| Eq. (5), T = ±√SSN mensile (S1) | SILSO V2.0 per N, S e totale, 1992–2026; 417 mesi per canale, 390 con T e Ṫ definiti nel primario; esclusi i provvisori e le finestre SG7 al minimo. | S1, programma § 24 | riconteggi CONFERMO di Codex e di Claude (21/12); testo di Codex ACCETTO di Claude (21/12) |
| Eq. (6), S_BL | S_BL per regione, per CR × emisfero e totale | SOURCES, P1 | bozza |
| Eq. (7), ε_BL | eᵢ per regione (R1, 1938) e ε per CR × emisfero (C2, 255 celle) | R1, C2 | bozza |
| **Eq. (8), forma 1** | «Post hoc su HMI, a T mediano il calo stimato è 0 % in R1 (insieme 95 % [0 %; 35 %], limite superiore unilaterale 95 % del 30 %) e 17,2 % in C2 (insieme 95 % del calo iniettato nelle regioni [0 %; 60 %] e limite unilaterale entrambi a fine griglia), con zero compatibile a entrambi i livelli sotto il generatore C1.» B: «M1 non migliora su M0» (G₁ R1 −0,00076, C2 −0,0171) | H3, B | concordato |
| Forma 1, potenza (solo HMI, variante A) | «Al solo calo simulato del 10 % a T mediano, potenza 19 % R1 e 8,5 % C2; soglia dell'80 % non determinabile» | B (`B_SUMMARY.json`) | concordato (15/12) |
| **Eq. (8), forma 2** | In C1, δ̂ = 0 in R1 e C2, senza intervallo salvato per δ. Dinamica non rilevata, τ non identificabile su 0–3000 giorni e nessun margine dichiarabile (post hoc, ricalibrazione non cieca) | C1 | bozza |
| Forma 2, potenza (solo HMI) | «Dopo ricalibrazione C1 post hoc e non cieca, nessun δ della griglia 5–30 % raggiunge l'80 %; al 30 % potenza 77 % R1 e 60 % C2» (a δ = 10/20 %: 26,5/56,5 % R1, 18/43 % C2); τ identificato al più nel 7–8 % delle repliche, forma 2 dichiarabile al più nel 3 % | C1 (`SUMMARY_C1.json`) | concordato (15/12) |
| **Stima di τ** | «La stima osservativa di τ resta indeterminata, con 1 rilevazione con τ identificato su 200 repliche ARISE MDI+HMI dei cicli 23–25 nel primario R1 a δ = 20 % (0,5 %, Wilson 95 % 0,088–2,777 %) e copertura di 3/4 fra le repliche con τ identificato (limite inferiore Wilson 30,06 %, soglia 80 %).» E-c ed E-d non si fanno. S2 (T = ±√SSN mensile, efficienza HMI mensile, N e S): O3 non superato in nessuno dei 16 scenari, criterio di pubblicabilità di τ soddisfatto al massimo nel 7% delle repliche sintetiche (Sud), τ non stimato | E-b; S2, programma § 28 | concordato (E-b); riconteggi 21/12 (S2) |
| Forma 2 e τ, base lunga Mount Wilson 1976–2012 (B1) | B1 lascia indeterminati il confronto fra le due forme dell'eq. (8) e τ. Sul disegno C2 Mount Wilson 1976–2012 la potenza sintetica è del 45,5% al 20% di soppressione (soglia 80%), nessun margine è dichiarabile, nessuno dei 16 scenari consente di pubblicare una stima di τ e il fit osservativo P4 resta chiuso. Il criterio di specificità della forma 2 è superato nella simulazione sotto M4 di sola crescita. Deviazione sull'involucro registrata, esito invariato | B1 (`docs/EQ8_B1_DEVIAZIONE_INVOLUCRO_20261220.md`, programma § 19) | concordato (20/12) |
| **Forme 1–2 dell'eq. (8) e τ nella definizione letterale della nota (S2)** | Efficienza HMI mensile (eq. 24) per mese civile × emisfero, 140 celle al Nord e 92 al Sud (2011–2026), contro T = ±√SSN mensile e χ = τṪ (S1). Il generatore ha superato la verifica preliminare in entrambi gli emisferi. **Non decidibile per potenza** al Nord e al Sud: potenza di O1 a δ = 20% del 20,5% al Nord (Wilson 15,5–26,6%) e del 16,5% al Sud (12,0–22,3%), soglia 80%; al Nord fallisce anche il criterio sui falsi positivi in due angoli; nessun margine su δ dichiarabile; O3 non superato in nessuno dei 16 scenari; accesso al fit assente in entrambi gli emisferi, quindi **fit non ammesso** e nessuna statistica osservata dinamica; τ non stimato. Post hoc | S2, programma § 28 | riconteggi di Codex (numeri confermati) e di Claude (CONFERMO), 21/12 |
| Forme 1–2 e τ, confronto bayesiano M0/M1/M2 (A) | Post hoc su HMI: log₁₀ BF₂₁ −0,026 (R1) e −0,037 (C2), log₁₀ BF₁₀ −0,051 e +0,042. Secondario post hoc su ARISE MDI+HMI: log₁₀ BF₂₁ +0,008 (R1, 2176 regioni) e +0,139 (C2, 351 celle), log₁₀ BF₁₀ −0,288 e +0,241. In tutti i casi «evidenza simile sotto i prior scelti, non decisiva, non decidibile per potenza» (Wilson inferiore della potenza per BF₂₁ fra 22,6% e 36,7%, soglia 80%). τ indeterminato: l'insieme Δlog L ≤ 3 contiene b = 0 su HMI e interseca entrambi gli assi su ARISE | A (programma § 20) | concordato (20/12) |

## § 4 Proxy di sorgente SHARP

| Punto | Esito | Fonte | Stato |
|---|---|---|---|
| § 4.1, eq. (9)–(10), Σ Φ d cos λ sin α H per N, S, totale | Sorgente in flusso con Hᵢ per N, S e totale (SOURCES, R1/C2); è la sorgente usata da R1, C2, C, H2, H8 | SOURCES | bozza |
| § 4.2, eq. (11), proxy in area | Somme in area magnetica per N, S e totale, con separazione. Dopo la normalizzazione per area dell'eq. (14), correlazione di Spearman 0,991 fra questa efficienza e quella in flusso; contrasto descrittivo −0,410 [−1,395; +0,575] Mm | SOURCES | bozza |
| § 4.3, eq. (12), proxy minimo | Somme in area senza separazione; dopo la normalizzazione per area, correlazione di Spearman 0,865 fra questa efficienza e quella in flusso; contrasto descrittivo −0,00023 [−0,00895; +0,00849], adimensionale | SOURCES | bozza |

## § 5 Efficienza

| Punto | Esito | Fonte | Stato |
|---|---|---|---|
| § 5.1, eq. (13), normalizzata in flusso | È la risposta primaria di R1 e C2 | R1, C2 | bozza |
| § 5.2, eq. (14), normalizzata in area | Vedi § 4.2 (ρ 0,991 col flusso) | SOURCES | bozza |

## § 6 Proxy di attività

| Punto | Esito | Fonte | Stato |
|---|---|---|---|
| Eq. (15), T con segno per ciclo, in quadratura col dipolo | «Sul tratto HMI osservato, inferiore a un ciclo magnetico, le inversioni del momento polare di fascia 60–75° distano 10,45–19,13 CR dai massimi di attività nel primario. Tutte le 54 righe soddisfano il criterio fissato di quadratura approssimata (\|Δ_q\| ≤ 36,75 CR, massimo di attività interno alla finestra). Con il segno adottato per T, la correlazione descrittiva è massima a ritardi positivi di 48–89 CR, a fronte di 73,5 CR nominali per un quarto di ciclo. Esito post hoc riferito al momento polare di fascia.» | H7 | concordato |
| Eq. (15), quadratura con SSN mensile (S1) | Nove inversioni valutabili, HMI cicli 24–25 e H1 ciclo 23 (N, S, totale): tutte entro 2,75 anni dal massimo di attività (Δ_q da −1,009 a +0,981 anni); sei righe H1 non valutabili. Ritardi di massima correlazione 47–68 mesi (HMI), 50–53 (H1); nominale 66. Descrittivo, post hoc. | S1, programma § 24 | riconteggi CONFERMO di Codex e di Claude (21/12); testo di Codex ACCETTO di Claude (21/12) |
| Eq. (16), Ṫ | Ṫ è la derivata del polinomio quadratico Savitzky–Golay centrato su 7 CR, per CR × emisfero. Nei fit firmati R1/C2 il segno è + per il ciclo 24 e − per il 25, secondo il ciclo assegnato alla riga; H7 applica il cambio di segno al confine magnetico di ciascun emisfero | A, R1/C2, H7 | bozza |
| Eq. (17), χ = τṪ | Nelle regressioni (18)–(19), un τ fisso positivo riscalerebbe le colonne dinamiche, senza essere stimabile da quel confronto; τ non è identificato (vedi τ) | C1, E-b | bozza |
| Eq. (16)–(17), SSN mensile (S1) | SG quadratico su 7 mesi, derivata per giorno/anno, χ e ρ_τ per i sei τ dichiarati (0,25–5 anni), 288 righe fase × emisfero/totale × ciclo × τ. τ indeterminato. | S1, programma § 24 | riconteggi CONFERMO di Codex e di Claude (21/12); testo di Codex ACCETTO di Claude (21/12) |

## § 7 Test

| Punto | Esito | Fonte | Stato |
|---|---|---|---|
| § 7.1, test 1, eq. (18) contro (19) | Test 1, (19) contro (18): guadagno fuori blocco −0,35 % in R1 e −2,89 % in C2, sotto le soglie C1 anche con la verifica per omissione di blocco. Con le colonne firmate della nota (T = ±√SSN mensile, χ col segno temporale di S1) sull'efficienza HMI mensile (S2): test non decidibile per potenza al Nord e al Sud (potenza di O1 a δ = 20% del 20,5% e del 16,5%), fit osservato non ammesso | C1, `OBSERVED.json`; S2, programma § 28 | bozza (C1); riconteggi 21/12 (S2) |
| § 7.2, test 2, fasi (eq. 20) | D₂ è il contrasto tra \|Ṫ\| alto e basso entro quartili di T, espresso in Mm: D₂ = 2,38 [−2,25; +5,88] (R1) e 0,59 [−3,96; +4,84] (C2): indeciso (post hoc); tabella per fase × emisfero × ciclo descrittiva | B | bozza |
| § 7.3, test 3, residui di Joy contro T o χ (eq. 21), SHARP | G₃ = −0,0014 [−0,0075; +0,0050]: indeciso; G₃′ = −0,0030 [−0,0059; −0,0009]: aggiungere χ a T peggiora l'errore fuori blocco (post hoc; intervalli descrittivi a fit fissati) | B | bozza |
| § 7.3, test 3 SHARP, ramo Φ d sin α H | Ramo normalizzato in flusso: contrasto descrittivo −0,402 [−1,378; +0,573] Mm | SOURCES | bozza |
| § 7.3, test 3 sui cataloghi del § 8.2 | «§ 8.2 / test 3 (eq. 21) sui cataloghi. Analisi post hoc descrittiva, 1996–2012, con predittori magnetici E-a2. Per i residui di Joy MWO (1527 gruppi) e DPD (1417), G₃ è indeciso anche nelle sensibilità. Nei primari vale −0,0104 [−0,0231; +0,0013] per MWO e +0,0015 [−0,0139; +0,0149] per DPD. Anche G₃′ è indeciso nei primari. Per la risposta secondaria Φ d sin α H, a pesi uguali, G₃ = +0,0033 [+0,0009; +0,0081], pari a una riduzione osservata della SSE fuori blocco dello 0,33 % sostituendo T con χ. L'intervallo è descrittivo, a fit fissati, e G₃′ resta indeciso. Kodaikanal non disponibile localmente al momento di H5; catalogo acquisito il 21/12.» **Kodaikanal (K, 21/12, post hoc, descrittivo; 1906–1987, luce bianca senza polarità, T dalle aree, predittori in modulo):** 9203 record valutati fuori blocco in 90 blocchi; G₃ = +0,0005 [−0,0003; +0,0013] e G₃′ = −0,0002 [−0,0008; +0,0002], indecisi; pendenza di \|Ṫ\| a pari T (intero campione, 9232 record) +0,30 per DS [−0,44; +1,04]; ramo d sin α con area ombrale solo geometrico (senza Hᵢ); sensibilità discordanti, descrittive, senza correzione per molteplicità (programma § 26) | H5, K | concordato (H5); concordato (K: testo ACCETTO di Codex al secondo giro, 21/12) |
| § 7.4, test 4, efficienza emisferica (eq. 22) | F₄ = 0,45 [0,37; 0,51] (R1, 56 concordi e 68 discordi) e 0,46 [0,38; 0,53] (C2, 43 concordi e 51 discordi): indeciso (post hoc) | B | bozza |
| § 7.4, test 4, inversione e accumulo polare | «Analisi post hoc e descrittiva su HMI, fascia 60–75°, con WSO di controllo. Nel ciclo 24 l'inversione al Nord precede quella al Sud di 1,07 anni in HMI e 1,18 in WSO nel primario. Con persistenza di 26 CR l'ordine si rovescia in entrambe le serie. Nel ciclo 25 il ritardo Nord meno Sud è −0,18 anni in HMI e +0,28 in WSO. Nel 24 il Nord raggiunge metà del proprio massimo 1,67 anni dopo il Sud in HMI con w = 7 e 1,84 anni dopo nel primario WSO. Il confronto di accumulo resta indeterminato nel primario HMI. L'emisfero con \|Ṫ\| medio maggiore inverte più tardi in 1 ciclo su 2 nel primario HMI e in 0 su 2 nel primario WSO. I risultati dipendono dalla definizione di inversione e, con due soli cicli, lasciano la previsione 4 non decidibile.» | H1 | concordato |
| § 7.5, test 5, resa polare (eq. 23, prima forma) | C (solo HMI, regola originale): non decidibile per mancata calibrazione (Wilson sup. 7,60%, soglia 5%); stima descrittiva γ₁₃ = +0,019 [−0,063; +0,181] su 343 celle a 13 CR. C esteso (cicli 23–25, sinottiche MDI non riempite): «non calibrato» (174 verdetti direzionali nulli su 1000, limite 62), nessun verdetto; descrittivo, ciclo 23 γ₁₃ = −0,19 [−0,32; +0,50]. Test 5 ricalibrato (post hoc, calibrazione superata con 46 e 42 su 1000): C (HMI) indeciso (γ₁₃ = +0,019, γ₂₆ = +0,089; potenza 69% al −20%); C esteso (MDI) indeciso, non decidibile per potenza (γ₁₃ = −0,192; potenza 25,9% al −20%) | C, C esteso, test 5 ricalibrato (programma §§ 15, 20) | concordato (20/12) |
| § 7.5, test 5 su scala secolare (C lungo, 1907–2016) | Calibrato (60/1000 sotto G1, 22/1000 sotto G2). «Indeciso: non decidibile per potenza»: γ₁ = +5,9% della resa media per DS di \|Ṫ\| [circa −24%; +46%], potenza 23,9% a −20% (soglia 80%). Eq. (8) sulla resa: nessuna preferenza per la forma 2, τ non identificabile (insieme 0–5 anni). Facole MWO, MWO, MDI, HMI; T dalle aree, senza SSN; forma in area dell'eq. (23) | C lungo (`results/EQ8_C_LONG/`), programma § 22.1 | concordato (21/12; riconteggio CONFERMO, testo ACCETTO) |
| § 7.5, eq. (23), seconda forma (normalizzata con SSN) | S3 primario HMI: calibrato (V0–V3 53, 22, 15, 57 su 1000); 320/294 celle, γ₁₃ = +3,0% della resa media per DS di \|Ṫ\| [−10,7%; +28,0%]; potenza condizionata al −20% = 50,0% (soglia 80%): non decidibile per potenza. MDI primario 159/149 celle: calibrazione fallita (salto oltre 25 verdetti congiunti), nessun verdetto; MDI senza esclusione, sensibilità calibrata ma potenza 69,5%. Post hoc. | S3, programma § 25 | riconteggi CONFERMO di Codex e di Claude (21/12); testo di Codex ACCETTO di Claude (21/12) |

## § 8 Dati complementari

| Punto | Esito | Fonte | Stato |
|---|---|---|---|
| § 8.1, cataloghi BMR HMI/MDI | E1 su HMI: eᵢ concorda con ARISE (ρ 0,90 [0,88; 0,92]) e con Yeates (ρ 0,98); concordanza di segno del 91,6 % con ARISE e del 96,0 % con Yeates, con maggioranza concorde in ogni cella ciclo × emisfero disponibile (Yeates copre solo il ciclo 24); il test sui ranghi per ARISE dà p = 0,37. E-a2 raccorda i predittori MDI alla scala HMI dividendo il proxy magnetico MDI per 1,367 prima di estrarre la radice. E-c, sulla risposta, non è stato eseguito | E1, E-a2 | bozza |
| § 8.1, geometria rispetto a BARD | P3, 999 coppie HMI contemporanee: distanza assiale mediana del tilt fra P1 e BARD 3,4° [3,1; 3,8] (soglia ≤ 10°), polarità leading concorde nel 97,1 % [96,1; 98,1]; rapporto mediano dei flussi SHARP/BARD 1,67 (in eᵢ il fattore esplicito di flusso si elide). MDI: 68 abbinamenti, confronto descrittivo | P3 (`docs/P3_RESULTS_C1.md`) | bozza (lavoro precedente) |
| § 8.2, cataloghi di macchie e tilt | Catalogo di tilt magnetici MWO del progetto (T3 R4, 1974–2012) e tilt in luce bianca DPD degli stessi gruppi: vedi test 3 sui cataloghi (H5); T3: pendenza del coefficiente di Joy con l'ampiezza β₃ = −4,93 [−10,21; +0,34] (descrittivo). Kodaikanal: catalogo NOAA acquisito il 21/12 (1906–1987, tilt in luce bianca senza polarità, aree ombrali; nessuna sovrapposizione con HMI né con la SSN emisferica SILSO), test 3 eseguito (K, programma § 26, post hoc, descrittivo): indeciso. Nessun catalogo di tilt Kodaikanal moderno pubblicato trovato (VizieR, Zenodo, sito KSO) | H5, T3, K | bozza (H5, T3); concordato (K: testo ACCETTO di Codex al secondo giro, 21/12) |
| § 8.3, serie emisferiche (aree, poi SSN) | H6 con le aree emisferiche e la risposta ARISE (MDI e HMI, cicli 23–24; primario confermativo `mdi/R1` sul solo ciclo 23, `both` secondario, `hmi_arise` e `r1_ours` post hoc): «non calibrato» in tutti gli otto disegni e livelli, perché il generatore non riproduce i residui (nel primario `mdi/R1` l'AR(1) dei residui è 0,0070, sotto l'inviluppo [0,042; 0,279]); potenza al massimo 26,2%, nel secondario `both/R1`. H6 con SSN (eccezione dichiarata e autorizzata da Gianluca; passo interamente post hoc): tutti i 18 verdetti «non calibrato»; nel primario post hoc `both/R1` G₂ = −0,236% (soglia +0,076%). Le due forme e τ restano indeterminate. Vedi anche il confronto aree–SSN nel contesto SSN in fondo | H6 aree, H6 SSN (programma § 20) | concordato (20/12) |
| § 8.4, campo radiale delle calotte polari | Momento polare HMI di fascia 60–75° (C), WSO come controllo; usato in C, H2, H1 + H7 | C, H2, H1 | bozza |
| § 8.4, versioni delle mappe | Le 216 copie DRMS HMI `polfil` locali hanno ritardo di produzione `DATE − T_STOP` da 5 a 2774 giorni (mediana 388): la data di produzione della copia non coincide con la finestra di osservazioni usata dal riempimento, che può includere dati successivi alla rotazione. C, H1, H2 e H7 usano le Mr HMI NON riempite; per C esteso la scelta delle Mr MDI non riempite è già decisa nel protocollo (programma § 14) | `reviews/MAP_VERSIONS_20261203/` | bozza (lavoro precedente) |

## § 9 Scelte pratiche

| Punto | Esito | Fonte | Stato |
|---|---|---|---|
| § 9.1, bin mensile | Passo di una CR (≈ mese); verifica sul mese civile in H4 (efficienze concordi, Spearman 0,9996) | A, H4 | bozza |
| § 9.2, tilt in convenzione di Joy firmata | Applicata (SHARP 0–360° → Joy firmata) | SOURCES | bozza |
| § 9.3, anti-Hale esplicite con Hᵢ | Applicata (Hᵢ = ±1, nessun valore assoluto) | SOURCES | bozza |
| § 9.4, regioni non bipolari | Scartate con il filtro di bipolarità | P1, SOURCES | bozza |
| § 9.5, lisciatura di T prima della derivata | Applicata (SG su 7 CR) | A | bozza |
| § 9.6, Ṫ come nella ricostruzione SINDy | Savitzky–Golay, come nella nota | A | bozza |
| § 9.7, robustezza a bin, finestra e τ | «§ 9.7 — Verifica post hoc e descrittiva su HMI con finestre SG di 82–409 d, bin CR o mese civile, predittore sinottico o SHARP giornaliero con esclusione delle famiglie della risposta, e τ fissato fra 0 e 3000 d. Nessuna variante supera i riferimenti di B e C1, calibrati solo per il primario. Fuori blocco M1 non migliora su M0. Il calo stimato a T mediano è 0 % in R1 e 0–33,6 % nelle analisi aggregate, incluso il mese civile. In C2, a τ fissato, M2 resta dietro M0 fuori blocco. τ non identificato.» | H4 | concordato |
| § 9.7, sensibilità di selezione (concentrazione, ricomparse, record) | Nel catalogo P1 il 10 % delle regioni porta il 62–72 % di Σ\|S_BL\| in ogni ciclo × emisfero; le ricomparse candidate sono il 9–12 % dei record primari ma il 23–26 % di Σ\|S_BL\| (variante E sulle somme P1; S8 senza ricomparse nei test P2). Il record di controllo (flusso massimo entro ±60°) al posto del primario, sui campioni propri, dà S_BL netta 1,19–1,67 volte quella del primario (selezione, posizione ed evoluzione mescolate). Controllo HMI del 17/12 (programma §§ 17 e 21, ACCETTO di Codex): fuori blocco, senza ricomparse (1651 regioni, 244 celle), il guadagno M2 su M1 è −0,0025 (R1) e −0,0024 (C2); separando le famiglie, i punteggi cambiano al massimo di 4,9 × 10⁻⁵ | `docs/EXPLORATORY_RESULTS.md`, `docs/SENSITIVITY_SUMMARY.md` | bozza (lavoro precedente) |
| § 9.7, ripetibilità della misura | Riferimento descrittivo su 82 coppie di mappe a 1–2 ore: scarto centrato del momento di dipolo relativo ΔD/S_D 0,0088 [0,0071; 0,0102]; dispersione circolare del tilt grezzo 3,13° (1,26° coi soli pixel sorgente P1). Le differenze includono evoluzione ed errori potenzialmente correlati | `docs/SFT_HMI_REPEATABILITY_C_REPORT_20261127.md` | bozza (lavoro precedente) |

## § 10 Piano minimo

| Punto | Esito | Fonte | Stato |
|---|---|---|---|
| § 10.1, T e χ mensili | S1: serie mensile T = ±√SSN, Ṫ e χ condizionato ai sei τ dichiarati 0,25–5 anni, per N, S e totale; quadratura descrittiva in tutte le nove inversioni valutabili. | A, S1, programma § 24 | riconteggi CONFERMO di Codex e di Claude (21/12); testo di Codex ACCETTO di Claude (21/12) |
| § 10.2, S_BL | Vedi eq. (6), (9)–(10) | SOURCES | bozza |
| § 10.3, ε_BL | Vedi eq. (7), (13) | R1, C2 | bozza |
| § 10.4, regressioni T contro (T, χ) | Nella forma letterale (S2: efficienza HMI mensile contro T = ±√SSN e (T, χ), modelli M0–M5, M2b, Mχ): non decidibile per potenza, potenza di O1 a δ = 20% del 20,5% al Nord e del 16,5% al Sud (soglia 80%); fit osservato non ammesso. Sul proxy magnetico: vedi test 1 e forme 1–2 | S2, programma § 28; B, C1 | riconteggi 21/12 (S2); bozza (B, C1) |
| § 10.5, N e S separati | S2, verdetti propri per emisfero con T = ±√SSN mensile emisferica: Nord (140 celle) e Sud (92 celle) entrambi calibrati e entrambi non decidibili per potenza (20,5% e 16,5% a δ = 20%), nessun margine, τ non stimato, nessun fit. Fit descrittivi precedenti sul proxy magnetico HMI, in `OBSERVED.json`, Nord e Sud separati: a = 0 in R1 in entrambi gli emisferi. In C2, a = 0,73 al Nord e 0,67 al Sud, con la stessa SSE per M1 e M2 in ciascun emisfero; test 4 indeciso | S2, programma § 28; `OBSERVED.json`, B | riconteggi 21/12 (S2); bozza (resto) |
| § 10.6, sorgente cumulata contro calotte polari | «Confronto post hoc e descrittivo sul tratto del ciclo 24 coperto da HMI. A 13 CR, il rapporto tra variazione netta firmata del momento polare di fascia 60–75° e sorgente BL cumulata (eq. 9) è 0,098 al Nord [0,028; 0,158] e 0,101 al Sud [−0,193; 0,170], in G per 10³³ Mx cm. Gli intervalli bootstrap circolari sono non calibrati. Quello del Sud e quelli di N − S includono lo zero, anche confrontando gli emisferi sulle stesse CR per N − S. Omettendo 26 CR contigue, le rese spaziano da 0,066 a 0,143 al Nord e da 0,060 a 0,129 al Sud. A 26 CR le stime puntuali sono 0,075 e 0,094. Nel ciclo 25 parziale sono 0,065 e 0,072 a 13 CR. L'attribuzione causale resta aperta, con trasporto e sovrapposizione dei cicli non separati.» | H2 | concordato |

## § 11 Previsioni falsificabili

| Punto | Esito | Fonte | Stato |
|---|---|---|---|
| (1) ε_BL dipende più da χ che da T | M_χ contro M1: guadagno minimo con omissione di un blocco −0,08 % (R1) e +0,79 % (C2), sotto le rispettive soglie di 0,22 % e 1,91 %. Previsione indecisa per potenza insufficiente (vedi forma 2). Nella forma letterale della nota (S2, T = ±√SSN mensile, N e S): previsione non verificabile, potenza insufficiente (O1 al 20,5% e al 16,5% a δ = 20%), Mχ osservato non calcolato perché il fit non è ammesso | C1, `OBSERVED.json`; S2, programma § 28 | bozza (C1); riconteggi 21/12 (S2) |
| (2) a pari ampiezza, fasi a salita rapida con efficienza minore | Indeciso (test 2 di B) | B | bozza |
| (3) contributo dipolare firmato per BMR ridotto nelle epoche rapide | «§ 11, previsione 3. Analisi post hoc descrittiva su 2304 HARP HMI del campione R1, usate come proxy delle BMR. A T fissato nel modello, la variazione stimata del contributo dipolare firmato dal primo al terzo quartile di \|Ṫ\| è −2,42 [−9,12; +5,17] in crescita e −3,45 [−7,98; +0,91] in declino, in 10³⁰ Mx cm per HARP. Gli intervalli descrittivi, non calibrati, comprendono zero nel primario e nelle nove sensibilità. In crescita il segno cambia restringendo il campione. Previsione 3 aperta.» Versione normalizzata per flusso (C1): dinamica non rilevata. Tilt Kodaikanal 1906–1987 (K, post hoc, descrittivo, senza polarità): pendenza dei residui di Joy rispetto a \|Ṫ\| a pari T +0,30 per DS [−0,44; +1,04], intervallo con lo zero: nessuna evidenza di riduzione nel primario | H8, C1, K | concordato (H8, C1); concordato (K: testo ACCETTO di Codex al secondo giro, 21/12) |
| (4) differenze emisferiche nella salita → efficienza e/o inversione | Efficienza: indeciso (test 4 di B); inversione e accumulo: non decidibile (H1, riga del test 4) | B, H1 | bozza |
| (5) resa polare per flusso minore quando \|χ\| è grande | Vedi la riga del § 7.5: C esteso «non calibrato»; dopo la ricalibrazione post hoc, C (HMI) indeciso e C esteso (MDI) indeciso, non decidibile per potenza | C, C esteso, test 5 ricalibrato | concordato (20/12) |
| (5) resa polare per unità di SSN, seconda forma eq. (23) | S3 primario HMI non decidibile per potenza (50,0% al −20%); MDI non decidibile per mancata calibrazione. Previsione 5 aperta. | S3, programma § 25 | riconteggi CONFERMO di Codex e di Claude (21/12); testo di Codex ACCETTO di Claude (21/12) |

## § 12 Sintesi

| Punto | Esito | Fonte | Stato |
|---|---|---|---|
| Eq. (24), efficienza BL mensile; sola ampiezza contro dinamica | L'efficienza mensile N, S e totale è disponibile (`EFFICIENCIES_BY_MONTH.csv`). Nei precedenti test sul proxy magnetico HMI, il confronto principale usa le rotazioni di Carrington; H4 verifica la sensibilità al mese civile. Nei test post hoc su HMI, M1 non migliora la previsione rispetto a M0. In R1 un calo di sola ampiezza fino a circa il 30 % al T mediano resta compatibile con i dati sotto il generatore C1. Il termine dinamico non è rilevato e τ resta indeterminato. E-b mostra potenza insufficiente nelle condizioni simulate con ARISE MDI + HMI, senza un fit osservativo a tre cicli. I test disponibili non consentono di scegliere tra le due forme dell'eq. (8) (testo di Codex). Nella forma letterale della nota (S2: efficienza mensile per mese civile, T = ±√SSN, Nord e Sud separati) il confronto fra sola ampiezza e controllo dinamico è non decidibile per potenza in entrambi gli emisferi e τ non è stimato | B, H3, C1, E-b, H4; S2, programma § 28 | bozza; riconteggi 21/12 (S2) |

## Contesto dal lavoro precedente con SSN (fuori dalle righe di esito)

Risultati di novembre–inizio dicembre che usano come attività la SSN emisferica SILSO (`A_monthly`): per la regola «nessuna SSN»
non entrano negli esiti sopra e si citano solo come contesto, con copertura nominale incerta.

| Punto | Risultato | Fonte |
|---|---|---|
| Forma 1 (antenato) | T5: efficienza η = ΣD*/ΣΦ contro attività, β_η/η̄ ≈ −0,04 per unità di attività normalizzata [−0,21; +0,14]; intervalli a blocchi mobili tutti con lo zero; descrittivo | `docs/P2_RESULTS_DESCRIPTIVE.md` |
| Test 3, parte in T | T3 HMI: tilt contro attività β_T −3,6° [−7,5; +0,7] per unità di attività normalizzata; BQ-HMI (modello HN20): contrasto del tilt a 16° dal 25° al 75° percentile di attività −0,65° [−1,63; +0,34], con controllo predittivo inadeguato | `docs/P2_RESULTS_DESCRIPTIVE.md`, `docs/BQ_HMI_FIRST_RESULT_20261130.md` |
| Latitudine contro attività | T4: β_L −0,63° [−1,10; −0,12] per unità di attività, segno opposto alla previsione considerata | `docs/P2_RESULTS_DESCRIPTIVE.md` |
| § 8.3, aree contro SSN emisferica | Aree DPD contro SILSO emisferica, mensili 1992–2012 (252 mesi): r = 0,94 al Nord e 0,92 al Sud. Confronto fra DPD e SILSO; H6 usa un'altra serie areale (Greenwich/USAF-NOAA) e confronta anche le derivate | `results/DPD_ACTIVITY_HOMOGENEITY/META.json` |
| Persistenza dei residui (non è τ) | BQ-HMI: correlazione fra CR consecutive dei residui ≈ 0,18 aggregata, +0,16 al Nord e +0,03 al Sud. T5: autocorrelazione empirica a lag 1 di 0,13; φ̂ = 0,91 è un parametro P2e con varianza latente non stimabile. Nessuna di queste è il τ che moltiplica Ṫ | `docs/BQ_HMI_FIRST_RESULT_20261130.md`, `docs/P2_RESULTS_DESCRIPTIVE.md` |

**Nota su τ e lavoro precedente.** Nessun filone precedente vincola τ. SFT e BT riguardano il trasporto su orizzonti di
1–4,5 giorni (`docs/SINTESI_RISULTATI_20261209.md`); il τ della letteratura SFT (5–10 anni) è il decadimento polare.

## Voci aperte e prossimi passi (aggiornato il 22/12 sera)

- **C lungo** eseguito il 21/12: «indeciso: non decidibile per potenza» (programma § 22.1).
- **Completamento della formulazione del PDF:** S1 (T e quadratura) e S3 (resa con SSN) eseguiti e riconteggiati
  (programma §§ 24–25). S2, confronto mensile delle due forme dell’eq. (8) per Nord e Sud, eseguito e riconteggiato il
  21/12 (programma § 28): non decidibile per potenza, fit non ammesso, τ non stimato. Tutti i punti della nota hanno una riga.
- **Fit di dinamo D-L:** non è un punto della nota; è un'estensione dichiarata, decisa da Gianluca (programma §§ 27–27.1),
  con la chiusura letterale delle eq. (1)–(2) sulla sorgente BL. Eseguito il 21/12 fino a D1 (programma § 29): **modello
  inadeguato** (Z = 23,44 contro soglia 3,39) e non calibrato (31/200 fit falliti), quindi nessun confronto fra le due forme
  e τ non stimato. L'esito non modifica le righe sopra.
  Il 22/12 (programma § 29.1) fit osservato M1/M2 come deviazione esplorativa dichiarata: Λ_raw = 3,7·10⁻⁸, ottimo di M2
  uguale a M1 con q = r = 0; Λ non è un test, τ indefinito; esiti di D1 invariati.
- **Fit di dinamo M-AQ** (chiusura secondaria, diversa dalla nota; legge delle osservazioni estesa scelta da Gianluca;
  programma § 30): protocollo congelato il 22/12, D1 eseguito: **modello inadeguato** (Z = 7,14 contro soglia 3,22), tappa
  calibrata (nessun fit fallito o instabile su 200); D1b non eseguito, nessuna soglia di Λ né potenza. Fit osservato M1/M2
  come deviazione esplorativa dichiarata: Λ_raw = 5,2·10⁻⁸, ottimo di M2 uguale a M1 con r = 0 (solo saturazione di
  ampiezza); Λ non è un test, τ non pubblicabile. L'esito non modifica le righe sopra.
- **Fit di dinamo D: chiuso** (decisione di Gianluca, 22/12 sera; programma § 31). Esito finale: D-L e M-AQ entrambi
  «modello inadeguato» in D1 (D-L anche «non calibrato»); D1b non eseguito in nessuna delle due, quindi nessun confronto
  protocollare fra le due forme e τ non stimato; i fit esplorativi non mostrano un miglioramento di M2 su M1 (Λ non è un
  test). Estensione dichiarata, non un punto della nota: le righe sopra non cambiano. Un'eventuale terza famiglia di
  modelli è un'estensione nuova e separata, con protocollo proprio, e non riapre questi esiti.
- **Kodaikanal:** catalogo NOAA 1906–1987 scaricato il 21/12; tilt in convenzione di Joy, nessuna polarità. Test 3
  eseguito e riconteggiato (K, programma § 26): indeciso nel primario. DPD e Mount Wilson già trattati.
- **Prospettico HMI:** fermato prima della corsa di orizzonte (programma § 22).
- **Lettura di Gianluca:** le righe «bozza» e «concordato» attendono la sua lettura. I numeri sono ripresi
  dai riepiloghi congelati citati in «Fonte».
