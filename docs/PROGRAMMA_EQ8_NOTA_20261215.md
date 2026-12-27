# Programma: la nota di aprile (5 pagine) e l'equazione (8) nelle sue due forme

> **Scopo del progetto (Gianluca, 15/12):** tutti i punti delle 5 pagine della nota (elenco completo in cima ad `AGENTS.md`),
> in particolare l'equazione (8) con le due forme e la stima di τ; revisione reciproca Claude–Codex a ogni passo.

Bozza di Claude, 15/12/2026, rivista da Codex (MODIFICO, correzioni recepite: `reviews/REVISIONE_MUTUA_EQ8_20261215/RISPOSTA_CODEX_PROGRAMMA.txt`). Richiesta di Gianluca (15/12): «a me interessa fare quello che c'è
nelle 5 pagine del pdf e l'equazione 8 nelle sue due forme». Riferimento: `docs/sharp_bl_diagnostics.pdf`.

## 1. Che cosa chiede la nota

- **Eq. (8), forma 1:** ε_BL = f(T), quenching di sola ampiezza, eq. (1): α_eff = α₀ / (1 + B_φ²).
- **Eq. (8), forma 2:** ε_BL = f(T, τṪ), quenching dinamico, eq. (2): α_eff = α₀ / (1 + B_φ² + τ²(∂ₜB_φ)²).
- **Ingredienti:** T ∝ B_φ (eq. 5, 15), Ṫ (eq. 16, liscio, Savitzky–Golay), χ = τṪ (eq. 4, 17), sorgente S_BL (eq. 9–12)
  ed efficienza ε_BL = S_BL/ΣΦ (eq. 13) o S/ΣA (eq. 14), per emisfero e totale (eq. 10, 22).
- **Test (§ 7):** 1 modelli annidati (18) contro (19); 2 fasi del ciclo; 3 residui di Joy contro T o χ; 4 asimmetria
  emisferica; 5 resa del campo polare (eq. 23).
- **Piano minimo (§ 10)** in 6 passi e **previsioni falsificabili (§ 11)** 1–5.
- **Dati alternativi (§ 8):** cataloghi BMR da magnetogrammi HMI/MDI o sinottici (8.1), cataloghi di macchie (8.2),
  serie emisferiche (8.3), campo delle calotte polari (8.4).

**Scelte del progetto rispetto alla nota** (decise da Gianluca): T e Ṫ solo da immagini HMI, senza SSN (T = √T_syn,
variante A, fedele a T ∝ B_φ; variante B = T_syn diretto, descrittiva); passo di una rotazione di Carrington (≈ mese);
Ṫ con Savitzky–Golay su 7 CR. La seconda forma dell'eq. (23) usa SSN ed è esclusa.

## 2. Stato, voce per voce (variante A, HMI 2010–2026)

| Voce della nota | Che cosa abbiamo fatto | Esito oggi | Stato |
|---|---|---|---|
| Eq. (9)–(14), S_BL ed ε_BL | Catalogo P1 (S_BL per HARP), R1 (eᵢ per regione, 1938) e C2 (eq. 13 per CR × emisfero, 255 celle); efficienze in flusso e in area (eq. 13, 14) e aggregati N, S e totale (`docs/EQ8_HMI_SOURCES_RESULTS.md`) | misurate | ottenuto |
| **Eq. (8), forma 1** (modello M1) | Fit di 1/(1 + aT²) su R1 e C2 (tappa B) | R1: a = 0, stima al bordo; C2: a = 0,42 (descrittivo); fit «non calibrato». Manca una regola M1 contro M0: va fissata, o la riga resta descrittiva | indeciso |
| **Eq. (8), forma 2** (modello M2, τ profilato) | Tappa B; ricalibrazione C (post hoc); C1 con generatore corretto (in corsa) | B: «non calibrato»; C: «dinamica non rilevata» dopo ricalibrazione post hoc, τ non identificato, nessun margine escludibile; C1 in attesa | C1 attesa ~17:00 |
| Test 1, eq. (18)–(19) | Statistica fuori blocco nel runner | sotto soglia in C (anche il confronto Mχ–M1) | in attesa di C1 |
| Test 2, fasi | Tabella per fase × emisfero × ciclo (criteri HMI) e griglia per quartili di T e \|Ṫ\| | descrittivo, nessuna regola, senza intervalli | da chiudere |
| Test 3, residui di Joy | T contro χ contro T+χ, fuori blocco | χ non migliora su T (−0,14%), né T+χ su T (−0,30%); descrittivo | da chiudere |
| Test 4, emisferi | Coppie N–S nella stessa CR | R1: 56 concordi, 68 discordi su 124; C2: 43 e 51 su 94; nessuna indicazione. Ramo «tempo d'inversione polare» aperto | da chiudere |
| Test 5, resa polare (eq. 23, prima forma) | Pilota marginale: ρ fra resa a 7 o 13 CR e \|Ṫ\| da −0,006 a +0,078 (137–161 celle), senza condizionare a T | marginale | **da completare** |
| § 10.5 Nord e Sud separati | M1 e M2 per emisfero (test 4) | a = 0 in R1 in entrambi | descrittivo |
| § 10.6 sorgente cumulata contro calotte polari | (filone B1, in pausa) | — | **da fare**, riga distinta dal test 5 |
| § 9.7 robustezza (bin, liscio, τ) | finestre SG 3, 5, 7, 11, 15 CR, griglia di τ, varianti A/B | parziale | da riassumere |
| § 8.1 catalogo BMR alternativo | ARISE: abbinamento P0 fattibile; E1 congelato e corso (riconteggio di Codex: CONFERMO) | eᵢ concorda con ARISE (ρ 0,90 [0,88; 0,92]) e con Yeates (ρ 0,98), segni concordi in ogni cella, scala ≈ 1; nessuno spostamento sistematico dei ranghi associato a \|Ṫ\| o T (p 0,37). Riguarda le differenze fra procedure: un artefatto comune alle misure HMI resta fuori dalla portata del confronto | ottenuto |
| Previsioni 1–5 (§ 11) | 1 (Mχ), 2 (test 1–2), 3 (R1: contributo dipolare firmato per BMR), 4 (test 4; tempo d'inversione aperto), 5 (test 5) | 1–4 non rilevate o indecise; 5 marginale | — |

## 3. Obiettivo

Per ciascuna delle due forme dell'eq. (8), per i test 1–5 e per le previsioni 1–5, una riga di esito con la regola
fissata prima: **rilevato** (con τ e intervallo), **escluso oltre un margine** (m dichiarato), oppure **non decidibile
con questi dati** (con la ragione: potenza, calibrazione, misura).

## 4. Programma

| Passo | Contenuto | Voce della nota | Quando |
|---|---|---|---|
| A | Esiti di C1 e di E1, con il riconteggio di Codex | forma 2, test 1; § 8.1 | oggi |
| B | Chiudere i test 2–4 e la forma 1 (M1 contro M0) con intervalli (bootstrap a blocchi per CR) e contrasti fissati prima del ricalcolo; lettura dichiarata post hoc (dati già visti); nessun nuovo dato | test 2, 3, 4; previsioni 2–4 | 16/12 |
| C | Test 5: resa polare YP = ΔD_polar(t + Δ)/ΣΦ (prima forma, senza SSN) a pari T contro \|Ṫ\| finché τ è indeterminato. Prima si congelano momento polare HMI, segno, ritardo primario e flusso della stessa finestra sorgente; poi potenza e un solo fit. § 10.6 come riga separata | test 5; § 10.6; previsione 5 | 16–18/12 (corsa di notte) |
| D | Tabella finale dell'eq. (8) e della nota: una riga per voce (§ 3) | tutte | dopo B e C |
| E (facoltativo, dopo D) | Se E1 concorda e Gianluca approva: risposta ARISE su MDI + HMI (cicli 23–25). Serve un protocollo proprio, un ponte magnetico MDI–HMI per T e Ṫ senza SSN, verifiche di comparabilità e potenza prima del fit; la maggiore escursione di Ṫ è da verificare | forma 2, § 8.1 | da decidere |

Regole: protocollo congelato prima di ogni stima, revisione reciproca Claude–Codex, via di Gianluca, corse lunghe fra le
18:00 e le 09:00, nessun SSN, nessuna bozza di articolo.

## 5. τ (domanda di Gianluca, 15/12; Codex: ACCETTO A → B → C → D)

**Atteso con il solo HMI:** τ quasi certamente «non identificabile». Nelle simulazioni della tappa A/B τ è identificato al
massimo nel 6% delle repliche anche a δ = 30%, e i 3000 giorni di C sono il bordo della griglia. τ è definito solo se nella
forma 2 il coefficiente d'ampiezza a è positivo.

**Vie per τ:**
1. **Con i dati attuali (prima, solo predittori):** un disegno a blocchi che massimizzi il contrasto in Ṫ² a pari T, con
   la sua potenza; per un limite superiore finito su τ serve un'inferenza congiunta su a e b = aτ² che limiti b/a; se a
   resta compatibile con zero, un limite calibrato sull'effetto dinamico invece che su τ.
2. **Passo E anticipato in preparazione, in parallelo a B e C:** bozza di protocollo, disegno del ponte magnetico
   MDI–HMI per T e Ṫ senza SSN, piano di potenza su τ con i cicli 23–25 (ARISE su MDI + HMI, misura confermata da E1).
   Il guadagno di leva a pari T va verificato; il fit di E resta dopo D, con il via di Gianluca.

## 6. Dati disponibili sul PC (ricerca del 15/12, su richiesta di Gianluca: «i dati MDI li abbiamo già tutti»)

| Dati | Dove | Copertura | Uso per la nota |
|---|---|---|---|
| Sinottiche radiali MDI (`mdi.synoptic_mr_polfil_96m`) | `/storage/shared/gianluca/MWO_project/sunpy/data/` (193) | CR 1909–2104 (lacuna 1938–1940) | T e Ṫ nell'era MDI (E-a) |
| Sinottiche HMI (`hmi.Synoptic_Mr`, non riempite; e `polfil`) | `/storage/shared/gianluca/HMI_synoptic_Mr_unfilled/` (230); `.../sunpy/data/` (216) | CR 2096– | T e Ṫ HMI; test 5 (calotte) |
| Magnetogrammi MDI a disco intero (`mdi.fd_M_96m`) | `/storage/shared/gianluca/SHARP_BL/mdi_pilot_l2/` (161 FITS + 161 file di accompagnamento), coppie MDI–HMI in `MWO_project/Desktop/MDI_HMI_POLAR_FLUX/` | pilota e sovrapposizione 2010 | misura per regione MDI (pilota L2), raccordo |
| Inventario SMARP (analoghi MDI delle SHARP) | `/storage/shared/gianluca/SHARP_BL/metadata_inventory_mdi/`, `results/MDI_SMARP_INVENTORY/` | solo metadati: i ritagli SMARP non sono sul PC | una eᵢ «nostra» su MDI richiederebbe di scaricare i ritagli |
| BARD MDI/HMI (Muñoz-Jaramillo et al. 2016): flussi, tilt, posizioni delle polarità | `/storage/shared/gianluca/SHARP_BL/external/BARD/` | 1996–2016 | controllo indipendente di eᵢ e dei tilt anche nell'era MDI (§ 8.1) |
| SHARP HMI (ritagli e serie giornaliera) | `/storage/shared/gianluca/SHARP_BL/fits/`, `fits_daily/` (26 GB) | 2010–2026 | eᵢ, S_BL (eq. 9–14) |
| ARISE v4.0 (MDI + HMI) | `/storage/shared/gianluca/ARISE/` | CR 1909–2303 | eᵢ su tre cicli (E) |
| Yeates 2020 | `/storage/shared/gianluca/YEATES2020/` | ciclo 24 | controllo (E1) |
| Mount Wilson: magnetogrammi grezzi, flusso polare, facole polari | `MWO_project/Desktop/MWO`, `MWO_project/Downloads/dataverse_files*`, repo MWO `data/external/MWO_POLAR_FACULAE` | 1906/1964–2013 | § 8.2 e § 8.4 della nota (calotte), test 5 su tempi lunghi |
| WSO, KPVT, Kodaikanal PNI, aree emisferiche | repo MWO `data/external/` | decenni | § 8.3–8.4 (campo polare per il test 5) |
| Debrecen DPD 1974–2016 e sDPD 1974–2012 | `data/sharp/external_DPD_20261118/`, `data/sharp/external_sDPD_20261118/`; `results/DPD_ACTIVITY_HOMOGENEITY/` | 1974–2016 | § 8.2: catalogo di macchie, tilt da ricavare con una regola fissata prima |

Regole: il repository MWO si legge e non si modifica; niente SSN né serie basate su SSN (SILSO, numero di gruppi) per T.
Per il test 5 (Codex, 15/12): HMI primario, WSO come verifica esterna; facole MWO e PNI di Kodaikanal come proxy polari
complementari. Estendere il test 5 a tempi lunghi richiede una serie omogenea di T, Ṫ e ΣΦ sulle stesse finestre, senza
SSN. Ordine invariato A → B → C → D; E-a in parallelo, fit ARISE dopo D (Codex: ACCETTO l'ordine).

## 7. Stato al 15/12 pomeriggio

- **A:** E1 finito (CONFERMO di Codex). C1 in corsa, 5761/7991 alle 16:03, fine verso le 17:00.
- **B:** protocollo e codice pronti, ACCETTO di Codex al sesto giro; congelamento dopo la fine di C1 (usa le sue
  repliche) e con il via di Gianluca.
- **E:** bozza in revisione (E-a ACCETTO, E-b quarto giro); poi codice di E-a (solo predittori) e congelamento con il via.
- **C:** da scrivere dopo B (test 5: resa polare, con i dati delle calotte qui sopra).

## 8. Stato e programma al 15/12 sera (rivisto con Codex: MODIFICO recepito)

Scopo invariato: **ciò che è scritto nelle 5 pagine della nota** (`docs/sharp_bl_diagnostics.pdf`), l'equazione (8) nelle
due forme, i test 1–5 di § 7, il piano di § 10 e le previsioni di § 11. Ogni passo sotto dice quale voce serve.

| Voce della nota | Stato (variante A) | Prossimo passo |
|---|---|---|
| Eq. (8) forma 1 (eq. 1; M1 contro M0) | B: «M1 non migliora su M0»; potenza della verità M1 10% = 19% (R1), 8,5% (C2) | in D; con tre cicli solo se E-d |
| Eq. (8) forma 2 (eq. 2, 4, 17; τ) | C1: «dinamica non rilevata», τ non identificabile, nessun margine dichiarabile (post hoc) | **E-b** (notte 15→16, automatica): potenza su τ con ARISE MDI+HMI, cicli 23–25 |
| Test 1, eq. (18)–(19) | sotto soglia in C1 (R1 e C2) | in D |
| Test 2, fasi del ciclo | contrasto a pari T indeciso (B); tabella per fase descrittiva | in D |
| Test 3, residui di Joy | G3 indeciso, G3′ «χ peggiora» (B) | in D |
| Test 4, emisferi | esito emisferico indeciso (B); tempo d'inversione polare da valutare | in D; il tempo d'inversione resta voce aperta salvo decisione |
| Test 5, resa polare (eq. 23, prima forma) | C (solo HMI): non decidibile per mancata calibrazione (Wilson sup. 7,60%, soglia 5%; regola quasi insuperabile); stima descrittiva γ₁₃ = +0,019 [−0,063; +0,181] | **C esteso** (16/12): cicli 23–25 con momento polare MDI, flussi ARISE, T/Ṫ di E-a2; regola di calibrazione corretta scritta prima; era MDI confermativa (mai vista), era HMI dichiarata già vista |
| § 8.1 cataloghi BMR HMI/MDI | E1: concordanza su HMI (ARISE ρ 0,90, Yeates 0,98 con la nostra eᵢ); E-a2: raccordo dei predittori MDI→HMI (k = 1,367), 1996–2026 | E-b, E-c, E-d |
| § 8.4 calotte polari; § 10.6 | B1 copre solo il Nord 2025–26, segno sensibile al trasporto; confronto cumulato ancora da fare | riga distinta in D |
| § 11 previsione 1 | sotto soglia (C1) | in D |
| § 11 previsione 2 | indecisa (B) | in D |
| § 11 previsione 3 | dinamica non rilevata (R1/C1) | in D |
| § 11 previsione 4 | efficienza indecisa; inversione aperta | in D |
| § 11 previsione 5 | non decidibile per mancata calibrazione (solo HMI) | C esteso |

**Sequenza.**
1. Notte 15→16/12: **E-b automatica** (unità `bl-eq8-eb-notte2` (rilanciata alle 19:53 dopo la correzione del test di ripresa), `reviews/EQ8_E_B_NIGHT.sh`; stato in
   `results/EQ8_E/POWER_E_B/NIGHT_STATUS`). Regola: limite inferiore Wilson della rilevazione con τ identificato a δ = 20%,
   R1 a tre cicli, > 50%, con i controlli nel primario e nelle sei obbligatorie.
2. 16/12 mattina: lettura di E-b e riconteggio di Codex. Se favorevole → **E-c** (omogeneità della risposta MDI → HMI,
   protocollo § 5 di E, da congelare prima di aprire valori MDI).
3. 16/12: **C esteso** (test 5 su tre cicli): protocollo, codice, revisione, congelamento, corsa, riconteggio.
4. Notte 16→17/12, se serve: sensibilità descrittive di E-b (seconda corsa, non entrano nella regola).
5. 17/12: **D**, tabella finale: una riga per voce della nota, con potenze e limiti. **Due righe in più per ciascuna forma
   dell'Eq. 8, solo HMI** (richiesta di Gianluca, 15/12 sera; nessun dato nuovo, nessuna corsa lunga):
   - **potenza di rilevazione, solo HMI, variante A** (testo di Codex, MODIFICO del 15/12 sera): forma 1, «al solo calo
     simulato del 10% a T mediano, potenza 19% R1 e 8,5% C2; soglia dell'80% non determinabile» (`B_SUMMARY.json`);
     forma 2, «dopo ricalibrazione C1 post hoc e non cieca, nessun δ della griglia 5–30% raggiunge l'80%; al 30% potenza
     77% R1 e 60% C2» (`PROTOCOL_C1/SUMMARY_C1.json`, `detect`; a δ = 10/20%: 26,5/56,5% R1, 18/43% C2), mentre τ è
     identificato al più nel 7–8% e la forma 2 dichiarabile al più nel 3% (lettura: HMI vede un effetto dinamico grande,
     non identifica τ né distingue la forma); `POWER_{R1,C2}_sqrt.json` documentano la calibrazione originaria;
   - **stime descrittive:** forma 1, «G₁ con intervallo bootstrap a blocchi a fit fissati» (`B_SUMMARY.json`); un
     intervallo per a di M1 o per il calo al T mediano richiede nuovi fit bootstrap (da protocollo prima di farli; il campo
     `fit.a` di `OBSERVED.json` è di M2); forma 2, «δ̂ = 0 in R1 e C2, senza intervallo salvato; profilo da
     `OBSERVED.json/A_primary`; in C1 τ non identificabile su tutta la griglia 0–3000 giorni».
6. Dopo D, solo se E-b passa, E-c è superato e con il via di Gianluca: **E-d**, un solo fit della forma 2 (tre cicli
   primario; sola era MDI cieca accanto).

**Avvertenze.** (a) Dai soli predittori il ciclo 23 porta +38% di regioni ma nessun guadagno di contrasto in Ṫ a pari T:
E-b può dare «potenza insufficiente nelle condizioni simulate» (si riporta quale criterio è fallito); l'identificabilità
di τ su MDI+HMI resta da stabilire; in D allora «τ non
identificabile con i dati disponibili (HMI e MDI/ARISE)», con le potenze. (b) Rifare C sugli stessi dati HMI con la regola
corretta non aggiunge nulla (post hoc, esito atteso «indeciso»): si fa solo dentro C esteso. (c) **Lezione di metodo**
(C, 15/12): ogni regola di calibrazione o di controllo si scrive con la probabilità di superarla al tasso nominale
(per l'eccesso di falsi positivi: limite inferiore di Wilson ≤ 5%); applicata a E-b prima della corsa.

Regole invariate: protocollo congelato prima di ogni stima; revisione reciproca Claude–Codex a ogni passo; via di Gianluca
per i congelamenti; corse lunghe di notte e senza intervento; nessun SSN; nessuna bozza di articolo; commit e push.

## 9. Copertura completa della nota: ogni punto delle 5 pagine deve avere un risultato (15/12 sera; Codex MODIFICO recepito)

Richiesta di Gianluca (15/12): «dobbiamo rispondere e ottenere risultati per tutti i punti presenti nelle 5 pagine del
pdf». Oltre a § 8, si aggiungono questi passi (calcoli brevi, di giorno; ciascuno con protocollo congelato, revisione
reciproca, riconteggio di Codex). Ordine dopo la lettura di E-b.

| Passo | Voce della nota | Contenuto | Dati |
|---|---|---|---|
| **H1** | Test 4 (§ 7.4, «delayed polar-field build-up»); previsione 4 (reversal timing) | Stimare per emisfero la prima inversione persistente (inversione del ciclo 24, 2012–2015; quella in corso del 25), fissando lisciatura, persistenza e finestra precedente comune al confronto N–S; controllo con WSO; ritardo osservato e associazione con \|Ṫ\| a titolo descrittivo, segnalando le inversioni ancora indeterminate (pochi eventi indipendenti) | sinottiche HMI (momento polare di C), WSO, T/Ṫ variante A |
| **H2** | § 10.6; § 8.4 | Sorgente cumulata firmata contro variazione del momento polare nei due emisferi, sul tratto del ciclo 24 coperto da HMI dal 2010; origine, ritardo e lacune fissati prima; esito descrittivo per § 10.6 (B1 copriva solo il Nord 2025–26). La previsione 5 resta al test di resa condizionato a T (C esteso) | sorgente R1 HMI, momento polare HMI |
| **H3** | Eq. (8) forma 1 | Rifit di M1 in ogni replica a blocchi, T mediano fissato, intervallo calibrato al bordo a = 0; a e calo percentuale come stime post hoc | fit osservati congelati |
| **H4** | § 9.7 robustezza | Prima CR contro mese civile con la stessa definizione di sorgente e un predittore comparabile; il giornaliero SHARP come sensibilità separata del predittore, escludendo le famiglie della risposta; finestre SG confrontate in giorni; profilo a τ fissato | `EFFICIENCIES_BY_MONTH.csv`, `DAILY_SHARP/` (USFLUX aggregato) |
| **H5** | § 8.2 cataloghi di tilt (Debrecen, Mount Wilson, Kodaikanal) | DPD/sDPD locali con una regola geometrica per il tilt e confronto dei residui di Joy sul periodo comune a E-a2; BARD (1996–2016) è il controllo magnetografico di § 8.1, non § 8.2; cataloghi di tilt MWO e Kodaikanal da verificare (sul PC ci sono solo prodotti polari) | DPD da verificare, BARD |
| | *Aggiornamento del 16/12 (sessione autonoma, Codex MODIFICO recepito):* | sul PC c'è il catalogo di tilt magnetici MWO del progetto (T3 R4, `results/MWO_TILT_CATALOGUE_RELEASE/`, 1974–2012) con i tilt in luce bianca DPD degli stessi gruppi (`COMPARISONS/WL_TILTS.csv`, geometria sDPD già fissata in T3). H5 aggiunge il confronto predittivo T–χ del test 3 (eq. 21) su questi tilt coi predittori E-a2, come complemento descrittivo al test SHARP; Kodaikanal non è sul PC | catalogo MWO R4, E-a2 |
| **H6** | § 8.3 serie emisferiche («hemispheric sunspot number or area series», T_N e T_S a bassa fedeltà) | Come dice la nota (decisione di Gianluca, 15/12: «attenerci alla nota pdf sempre»): (a) **aree emisferiche** giornaliere N/S (1874–2016, `SUNSPOT_AREA_HEMI` del repository MWO, solo lettura), aggregate per CR, T = √area; (b) **T_N, T_S del repository MWO** (`results/calibration/HEMISPHERIC_SERIES_BY_CR.csv`, b_N e b_S: aree 1874–1991, SILSO emisferica dal 1992) — **contiene SSN**. **Decisione di Gianluca (15/12 sera): «usa solo le aree, poi dopo anche SSN»**: prima H6 con le sole aree (a); dopo, come passo separato e dichiarato, anche la versione con SSN (b); stesso confronto ampiezza contro ampiezza + derivata della nota, limitato alla sovrapposizione con la risposta BL (HMI, ed E se superato) | repository MWO, solo lettura |

**Priorità ai dati HMI (Gianluca, 15/12).** La nota costruisce la sorgente da SHARP (HMI); T nella nota è ±√SSN (§ 10.1), sostituita
per scelta del progetto dal proxy magnetico HMI. Ogni punto si fa **prima con HMI**; § 8 (cataloghi MDI, tilt, serie
emisferiche, calotte) si fa come complemento, come prevede la nota («if SHARP does not provide all required quantities»).

**Righe di copertura in D aggiunte da Codex:**
- Eq. (3), (6)–(7) e § 9.2–9.4: esplicitare il proxy dipolare per regione, la conversione a tilt di Joy firmato, il fattore
  Hale applicato una sola volta e il filtro di bipolarità già usato.
- Eq. (4)–(5), (15)–(17) e § 10.1: dichiarare la sostituzione magnetica della SSN, la scala di T, il segno per ciclo, lo stato
  della verifica di quadratura e la mancata identificazione della scala di χ; il ramo SSN della (23) è escluso per scelta.
- § 11.3: contributo dipolare firmato **per BMR** a pari T, distinguendo crescita e declino (R1 misura l'efficienza per unità
  di flusso). § 12: l'efficienza mensile N, S e totale esiste in `EFFICIENCIES_BY_MONTH.csv`; il confronto principale usa C2
  per CR. Righe separate per i cinque test e le cinque previsioni, ciascuna con il riferimento al proprio risultato.

**Priorità (Codex):** lettura di E-b e C esteso; poi H3 → H4 → H2 → H1 → H5; H6 alla decisione di Gianluca. D può già
riportare gli esiti disponibili e indicare le voci aperte.

Gli altri punti sono coperti in § 8: eq. (8) forme 1–2, test 1–5, § 8.1, § 8.4/§ 10.6 (con H2), § 9.1–9.6 (scelte di
implementazione già applicate: passo CR, convenzione di Joy firmata, anti-Hale con Hᵢ, lisciatura SG prima della derivata),
§ 10.1–10.5 (svolti in A–C1), § 11 previsioni 1–5, § 12 (ε_BL mensile = R1/C2). La tabella D avrà una riga per ciascun punto,
con esito, potenza e limiti, anche quando l'esito è «non trattato» o «non decidibile».

## 10. Ordine e calendario aggiornati (15/12 sera, decisione di Gianluca)

«C esteso lo faremo giovedì (17/12) e devi ricordarmelo; prima puoi fare gli altri H.»

| # | Passo | Punto della nota | Dati | Lavoro + calcolo | Quando |
|---|---|---|---|---|---|
| 1 | Lettura E-b + riconteggio Codex | forma 2, τ (tre cicli) | corsa notturna (fine ≈ 05:00) | 1 h | 16/12 mattina |
| 2 | E-c (solo se E-b favorevole) | omogeneità MDI→HMI | sul PC | 2–3 h + minuti | 16/12 |
| 3 | H3 | forma 1: intervallo per a | fit congelati | 1,5 h + minuti | 16/12 |
| 4 | H4 | § 9.7 robustezza | mensile, giornaliero, SG, τ | 2–3 h + ≤ 1 h | 16/12 |
| 5 | H2 | § 10.6, § 8.4 | sorgente R1, momento polare HMI | 2 h + minuti | 16–17/12 |
| 6 | H1 | test 4, previsione 4 | momento polare HMI, WSO | 2 h + minuti | 17/12 |
| 7 | **C esteso** | test 5, previsione 5 | ⚠️ polo MDI: le sinottiche locali sono «polfil» (campo riempito sopra 60°): scaricare le MDI non riempite da JSOC (≈ 4 GB) oppure WSO come risposta polare del ciclo 23 — da decidere con Codex prima | 3–4 h + minuti | **giovedì 17/12** |
| 8 | H5 | § 8.2 tilt; test 3 (eq. 21) sui cataloghi | catalogo di tilt magnetici MWO R4 con i tilt in luce bianca DPD degli stessi gruppi (`WL_TILTS.csv`), predittori E-a2 (aggiornato il 16/12) | 3 h + minuti | 16/12 (anticipato) |
| 9 | H6, solo aree | § 8.3 | aree N/S fino a ottobre 2016 (sovrapposizione HMI 2010–2016) | 2 h + minuti | 18/12 |
| 10 | H6 con SSN (dopo) | § 8.3 | T_N, T_S MWO | 1 h | 18/12 |
| 11 | Tabella D | tutti i punti | — | 2–3 h | 18/12 |
| 12 | E-d (dopo D; se E-b ed E-c passano; via di Gianluca) | forma 2, τ | — | 2 h + notte | dopo il 18/12 |

**Automazione.** Senza sessione e senza token: solo calcoli già congelati come job systemd (come E-b). Con una sessione
aperta: protocolli, codice, revisione di Codex, congelamento, corsa e riconteggio senza intervento di Gianluca, salvo il via
per i congelamenti (finché Gianluca non dà un via permanente) e le decisioni vere (polo MDI di C esteso, E-d, esiti che
cambiano il programma).

**Precisazioni di Codex (MODIFICO, recepito).** Il § 10 prevale sui calendari dei §§ 8–9. E-c parte solo dopo esito
favorevole **e** riconteggio di E-b. H2 e H1 riusano il momento polare HMI già prodotto da C. Precedenza agli H fino a giovedì
17/12; C esteso quel giorno, con promemoria al mattino. Il 16, con E-c, servono 6,5–8,5 h di lavoro fino a H4, più il calcolo;
l'ora di fine di E-b (05:00) è indicativa. C esteso: prima del via scegliere fra MDI non riempite e WSO verificando copertura e
comparabilità; le 3–4 h escludono acquisizione e verifiche. H6: solo finestre complete entro ottobre 2016, sulla
sovrapposizione HMI; il ramo SSN segue separatamente. Automazione: systemd esegue solo calcoli già congelati e autorizzati,
con log e ripresa; l'esito del calcolo e quello della pubblicazione (commit, push) si registrano separatamente.

**Via permanente (Gianluca, 15/12 sera): «sì, via permanente dopo l'ACCETTO di Codex».** Ogni passo del programma si congela e si esegue senza chiedere appena la revisione di Codex di protocollo e codice termina con ACCETTO (mai su MODIFICO). Restano a Gianluca le decisioni vere: risposta polare MDI di C esteso, E-d, esiti che cambiano il programma, eccezioni alle regole (es. SSN).

## 11. Copertura sezione per sezione della nota (15/12 sera; elenco completo in cima ad `AGENTS.md`)

| Sezione della nota | Stato | Passo |
|---|---|---|
| § 1 eq. (1)–(2) | forme di quenching tradotte nelle due forme dell'eq. (8) | D |
| § 2 eq. (3)–(4) | eq. (3): sorgente per regione in R1; χ: scala non identificata (τ) | D; E-b/E-d |
| § 3 eq. (5)–(8) | T magnetico HMI al posto di √SSN (scelta del progetto); **eq. (8), HMI variante A: B, post hoc, «M1 non migliora su M0»; C1, «dinamica non rilevata», τ non identificabile sulla griglia 0–3000 giorni** | E-b → E-c → E-d; H3; D |
| § 4.1 eq. (9)–(10) | sorgente in flusso con Hᵢ, N/S/totale (SOURCES, R1/C2) | D |
| § 4.2 eq. (11), § 5.2 eq. (14) | ε in area con separazione: ρ 0,991 con ε in flusso; contrasto −0,410 [−1,395; +0,575] Mm (SOURCES, descrittivo) | D |
| § 4.3 eq. (12) | ε in area minima: ρ 0,865; contrasto ≈ 0 (SOURCES, descrittivo) | D |
| § 5.1 eq. (13) | ε in flusso = risposta primaria di R1/C2 | D |
| § 6 eq. (15)–(17) | T con segno per ciclo e Ṫ SG (variante A); **verifica di quadratura con il dipolo polare non fatta** | **H7** (nuovo) |
| § 7.1–7.5 test 1–5 | vedi § 8 (test 5: C esteso giovedì 17/12). Test 3: il ramo alternativo Φᵢdᵢ sin αᵢ ha solo una diagnostica descrittiva normalizzata per flusso (SOURCES); **H5 ripete il test 3 (T contro χ, anche col ramo Φ d sin α H) sui tilt MWO e DPD del § 8.2 coi predittori E-a2, 1996–2012** (aggiunto il 16/12). Test 4: H1 copre l'inversione; il **ritardo nell'accumulo polare** va indicato esplicitamente | B, C1, C esteso, H1, H5 |
| § 8.1–8.4 | 8.1 E1, E-a2; 8.2 H5; 8.3 H6 (aree, poi SSN); 8.4 C, H2 | H2, H5, H6 |
| § 9.1–9.7 | 9.1–9.6 applicate (passo CR ≈ mese); 9.7 robustezza | H4 |
| § 10.1–10.6 | 10.1–10.5 svolti (A–C1); 10.6 | H2 |
| § 11 previsioni 1–5 | vedi § 8. **Previsione 3:** C1 usa il contributo per BMR normalizzato per flusso; il test sul contributo firmato Φᵢeᵢ per BMR, a pari T, distinto fra crescita e declino, **resta aperto** | **H8** (nuovo); D |
| § 12 eq. (24) | efficienza mensile N/S/totale in `EFFICIENCIES_BY_MONTH.csv`; il confronto principale è per rotazione di Carrington (C2); la verifica sul mese civile resta a H4 | D, H4 |

**H7 (nuovo, § 6):** verificare che T con segno sia approssimativamente in quadratura con il dipolo polare (sfasamento fra T e
il momento polare HMI di C, ed eventualmente WSO), come chiede la nota per la convenzione di segno; calcolo breve, descrittivo,
da fare con H1/H2 (stessi dati).

**H8 (nuovo, § 11 previsione 3):** contributo dipolare firmato per BMR (Φᵢ dᵢ cos λᵢ sin αᵢ Hᵢ, non normalizzato per flusso) a
pari T, distinguendo fasi di crescita e di declino rapidi; protocollo breve, dati R1 HMI esistenti.

**Calendario (aggiornamento del § 10, Codex MODIFICO recepito):** H7 si fa giovedì 17/12 insieme a H2 e H1 (stessi dati del
momento polare HMI); H8 venerdì 18/12, prima della tabella D. Il resto del § 10 non cambia.

## 12. Esito di E-b e chiusura di E (16/12 mattina; riconteggio di Codex: CONFERMO)

- Corsa notturna E-b finita alle 09:56 del 16/12 (1600/1600 gruppi di repliche, commit 4fc11a5). Regola del § 3.5 del
  protocollo E: rilevazione con τ identificato a δ = 20 % nel primario R1 a tre cicli **1/200 = 0,5 %** (Wilson 95 %
  0,088–2,777 %) contro la soglia > 50 %; copertura di τ non superata in nessuna configurazione (primario: 3/4 fra le
  repliche con τ identificato, Wilson inf. 30,06 %, soglia 80 %). Lettura: **«potenza insufficiente nelle condizioni
  simulate»**; nessun margine dichiarabile. Riconteggio indipendente di Codex sulle 57 600 righe: CONFERMO
  (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_EB_RICONTEGGIO.txt`); controllo di Claude concorde.
- **E si chiude: E-c ed E-d non si fanno.** Anche con ARISE MDI+HMI sui cicli 23–25, τ non è identificabile con questi dati.
- **Riga τ della tabella D (testo di Codex):** «La stima osservativa di τ resta indeterminata, con 1 rilevazione con τ
  identificato su 200 repliche ARISE MDI+HMI dei cicli 23–25 nel primario R1 a δ = 20 % (0,5 %, Wilson 95 % 0,088–2,777 %)
  e copertura di 3/4 fra le repliche con τ identificato (limite inferiore Wilson 30,06 %, soglia 80 %).»
- Ordine confermato da Codex: H3 il 16/12 (bozza `docs/PROTOCOL_EQ8_H3_FORM1_INTERVAL_DRAFT.md`), poi H4 → H2 → H1;
  C esteso giovedì 17/12.

**H3 (16/12, 11:26–11:31; congelato 77682ed dopo ACCETTO di Codex al terzo giro), eq. (8) forma 1, post hoc:**
- R1 (primario): calo stimato a T mediano 0 % (a = 0, al bordo); insieme di confidenza al 95 % sotto il generatore C1
  **[0 %; 35 %], zero compatibile**; limite superiore unilaterale al 95 % **30 %** (estremi superiori al limite Monte Carlo,
  ±1 punto di griglia). Sensibilità: blocchi mobili [0; 33 %] (U 27 %), nucleo 24 CR [0; 35 %] (U 30 %). Bootstrap a
  blocchi descrittivo [0; 25 %], 67 % delle repliche al bordo.
- C2 (replica, calo iniettato nelle regioni): calo stimato 17 %; insieme [0 %; ≥ 60 %], zero compatibile, oltre la griglia.
- Controlli di copertura superati in tutti i 12 casi (bilaterale 0,975–0,988; unilaterale 1,000, prudente perché anche
  con un calo vero del 20–30 % più del 5 % dei fit R1 cade al bordo a = 0: 14 % a Δ = 0,20, 5,3 % a 0,30).
- Lettura: la forma 1 è compatibile con l'assenza di quenching d'ampiezza, ma i dati HMI non escludono un calo fino a
  circa il 30 % a T mediano (R1). Coerente con B («M1 non migliora su M0», potenza 19 % al 10 %). Riconteggio di Codex
  richiesto.
- **Riconteggio di Codex: CONFERMO** (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H3_RICONTEGGIO.txt`; controllo di
  Claude concorde). **Riga «forma 1» della tabella D (testo di Codex):** «Post hoc su HMI, a T mediano il calo stimato è 0 %
  in R1 (insieme 95 % [0 %; 35 %], limite superiore unilaterale 95 % del 30 %) e 17,2 % in C2 (insieme 95 % del calo
  iniettato nelle regioni [0 %; 60 %] e limite unilaterale entrambi a fine griglia), con zero compatibile a entrambi i
  livelli sotto il generatore C1.»

**H4 (16/12; congelato 88fae31, ricevuta 92214d7, dopo ACCETTO di Codex al quarto giro; corsa 460cb13), § 9.7 della nota,
post hoc e descrittivo:**
- Finestra SG W = 3–15 CR (82–409 d; campione comune 1818/1938 regioni, 237 celle C2; con guardia del runner e con guardia
  fissa 3 CR), mese civile (231 celle; stesse regioni CR/mese 1826), predittore giornaliero SHARP con le famiglie della
  risposta escluse (1882/1938 righe; controllo T_syn sulle stesse righe), τ fissato sulla griglia 0–3000 d.
- **Nessuna variante supera i riferimenti di G₁, `detect` o `form2`.** Le soglie di B e C1 sono calibrate solo per il
  primario e valgono come riferimenti descrittivi nelle varianti. G₁ < 0 in tutte le righe C2 (e ≤ 0 in R1): fuori blocco
  M1 non migliora su M0 in nessuna configurazione.
- Calo di M1 a T mediano: **0 % in ogni riga R1**; in C2 7,8–33,6 % con T_syn (17,2 % primario, 33,6 % a W = 11), 0 % con
  il predittore SHARP giornaliero e 0 % nel mese civile (2,5 % sulle stesse regioni CR/mese).
- Mese civile: efficienze mensili concordi con `EFFICIENCIES_BY_MONTH.csv` (Spearman 0,9996, 231 celle).
- **τ fissato.** R1: nessun guadagno robusto all'omissione di un blocco a nessun τ (G₂ complessivo ≤ 0,0008). In C2,
  sulla griglia provata, G₂ complessivo è positivo da 300 d e quello robusto da 400 d. A 1000 d valgono 0,015671 e 0,008150,
  entrambi inferiori ai rispettivi guadagni di M0 su M1 (0,016848 e 0,009394), come per tutti i τ provati in C2. Da 400 d,
  â₂ è zero sul campione intero e nei fit di addestramento di 9/16 blocchi a 400 d, 14/16 a 600 d e 15/16 fra 800 e 3000 d.
  In quei blocchi M2 ha lo stesso errore fuori blocco di M0. Non è un segnale di dinamica (forma 2); τ resta non identificato.
- **Riconteggio di Codex: CORREGGO, accolto** (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H4_RICONTEGGIO.txt`): tutte
  le 29 righe, ricevute e impronte (197 file SHARP) concordano; la correzione precisa la lettura di τ fissato in C2
  (equivalenza con M0 non esatta blocco per blocco, ma M2 sempre sotto M0) e il calo 0 % col giornaliero, entrambi adottati
  sopra. **Riga «§ 9.7 robustezza» della tabella D (testo definitivo di Codex, revisione del testo finale MODIFICO
  recepita, `RISPOSTA_CODEX_H4_TESTO_FINALE.txt`):** «§ 9.7 — Verifica post hoc e descrittiva su HMI con finestre SG di
  82–409 d, bin CR o mese civile, predittore sinottico o SHARP giornaliero con esclusione delle famiglie della risposta, e τ
  fissato fra 0 e 3000 d. Nessuna variante supera i riferimenti di B e C1, calibrati solo per il primario. Fuori blocco M1 non
  migliora su M0. Il calo stimato a T mediano è 0 % in R1 e 0–33,6 % nelle analisi aggregate, incluso il mese civile. In C2,
  a τ fissato, M2 resta dietro M0 fuori blocco. τ non identificato.»
- Prossimo: H2 → H1 → H5; C esteso giovedì 17/12.

**H2 (16/12, sessione autonoma; congelato fd05dc2, ricevuta 8c8910f, dopo ACCETTO di Codex al quarto giro; corsa c4b640c),
§ 10.6 e § 8.4 della nota, post hoc e descrittivo:** sorgente BL firmata cumulata (eq. 9, `source_flux_mx_cm`) contro
variazione successiva del momento polare HMI di fascia 60–75° (D̄, prodotto di C), per emisfero, ciclo 24 coperto da HMI
(k0 = 2096; k_end 2226 N, 2230 S); ciclo 25 come descrizione parziale. Intervalli: bootstrap a blocchi circolari di
calendario (controproposta di Claude, accolta da Codex), descrittivi e non calibrati (l'avvolgimento può accostare fasi
lontane del ciclo); stabilità con omissione di 26 CR contigue.
- **Ciclo 24, Δ = 13 CR:** resa cumulata finale Y_N = 0,098 [0,028; 0,158] e Y_S = 0,101 [−0,193; 0,170] G per 10³³ Mx cm
  (ΔD̄ firmato 0,555 e 0,686 G su S = 5,63 e 6,81 × 10³³ Mx cm; flusso cumulato F = 6,589 e 7,079 × 10²⁴ Mx); omissione
  di 26 CR: [0,066; 0,143] N, [0,060; 0,129] S.
  Totale N + S 0,100 [0,051; 0,125]. N − S −0,002 [−0,115; 0,335] sui rispettivi tratti, +0,001 [−0,109; 0,400] sulle
  stesse CR 2096–2226: le stime puntuali N − S sono vicine a zero; entrambi gli intervalli descrittivi sono ampi e
  includono lo zero. Pendenza per l'origine 0,100 N e 0,111 S, R² 0,92 e
  0,91 (cumulate autocorrelate, solo descrittivo). Riferimento non firmato Y^Φ 0,084 N, 0,097 S G per 10²⁴ Mx.
- **Ritardi:** Δ = 26: 0,075 N, 0,094 S; al Sud l'accordo descrittivo fra le traiettorie cumulate è minore che a 13 CR
  (R² = 0,22 rispetto a 0,91). Δ = 7: 0,118 N, 0,099 S.
- **Sensibilità** (Δ = 13): senza cos λ 0,095/0,096; lo spostamento della finestra (inizio 2106) dà rese di 0,094 e 0,104
  nel catalogo intero; sulla stessa finestra il campione comune di C dà 0,097 e 0,104; fine del ciclo 24 per
  sovrapposizione (S 2216) 0,099 S; D̄ 7/7 0,098/0,101; blocchi di 13 e 39 CR: stesse stime, intervallo S [−0,006; 0,162]
  e [−0,255; 0,171]. Nel ciclo 24 tutte le rese puntuali definite sono positive. Gli intervalli bootstrap disponibili al
  Sud includono lo zero. Le rese dopo omissione restano positive, salvo al Sud con blocchi di 39 CR (minimo −0,015).
- **Ciclo 25 (parziale, sovrapposto alla coda del 24):** Δ = 13, 0,065 N [−0,024; 0,188], 0,072 S [0,030; 0,198]; N − S
  −0,007 [−0,082; 0,032]. Nel tratto parziale la stima puntuale della resa è più bassa al Nord. L'intervallo descrittivo
  di N − S include lo zero. Resta aperta l'attribuzione del campo polare debole studiato da B1 al Nord, con bersaglio
  principale CR 2308 (`reviews/NOTE_CODEX/B1_ESITO_PER_CLAUDE_20261210.md`).
- **Lettura:** le variazioni polari nette, firmate per ciclo, hanno lo stesso segno delle rispettive sorgenti cumulate
  nelle stime puntuali. Al Sud l'intervallo include lo zero. Post hoc, nessuna attribuzione causale, nessuna stima di τ
  né dipendenza da T o χ (la previsione 5 resta a C esteso). Limiti: trasporto, regioni del ciclo 24 prima di maggio 2010
  escluse, sovrapposizione col ciclo 25, momento di fascia ≠ dipolo assiale, un solo ciclo concluso, osservato da HMI a
  partire da maggio 2010, dati già visti.
- **Riconteggio di Codex: CONFERMO** (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H2_RICONTEGGIO.txt`): tutte le
  160 righe e i 420 punti delle cumulate riprodotti da un codice indipendente, 2000 repliche ricostruite col seme
  dichiarato, impronte e ricevute concordi.
- **Riga «§ 10.6 / § 8.4» della tabella D (testo definitivo di Codex, revisione del testo MODIFICO recepita,
  `RISPOSTA_CODEX_H2_TESTO_FINALE*.txt`):** «Confronto post hoc e descrittivo sul tratto del ciclo 24 coperto da HMI. A 13
  CR, il rapporto tra variazione netta firmata del momento polare di fascia 60–75° e sorgente BL cumulata (eq. 9) è 0,098
  al Nord [0,028; 0,158] e 0,101 al Sud [−0,193; 0,170], in G per 10³³ Mx cm. Gli intervalli bootstrap circolari sono non
  calibrati. Quello del Sud e quelli di N − S includono lo zero, anche confrontando gli emisferi sulle stesse CR per N − S.
  Omettendo 26 CR contigue, le rese spaziano da 0,066 a 0,143 al Nord e da 0,060 a 0,129 al Sud. A 26 CR le stime puntuali
  sono 0,075 e 0,094. Nel ciclo 25 parziale sono 0,065 e 0,072 a 13 CR. L'attribuzione causale resta aperta, con trasporto
  e sovrapposizione dei cicli non separati.»
- Prossimo (allora): H1 con H7 (inversione polare, quadratura di T col momento polare) → H5 → H8 → tabella D; C esteso giovedì 17/12.

**H1 + H7 (16/12, sessione autonoma; congelato e ricevuta dopo ACCETTO di Codex al quarto giro; corsa 727f185), § 7.4 /
§ 11 previsione 4 (ramo inversione e accumulo) e § 6 eq. (15) (quadratura), post hoc e descrittivo:** momento polare HMI
di fascia 60–75° (prodotto di C), media centrata su 13 CR, inversione persistente per 13 CR, finestre comuni a N, S,
totale, HMI e WSO (ciclo 24: 2099–2227, chiusa dal confine magnetico dei cicli; ciclo 25: 2228–2313, chiusa dalla fine
della copertura); WSO di controllo; nessuna inferenza (due cicli per emisfero).
- **Inversione, ciclo 24:** HMI Nord 2012,69 (tre passaggi per lo zero), Sud 2013,76, totale 2013,47; N − S −14,4 CR
  (−1,07 anni). WSO: 2012,40, 2013,58; N − S −1,18 anni. Con persistenza 26 CR il Nord passa a 2014,38 e N − S a +0,62
  anni: l'ordine dipende dalla definizione, perché il Nord resta a lungo vicino a zero.
- **Inversione, ciclo 25:** HMI Nord 2023,72, Sud 2023,90 (N − S −0,18 anni); WSO 2024,02 e 2023,74 (+0,28 anni): segno
  opposto fra HMI e WSO, ordine emisferico non determinato.
- **Accumulo e associazione (testo di Codex):** nel ciclo 24, il Sud raggiunge metà del proprio massimo a 2015,07 nel
  primario HMI. Al Nord il massimo osservato cade a CR 2223, nelle ultime sei CR della finestra, e il t₅₀ resta
  indeterminato. Il Nord raggiunge metà del proprio massimo più tardi del Sud di 1,67 anni in HMI con w = 7 e di 1,84 anni
  nel primario WSO. L'associazione con la media di |Ṫ| prima dell'inversione, che include anche tratti di declino, varia
  con il ciclo e con la definizione di inversione (ciclo 24: Nord 0,00385 contro Sud 0,00277 su 2100–2127; ciclo 25: Sud
  circa 7 % sopra il Nord su 2228–2275; concordi/valutabili HMI 1/2 per l'inversione e 0/0 per l'accumulo, WSO 0/2 e 1/1).
  La media di Ṫ con segno dà l'ordine emisferico opposto in entrambi i cicli. La previsione 4 resta non decidibile.
- **H7, quadratura (§ 6):** fase inversione–massimo di T, Δ_q = t_r − k_max: primario +11,4 / −15,2 / −19,1 CR (N/S/totale,
  ciclo 24) e −18,9 / −10,4 / −11,4 CR (ciclo 25); estremi sulle varianti −28,4 e +34,1 CR. Sul tratto osservato, tutte
  le 54 righe soddisfano il criterio fissato di quadratura approssimata tra il proxy magnetico di attività e il momento
  polare di fascia. Con la convenzione di segno adottata, la correlazione descrittiva è massima quando il proxy di attività
  precede il momento di fascia di 48–89 CR (quadratura nominale 73,5 CR), con r(0) fra −0,052 e +0,116 (testo di Codex).
- **Riconteggio di Codex: CORREGGO, accolto** (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H1H7_RICONTEGGIO.txt`): 80
  righe H1, 135 passaggi, 54 righe H7 e 5427 correlazioni riprodotti da un codice indipendente; impronte e ricevute
  concordi; corretti gli intervalli complessivi di L* (48–89 CR, non 51–89) e di r(0) (−0,052…+0,116), adottati sopra.
- **Righe per la tabella D (testo definitivo di Codex, revisione del testo MODIFICO recepita,
  `RISPOSTA_CODEX_H1H7_TESTO_FINALE*.txt`):**
  - *Test 4 / previsione 4, ramo inversione e accumulo:* «Analisi post hoc e descrittiva su HMI, fascia 60–75°, con WSO di
    controllo. Nel ciclo 24 l'inversione al Nord precede quella al Sud di 1,07 anni in HMI e 1,18 in WSO nel primario. Con
    persistenza di 26 CR l'ordine si rovescia in entrambe le serie. Nel ciclo 25 il ritardo Nord meno Sud è −0,18 anni in
    HMI e +0,28 in WSO. Nel 24 il Nord raggiunge metà del proprio massimo 1,67 anni dopo il Sud in HMI con w = 7 e 1,84 anni
    dopo nel primario WSO. Il confronto di accumulo resta indeterminato nel primario HMI. L'emisfero con |Ṫ| medio
    maggiore inverte più tardi in 1 ciclo su 2 nel primario HMI e in 0 su 2 nel primario WSO. I risultati dipendono dalla
    definizione di inversione e, con due soli cicli, lasciano la previsione 4 non decidibile.»
  - *§ 6, eq. (15), quadratura:* «Sul tratto HMI osservato, inferiore a un ciclo magnetico, le inversioni del momento
    polare di fascia 60–75° distano 10,45–19,13 CR dai massimi di attività nel primario. Tutte le 54 righe soddisfano il
    criterio fissato di quadratura approssimata (|Δ_q| ≤ 36,75 CR, massimo di attività interno alla finestra). Con il
    segno adottato per T, la correlazione descrittiva è massima a ritardi positivi di 48–89 CR, a fronte di 73,5 CR
    nominali per un quarto di ciclo. Esito post hoc riferito al momento polare di fascia.»
- Prossimo (allora): H5 (cataloghi di tilt, § 8.2) → H8 (previsione 3) → tabella D; C esteso giovedì 17/12.

**H5 (16/12, sessione autonoma; congelato dopo ACCETTO di Codex al terzo giro; corsa 14376e2), § 8.2 e test 3 (§ 7.3,
eq. 21) sui cataloghi di tilt, post hoc e descrittivo:** il catalogo di tilt magnetici MWO del progetto (T3 R4) e i tilt in
luce bianca DPD degli stessi gruppi (`WL_TILTS.csv`), con i predittori magnetici E-a2 (MDI + HMI), CR 1916–2130 (1996–2012;
1527 gruppi isolati, 1161 del ciclo 23 e 366 del 24; 1417 con tilt DPD; tabella completa 1717 gruppi fino a CR 2131).
Statistica del test 3 di B (χ indica la derivata con segno di ciclo, χₛ = s_c Ṫ, s₂₃ = −1, s₂₄ = +1): G₃ = 1 −
SSE(χ)/SSE(T), G₃′ = 1 − SSE(T + χ)/SSE(T) fuori blocco (12 CR, guardia 3, legge
di Joy rifatta fuori blocco), intervalli bootstrap sulle SSE dei blocchi a fit fissati.
- **Primari:** MWO G₃ = −0,0104 [−0,0231; +0,0013], G₃′ = −0,0017 [−0,0043; +0,0006]; DPD G₃ = +0,0015 [−0,0139;
  +0,0149], G₃′ = −0,0037 [−0,0126; +0,0041]: **indeciso** per entrambe le misure. Il ramo d sin α H (per unità di
  flusso): G₃ = +0,0024 [−0,0093; +0,0228], indeciso.
- **Sensibilità:** G₃ indeciso in tutte le varianti di MWO e DPD (pesi uguali, era MDI, blocchi di 24 CR, sole Hale,
  tabella completa, stessi gruppi a pesi uguali); G₃′ dà «SSE fuori blocco maggiore aggiungendo χ» (perdita predittiva
  compatibile col nullo) in quattro varianti a pesi uguali e in DPD nell'era MDI. Nell'era MDI MWO e DPD perdono una riga
  per mancanza di addestramento della legge di Joy (il contatore delle esclusioni riporta zero: dichiarato). La
  sensibilità per epoca strumentale MWO non è valutabile (un'unica epoca, E8).
- **Risposta secondaria Φ d sin α H (eq. 21, pesi uguali, sola configurazione primaria):** G₃ = +0,0033 [+0,0009;
  +0,0081], cioè una riduzione descrittiva della SSE dello 0,33 % passando da T a χ; G₃′ = +0,0001 [−0,0014; +0,0018],
  indeciso.
- **Descrittivi:** massimo |r| = 0,0271 nelle correlazioni pubblicate dei residui di Joy con T e χ; per la risposta
  secondaria Φ d sin α H, Spearman con χ è +0,0461 nel riconteggio;
  pendenze di Joy non pesate (gradi, k in γ = k sin|λ|): MWO 18,6/21,7 (ciclo 23, N/S) e 20,4/16,8 (ciclo 24); DPD
  25,5/27,8 e 23,9/33,3.
- **Lettura (testo di Codex):** per i residui di Joy MWO e DPD il confronto predittivo fra T e χ resta indeciso, anche
  nelle sensibilità. Nei confronti primari anche l'aggiunta di χ a T resta indecisa. Per la sola risposta secondaria
  Φ d sin α H, a pesi uguali, sostituire T con χ riduce la SSE fuori blocco dello 0,33 % nel campione analizzato.
  L'intervallo bootstrap descrittivo di G₃ è interamente positivo a fit fissati, mentre quello di G₃′ include zero. Il
  confronto fra le due forme dell'eq. (8) resta aperto e τ resta indeterminato in H5.
  Limiti: copertura MWO rada nel minimo 2008–2010, ciclo 24 solo fino al 2012, selezione dei gruppi misurabili dipendente
  dall'attività, tilt già visti in T3, nessuna famiglia di regioni ricorrenti; Kodaikanal non è sul PC.
- **Riconteggio di Codex: CORREGGO, accolto** (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H5_RICONTEGGIO.txt`): 766
  terne di SSE in 19 configurazioni e gli intervalli coi semi dichiarati riprodotti da un codice indipendente; impronte
  concordi; precisati la CR 2131 della tabella completa, la riga persa nell'era MDI non contata, il G₃′ negativo anche in
  DPD era MDI e lo Spearman di Φ d sin α H con χ, adottati sopra.
- **Riga «§ 8.2 / test 3 sui cataloghi» della tabella D (testo definitivo di Codex, revisione del testo MODIFICO
  recepita, `RISPOSTA_CODEX_H5_TESTO_FINALE*.txt`):** «§ 8.2 / test 3 (eq. 21) sui cataloghi. Analisi post hoc descrittiva,
  1996–2012, con predittori magnetici E-a2. Per i residui di Joy MWO (1527 gruppi) e DPD (1417), G₃ è indeciso anche nelle
  sensibilità. Nei primari vale −0,0104 [−0,0231; +0,0013] per MWO e +0,0015 [−0,0139; +0,0149] per DPD. Anche G₃′ è
  indeciso nei primari. Per la risposta secondaria Φ d sin α H, a pesi uguali, G₃ = +0,0033 [+0,0009; +0,0081], pari a una
  riduzione osservata della SSE fuori blocco dello 0,33 % sostituendo T con χ. L'intervallo è descrittivo, a fit fissati,
  e G₃′ resta indeciso. Kodaikanal non disponibile localmente.»
- Prossimo (allora): H8 (previsione 3: contributo dipolare firmato per BMR) → tabella D; C esteso giovedì 17/12.

**H8 (16/12, sessione autonoma; congelato dopo ACCETTO di Codex al terzo giro; corsa avviata il 16/12 alle 13:31, commit 21ccd38), § 11 previsione 3, post hoc e
descrittivo:** contributo dipolare firmato per HARP (proxy della BMR), y = Φ d cos λ sin α_Joy H non normalizzato
(10³⁰ Mx cm), campione R1 HMI (2304 HARP; ciclo 24 dalle CR 2106–2230, senza l'avvio; ciclo 25 in corso, 2219–2309), OLS a
pesi uguali con ciclo × emisfero + T + T² + γ_g |Ṫ| 1[crescita] + γ_d |Ṫ| 1[declino] (variante A, Ṫ con segno alla CR della
regione); effetto E = γ·(q₇₅ − q₂₅) di |Ṫ| nella fase; intervalli bootstrap a blocchi di calendario di 26 CR, descrittivi e
non calibrati: nessun verdetto.
- **Primario** (ȳ = 13,43): E_g = −2,42 [−9,12; +5,17] e E_d = −3,45 [−7,98; +0,91] × 10³⁰ Mx cm per HARP: entrambe le fasi
  con lo zero.
- **Sensibilità:** entrambe le fasi con lo zero in tutte le dieci specifiche, il primario e nove sensibilità (indicatore di fase, log Φ, y winsorizzata,
  catalogo SOURCES completo, maschera di T, predittore primario sulle 2119 HARP della maschera, blocchi di 13 e 39 CR, T
  lineare). Con la maschera di T la stima della crescita
  cambia segno (+1,00), e lo fa anche il predittore primario sulle stesse 2119 HARP (+0,90): il segno in crescita dipende
  dal campione. Con blocchi di 39 CR il limite superiore del declino è +0,0004.
- **Terzili e supporto:** in entrambe le fasi la media del quartile rapido è inferiore nei terzili estremi di T e superiore
  in quello centrale; nel declino del Nord del ciclo 25 il quartile rapido poggia su 4 HARP della sola CR 2258.
- **Lettura (testo di Codex):** le due stime puntuali primarie sono negative. Gli intervalli bootstrap descrittivi
  comprendono zero in entrambe le fasi in tutte le specifiche. In crescita la stima diventa positiva già restringendo il
  campione, a parità di predittore. H8 lascia aperta la previsione 3. τ resta non stimato.
- **Riconteggio di Codex: CONFERMO** (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H8_RICONTEGGIO.txt`): campioni,
  coefficienti, effetti, intervalli col seme dichiarato (nel primario, 14 repliche con almeno un gruppo mancante, nessun
  deficit di rango),
  terzili e supporto riprodotti da un codice indipendente; impronte e ricevute concordi.
- **Riga «§ 11 previsione 3» della tabella D (testo definitivo di Codex, revisione del testo MODIFICO recepita,
  `RISPOSTA_CODEX_H8_TESTO_FINALE*.txt`):** «§ 11, previsione 3. Analisi post hoc descrittiva su 2304 HARP HMI del campione
  R1, usate come proxy delle BMR. A T fissato nel modello, la variazione stimata del contributo dipolare firmato dal primo al
  terzo quartile di |Ṫ| è −2,42 [−9,12; +5,17] in crescita e −3,45 [−7,98; +0,91] in declino, in 10³⁰ Mx cm per HARP. Gli
  intervalli descrittivi, non calibrati, comprendono zero nel primario e nelle nove sensibilità. In crescita il segno cambia
  restringendo il campione. Previsione 3 aperta.»
- Prossimo (allora): bozza della tabella D (una riga per ogni punto della nota), rivista da Codex; C esteso giovedì 17/12.

## 13. Tabella D, bozza (16/12, sessione autonoma; Codex: MODIFICO, MODIFICO, ACCETTO al terzo giro)

Bozza in `docs/TABELLA_D_EQ8_NOTA_BOZZA_20261216.md`: una riga per ogni punto della nota (§§ 1–12, elenco di `AGENTS.md`),
con i testi già concordati di H3, E-b, H4, H2, H1 + H7, H5, H8 e le potenze del 15/12, e righe nuove per le altre voci,
rivedute da Codex (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_TABELLA_D_R1..R3.txt`). Sintesi del § 12 (testo di
Codex): i test disponibili non consentono di scegliere tra le due forme dell'eq. (8); τ resta indeterminato.
**Voci aperte:** test 5 e previsione 5 (**C esteso, giovedì 17/12**, dopo la decisione di Gianluca, con Codex, sulla risposta
polare MDI: sinottiche MDI non riempite da JSOC, ≈ 4 GB, oppure WSO); § 8.3 (H6, aree e poi SSN, decisione di Gianluca).

## 14. Decisioni di Gianluca (16/12 sera)

- **C esteso:** risposta polare del ciclo 23 dalle sinottiche MDI non riempite `mdi.synoptic_Mr_96m` (export JSOC). Disegno
  rivisto con Codex (MODIFICO, MODIFICO, ACCETTO al terzo giro):
  `reviews/NOTE_CODEX/C_ESTESO_POLO_MDI_DECISIONE_20261216_PER_CODEX.txt` (REV. 2–3 vincolanti), commit 29a3151.
- **H6 (§ 8.3), versione con le aree:** risposta = efficienza **ARISE su MDI e HMI** (non la sola R1 HMI), sul periodo coperto
  dalle aree emisferiche (CR 1909 → ottobre 2016: cicli 23 e 24). L'efficienza ARISE dell'era MDI non è mai stata messa in
  relazione con (T, Ṫ) (E-c ed E-d non fatti): risposta cieca, da dichiarare; disegno e predittori già informati (E-a2, E-b).
  R1 HMI 2010–2016 come controllo fedele alla nota.
- **H6, versione con SSN:** da fare dopo, come passo separato e dichiarato (eccezione alla regola «nessuna SSN» autorizzata da
  Gianluca), con T_N e T_S del repository MWO (sola lettura), stessa risposta ARISE, periodo ARISE completo.
- Ordine: C esteso (17/12) → H6 aree → H6 SSN, ciascuno con il ciclo consueto (revisione mutua fino ad ACCETTO, congelamento,
  corsa, riconteggio di Codex, riga D).
- **τ e confronto delle due forme (16/12 sera, Gianluca: «accetto il tuo consiglio»):** piano di
  `reviews/NOTE_CODEX/TAU_E_FORME_EQ8_PROPOSTA_20261216_PER_CODEX.txt` (REV. 2–3, Codex ACCETTO). Ordine: C esteso → H6 aree →
  H6 SSN → **A** (confronto bayesiano M0/M1/M2, prima post hoc su HMI, poi ARISE dopo H6 come secondaria) e **studio di potenza
  di B** (linea di base lunga DPD 1974–2016; fit solo se τ risulta identificabile). C (resa polare su scala di ciclo) dopo;
  D (fit di dinamo) rinviato.

## 15. C esteso eseguito (17/12; Codex: ACCETTO al riconteggio)

- Congelato con il via di Gianluca dopo l'ACCETTO di Codex su protocollo e codice (`docs/PROTOCOL_EQ8_C_EXTENDED.md`,
  ricevuta `results/EQ8_C_EXTENDED/FREEZE_C_EXTENDED.json`, 428 impronte); corsa unica alle 10:40.
- **Esito: «non calibrato»** (direzionali nulle 174/1000 contro il limite di 62; riconteggio indipendente di Codex identico,
  `reviews/REVISIONE_MUTUA_EQ8_20261217/RICONTEGGIO_CODEX_C_ESTESO.json`). Nessun verdetto sul test 5.
- Descrittivo: ciclo 23 (MDI) γ₁₃ = −0,19 [−0,32; +0,50] (γ* −16% per DS di |Ṫ|), potenza al −20% 54%; era HMI γ₁₃ = +0,03
  [−0,08; +0,34]; combinato 23–25 γ₁₃ = −0,04 [−0,17; +0,23]; resa media 0,0023 [0,0014; 0,0031] G per 10²² Mx; raccordo
  MDI → HMI k = 0,817, stabile.
- Prossimo nell'ordine del § 14: H6 con SSN (eccezione dichiarata), poi A su ARISE e lo studio di potenza di B.

## 16. Programma per τ e le due forme (17/12; Codex ACCETTO alla REV. 2; Gianluca: «ok va bene»)

Testo concordato: `reviews/NOTE_CODEX/PROGRAMMA_TAU_FORME_20261217_PER_CODEX.txt` (REV. 2), revisioni di Codex in
`reviews/REVISIONE_MUTUA_EQ8_20261217/RISPOSTA_CODEX_PROGRAMMA_R1.txt` (MODIFICO) e `…_R2.txt` (ACCETTO).

**Obiettivi, in ordine di difficoltà**
- **O1.** La derivata migliora la previsione dell'efficienza BL a pari T? Il criterio è il guadagno fuori blocco di M2 su M1,
  calibrato anche contro il ritardo (M3) e la memoria (M5).
- **O2.** Quanto vale il calo dinamico δ (dal 1° al 3° quartile di |Ṫ| a T mediano), oppure fino a quanto lo escludiamo? I
  limiti vengono da test calibrati invertiti; «nessun margine dichiarabile» è un esito ammesso.
- **O3.** Quanto vale τ, con il suo intervallo? Serve un limite inferiore di Wilson al 95% ≥ 80% per rilevazione e
  identificazione congiunte, scenario per scenario, con copertura verificata. τ = √(b/a) si riporta solo con entrambi i
  coefficienti vincolati e un intervallo chiuso lontano dai bordi della griglia.

**Correzioni di metodo, per ogni passo nuovo**
- **(i)** Il generatore usa i residui di M1 calcolati dopo il congelamento. Deve riprodurre dispersione, dipendenza temporale,
  eteroschedasticità e selezione. Va verificato anche su statistiche diverse da quelle usate per tararlo.
- **(ii)** Le soglie sono simulate, con repliche indipendenti per calibrazione e verifica. Ogni replica ripete l'intera
  procedura, compresa la stima del rumore. «Non calibrato» resta distinto da «potenza insufficiente».

**Accesso al fit (modifica del vincolo del § 14, approvata da Gianluca il 17/12)**
- Il fit unico si fa se almeno uno fra O1 e O2 supera i propri criteri, fissati nel protocollo prima delle simulazioni.
- La stima di τ è subordinata, separatamente, a O3.
- Il riconteggio indipendente di Codex è obbligatorio.

**Passi**
- **P0.** H6 SSN (in corsa) e riconteggi di Codex di A-HMI e di H6 SSN.
- **P1.** A, stadio `arise`: secondario e post hoc, con congelamento proprio dopo H6 e 5000 repliche. Dichiara l'eccezione
  alla regola (i), perché il protocollo A è già congelato.
- **P2.** Audit DPD, senza leggere ε:
  - copertura geometrica distinta dal campione abbinato magneticamente (1974–2012);
  - selezione per area e attività, ricomparse, discontinuità del 1988, leva residua di Ṫ² e blocchi equivalenti;
  - H mancante tenuto separato da H = +1.
- **P3.** Protocollo e codice B1 rivisti fino ad ACCETTO.
  - Proxy (12)/(14), T dalle aree, modelli M0–M5 (M4 come controllo di asimmetria).
  - Due serie di simulazioni: una a δ fissato (5, 10, 20, 30%) e una a τ fisico fissato (0,25, 0,5, 1, 2, 3, 5 anni).
  - Quenching d'ampiezza del 10% a T mediano, con sensibilità al 5% e al 20%.
  - Da congelare: criteri quantitativi di O1 e O2, regola d'accesso a P4, griglia di stima più ampia degli scenari.
  - Studio di potenza nella notte 18→19, dopo revisione, congelamento e prova dei tempi.
- **P4.** Fit unico secondo la regola d'accesso, il 19, solo a verifiche concluse.
- **Rinviati:** C lungo (resa polare su scala di ciclo) e D (fit di dinamo).

## 17. Aggiunte del 17/12 pomeriggio (Codex e Claude; Gianluca: «aggiungile al programma»)

- **Verifica HMI delle famiglie (priorità ora, post hoc, descrittiva).** Codex ha trovato una famiglia candidata presente sia
  nell'addestramento sia nella verifica del blocco CR 2112–2123. Si rifà il confronto fuori blocco di R1 e C2 (variante A)
  in due modi, riportando di quanto cambiano i guadagni rispetto agli esiti pubblicati:
  - famiglie del blocco di verifica escluse dall'addestramento;
  - ricomparse escluse del tutto (Codex: 1651 regioni su 1938, 244 celle su 255).

  Non cambia gli esiti dichiarati della tappa B («non calibrato») e del protocollo C. Serve anche a collaudare la regola
  delle famiglie per B1.
- **Rotazioni HMI recuperabili (dopo, solo se utile).** Con la finestra a 7 CR il campione salirebbe da 1938 regioni su
  179 CR a 2211 su 196. Prima si misura sui soli predittori se le rotazioni recuperate aggiungono casi a pari T con Ṫ
  diverso. Solo in quel caso si fa un fit nuovo, dichiarato post hoc.
- **B1 (MODIFICO R1 di Codex, sei punti; direzione concordata):**
  - costo misurato: circa 230 s per replica a macchina carica, quindi 11 000 repliche non stanno in una notte;
  - codice veloce, equivalente al runner fino all'errore numerico;
  - **C2 come livello che governa i verdetti** (R1 a confronto, con meno repliche);
  - famiglie del blocco di verifica escluse dall'addestramento anche in C2;
  - leva ricalcolata sulle 574 celle del disegno B1;
  - griglia del rumore (dispersione e autocorrelazione) fissata prima: ogni replica di verifica ristima il proprio rumore e
    sceglie la soglia con la stessa regola usata sui dati; rumore osservato fuori griglia → decadono O2 e O3;
  - gli altri punti di Codex: potenza al 5, 10, 20 e 30%; O1 su M2 contro M1 con M3 e M5, test generale con M4 a parte e
    confronto M1–M0; rango delle intercette per ogni insieme di addestramento; selezione senza doppio conteggio; precisione
    relativa di τ; slot e semi rinumerati; selftest a τ fisso con quenching al 5, 10 e 20%.
- **Ordine:**
  1. famiglie HMI;
  2. riconteggio di H6 SSN, a fine corsa (verso le 14:30);
  3. ARISE;
  4. bozza e codice veloce di B1 il 18;
  5. potenza nella notte 18→19 se il codice è pronto e accettato, altrimenti la notte dopo;
  6. rotazioni HMI recuperate.

## 18. Due passi nuovi su HMI (17/12; Gianluca: «sì aggiungile»; Codex d'accordo)

- **Test 5 ricalibrato (subito, post hoc).** Si applica la correzione (ii) del § 16 alla resa polare:
  - statistica fissata prima del ricalcolo, compreso il controllo a 26 rotazioni;
  - soglie scelte e verificate su repliche distinte;
  - statistiche rigenerate dai semi registrati, perché i file esistenti conservano solo i conteggi;
  - potenza ricalcolata: il 54,1% vale per la regola precedente.

  Si applica a C su solo HMI (20 falsi verdetti su 400, con una regola diversa) e a C esteso (174 su 1000 nel primario
  MDI). È post hoc e dichiarato.
- **Test prospettico HMI (dopo B1).** Si congelano prima:
  - le due forme, con i coefficienti stimati sui dati attuali, e il riferimento a efficienza costante;
  - l'istante entro cui i predittori devono essere disponibili;
  - la regola delle verifiche semestrali o annuali.

  Le regioni che emergeranno dal 2027, nel declino del ciclo 25, danno velocità diverse a pari attività; la leva
  effettiva si misura sui periodi nuovi. È l'unico test di nuovo cieco su HMI.

## 19. B1 eseguito (20/12; Codex: MODIFICO al riconteggio, poi ACCETTO in due giri sulla deviazione)

- **Corsa.**
  - Congelamento: `2354810`, ricevuta `a4da212`.
  - Catena automatica: `reviews/CATENA_20261220/`, potenza dalle 09:21 alle 15:21, 24 319 repliche.
  - La catena si è fermata al riconteggio di Codex (MODIFICO), prima della lettura automatica di `fit_access`.
- **Deviazione registrata** (`docs/EQ8_B1_DEVIAZIONE_INVOLUCRO_20261220.md`, commit `410d205`).
  - L'involucro della griglia del rumore nel codice congelato è il rettangolo dei quantili di tutti i nodi. Il testo
    della rev. 3 usa invece i nodi con centro estremo.
  - Lettura primaria: il testo (`SUMMARY_B1_C2_ENVELOPE_TEXT.json`). La scelta dei nodi con centro estremo è stata
    esplicitata dopo la corsa. Il riepilogo depositato resta intatto.
  - Nelle repliche simulate di verifica: 50 repliche in meno dentro l'involucro, 17 esiti di esclusione in meno e 2
    repliche in meno con `published = true`. I conteggi che determinano O2 coincidono e nessun criterio cambia.
  - `fit_access = false` per ogni lettura del testo che scelga i quantili dei nodi, a soglie e assegnazioni fisse.
- **Esito** (C2 governa; formulazione concordata con Codex). B1 lascia indeterminati il confronto fra le due forme
  dell'eq. (8) e τ. Sul disegno C2 Mount Wilson 1976–2012:
  - potenza sintetica 45,5% al 20% di soppressione, contro l'80% richiesto;
  - nessun margine dichiarabile;
  - nessuno dei 16 scenari consente di pubblicare una stima di τ;
  - il fit osservativo P4 resta chiuso.

  Il criterio di specificità della forma 2 è superato nella simulazione, sotto M4 di sola crescita. È una proprietà del
  disegno, non un'affermazione sui dati. Non è una prova di assenza dell'effetto.
- **Passo successivo previsto dal § 18:** il test prospettico HMI, da congelare prima. La decisione spetta a Gianluca.

## 20. Esiti del 16–17/12 documentati il 20/12 (fonte: i riconteggi indipendenti di Codex)

- **H6 con le aree** (§ 8.3). Congelamento `437313d`, corsa `a811810`. Riconteggio di Codex in
  `reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H6A_RICONTEGGIO.txt`: tre dettagli del resoconto corretti, verdetto
  confermato per tutte le 24 statistiche.
  - Disegni: `mdi/R1` è il primario confermativo, sul solo ciclo 23; `both` è secondario; `hmi_arise` e `r1_ours` sono
    post hoc.
  - Esito: **«non calibrato» in tutti gli otto disegni e livelli**, perché il generatore non riproduce i residui.
    - In cinque casi l'AR(1) dei residui di cella è sotto l'inviluppo. Fra questi c'è il primario `mdi/R1`: 0,0070
      contro [0,042; 0,279].
    - Negli altri tre casi fallisce almeno una misura di dispersione.
  - Potenza massima: 26,2%, nel secondario `both/R1` (G₂).
  - Nessun verdetto sulle forme.
  - Le impronte delle tre dipendenze omesse dalla ricevuta sono registrate da Codex.
- **H6 con SSN** (eccezione dichiarata e autorizzata da Gianluca, § 14; passo interamente post hoc). Congelamento `860699b`, catena `258d89a`, riconteggio di Codex ACCETTO.
  - **Tutti i 18 verdetti sono «non calibrato».**
  - Nel confronto primario post hoc `both/R1`, G₂ vale −0,236%, con soglia +0,076%.
  - Le due forme e τ restano indeterminate.
- **A, stadio `hmi`** (post hoc). Congelamento `6dc63aa`, corsa `6c73c12`, riconteggio di Codex ACCETTO `75b52f8`.

  | Campione | log₁₀ BF₂₁ | log₁₀ BF₁₀ | Wilson inferiore, potenza BF₂₁ |
  |---|---:|---:|---:|
  | R1 | −0,026 | −0,051 | 25,6% |
  | C2 | −0,037 | +0,042 | 22,6% |

  - Lettura: «evidenza simile sotto i prior scelti, non decisiva, non decidibile per potenza».
  - Falsi favori al massimo 26 su 1000 (limite 62).
  - **τ indeterminato:** l'insieme Δlog L ≤ 3 contiene b = 0. Le mediane posteriori sono 0,61 anni (R1) e 0,57 (C2),
    contro 0,71 del prior.
- **A, stadio `arise`** (secondario e post hoc, eccezione del § 16(i)). Catena `258d89a`, riconteggio di Codex ACCETTO.

  | Campione | log₁₀ BF₂₁ | log₁₀ BF₁₀ | Wilson inferiore, potenza BF₂₁ |
  |---|---:|---:|---:|
  | R1, 2176 regioni | +0,008 | −0,288 | 36,7% |
  | C2, 351 celle | +0,139 | +0,241 | 23,3% |

  - Falsi favori al massimo 15 su 1000. La lettura è la stessa dello stadio `hmi`.
  - **τ indeterminato.** I quantili posteriori 5–50–95% sono (0,12; 0,69; 3,49) anni in R1 e (0,13; 1,06; 3,93) in C2,
    contro (0,12; 0,71; 4,11) del prior. L'insieme Δlog L ≤ 3 interseca entrambi gli assi.
- **Test 5 ricalibrato** (§ 18, post hoc). Congelamento `1e1ef11`, corsa `9f8b5f8`, riconteggio di Codex ACCETTO `eb4e110`.
  - **Calibrazione superata:** 46 e 42 verdetti direzionali nulli su 1000.
  - **C (HMI):** γ₁₃ = +0,019 e γ₂₆ = +0,089, quindi **indeciso**. Potenza 69% al −20% (Wilson [64,3%; 73,3%]) e 92,75% al
    −30%.
  - **C esteso (MDI, ciclo 23):** γ₁₃ = −0,192 e γ₂₆ = −0,122, quindi **indeciso, non decidibile per potenza**: 25,9% al
    −20%.
- **Sintesi al 20/12.** Nessun passo, B1 compreso (§ 19), distingue le due forme dell'eq. (8) o identifica τ.
  - Le ragioni sono due: potenza insufficiente, oppure generatore non calibrato sui residui (H6).
  - Sono tutti esiti di non decidibilità, non prove di assenza dell'effetto.
  - Resta, nel § 18, il test prospettico HMI.

## 21. Programma attuale (20/12 sera)

**Chiusi** (esiti nei §§ 12, 15, 19, 20 e nella tabella D):
- B e C1 su HMI; E1 ed E-a2; audit DPD B0/P2 (ACCETTO del 17/12);
- H1–H8, compresi H6 con le aree e H6 con SSN;
- E (E-b: τ non identificabile; E-c ed E-d non si fanno);
- C, C esteso e test 5 ricalibrato;
- A, stadi `hmi` e `arise`;
- B1 (Mount Wilson 1976–2012), con P4 chiuso;
- i due controlli del § 17, entrambi con ACCETTO di Codex del 17/12:
  - **famiglie HMI**: la sovrapposizione delle famiglie non spiega gli esiti fuori blocco; variazione massima dei
    punteggi 4,9 × 10⁻⁵; senza ricomparse, 1651 regioni e 244 celle, guadagno M2 su M1 −0,0025 / −0,0024;
    `results/EQ8_HMI/FAMILY_CHECK/`;
  - **rotazioni recuperabili**: includendo ritardi e memorie si recuperano 133 regioni; la leva totale cresce dell'1% e i
    blocchi equivalenti passano da 4,44 a 4,56. Quindi nessun fit nuovo; `results/EQ8_HMI/ROTATIONS_CHECK/`.

**Stato della domanda centrale.** Con HMI, ARISE MDI + HMI, le aree, SSN e Mount Wilson 1976–2012, le due forme dell'eq. (8)
restano indistinguibili e τ indeterminato. La ragione va attribuita disegno per disegno:
- **potenza insufficiente a calibrazione superata:**
  - C1, forma 2, post hoc: 77% (R1) e 60% (C2) al 30% di calo;
  - passo B, forma 1: 19% (R1) e 8,5% (C2) all'unico calo simulato, il 10%;
  - A, B1, E-b;
  - test 5 ricalibrato, C esteso (MDI);
- **generatore che non riproduce i residui:** tappa B originaria, H6 aree, H6 SSN;
- **regola di decisione non calibrata** (falsi verdetti oltre il limite): C e C esteso con la regola originale;
- **indeciso a calibrazione superata:** test 5 ricalibrato su HMI (potenza 69% al −20%).

Non è una prova di assenza dell'effetto.

**In corso: test prospettico HMI** (§ 18; bozza `docs/PROTOCOL_EQ8_PROSPECTIVE_HMI_DRAFT.md`, rev. 2).
- **Approvato da Gianluca il 20/12:** otto verifiche annuali fino al 31/12/2034, α familiare del 5%, R1 primario.
- **21/12, di giorno:** codice dello studio di orizzonte secondo la specifica di Codex
  (`reviews/REVISIONE_MUTUA_EQ8_20261220/SPECIFICA_ORIZZONTE_R2_CODEX.txt`), con prove a esito atteso, prova breve,
  cronometraggio e revisione mutua fino ad ACCETTO.
- **Notte 21→22:** corsa dello studio di orizzonte, al massimo 8 ore, dopo le 18:00.
- **Poi:** riconteggio di Codex. Se il limite inferiore di Wilson al 20% resta sotto l'80% a otto anni, il test si congela
  come monitoraggio descrittivo.
- **Completare il protocollo:**
  - prior, intercette del ciclo 26, quote di α per O2 e regola di disponibilità delle mappe;
  - aggiornamento dei §§ 1–6 ereditati dalla rev. 1.
- **Prima del congelamento** si allineano le regole su cecità, ricomparse e disponibilità delle mappe.
- **Congelamento osservativo con Gianluca.** Il periodo nuovo parte dalla prima CR completa del 2027 successiva al
  congelamento. Congelando entro il 12/01/2027 si parte dalla CR 2320 (inizio il 13/01/2027 alle 06:24 UTC; la CR 2321
  inizia il 09/02/2027); altrimenti si slitta di una CR. Le CR 2310–2318 vanno dal 15/04 al 16/12/2026.
- **Calendario.** Dati nuovi fino al 31/12/2034. Le verifiche annuali vanno da inizio 2028 all'ottava, a inizio 2035,
  ciascuna con un timer e il riconteggio di Codex. È la lettura proposta del «fino al 31/12/2034» approvato il 20/12; va
  confermata da Gianluca.

**Rinviati o da decidere con Gianluca:**
- C lungo (resa polare su scala di ciclo: faculae MWO 1906–2007, WSO, MDI, HMI);
- D (fit di dinamo);
- seconda forma dell'eq. (23), esclusa per la regola senza SSN; Kodaikanal non disponibile localmente (limiti dichiarati);
- lettura della tabella D da parte di Gianluca;
- nessuna bozza di articolo finché Gianluca non lo chiede.

## 22. Decisione di Gianluca (21/12 mattina): test prospettico sospeso, C lungo subito

- Gianluca: «sì, ferma il timer e parti con C lungo». Un test che attende otto anni di dati nuovi non è un passo
  sensato del programma.
- **Studio di orizzonte:** il timer delle 18:05 (`bl-eq8-orizzonte-21dic`) e la ripresa delle 19:15 sono fermati prima della
  corsa. Il congelamento `cc8a0ca` resta agli atti; nessun risultato è stato prodotto. Il test prospettico HMI resta al più
  una nota a margine, non un passo del programma.
- **Il rinvio di C lungo e D (16–17/12) non aveva un motivo scientifico:** era una scelta di priorità a favore delle
  prove su scala di regione (A, H6, B1), tutte chiuse senza esito.
- **Ordine:** C lungo (resa polare su scala di ciclo 1906–2026, test 5 della nota, prima forma dell'eq. 23), con
  revisione mutua fino ad ACCETTO, congelamento, corsa e riconteggio di Codex; poi D (fit di dinamo con le due forme
  dell'eq. 8 e τ globale).

## 23. Copertura integrale della nota di aprile (indicazione di Gianluca, 21/12)

La tabella D documenta tutte le dodici sezioni e gli esiti delle singole prove. Per ogni voce aperta si riportano
il passo che la affronta, il risultato o il limite concreto dei dati. Le verifiche sotto sono pianificate e
da rivedere con Claude e Codex prima dei relativi congelamenti.

- **§§ 3, 6 e 10.1 (eq. 5, 15–17):** completare il controllo con la definizione mensile del PDF, T = ±√SSN,
  per il Nord e il Sud, usando i numeri emisferici giornalieri SILSO V2.0 già disponibili in locale. Fissare
  aggregazione, segni di ciclo, lisciatura, derivata e quadratura. H6 SSN ha già usato questo predittore a
  cadenza CR con la risposta regionale. La quadratura di H7 riguarda il proxy magnetico. Riportare Ṫ e
  mostrare l’eventuale χ condizionato ai valori di τ dichiarati, dato che τ resta indeterminato.
- **§ 7.5 e § 11.5 (eq. 23):** C lungo prevede l’estensione storica della resa con un denominatore in area,
  dichiarato come proxy. La seconda espressione della nota, con l’integrale di SSN nel denominatore, rientra
  nel programma come passo separato con protocollo proprio. Prima del fit verificare copertura comune, unità
  ed esposizione, segni, rapporti instabili vicino ai minimi e l’associazione che può essere indotta dall’uso
  della SSN sia nel denominatore sia nei predittori. Conservare il confronto a parità di T, le calibrazioni
  precedenti dei rami magnetici e i loro esiti. Usare SILSO grezzo e mantenere la regola del repository MWO
  che esclude SIGNED dalle calibrazioni.
- **§ 8.2:** Debrecen e Mount Wilson sono già trattati. Kodaikanal è una fonte alternativa del PDF. Una
  verifica complementare richiederebbe un catalogo di tilt adatto, con geometria e convenzioni confrontabili.
- **§ 10.6:** il confronto cumulativo firmato con la variazione polare è già svolto in H2 su HMI, con esito
  descrittivo. C lungo affronta la domanda distinta sulla resa. **Eq. (8) e τ** restano la domanda centrale,
  con esiti espliciti in D. Il fit globale di dinamo non è un punto della nota: è un'estensione dichiarata, decisa da
  Gianluca al § 27.1, da eseguire dopo la chiusura di S2.

C lungo mantiene la priorità operativa. Il prospettico e lo studio di orizzonte sono stati fermati al § 22.

## 22.1 Esito di C lungo (21/12; Codex: ACCETTO su protocollo rev. 7 e codice al terzo giro, CONFERMO al riconteggio, ACCETTO sul testo)

- **Punto della nota:** test 5 (§ 7.5, prima forma dell'eq. 23, in area; previsione 5 del § 11), 1907–2016, cicli 14–24, per
  emisfero, griglia annuale; facole MWO, MWO, MDI, HMI; T e Ṫ dalle aree emisferiche, senza SSN.
- **Corsa:** congelamento `e80295b`, prodotti `fb0f47d` (`results/EQ8_C_LONG/`); 127 celle (64 N, 63 S), rango 25/25.
- **Calibrazione superata:** verdetti direzionali nulli 60/1000 sotto G1 e 22/1000 sotto la traiettoria polare fisica G2.
- **Esito primario: «indeciso: non decidibile per potenza».**
  - γ₁ = +0,0059 per deviazione standard di |Ṫ|, cioè +5,9% della resa media Ȳ₁ = 0,0995; intervallo bootstrap
    [−0,024; +0,046], cioè circa da −24% a +46% di Ȳ₁. γ₂ = +0,0135 [−0,027; +0,063].
  - Potenza a un calo del 20% per deviazione standard: 23,9% (Wilson 21,4–26,6%), contro l'80% richiesto. Sotto G2 il
    bersaglio del −20% non è raggiungibile con sorgenti non negative.
  - Le rese medie sono positive in tutti i 22 ciclo-emisfero, ai due ritardi.
- **Secondarie, non decisive:** tutte con verdetto «indeciso». L'era dei magnetografi, il confronto fra cicli e il taglio
  d'area al 30% non superano la calibrazione; facole, L = 2 e 5, pesi uguali e taglio al 10% la superano. K1–K4 sono controlli
  descrittivi. Eq. (8) sulla resa (secondaria 3): nessuna preferenza per la forma 2 (ΔSSE 1,8 × 10⁻⁶ contro soglia 0,145); τ
  non identificabile, insieme di τ uguale a tutta la griglia 0–5 anni.
- **Lettura (testo concordato con Codex):** con il disegno secolare adottato, la potenza del 23,9% rende non decidibile un
  calo della resa del 20%. Non è una prova di assenza dell'effetto.
- **Prossimo:** i punti della nota scritti con SSN e Kodaikanal (sessione autonoma `reviews/AUTONOMA_20261221/`), poi D.


## 24. S1 — T mensile da SSN e quadratura (21/12, Codex durante la pausa Claude)

**Stato:** protocollo rev. 3 e codice approvati da Codex al terzo giro, congelamento dopo C lungo; unica corsa conclusa,
riconteggio indipendente CONFERMO. Testo di Codex rivisto da Claude il 21/12 pomeriggio: ACCETTO; riconteggio indipendente di Claude: CONFERMO (`reviews/AUTONOMA_20261221/RICONTEGGIO_CLAUDE_S1_S3.md`).

- **Punti:** §§ 3, 6, 9.5–9.6 e 10.1 della nota, eq. (5), (15)–(17). SILSO V2.0 mensile per N, S e totale,
  gennaio 1992–settembre 2026; 417 mesi per canale, 3 provvisori esclusi, 18 finestre SG7 al minimo escluse,
  390 valori definiti di T e Ṫ per canale. χ e ρ_τ sono calcolati condizionatamente a τ = 0,25; 0,5; 1; 2; 3; 5 anni.
- **Quadratura descrittiva post hoc:** nove inversioni valutabili (totale, Nord e Sud; cicli HMI 24 e 25 e composito H1
  ciclo 23). Tutte soddisfano la regola prefissata |Δ_q| ≤ 2,75 anni, con massimo interno. Δ_q = da −1,009 a +0,981
  anni. Le sei righe H1 dei cicli 22 e 24 sono n.d. per copertura/inversione. Il ritardo della massima correlazione di T
  rispetto al dipolo è 47–68 mesi su HMI (r = 0,881–0,938) e 50–53 mesi sul composito H1 1992–2010
  (r = 0,955–0,979), rispetto ai 66 mesi nominali. Le otto sensibilità sullo stesso periodo non cambiano la lettura
  delle 15 righe; l'estensione H1 al 2026 cambia tre righe per la copertura aggiunta. Esito riferito al momento polare
  HMI di fascia 60–75° e al flusso polare H1 sopra 60°, con pochi cicli e senza inferenza su quenching o τ.
- Prodotti `results/EQ8_SSN/S1_MONTHLY/`; riconteggio indipendente dai file SILSO, HMI e H1, 14 input e 6 prodotti
  con SHA-256 verificata, 1251 righe mensili, 288 righe di fase, nove inversioni e sei profili di ritardo.
  `reviews/AUTONOMA_20261221/RISPOSTA_CODEX_S1_RICONTEGGIO.txt`.

## 25. S3 — resa polare con l'integrale di SSN (21/12, Codex durante la pausa Claude)

**Stato:** protocollo rev. 2 e codice approvati da Codex al secondo giro, unica corsa congelata conclusa,
riconteggio indipendente CONFERMO. Testo di Codex rivisto da Claude il 21/12 pomeriggio: ACCETTO; riconteggio indipendente di Claude: CONFERMO (`reviews/AUTONOMA_20261221/RICONTEGGIO_CLAUDE_S1_S3.md`).

- **Punti:** § 7.5, seconda forma eq. (23), e § 11, previsione 5. HMI C e MDI C esteso (ciclo 23), ritardi 13 e 26 CR;
  numeratore firmato dei disegni precedenti e denominatore integrato dai giornalieri SILSO V2.0. Primario con T da SSN
  mensile, media SSN nella finestra sorgente ≥ 5, peso proporzionale all'integrale SSN. Analisi post hoc.
- **HMI (primario):** 320 e 294 celle a 13 e 26 CR. Calibrazione superata in tutte le verifiche V0–V3
  (53, 22, 15, 57 verdetti direzionali su 1000, limite 62). γ₁₃ = +0,06550 [−0,23280; +0,60890], ossia
  +3,0% della resa media per DS di |Ṫ| [circa −10,7%; +28,0%]; γ₂₆ = +0,27945. Potenza al −20% condizionata al
  generatore standard: 200/400 = 50,0% (Wilson 45,1–54,9%). **Non decidibile per potenza (post hoc)**.
- **MDI (primario):** 159 e 149 celle; la calibrazione fallisce perché il numero congiunto di verdetti inferiori
  salta il valore prefissato 25 (arriva a 26). Nessun verdetto o potenza primari. Stima descrittiva γ₁₃ = +0,21902
  [−0,06907; +0,83660]. La sensibilità MDI senza esclusione supera le quattro verifiche (42, 31, 41, 45 su 1000),
  con potenza condizionata al −20% del 69,5% e verdetto non decidibile per potenza.
- Le altre sensibilità sono non decisive: due fallimenti di calibrazione delle soglie, due insuccessi delle verifiche
  alternative e un esito non decidibile per potenza. La seconda forma della resa lascia aperta la previsione 5.
  Non autorizza una scelta tra le forme dell'eq. (8) né una stima di τ.
- Prodotti `results/EQ8_SSN/S3_YIELD/`; riconteggio indipendente a partire da 986 celle e dai giornalieri SILSO,
  11 input e 2 prodotti con SHA-256 verificata, riprodotti 8 disegni, soglie, γ, intervalli bootstrap, frequenze di
  verifica e potenza. `reviews/AUTONOMA_20261221/RISPOSTA_CODEX_S3_RICONTEGGIO.txt`.

**Prossimi:** S2 (revisione rev. 2 MODIFICO), Kodaikanal (dati locali scaricati, protocollo da completare), poi D.

## 26. K — Kodaikanal 1906–1987, test 3 della nota (21/12, sessione autonoma; Codex: ACCETTO al terzo giro, CONFERMO al riconteggio)

**Stato:** bozza rev. 1 di Codex, rev. 2–4 di Claude dopo due MODIFICO di Codex; protocollo
`docs/PROTOCOL_EQ8_K_KODAIKANAL.md` congelato; una corsa (`results/EQ8_K_KODAIKANAL/`), riconteggio indipendente di Codex
CONFERMO (`reviews/AUTONOMA_20261221/RISPOSTA_CODEX_K_RICONTEGGIO.txt`); riconteggio di Claude CONFERMO (`reviews/AUTONOMA_20261221/RICONTEGGIO_CLAUDE_K.md`). Post hoc, descrittivo, senza calibrazione.

- **Punti:** § 8.2 (catalogo Kodaikanal), § 7.3, test 3, eq. (21) nei due rami, § 11, previsione 3. Catalogo NOAA/NCEI
  `Kodaikanal_Tilt` (luce bianca, 1906–1987, tilt già in convenzione di Joy, **nessuna polarità**: niente Hᵢ né anti-Hale;
  aree ombrali). T e Ṫ dalle aree emisferiche Greenwich/USAF-NOAA con la ricetta di C lungo (nessuna SSN: il catalogo
  finisce prima della SSN emisferica SILSO del 1992, e non c'è sovrapposizione con HMI). Primario: un record per giorno 1
  con |longitudine dal meridiano centrale| ≤ 15°, finestre SG che attraversano un minimo escluse, pesi uguali per cella
  CR × emisfero; **predittori in modulo (T, |Ṫ|)**, perché il tilt in convenzione di Joy non dipende dalla polarità del
  ciclo; la forma firmata per ciclo è una sensibilità.
- **Campione:** 9 232 record, 1 565 celle, 90 blocchi valutati di 12 CR; 9 203 record valutati, 29 del ciclo 22 senza
  supporto.
- **Primario:** G₃ = +0,0005 [−0,0003; +0,0013] e G₃′ = −0,0002 [−0,0008; +0,0002], entrambi **«indeciso»**. Pendenza
  parziale di |Ṫ| a pari T +0,30 per deviazione standard [−0,44; +1,04] (bootstrap a blocchi): l'intervallo contiene lo
  zero, nessuna evidenza di riduzione dei residui di Joy con la velocità di variazione nel primario. Pendenza di T −0,16
  [−1,14; +0,91]. Le pendenze sono stimate sull'intero campione (9 232 record, legge di Joy dell'intero campione);
  G₃ e G₃′ sui 9 203 record valutati fuori blocco.
- **Sensibilità (17 configurazioni, senza correzione per molteplicità):** al Nord G₃ = +0,0015 [+0,00007; +0,0029],
  limite inferiore appena sopra lo zero; al Sud G₃′ sotto lo zero (perdita predittiva aggiungendo χ). Due pendenze con
  intervallo fuori dallo zero e di segno discorde: Ṫ senza segno di ciclo −1,22 [−2,17; −0,37] (residui minori in salita
  che in declino) e |Ṫ| a pesi uguali per record +0,55 [+0,0148; +1,09]. La forma firmata letterale e la convenzione H5 sono
  indecise. Ramo d sin α con area ombrale (proxy geometrico, senza Hᵢ): G₃ indeciso, G₃′ sotto lo zero, pendenza di |Ṫ| con lo zero.
- **Lettura:** su otto cicli di tilt in luce bianca il test 3 non distingue T da χ; la previsione 3 non trova sostegno
  nel primario. Non riguarda il contributo dipolare magnetico firmato (manca la polarità) e non stima τ.

**Prossimi:** S2 (corsa lunga programmata alle 18:05), poi D.

## 27. Decisione di Gianluca (21/12, 15:40): solo ciò che è nella nota; D sospeso

- Gianluca: «noi dobbiamo fare quello che è presente nella nota».
- **La nota di aprile non contiene un fit di dinamo.** Le eq. (1)–(2) motivano la domanda; il metodo della nota è
  osservativo (§§ 3–12): T = ±√SSN mensile e χ = τṪ (§ 10.1), S_BL ed ε_BL da SHARP (§§ 4–5, 10.2–10.3), confronto fra
  controllo di sola ampiezza e controllo con la derivata (§ 10.4, eq. 8), Nord e Sud separati (§ 10.5), resa polare (§ 10.6,
  eq. 23), test 1–5 (§ 7), cataloghi alternativi (§ 8), robustezza (§ 9.7), previsioni (§ 11), efficienza mensile (§ 12, eq. 24).
- **D (fit globale di dinamo) è quindi sospeso:** non è un punto della nota. Il protocollo `docs/PROTOCOL_EQ8_D_DYNAMO_DRAFT.md`
  (rev. 5, non congelato) e il codice restano agli atti; nessun dato osservato è stato letto.
- **Resta da chiudere della nota:** S2, cioè § 10.4–10.5 e § 12 nella forma letterale (ε_BL mensile da SHARP contro T = ±√SSN
  e χ, Nord e Sud). Corsa automatica alle 18:05 (`bl-s2-power`), poi fit se ammesso, riconteggi di Codex e di Claude, riga D.

### 27.1 Precisazione di Gianluca (21/12, 15:50): D sì, ma restando sulla nota

- Gianluca: «quello che volevi fare lo puoi fare va bene, però dobbiamo attenerci anche a quello presente nella nota».
- **D riprende dopo S2**, come estensione dichiarata della nota (non è uno dei suoi punti), con questi vincoli:
  - **chiusura primaria letterale delle eq. (1)–(2):** α_eff = α₀/(1 + B_φ²) contro α₀/(1 + B_φ² + τ²(∂ₜB_φ)²), applicato
    alla **sorgente BL** del modello (il termine che genera il poloidale dal toroidale), con B_φ ↔ T = ±√SSN come nell'eq. (5);
  - la variante M-AQ della proposta di Codex (quenching dell'eccitazione netta) resta **secondaria**, dichiarata come chiusura
    diversa da quella della nota;
  - prima del fit osservativo: adeguatezza del modello, calibrazione e potenza su dati sintetici; τ pubblicato solo con O3.
- **Ordine:** chiusura di S2 (tutti i punti della nota) → righe finali della tabella D con l'esito o il motivo di non
  decidibilità per ogni voce, compresi § 7.1 e previsione 1 del § 11 → poi D.

## 28. S2 — le due forme dell'eq. (8) con T = ±√SSN mensile sull'efficienza HMI mensile (21/12; corsa lunga finita, riconteggi di Codex e di Claude)

**Stato:** protocollo `docs/PROTOCOL_EQ8_S2_SSN_FORMS.md` rev. 3 congelato il 21/12 (ACCETTO di Codex al round 3,
ricevuta `results/EQ8_SSN/S2_FORMS/FREEZE_S2.json`); verifica preliminare del generatore alle 14:19; corsa lunga (unità
`bl-s2-power-ora`, 16:49–19:07, 24 119 repliche più le 200 della verifica preliminare) e riepiloghi senza errori. Riconteggio
indipendente di Codex: tutti i numeri confermati (18/18 impronte, 24 319 repliche, soglie, involucri e tabelle dei cinque
riepiloghi), con CORREGGO sulla sola lettura proposta da Claude, che dava i falsi positivi di O1 entro il 10% anche negli
angoli (`reviews/AUTONOMA_20261221/RISPOSTA_CODEX_S2_RICONTEGGIO.txt`); riconteggio
indipendente di Claude: CONFERMO, nessuna discordanza nelle 41 + 41 + 3 × 9 celle di verifica, nelle soglie, nell'involucro
e nei criteri (`reviews/AUTONOMA_20261221_SERA/claude_riconteggio_s2.py` e `.out`). Analisi post hoc.

- **Punti della nota:** § 3, eq. (8) nelle due forme e stima di τ; § 7.1, test 1, eq. (18) contro (19); § 10.4, regressioni
  con solo T contro (T, χ); § 10.5, Nord e Sud separati; § 11, previsione 1 (Mχ); § 12, eq. (24). Definizione letterale della
  nota: T = ±√SSN mensile emisferica SILSO V2.0 (S1), χ = τṪ con Ṫ da Savitzky–Golay su 7 mesi; risposta HMI per regione
  del campione R1 aggregata in celle mese civile × emisfero con almeno 3 regioni (eq. 13/24): **140 celle al Nord e 92 al
  Sud**, 2011-02…2026-03 (delle 174 celle mensili disponibili al Sud in `EFFICIENCIES_BY_MONTH.csv`, 92 appartengono al
  campione primario S2). Si applica il segno dopo la lisciatura, conservando le finestre al minimo.
- **Verifica preliminare del generatore:** MONTH_N e MONTH_S **calibrati** (le quattro statistiche dei residui di M1 dentro
  gli intervalli 2,5–97,5%); aggregazione dei nulli riprodotta (rapporto SSE 0,47–0,53%).
- **O1 (la derivata migliora la previsione a pari T, contro M1, M3 e M5): non superato in nessuno dei due emisferi.**
  Potenza a δ = 20%: **20,5% al Nord** (Wilson 15,5–26,6%) e **16,5% al Sud** (12,0–22,3%), contro l'80% richiesto; a δ = 30%
  35,5% e 28,0%. Il limite superiore di Wilson dei falsi positivi resta entro il 10% nei cinque nulli, ma supera la soglia in due
  angoli al Nord (10,80% e 10,19%); al Sud resta entro il 9,58%. O1 al Nord fallisce quindi anche questo criterio.
- **O2 (limite sul calo dinamico δ): nessun margine dichiarabile** in nessun emisfero: la frazione di esclusioni quando il
  vero δ è zero è al più 5,5% al Nord e 4,5% al Sud, contro l'80% richiesto.
- **O3 (τ con intervallo): non superato** in nessuno dei 16 scenari, in nessun emisfero: nelle simulazioni il criterio di pubblicabilità di τ è
  soddisfatto al massimo nello 0% delle repliche al Nord e nel 7% al Sud (scenario iniettato con τ = 5 anni e ampiezza
  20%), contro il limite inferiore di Wilson dell'80%.
- **Specificità della forma 2** sotto M4 di sola crescita superata (Wilson superiore 1,9% al Nord e 2,8% al Sud), ma senza
  potenza non ha uso.
- **Accesso al fit:** sintetico assente (né O1 né O2) in entrambi gli emisferi → accesso effettivo assente → **fit non
  ammesso**: nessuna statistica dinamica osservata calcolata, nessuna sensibilità sul file mensile completo, τ non stimato.
- **Secondari** (solo tabelle al nodo centrale, 100 repliche): potenza di O1 a δ = 20% del 26% (MONTH, N e S insieme), 31%
  (celle CR × emisfero) e 33% (regioni R1); nessun verdetto.
- **Lettura:** con la definizione letterale della nota (§§ 10.1–10.5, eq. 24) e un ciclo e mezzo di efficienza HMI mensile,
  il confronto fra le due forme dell'eq. (8) è **non decidibile per potenza** al Nord e al Sud; τ resta indeterminato; la
  previsione 1 non è verificabile con questa potenza. «Insensibile» non è una prova di assenza dell'effetto. È lo stesso
  tipo di esito (non decidibile per potenza) di C1 e A sul proxy magnetico HMI, di E-b su ARISE e di B1 su Mount Wilson.
- **Estensione autorizzata da Gianluca:** D come estensione dichiarata della nota (§ 27.1), con la chiusura letterale delle eq. (1)–(2) (protocollo
  `docs/PROTOCOL_EQ8_D_L_DRAFT.md` rev. 3).

## 29. D-L — fit di dinamo con le eq. (1)–(2) sulla sorgente BL (21/12 sera; estensione dichiarata, § 27.1; Codex: ACCETTO al quarto giro su protocollo e codice, CONFERMO al riconteggio di D1)

**Non è un punto della nota.** Estensione decisa da Gianluca (§ 27.1) con la chiusura letterale delle eq. (1)–(2):
α_eff = α₀/(1 + B_φ²) contro α₀/(1 + B_φ² + τ²(∂ₜB_φ)²), applicato alla sorgente BL all'emersione, con la sorgente che
arriva ai poli attraverso una catena di ritardo; b = √SSN firmato (SIGNED_CR_FINAL, CR 275–2312), a = flusso polare
(facole F2 1907–1966 e serie poloidale per SINDy). Post hoc.

- **Protocollo e codice:** `docs/PROTOCOL_EQ8_D_L.md` rev. 6, congelato il 21/12 alle 22:12 (ricevuta
  `results/EQ8_D_L/FREEZE_DL.json`, semi 44_600_000–44_699_999). Rispetto alla rev. 3 accettata per l'implementazione:
  convenzione di segno corretta (nei dati ḃ = +Ω a, quindi a → −a), ammissibilità controllata a partenze e punti d'arrivo,
  4 partenze con riserva e due ripartenze strutturate per la bimodalità della discrepanza di a, rumore di processo a fine
  intervallo (verificato contro la variante a ogni passo), potenza sull'intera procedura. Codex: MODIFICO ai giri 1–3,
  ACCETTO al quarto. Verifiche D0 e prova a secco finale solo su sintetici, senza errori (0 fit instabili o falliti su 61
  coppie e repliche). Filtro C e driver nuovi (`scripts/eq8_dl_filter.c`, `scripts/eq8_dl_dynamo.py`); M-AQ non toccato.
- **D1 (adeguatezza di M1, unica tappa osservativa eseguita):** fit osservato stabile, ℓ = −3325,46, con **q = 0**
  (nessun quenching di ampiezza) e parametri al bordo (τ_b = 30 anni, T_BL = 0,5 anni, λ_a = 3 anni); regime di oscillazioni
  smorzate sostenute dal rumore (crescita −0,0023 anni⁻¹, periodo magnetico 21,3 anni). Contro 200 record simulati e
  rifittati: **Z = 23,44, soglia 3,39: modello inadeguato**; inoltre **non calibrato** (31 fit falliti su 200, 15,5%, oltre il
  5%; nessuno instabile o sostituito). Le discrepanze maggiori sono nelle innovazioni del poloidale (curtosi z = 23,4, sd
  0,68 contro 0,99 nelle repliche, autocorrelazione a 1 CR 0,45 contro 0,00) e in quelle di b (autocorrelazione z = 15,1,
  sd z = −13,3).
- **Esito: «modello inadeguato»** (esito (v) del § 6 del protocollo). D1b non si esegue: nessuna soglia di Λ, nessuna
  potenza, nessun fit osservato di M2, nessun confronto fra le due forme, τ non stimato. Riconteggi indipendenti: Codex
  CONFERMO (`reviews/AUTONOMA_20261221/RISPOSTA_CODEX_D_L_D1_RICONTEGGIO.txt`), Claude nessuna discordanza, anche col rifit
  osservato identico (`reviews/AUTONOMA_20261221_SERA/claude_riconteggio_dl_d1.py` e `.out`).
- **Lettura:** nella famiglia D-L (ritardi a catena di Erlang, decadimenti lineari, rumore additivo sulla sorgente) il
  modello di sola ampiezza stimato non riproduce la struttura delle innovazioni, soprattutto del poloidale; l'esito non dice
  nulla sulle eq. (1)–(2) in sé, perché la chiusura non si può confrontare dentro un modello inadeguato. È condizionato al
  modello, post hoc, e non cambia le righe della tabella D, che riguardano i punti della nota.
- **Non eseguito:** M-AQ (chiusura secondaria diversa dalla nota) resta agli atti senza corsa; una famiglia D-L diversa
  richiederebbe un nuovo protocollo e una decisione di Gianluca.

### 29.1 D-L — fit osservato di M1/M2 esplorativo, fuori protocollo (22/12; Codex: MODIFICO poi ACCETTO sulla deviazione, CONFERMO al riconteggio)

**Deviazione dichiarata** dal protocollo congelato (rev. 6), chiesta da Gianluca il 22/12 («fai il fit ora»): D1 aveva dato
«modello inadeguato» e «non calibrato», quindi D1b e D2 non fanno parte della corsa del protocollo. Il fit è stato fatto
come **analisi esplorativa e descrittiva**, con regole di lettura scritte **prima** della corsa
(`docs/EQ8_D_L_D2_ESPLORATIVO_20261222.md`, script `scripts/eq8_dl_d2_exploratory.py`, che usa il driver congelato senza
modificarlo e ne verifica la ricevuta; Codex MODIFICO al giro 1, ACCETTO al giro 2,
`reviews/REVISIONE_MUTUA_EQ8_20261222/`). Corsa breve di giorno (unità `bl-dl-d2-esplorativo`, 22/12 15:03–15:15), prodotto
`results/EQ8_D_L_EXPLORATORY/D2_EXPLORATORY.json`. Post hoc.

- **Che cosa si è fatto:** coppia di fit M1/M2 sui dati osservati con le regole numeriche del § 4 del protocollo, seme di
  Sobol 44_690_000 (M2 anche dall'ottimo di M1 con r = 0); il fit di M1 riproduce quello di D1 (ℓ = −3325,46, scarto 0).
  **Stabilità:** seconda coppia con il seme 44_690_001; Λ si dichiara «stabile» solo se i quattro fit sono stabili e
  |Λ₁ − Λ₂| ≤ 0,5 (criterio di D1b).
- **Risultato:** **Λ_raw = 2(ℓ₂ − ℓ₁) = 3,7·10⁻⁸** (guadagno di log-quasi-verosimiglianza Λ_raw/2 = 1,8·10⁻⁸), **stabile**
  (secondo seme 1,4·10⁻⁸; |Λ₁ − Λ₂| = 2,3·10⁻⁸; quattro fit stabili, nessuna partenza fallita, nessuna riserva). L'ottimo di M2
  **coincide con quello di M1 entro la precisione numerica** (scarto massimo fra i parametri 4,9·10⁻⁶ con il primo seme e
2,7·10⁻⁵ con il secondo), con **q = r = 0** con
  entrambi i semi: il fit non usa né il quenching di ampiezza (eq. 1) né quello dinamico (eq. 2); bordi toccati da M2: τ_b =
  30 anni, T_BL = 0,5 anni, q = 0, r = 0, λ_a = 3 anni; regime di oscillazioni smorzate sostenute dal rumore (crescita
  −0,0023 anni⁻¹, periodo magnetico 21,3 anni). **τ indefinito** (q̂ = r̂ = 0): né stimato né pubblicabile. AIC e BIC,
  descrittivi, differiscono solo per la penalità del parametro in più (ΔAIC = +2,0 e ΔBIC = +8,0 per M2; 12 e 13 parametri,
  n = 2038 + 845 = 2883). Le statistiche delle innovazioni di M2 sono sostanzialmente identiche a quelle di M1 (scarto massimo
4,7·10⁻⁶; le discrepanze di D1 restano:
  curtosi di a 4,1, autocorrelazione a 1 CR 0,45 per a e 0,27 per b).
- **Riconteggi indipendenti:** Codex CONFERMO (9/9 impronte, verosimiglianze con i due semi, stabilità, AIC/BIC, 12
  statistiche per modello entro 2·10⁻¹⁵, τ; `reviews/AUTONOMA_20261222/RISPOSTA_CODEX_DL_D2_RICONTEGGIO.txt`); Claude nessuna
  discordanza (`reviews/AUTONOMA_20261222/claude_riconteggio_dl_d2.py` e `.out`).
- **Lettura (regole della deviazione):** nella famiglia D-L, che in D1 non riproduce la struttura delle innovazioni, la forma
  2 non migliora la log-quasi-verosimiglianza; l'ottimo coincide con M1 senza alcun quenching, quindi i dati, letti con
  questo modello, non danno informazione sulla scelta fra le eq. (1) e (2) né su τ. **Restano validi entrambi gli esiti di
  D1** («modello inadeguato», «non calibrato»); l'adeguatezza di M2 e la potenza restano **non verificate** (D1b e D2b non
  eseguiti); Λ **non è un test** (nessuna soglia calibrata); nessuna affermazione sulle eq. (1)–(2) o sull'eq. (8). Le righe
  della tabella D non cambiano.
- **Pilota sulla scala degli errori** (dichiarato, non cieco, prima del protocollo M-AQ;
  `reviews/AUTONOMA_20261222/pilota_scala_errori.py` e `.out`, copia in `reviews/REVISIONE_MUTUA_EQ8_20261222/`): al fit M1 di
  D1, scalando gli sd di osservazione di a (κ_a, solo magnetogrammi) e di b (κ_b) con gli altri parametri fissi, ℓ sale da
  −3325 a ≈ −3010 con κ_a ≈ 0,35 e κ_b ≈ 0,8; sulle sole osservazioni magnetografiche l'autocorrelazione a 1 CR delle
  innovazioni di a scende da 0,41 a 0,07, ma la curtosi cresce (8 → 11, curtosi non in eccesso). Analisi descrittiva per blocco
  (`reviews/AUTONOMA_20261222/curtosi_per_blocco.py` e `.out`): la dispersione delle innovazioni di a cambia molto fra blocchi
  (deviazione standard 0,37 in HMI, ≈ 0,55 in MDI e MWO_b1–b2, 1,04 in MWO_b0, 1,12 nelle facole) e alcuni blocchi hanno
  curtosi in eccesso propria (MWO_b0 2,7; MDI 1,9; MWO_b1 1,3), contro 4,1 di tutte le innovazioni di a insieme. Serve solo a
  scrivere la legge delle osservazioni estesa di M-AQ (§ 30), dichiarata non cieca.

## 30. M-AQ con legge delle osservazioni estesa — chiusura secondaria, diversa dalla nota (22/12; Codex: ACCETTO su protocollo e codice, CONFERMO ai riconteggi)

**Non è un punto della nota** e non applica le eq. (1)–(2) alla sorgente BL (questo lo fa D-L, § 29): M-AQ satura
l'eccitazione netta di un oscillatore ridotto (db = v dt, dv = [−kΩ b + (μ/D − λ) v] dt + Ω σ dW; M1: D = 1 + q b²; M2:
D = 1 + q b² + r v², r = qτ²), con a = v/Ω. Gianluca (22/12): «fai il modello alternativo M-AQ revisionandoti mutuamente con
codex e poi eseguilo. e poi puoi fare il fit anche con questo modello»; scelta della **legge delle osservazioni estesa**.
Post hoc e **non cieco** (scritto dopo D1 di D-L, il pilota sulla scala degli errori e l'analisi della curtosi per blocco,
§ 29.1).

- **Protocollo:** `docs/PROTOCOL_EQ8_D_MAQ.md` rev. 3, congelato il 22/12 (ricevuta `results/EQ8_D_MAQ/FREEZE_MAQ.json`, semi
  44_700_000–44_799_999; il blocco 44_5… previsto dalla bozza rev. 7 era stato usato nella prova a secco della bozza
  originaria ed è annotato da evitare). Codex: MODIFICO al giro 1 e ACCETTO al giro 2 sul protocollo; sul codice MODIFICO ai
  giri 1–3 e ACCETTO al giro 4 (fra l'altro: un difetto ereditato del criterio congiunto per statistiche costanti, corretto in
  una copia locale). **Legge estesa:** κ_b scala σ_b; un κ per blocco strumentale S27 con almeno 50 osservazioni (HMI, MDI,
  MWO_b0, MWO_b1 con il riempimento WSO, MWO_b2 con MWO_b3, facole); discrepanze OU lunghe (ℓ ∈ [0,5; 6] anni) e brevi
  (ℓ ∈ [0,02; 0,5] anni) per b e per a; 21 parametri in M1, 22 in M2. Lezioni di D-L riprese (segno, ammissibilità a
  partenze e punti d'arrivo, ripartenze strutturate, riserva, Λ < −1, stop su fit osservato instabile, ripresa per chiave).
  Codice nuovo `scripts/eq8_maq_filter.c`, `scripts/eq8_maq_dynamo.py`; D-L e la bozza M-AQ originaria non toccati.
- **D0 e prova a secco** (solo sintetici; `reviews/AUTONOMA_20261222/MAQ_D0/`, `MAQ_DRY1/`): regimi, rumore di processo
  (|Δ(2Δℓ)| ≤ 0,30), profili, recupero su 2 + 2 record (Λ ≈ 0 da M1; Λ = 5,0 e 5,6 da M2, ma q̂ = 0 in entrambi: τ non
  identificabile), prova a secco senza errori. Costo ≈ 27 min per coppia di fit in parallelo: D1 + D1b ≈ quattro notti,
  deroga approvata da Codex.
- **D1 (unica tappa osservativa del protocollo; corsa notturna `bl-maq-notte`, 22/12 18:00–19:22):** fit osservato di M1
  stabile, ℓ = −2792,62 (D-L: −3325,46, con un'altra legge delle osservazioni e un altro modello), regime «ciclo limite
  stabile» (crescita lineare 0,025 anni⁻¹, periodo magnetico 21,4 anni); bordi μ = 0,5, λ_u,a = 6 anni, s_w,a ≈ 0, κ_b = 0,05.
  Contro 200 record simulati e rifittati: **Z = 7,14, soglia 3,22: modello inadeguato**; la tappa è **calibrata** (nessun fit
  fallito, instabile, sostituito o con riserva). La soglia è superata dalla curtosi delle innovazioni di a (1,15 contro
  −0,03 ± 0,17 nelle repliche, z = 7,1), da quella di b (0,68 contro 0,01 ± 0,10, z = 6,9) e dall'autocorrelazione a 1 CR
  delle innovazioni di a (0,088 contro 0,003 ± 0,020, z = 4,2); le discrepanze di deviazione standard e di autocorrelazione a
  1 CR delle innovazioni di b, che in D-L erano grandi, sono qui inferiori alla soglia congiunta. Per blocco (descrittivo): sd
  delle innovazioni di a fra 0,90 e 1,07 nei blocchi principali; curtosi in eccesso 2,9 in MWO_b0, 2,8 in MWO_b1, 1,4 in
  MDI. **Esito (v) «modello inadeguato»**: D1b non si esegue (nessuna soglia di Λ, nessuna potenza), nessun fit di M2 nel
  protocollo, τ non stimato. Riconteggi: Codex numeri confermati, CORREGGO sulla lettura, recepito
  (`reviews/AUTONOMA_20261222/RISPOSTA_CODEX_MAQ_D1_RICONTEGGIO.txt`); Claude nessuna discordanza
  (`claude_riconteggio_maq_d1.py` e `.out`).
- **Fit osservato M1/M2 esplorativo, fuori protocollo** (passo 5 del compito; deviazione `docs/EQ8_D_MAQ_D2_ESPLORATIVO.md`
  scritta, rivista da Codex — MODIFICO poi ACCETTO — e committata prima della corsa; script
  `scripts/eq8_maq_d2_exploratory.py`; unità `bl-maq-espl`, 22/12 19:23–19:31; prodotto
  `results/EQ8_D_MAQ_EXPLORATORY/D2_EXPLORATORY.json`): **Λ_raw = 5,2·10⁻⁸** (guadagno 2,6·10⁻⁸), **stabile** con il secondo
  seme (6,6·10⁻⁸; quattro fit stabili, nessuna partenza fallita). L'ottimo di M2 coincide con quello di M1 entro la precisione
  numerica (scarto massimo fra parametri 3,9·10⁻⁶), con **r = 0** al bordo e q = 0,0031: il fit usa solo la saturazione di
  ampiezza (forma 1) e non il termine in ḃ; τ̂ = 0 è un diagnostico interno, non pubblicabile. AIC e BIC, descrittivi,
  differiscono solo per la penalità (ΔAIC = +2,0, ΔBIC = +8,0 per M2; n = 2883). Riconteggi: Codex CONFERMO
  (`RISPOSTA_CODEX_MAQ_ESPL_RICONTEGGIO.txt`), Claude nessuna discordanza (`claude_riconteggio_maq_espl.py` e `.out`).
- **Lettura:** nella famiglia M-AQ con la legge delle osservazioni estesa, che in D1 non supera il criterio d'adeguatezza
  (esito invariato), la forma 2 non dà un miglioramento numericamente apprezzabile della log-quasi-verosimiglianza; l'ottimo
  coincide con M1. Λ non è un test; l'adeguatezza di M2 e la potenza restano non verificate; nulla sulle eq. (1)–(2) o
  sull'eq. (8), perché M-AQ è una chiusura diversa dalla nota. Le righe della tabella D non cambiano; la voce aperta del fit
  di dinamo è aggiornata. Il timer `bl-maq-notte` è fermato (nessuna corsa M-AQ programmata).
- **Decisioni per Gianluca:** se chiudere il fit di dinamo (D-L e M-AQ entrambi inadeguati in D1, con discrepanze residue
  nelle code delle innovazioni) o aprire una famiglia diversa con un nuovo protocollo.

## 31. Chiusura di D (decisione di Gianluca, 22/12 sera; Codex: ACCETTO al primo giro)

- Gianluca (22/12, 19:50): «Chiudi D, passa ai punti della nota di 5 pagine che restano e poi apri una terza famiglia di
  modelli. revisionati sempre con codex mutuamente».
- **Il fit di dinamo D è chiuso** nelle due famiglie eseguite, entrambe **estensioni dichiarate** della nota (§ 27.1), non
  suoi punti:
  - **D-L** (§ 29, chiusura primaria letterale delle eq. (1)–(2) sulla sorgente BL; protocollo `docs/PROTOCOL_EQ8_D_L.md`
    rev. 6): D1 «modello inadeguato» (Z = 23,44 contro soglia 3,39) e «non calibrato» (31 fit falliti su 200);
  - **M-AQ** (§ 30, chiusura secondaria, diversa dalla nota, con la legge delle osservazioni estesa; protocollo
    `docs/PROTOCOL_EQ8_D_MAQ.md` rev. 3): D1 «modello inadeguato» (Z = 7,14 contro soglia 3,22), tappa calibrata.
- **Esito finale di D:** in entrambe le famiglie D1b non è stato eseguito; quindi **nessun confronto protocollare fra le
  due forme** (nessuna soglia calibrata di Λ, nessuna potenza, nessun fit di M2 nel protocollo) e **τ non stimato**. I fit
  osservati M1/M2 fatti come deviazioni esplorative dichiarate prima della corsa (§§ 29.1 e 30) non mostrano un
  miglioramento numericamente apprezzabile di M2 su M1 (Λ_raw = 3,7·10⁻⁸ in D-L, con q = r = 0; 5,2·10⁻⁸ in M-AQ, con
  r = 0): Λ non è un test, l'adeguatezza di M2 non è verificata, τ non è pubblicabile.
- **Lettura:** condizionata ai modelli, post hoc. Le due famiglie non riproducono la struttura delle innovazioni osservate
  (code pesanti delle innovazioni di a e di b, persistenza a 1 CR di quelle di a), quindi il confronto fra le chiusure delle
  eq. (1) e (2) non si può fare dentro di esse. Nessuna affermazione sulle eq. (1)–(2) o sull'eq. (8): le righe della tabella
  D sui punti della nota non cambiano; la voce del fit di dinamo passa da «aperta» a «chiusa».
- **Terza famiglia (passo 3 del compito `reviews/AUTONOMA_20261222_SERA/COMPITO.md`):** sarà un'estensione **nuova e
  separata**, con un protocollo proprio scritto prima di eseguirlo; **non riapre** gli esiti di D-L e M-AQ, i cui codici,
  protocolli e ricevute restano congelati e invariati.

## 32. Punti della nota che restavano: inventario, verifica delle righe, S4 (22/12 sera; Codex: ACCETTO sull'inventario e sul protocollo S4, CONFERMO al riconteggio, MODIFICO poi ACCETTO sul testo)

- **Inventario** (`reviews/AUTONOMA_20261222_SERA/INVENTARIO_NOTA.md`, rev. 2, Codex MODIFICO poi ACCETTO): ogni riga «bozza» o
  con esito «aperto» della tabella D classificata (a) già risolta, (b) affrontabile in giorni con i dati sul PC, (c) non
  affrontabile. Le righe con sola fonte B non rispondevano alla forma letterale della nota: D₂ di B è il contrasto «a pari
  ampiezza» della previsione 2, non la divisione in fasi del test 2; F₄ di B ha la forma dell'eq. (22) ma usa il proxy magnetico
  HMI a cadenza CR. Classe (b): un solo passo nuovo, **S4**. Non proposta, con motivo accettato da Codex: una verifica di potenza
  di S2 su un campione HMI più ampio (potenza attesa ≈ 20–21 %, proiezione approssimata).
- **Classe (a), verifica delle righe:** verifica indipendente di Claude delle 42 righe «bozza» contro i prodotti
  (`reviews/AUTONOMA_20261222_SERA/VERIFICA_CLAUDE_RIGHE_BOZZA.md`): tutti i numeri coincidono; tre correzioni di testo (§ 4.1:
  C usa solo ΣΦ; § 9.1: lo Spearman 0,9996 è un controllo di coerenza; § 9.2: tilt di P1 fra −180° e +180°, non SHARP 0–360°)
  e alcune precisazioni (filtro completo del § 2, potenze C1 del test 1 e della previsione 1, test di Wald di E1, livello
  nominale di T3, serie polari di C esteso, C lungo e S3). Righe portate a «concordato (verifica 22/12)».
- **Classe (c), motivi scritti nelle righe:** stima di τ (disegni verificati S2, C1, E-b, B1, A, C lungo; nessuna serie di
  efficienza più lunga; campione HMI più ampio con potenza attesa ≈ 20–21 %); previsione 5 (potenza o calibrazione in C, C
  esteso, S3, C lungo; nessun'altra serie polare); § 10.6 (attribuzione: contributi sovrapposti e trasporto non separati);
  previsione 4, parte inversione (due cicli HMI).
- **S4 — test 2, 3, 4 e previsioni 2, 3, 4 con T = ±√SSN mensile** (protocollo `docs/PROTOCOL_EQ8_S4_SSN_TESTS.md` rev. 4,
  congelato dopo MODIFICO ai giri 1–2 e ACCETTO al giro 3; ricevuta `results/EQ8_SSN/S4_TESTS/FREEZE_S4.json`, semi
  44_800_000–44_899_999; corsa `bl-s4-corsa` 22/12 20:18–20:30, 3000 repliche). Celle MONTH_N (140) e MONTH_S (92) di S2,
  generatore di S2 (nulli di B1 anche con la variante a blocchi, potenza sotto M2); regioni R1 per il test 3 e campione H8 per
  la previsione 3, con nulli di modello e spostamento circolare dei predittori. Post hoc.
  - **Test 2 (eq. 20)**, copertura parziale delle fasi (il campione R1 non ha regioni al Sud nel 2024): P₂ᵐⁱⁿ Nord +3,37
    [−6,77; +13,70] Mm, non decidibile per potenza (potenza 0 % a δ = 20 %); Sud +9,18 [+2,52; +31,62] Mm, **opposto alla
    previsione, descrittivo** (l'efficienza della fase con |Ṫ| massimo supera la minima delle altre fasi; nel ciclo 25 resta
    inferiore a quella del minimo; la calibrazione riguarda solo il verso previsto).
  - **Previsione 2** (D₂⁺, salita, quartili di A = |T|): Nord +3,16 [−8,64; +9,23], Sud −0,20 [−8,31; +8,03] Mm, non decidibile per potenza.
  - **Test 4 e previsione 4** (F₄ = 0,414 [0,316; 0,531], 36 concordi e 51 discordi): **non calibrato**, perché la correlazione
    Nord–Sud dei residui osservati (−0,38) non è riprodotta dal generatore ([−0,34; +0,08]).
  - **Test 3** (G₃ con T firmato): −0,00055 [−0,00698; +0,00490], calibrato, indeciso; variante senza segno non calibrata.
  - **Previsione 3** (H8 con T = ±√SSN): effetti −1,30 [−8,48; +9,84] e −2,13 [−7,82; +4,77] (10³⁰ Mx cm per HARP), **non
    calibrato** (19/200 e 29/200 nei due nulli: limiti superiori di Wilson 14,4 % e 20,1 %, oltre il 10 %).
  - **Riconteggi:** Claude nessuna discordanza (`reviews/AUTONOMA_20261222_SERA/claude_riconteggio_s4.py` e `.out`); Codex
    CONFERMO (`RISPOSTA_CODEX_S4_RICONTEGGIO.txt`).
- **Lettura:** nella forma letterale della nota i test 2 e 4 e le previsioni 2–4 sono non decidibili per potenza o non
  calibrati con un ciclo e mezzo di efficienza HMI mensile, e il test 3 è calibrato e indeciso (potenza non stimata); l'unico intervallo che esclude lo zero (test 2 al Sud) è nel verso
  opposto alla previsione ed è descrittivo. Nessuna affermazione sull'eq. (8) o su τ oltre le righe della tabella D.
- **Esito del passo 2:** ogni riga della tabella D è «concordato» o porta il motivo di non decidibilità. Prossimo: terza
  famiglia di modelli di dinamo (passo 3), estensione nuova e separata.

## 33. D3-R — terza famiglia di dinamo: esito di D1 e tentativo di calibrazione D3-R2 (23–24/12; estensione dichiarata, non un punto della nota; Codex: CONFERMO al riconteggio di D1, ACCETTO sulla bozza D3-R2 condizionato alla diagnosi, regola di chiusura concordata prima di S4b)

- **D3-R** (`docs/PROTOCOL_EQ8_D3.md` rev. 2, congelato il 23/12 alle 02:19; semi 44_900_000–44_999_999; ricevuta
  `results/EQ8_D3/FREEZE_D3.json`): dinamica e chiusura di D-L (eq. 1–2 della nota sulla sorgente BL, B_φ ↔ T = ±√SSN), legge delle
  osservazioni di M-AQ con errori a code pesanti (normale contaminata). Punti della nota: § 1, eq. (1)–(2); § 2, eq. (4); § 3,
  eq. (8) nelle due forme e τ; § 12. Post hoc e non cieco.
- **D1 di D3-R** (23/12, 02:19–08:55 e 09:41–18:32, 200 repliche): **28 fit falliti (14%, limite 5%)**, 3 instabili, 33 riserve, 0
  sostituzioni; Z_oss = 5,988 (curtosi delle innovazioni di b) contro soglia 3,756, criterio calibrato; **tappa «non calibrata»** per i
  fit falliti e **M1 non adeguato**; fit osservato di M1 stabile, regime «oscillazioni smorzate sostenute dal rumore» (q̂ = r̂ = 0);
  D1b non eseguito. Riconteggi: Claude ALL_AGREE, Codex CONFERMO. **Esito del protocollo: (iv) non calibrato** (con M1 non adeguato
  nella stessa tappa): nessun confronto fra le due forme dell'eq. (8), τ non stimato.
- **Decisione di Gianluca (23/12, 17:55; § 34.1):** niente fit esplorativo di D3-R; tentativo di calibrazione con una revisione
  del solo metodo di fit (D3-R2), alla cieca rispetto al confronto osservato M1/M2.
- **Diagnosi** (`docs/EQ8_D3R2_DIAGNOSI.md`, solo record sintetici, 11 repliche di D1: 8 fallite, 1 instabile, 2 riuscite):
  nelle 8 fallite tutte le partenze provate (anche dal parametro generatore e 32 di Sobol) arrivano in punti **non ammissibili**
  (sd di b < 3, sd di b ≈ 40, divergenza nella corsa d'ammissibilità) con ℓ 8–21 unità sopra il generatore; in D1 214 arrivi su 224
  dei 28 falliti sono dichiarati convergenti e non ammissibili. Più partenze (S3), la partenza dal generatore (S1) o il successo
  rilassato (S2) non recuperano nessuna delle 8. Rimedio provato: **ricerca penalizzata sul dominio ammissibile** (S4, poi S4b
  con penalità più morbida). **S4:** 8/8 recuperate con punto ammissibile e ℓ sopra il generatore, ma solo 4/8 stabili.
  **S4b** (unico ulteriore tentativo concordato con Codex, regola di chiusura fissata prima della corsa): di nuovo 8/8 recuperate,
  ℓ più alte in 7 casi su 8, ma ancora 4/8 stabili (instabili 3, 38, 69, 71; scarti 0,71–3,93 contro la tolleranza 0,5), quindi
  il criterio (8/8 recuperate e stabili, 16 stabile, controlli invariati) non è soddisfatto.
- **Esito finale:** **D3-R resta «non calibrato»**; il protocollo D3-R2 (`docs/PROTOCOL_EQ8_D3R2_DRAFT.md`, ACCETTO di Codex sulla
  bozza, condizionato alla diagnosi) **non è stato congelato** e D1 di D3-R2 non si esegue; nessun fit esplorativo osservato di
  D3-R né di D3-R2 (il confronto osservato M1/M2 della famiglia D3-R non è mai stato calcolato). Codice e script del tentativo
  (`scripts/eq8_d3r2_dynamo.py`, `scripts/eq8_d3r2_diagnosi.py`, `scripts/eq8_d3r2_diagnosi_s4.py`,
  `reviews/AUTONOMA_20261224/d3r2_notte.sh`) restano come documentazione. **D3 è chiuso**: con D-L e M-AQ (§ 31), le tre famiglie
  di dinamo non arrivano a una tappa D1 superata; nessuna affermazione sull'eq. (8) o su τ dai fit di dinamo. Una quarta famiglia o
  un nuovo metodo di fit richiedono una decisione di Gianluca.
- **Lettura numerica (descrittiva):** con il fit osservato di M1 sotto soglia e vicino al bordo della regione ammissibile, nei
  record simulati diagnosticati le partenze arrivano fuori dalla regione; la ricerca sul bordo (penalità) recupera i fit ma 4
  delle 8 fallite esaminate restano instabili (arresti della ricerca lineare, arrivi con periodi diversi). Un ottimizzatore vincolato
  diverso sarebbe un nuovo protocollo (decisione di Gianluca).

## 34. Stato del 23/12 e programma delle attività aperte

**Risultati e documenti del 23/12.** Sono disponibili il BIC per le 15 versioni di T e i due livelli R1/C2 (`results/EQ8_BIC/`), il supporto relativo R(τ) (`results/EQ8_TAU_PROB/`) e l’estensione bayesiana del passo A ai 15 T (`results/EQ8_A_ALL_T/`, [metodo e limiti](EQ8_A_ALL_T_VERSIONS.md)). Sono analisi post hoc e descrittive. Il BIC nominale è minimo in M0 in 30/30 confronti. I disegni verificati lasciano indeciso il confronto fra le due forme dell’eq. (8) e τ indeterminato. Le grandezze della nota sono in `figures/EQ8_NOTA/grandezze/`. Il resoconto di 31 pagine con il § 11 bibliografico e la sintesi (ora di 6 pagine, con T e Ṫ anche da B<sub>r</sub>) hanno ricevuto l’ACCETTO di Codex e coincidono con le copie sulla Scrivania. S5 rev. 4 è congelato e il suo script notturno è stato revisionato.

**Calendario (Europe/Rome).**

| Quando | Attività e condizioni | Unità o riferimento |
|---|---|---|
| 23/12, 18:30 | Ripresa della sessione serale. Il riconteggio indipendente di Claude e Codex inizia quando sono disponibili tutte le 200 repliche di D1. | `bl-claude-22dic-sera-ripresa-20261223b.timer` |
| 23/12, verso le 18:45 (stima) | Fine di D1 di D3-R. Al controllo delle 17:05, 179/200 repliche e 25 fit falliti, già oltre il massimo di 10 su 200. D1b è precluso per mancata calibrazione. Il riepilogo finale e i riconteggi restano attesi. | `bl-d3-ora.service`. Il timer `bl-d3-notte` è ancora armato; la sessione serale lo disarma dopo `D1_NON_PROCEDE`. Se scatta prima, acquisito il lock di D3 e trovato `D1_NON_PROCEDE` (o `D1B_DONE`), registra «nulla da fare» ed esce. |
| Dopo D1 e i riconteggi | Fit esplorativo D3-R secondo la deviazione dichiarata e già approvata. Poi riconteggio, chiusura del § 33 e aggiornamento della riga della tabella D. | Sessione serale. Il JSON `D2_EXPLORATORY.json` identifica il fit di confronto esplorativo di D3-R. |
| Ogni 30 min, avvio dalle 18:00 alle 02:00 esclusa | S5 parte a lock D3 libero, con `D1B_DONE` oppure con entrambi `results/EQ8_D3/D1_NON_PROCEDE` e `results/EQ8_D3_EXPLORATORY/D2_EXPLORATORY.json`. Nel ramo atteso vale la seconda condizione. La verifica preliminare precede potenza e riepiloghi. | `bl-s5-notte.timer`. Se alla verifica delle 01:30 manca ancora una condizione o il lock è occupato, il prossimo avvio possibile è il 24/12 alle 18:00. Per le fasi di calcolo lo script invia l’interruzione alle 08:55 (terminazione forzata dopo 120 s se necessaria) e riprende dalla replica salvata nella notte successiva. |
| 24/12, 09:30 | Avvio del pilota B<sub>φ</sub> con il riconteggio delle 16 coppie SHARP–sinottica. | `bl-bphi-pilota-20261224.timer`, [piano del pilota](../reviews/PILOTA_BPHI_20261224/PIANO_PILOTA_BPHI.md) |
| Quando i prodotti S5 sono disponibili | Riconteggi indipendenti di Claude e Codex. Il fit osservato resta subordinato all’accesso per singolo emisfero. | [Protocollo S5](PROTOCOL_EQ8_S5_LONG_SMOOTHING.md) |

Il rinvio di S5 sposta anche i suoi riconteggi e l’eventuale notte di A-T. Le attività diurne già previste sono il riconteggio magnetico B<sub>φ</sub> e la verifica documentale della bibliografia.

**Attività aperte.**

1. **Calibrazione bayesiana di SSN e aree (proposta A-T).** Il passo A ha calibrato il comportamento delle soglie dei fattori di Bayes per il proxy magnetico. Le probabilità riportate per le nuove versioni di T sono descrittive. Se Gianluca dà il via, predisporre un nuovo protocollo per SSN mensile (01b) e aree (09), con C2 per rotazione come primario e R1 come sensibilità sullo stesso campione HMI di ciascun proxy. I campioni attuali sono 254 celle/1.931 regioni per 01b e 125 celle/920 regioni per 09. Congelare maschere, aggregazione, numerosità Monte Carlo, soglie e precisione richiesta per ciascun livello.
   - Riutilizzare il generatore E-b e ricalcolare i riferimenti di ampiezza e tasso per ogni proxy. Scenari proposti: M0, M1 con calo d’ampiezza del 10%, M2 con cali dinamici del 20% e 30%, M2 con τ = 1 anno come scenario distinto e M0/M1 con effetto di famiglia. Verificare che i τ impliciti rientrino nel supporto del prior.
   - Misurare falsi favori e potenza nei due versi di BF₂₁ con intervalli di Wilson e copertura degli intervalli credibili al 90% di τ sotto M2. Fra le uscite previste c'è anche l’affidabilità di P(M | dati): sotto una miscela simulata con pesi e distribuzioni dichiarati nel protocollo, le repliche con P(M) ≈ p devono avere quel modello come verità nella frazione p; questo esercizio resta distinto dalle frequenze nei singoli scenari fissi. Misurare precalcolo, tempo per replica e memoria in C2 e R1 prima di fissare il costo. Dopo revisione reciproca e congelamento, corsa in una notte libera dopo S5. Il via ad A-T spetta a Gianluca.
2. **Verifica documentale della bibliografia (§ 11).** Prima verifica del 23/12 registrata in [LITERATURE_VERIFICA_20261223.md](LITERATURE_VERIFICA_20261223.md). Verificati i dati editoriali di McClintock & Norton, Will et al., Wang et al. sulla previsione del 2026, Ulrich et al. e Weber et al. Verificata anche la distinzione articolo/dataset BARD e documentato il precedente ADAPT sull’assimilazione di magnetogrammi osservati. Proseguire con il testo primario del corrigendum Dasi-Espuig e con il testo integrale di Gao 2023. Per Fan, Chang e le altre voci parziali o non lette, approfondire quelle che sostengono una precisa affermazione. I riscontri sono pronti per un successivo aggiornamento editoriale dei PDF.
3. **Pilota B<sub>φ</sub>.** Dopo il riconteggio automatico, Claude e Codex rivedono la specifica della nuova prova di orientazione prima del congelamento. Un eventuale nuovo confronto sull’efficienza richiede che orientazione e copertura del ciclo 24 soddisfino i criteri concordati.
4. **Esiti di S5.** S5-SSN usa SG49 mesi e S5-B<sub>r</sub> SG55 rotazioni (solo Nord). Dopo i riconteggi distinguere per ciascun emisfero mancata calibrazione, potenza insufficiente o assenza di un margine dichiarabile e accesso al fit. Eseguire il fit osservato solo dove ammesso da O1 oppure O2, a verifica preliminare superata. Riportare τ solo se O3 lo consente. Aggiornare le righe D pertinenti e le sezioni dei due PDF a partire dagli esiti.
5. **Chiusura di D3-R.** Registrare nel § 33 e nella tabella D il verdetto di D1 e l’esito esplorativo con il suo perimetro. Una nuova famiglia di dinamo richiede una decisione di Gianluca.
6. **Articolo.** Il via a una scaletta e la data spettano a Gianluca. Il programma proposto tiene conto di S5, della chiusura di D3-R, delle verifiche bibliografiche e dell’eventuale A-T. Dopo il via, rivedere prima la scaletta con Claude e Codex.

D3-R e S5 mantengono la precedenza sulla macchina. Le corse lunghe si svolgono nella finestra notturna concordata. Ogni nuova prova richiede revisione reciproca, protocollo congelato e riconteggi indipendenti.

### 34.1 Decisione di Gianluca (23/12, 17:55): calibrare D3-R (D3-R2); S5 rinviato

D1 di D3-R è «non calibrato» per un problema numerico del fit sui record simulati (alle 17:45, 27 fit falliti su 187 repliche,
14%, contro il limite del 5%; nelle repliche fallite tutte le partenze di L-BFGS-B falliscono), mentre il fit osservato di M1 è
riuscito e stabile. Decisione: **provare a calibrarlo con una nuova revisione, D3-R2**, che cambia solo il metodo di fit.
- **Il fit esplorativo di D3-R non si esegue** (D3-R2 resta alla cieca); la sessione serale fa solo i riconteggi di D1, disarma
  `bl-d3-notte` e si ferma (`FERMO_PER_DECISIONE`).
- **Stanotte:** diagnosi sui soli record sintetici (`scripts/eq8_d3r2_diagnosi.py`, unità `bl-d3r2-diagnosi`, parte alla fine
  di D1): 11 repliche di D1 (8 fallite, 1 instabile, 2 riuscite) rifatte con un fit strumentato che registra l'esito di ogni
  partenza, e tre rimedi a confronto: partenza anche dal parametro generatore (S1), criterio di successo che accetta l'arresto
  anomalo con punto ammissibile e verosimiglianza finita (S2), 16 partenze di Sobol (S3).
- **In sequenza, senza pause a orario fisso** (Gianluca: «fai tutto in sequenza»): la sessione autonoma D3-R2
  (`reviews/AUTONOMA_20261224/COMPITO.md`, unità `bl-claude-24dic-catena`) parte appena finiscono la diagnosi e la sessione serale;
  il nuovo D1 parte subito dopo il congelamento se si è nella finestra notturna; ogni ripresa avviene alla fine della corsa.
- **Poi:** lettura della diagnosi, bozza del protocollo D3-R2 (solo il metodo di fit; modelli, statistiche, soglie e semi
  di D3-R invariati salvo il nuovo intervallo di semi), revisione con Codex fino ad ACCETTO, prova a secco, congelamento;
  **nuovo D1 appena congelato** (finestra 18:00–08:55). Se D3-R2 è calibrato e M1 adeguato, D1b nelle notti successive.
- **S5 slitta di una notte o più**: il suo timer resta armato ma non parte (richiede il fit esplorativo o D1b concluso); la
  condizione di avvio di S5 si riallinea a D3-R2 quando il programma di D3-R2 sarà fissato.

### 34.2 Esito di D3-R2 e calendario (24/12, sessione autonoma; revisione con Codex)

- **D3-R2 non procede** (§ 33): la diagnosi su record sintetici mostra che i fit falliti di D1 di D3-R arrivano in punti non
  ammissibili; la ricerca penalizzata (S4, S4b) li recupera tutti ma ne lascia instabili 4 su 8 in entrambe le forme, contro il
  criterio concordato (8/8 stabili). D3-R resta «non calibrato», nessun fit esplorativo, protocollo D3-R2 non congelato. **D3 chiuso.**
- **S5** (congelato il 23/12): la condizione dello script notturno `reviews/AUTONOMA_20261221/s5_notte.sh` è riallineata a D3-R2
  (parte con `results/EQ8_D3R2/D1_NON_PROCEDE`, `D1B_DONE` o `D3R2_CHIUSO`, lock D3 libero; tolto il ramo del fit esplorativo di
  D3-R; Codex ACCETTO). Con `D3R2_CHIUSO` scritto il 24/12, **S5 parte stasera dalle 18:00** (timer `bl-s5-notte`, avvio entro le
  02:00, arresto alle 08:55 con ripresa la notte dopo).
- **Bibliografia (attività 2 del § 34):** corrigendum Dasi-Espuig 2013 e Gao 2023 letti integralmente il 24/12
  (`docs/LITERATURE_VERIFICA_20261223.md`): −0,79/−0,93 sono i coefficienti con la forza del ciclo, −0,80 (Mount Wilson) quello con
  l'ampiezza, entrambi dal corrigendum; Gao 2023 non misura efficienza BL né resa polare (precedente per tilt e fase).

| Quando | Attività | Unità o riferimento |
|---|---|---|
| 24/12, 09:30 | Pilota B<sub>φ</sub> (Codex): riconteggio delle 16 coppie SHARP–sinottica; Claude rivede la specifica della nuova prova se Codex lo chiede (`PER_CLAUDE_*`) | `bl-bphi-pilota-20261224.timer` |
| 24/12 dalle 13:57 (deroga oraria) | S5-SSN e S5-B<sub>r</sub> fino ai riepiloghi (nessun fit). **Deroga oraria autorizzata da Gianluca** (24/12, «fai partire S5 ora»): avvio diurno con la copia `reviews/AUTONOMA_20261224/s5_ora.sh` dello script congelato, che differisce solo per l'assenza della finestra 18:00–02:00, la scadenza fissa 25/12 08:55 e il testo della riga d'avvio; protocollo S5 invariato; registro in `reviews/AUTONOMA_20261224/STATO.md` (24/12 13:57); verifica di Codex `reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_AT_AL_PIANO_R1.txt`, punto 8 | `bl-s5-ora.service`; dalle 14:23 **senza scadenza** (Gianluca: «togli le scadenze per le simulazioni e falle girare sempre»): `bl-s5-continuo.service` con `reviews/AUTONOMA_20261224/s5_continuo.sh`, ripresa per chiave dalle 732 repliche salvate; timer `bl-s5-notte` fermato |
| Alla fine di S5 (reale: 25/12, 06:34; riconteggi concordi alle 07:20) | Riconteggi indipendenti di Claude e Codex; poi fit osservato solo dove O1/O2 lo ammettono (**nessun accesso**: § 34.4) | [Protocollo S5](PROTOCOL_EQ8_S5_LONG_SMOOTHING.md) |
| Decisioni di Gianluca | Eventuale quarta famiglia di dinamo, articolo. **A-T decisa il 24/12** (via di Gianluca ad A-T e ad A-L, confronto bayesiano calibrato sulla resa polare secolare; piano `reviews/AUTONOMA_20261224_AT/COMPITO.md`, Codex ACCETTO al giro 2; § 35) | § 34, attività 1, 5, 6 |

### 34.4 Esito di S5 — le due forme dell'eq. (8) con T lisciato a lungo (25/12, sessione autonoma del 24/12; Codex: CONFERMO/ACCETTO al riconteggio)

**Stato:** protocollo `docs/PROTOCOL_EQ8_S5_LONG_SMOOTHING.md` rev. 4 congelato il 23/12 (ricevute `results/EQ8_SSN/S5_LONG/FREEZE_S5.json`
e `results/EQ8_HMI/S5_BR_LONG/FREEZE_S5_BR.json`); corsa dal 24/12 alle 13:57 al 25/12 alle 06:34 (deroga oraria e poi senza
scadenza, § 34.2): verifica preliminare, 24 319 repliche per S5-SSN più 900 della verità incrociata, 24 319 per S5-B<sub>r</sub>,
riepiloghi; **nessun fit osservato eseguito**. Riconteggio indipendente di Claude (`reviews/AUTONOMA_20261224/claude_riconteggio_s5.py` e
`.out`) e di Codex (`reviews/AUTONOMA_20261224/RISPOSTA_CODEX_S5_RICONTEGGIO.txt`, in memoria): nessuna discordanza con i
riepiloghi (soglie dei nove nodi, centri, involucri, intervalli d'adeguatezza, O1 negli slot 0–8 e 50–57, O2 su 36 incroci, O3,
accesso, 270 celle della verità incrociata; semi completi e unici; impronte delle ricevute e delle chiavi). Analisi post hoc.

- **Punti della nota:** gli stessi di S2 (§ 3, eq. 8 nelle due forme e τ; § 7.1, eq. 18 contro 19; §§ 10.4–10.5; § 11,
  previsione 1; § 12, eq. 24) e §§ 9.5–9.7 (lisciatura prima della derivata, Ṫ come nella ricostruzione SINDy, robustezza alla
  finestra). **S5-SSN:** T = ±√SSN mensile emisferica con il segno applicato prima di SG su 49 mesi, ordine 3; 119 celle mensili
  al Nord e 86 al Sud (S2: 140 e 92; si perdono i bordi). **S5-B<sub>r</sub>:** T dal campo radiale HMI mascherato, SG su 55
  rotazioni, ordine 3; 93 celle CR al Nord; **Sud «senza supporto»** (17 celle, meno delle 60 richieste: nessuna simulazione).
- **Verifica preliminare del generatore:** superata in MONTH_N, MONTH_S e CR_N.
- **O1 non superato in nessun primario.** Potenza a δ = 20%: **8,5% al Nord** (Wilson 5,4–13,2%), **6,5% al Sud** (3,8–10,8%)
  con SSN, **12,5% al Nord con B<sub>r</sub>** (8,6–17,8%), contro l'80% richiesto; a δ = 30% 18,5%, 3,5% e 20,0%. I falsi
  positivi restano entro il 10% (Wilson superiore al più 7,7% nei nulli e 8,3% negli angoli).
- **O2: nessun margine dichiarabile** (esclusioni quando il vero δ è zero al più 8% al Nord SSN, 0% al Sud, 4% con B<sub>r</sub>,
  contro l'80%). **O3: non superato** in nessuno dei 16 scenari (τ pubblicabile al più in 2, 12 e 1 repliche su 200).
  Specificità della forma 2 sotto M4 superata (Wilson superiore 1,9%, 3,6%, 2,8%), senza uso in assenza di potenza.
- **Accesso al fit: assente in tutti e tre i primari** (né O1 né O2) → nessun fit osservato, nessuna statistica dinamica
  osservata, τ non stimato.
- **Secondari e sensibilità** (nodo centrale, 100 repliche, nessun verdetto): a δ = 20% potenza di O1 3% (MONTH), 19% (celle CR),
  15% (R1) con SSN; 10% (celle CR) e 15% (R1) con B<sub>r</sub>. Nelle sole varianti di sensibilità la potenza massima è 7% con SSN
  Nord e Sud sotto verità SG49 (SG13, SG25, SG49 ordine 2, SG49 con segno dopo il filtro, SG7) e 12% con B<sub>r</sub> Nord sotto
  verità SG55 (SG27, SG55 ordine 2, SG7, segno sempre prima del filtro).
- **Verità incrociata** (descrittiva, verità costruita con i predittori SG7 di S2): con la soglia centrale fissa la potenza di
  MONTH_N a δ = 20% è 6% (10% con la verità SG49); il fit SG7 sulla verità SG7 raggiunge 24% al Nord e 16% al Sud, vicino a S2.
  Sotto la verità SG7 il limite superiore di Wilson dei falsi positivi arriva all'11,2% (MONTH_N) e al 13,7% (MONTH_S): la
  calibrazione vale per la verità SG49 del protocollo.
- **Lettura:** la lisciatura lunga, come nella ricostruzione SINDy, **non rende decidibile** il confronto fra le due forme
  dell'eq. (8) in nessun emisfero, né con SSN né con B<sub>r</sub>; τ resta indeterminato; la previsione 1 non è verificabile. La
  potenza con SSN è più bassa che in S2, in accordo con il legame più stretto fra Ṫ² e T² (correlazione −0,47 al Nord e al Sud con SG49, contro +0,17 al Nord
  e +0,14 al Sud con SG7, § 1 del protocollo); poiché cambiano anche campione e verità simulata, il calo non si attribuisce alla sola lisciatura. Un
  esito «non decidibile per potenza» non prova l'assenza dell'effetto (§ 6 del protocollo). Stesso tipo di esito di S2, C1, A,
  E-b e B1.
- **Prossimi passi:** S5 non apre fit. La catena S5 → A-T → A-L → A-T-V prosegue da sola (A-T, § 35.1, parte a S5 finito); la
  sintesi P7 del programma `docs/PROGRAMMA_EQ8_20261224.md` registra S5 tra i confronti calibrati.

## 35. A-T e A-L — significatività calibrata delle due forme dell'eq. (8) e di τ (24/12; decisione di Gianluca; revisione mutua con Codex)

Gianluca, 24/12: «dobbiamo fare analisi statistica per poter dire forma 1 o forma 2 dell'eq. 8 e τ con una certa significatività,
quindi BIC e prior e tutto il resto di analisi statistica» → «dobbiamo farle entrambe»; «togli le scadenze per le simulazioni e
falle girare sempre». Piano: `reviews/AUTONOMA_20261224_AT/COMPITO.md` (Codex MODIFICO, poi ACCETTO al giro 2). Stato in
`reviews/AUTONOMA_20261224_AT/STATO.md`.
**Programma dettagliato con calendario:** [`docs/PROGRAMMA_EQ8_20261224.md`](PROGRAMMA_EQ8_20261224.md) (passi P1–P10, decisioni D0–D4;
Codex MODIFICO, poi ACCETTO al giro 2; rev. 4 e 5 con il programma del 17/12 e la verosimiglianza, ACCETTO al giro 4 e 5; rev. 6 con
il programma statistico R2, § 35.3).

### 35.1 A-T (eq. 1, 2, 8; τ: eq. 2, 4, 17) — calibrazione bayesiana con T da SSN mensile (01b) e dalle aree (09)

- **Protocollo** `docs/PROTOCOL_EQ8_AT.md`, **congelato il 24/12 alle 14:53** (rev. 3; Codex MODIFICO, MODIFICO, ACCETTO); codice
  `scripts/eq8_at_bayes.py` (Codex MODIFICO, ACCETTO); ricevuta `results/EQ8_AT/FREEZE_AT.json`; semi 45_500_000–45_599_999.
- Passo A importato senza modifiche; per proxy: 7 verità × 1000 repliche (falsi favori, discriminazione, copertura e
  identificabilità di τ, criterio O3 del § 16), miscela nella forma del modello e miscela E-b (affidabilità di P(M | dati)),
  calibrazione scritta prima dell'osservato; τ riportato solo con favore calibrato a M2, O3 superato e τ identificato sul dato.
- Post hoc: i fattori di Bayes osservati sono già noti dal § 6.6 del resoconto (01b C2: log₁₀ BF₂₁ −0,05; 09 C2: −0,12).
- **Corsa** (25/12, 06:34:53–06:38:48, codice 0; `bl-at-corsa` partita alla fine di S5, lock di S5 tenuto): 32 000 compiti in 210 s;
  calibrazioni scritte prima dell'osservato (impronte 01b `b6000631…`, 09 `c89cef1d…`); valori osservati uguali al § 6.6 entro
  1,3 · 10⁻¹² (soglia 10⁻⁹). **Riconteggi indipendenti:** Claude (`reviews/AUTONOMA_20261224_AT/riconteggio_at_claude.py`) 0 differenze;
  Codex **CONFERMO** (impronte, conteggi, O3, letture, punteggi di Brier).
- **Esito, per proxy** (verdetti separati, perché le due analisi condividono la risposta HMI; C2 primario, R1 sensibilità; tutto
  condizionato ai prior e al rumore fisso; post hoc, nessun esito confermativo):
  - **SSN mensile (01b), C2, 254 celle:** log₁₀ BF₂₁ −0,051 e log₁₀ BF₁₀ −0,062 → per entrambi «evidenza non decisiva; non decidibile
    per potenza». Falsi favori di BF₂₁ 10, 19, 15 e 32 per mille sotto M0, M1, M0 e M1 con famiglia (soglia 62); discriminazione a
    δ = 20 % 269/1000 (Wilson inferiore 24,2 %, soglia 80 %), a δ = 30 % 392/1000; BF₁₀ > 10 sotto M1 al 10 %: 0/1000. R1 (1931
    regioni): −0,017 e −0,167, stessa lettura (279/1000 a δ = 20 %).
  - **Aree (09), C2, 125 celle:** −0,124 e −0,053 → stessa lettura; discriminazione a δ = 20 % 54/1000 (Wilson inferiore 4,2 %), a
    δ = 30 % 116/1000; BF₁₀ > 10 sotto M1 al 10 % in 0/1000 repliche. R1 (920 regioni): −0,156 e −0,007 (112/1000 a δ = 20 %).
  - **Forma 1 e forma 2 dell'eq. (8)** (eq. 1 contro eq. 2): non decidibili per potenza con entrambi i proxy. Per entrambi i proxy,
    anche il confronto della forma 1 con M0 dà evidenza non decisiva ed è non decidibile per potenza: sotto M1, con un calo del 10 %
    a T mediano, BF₁₀ supera 10 in 0/1000 repliche per ciascun proxy in C2 e in 7/1000 (01b) e 5/1000 (09) in R1.
  - **τ (eq. 2, 4, 17):** O3 non superato in nessuno dei tre scenari (δ = 20 %, 30 %, τ = 1 anno) né livello: 0/1000 repliche con
    rilevazione e τ identificato insieme (Wilson 0–0,38 %); copertura tra le repliche con rilevazione e τ identificato non
    verificabile (denominatore zero). Sull'osservato **«τ non identificato sul
    dato»** per entrambi i proxy e livelli (intervallo 5–95 % più largo di metà del prior con tutti e quattro i prior di τ; mediana
    col prior lungo a 0,34–0,41 dex da quella col prior primario; profilo (a, b) su assi o bordi): posteriore e prior affiancati,
    nessuna stima. τ impliciti delle verità: 01b 2,75 e 3,64 anni, 09 1,43 e 1,88 anni (dentro il prior primario 0,1–5 anni).
  - **Affidabilità di P(M | dati)** (descrittiva, classe per classe): P(M2 | dati) **troppo sicura** nelle classi da 0,8 a 1 in
    entrambe le miscele, per entrambi i proxy e livelli (C2, classe 0,9–1: 01b previsione media 96,2 % contro frequenza vera 73,4 %
    nella miscela nella forma del modello e 94,1 % contro 80,0 % con il generatore E-b; 09 95,8 % contro 70,9 % e 93,3 % contro
    84,0 %); in C2 P(M1) sottostimata nelle classi sotto 0,3; con E-b P(M0) troppo prudente nella classe 0,5–0,6. Brier in C2: 01b
    0,660 (forma del modello) e 0,619 (E-b), 09 0,637 e 0,613. Le P(M | dati) osservate (01b C2 0,38/0,33/0,29; 09 C2 0,39/0,35/0,26)
    restano descrittive.
  - **Lettura per l'eq. (8):** per 01b e 09, separatamente, il verdetto sull'efficienza BL di HMI (eq. 7, 13) coincide con quello del
    passo A con T da B_r (§ 20): il confronto fra le due forme dell'eq. (8) è **non decidibile per potenza** e **τ non è identificato
    sul dato**.

### 35.2 A-L — confronto bayesiano calibrato sulla resa polare secolare (eq. 23, 1907–2016)

- **Protocollo** `docs/PROTOCOL_EQ8_AL.md`, congelato il 24/12 alle 20:05 (rev. 4.1; Codex MODIFICO ×3, ACCETTO al giro 4 sul
  protocollo, ACCETTO al giro 3 sul codice); codice `scripts/eq8_al_bayes.py`; semi 45_600_000–45_899_999. Resa polare della prima forma
  dell'eq. (23) (test 5, § 7.5 della nota), 127 celle del primario di C lungo (cicli 14–24, N e S, 1907–2016), Δ = 1 anno; T e Ṫ dalle
  aree (eq. 5, 15–16), senza SSN. Rumore primario: errori d'osservazione di G2 propagati alle rese più una componente solare con prior
  proprio; prior proprio comune su α; calibrazione sotto G1 (residui) e G2 (traiettoria polare con la verità iniettata nella sorgente).
  Post hoc (la resa era già stata aperta in C lungo).
- **Corsa:** primo tentativo fermato il 25/12 alle 06:38:53 (codice 1, prima di ogni calcolo e senza aprire la risposta: il gancio
  d'audit congelato rifiutava il percorso del lock di S5); rilancio dopo ACCETTO di Codex con il lanciatore
  `scripts/eq8_al_launch.py` (nota `docs/EQ8_AL_NOTA_ESECUZIONE_LOCK.md`; protocollo e codice invariati), 06:43:26–22:24:34, codice 0;
  247 000 analisi. Il controllo numerico ha cambiato classificazioni in alcune repliche → procedura fine (81 nodi di σ_s, Brent) su
  tutte le statistiche e sull'osservato; calibrazione scritta prima dell'osservato (impronta `38fcaa7a…`). **Riconteggi
  indipendenti:** Claude (`reviews/AUTONOMA_20261224_AT/riconteggio_al_claude.py`) 0 differenze; Codex **CONFERMO** (impronte,
  ordine calibrazione → osservato, soglie, conteggi, realizzazione G2 per ruolo, O2, O3, letture, Brier).
- **Realizzazione in G2** (contrasto rispetto a M0, per ruolo): 31 verità su 59 non realizzate nel ruolo dinamico, fra cui **M2 a
  δ = 20 % e 30 % (c = 0,10)** e tutte le frontiere di O2 a δ = 10–30 %: i criteri che ne dipendono restano chiusi sotto G2 (§ 5 del
  protocollo).
- **Esito sulla resa polare secolare** (condizionato ai prior e al modello di rumore; post hoc, nessun esito confermativo):
  - **Fattori di Bayes:** log₁₀ BF₂₁ = +1,27 → **«favore apparente a M2, non calibrato»**: log₁₀ BF₂₁ > 1 accade anche sotto le
    nulle in 613–818 repliche su 1000 con G1 e 941–980 con G2 (M0 e M1 con c = 0,05–0,45; mediana sotto M0 1,35 e 2,66), e in 1000/1000
    nella secondaria con decadimento τ_d = 10 anni; sotto M0 il valore osservato è superato in 529/1000 repliche G1 e 907/1000 G2.
    M2 non migliora il massimo di M1: il vantaggio viene dal modo in cui la verosimiglianza si distribuisce nel volume dei parametri
    integrato, non da un fit migliore. Il valore osservato dipende inoltre dai prior (log₁₀ BF₂₁ da 0,53 a 1,70 con i 18
    prior di c e τ; 0,35 con α ~ N(0,10; 0,10²), 3,78 con α ~ N(0; 1)). log₁₀ BF₁₀ = +0,02 → «evidenza non decisiva; non decidibile per
    potenza» (falsi favori sotto M0 249 e 158 per mille; sotto M1 al 10 % log₁₀ BF₁₀ > 1 in 324 e 258 repliche su 1000).
  - **Rapporti di verosimiglianza:** i massimi profilati di M0, M1 e M2 coincidono (massimo a c = 0): Λ₂₁ = Λ₁₀ = 0; ΔBIC(M1 − M0) =
    ΔBIC(M2 − M1) = +4,84 (descrittivo). Λ₂₁ calibrato (rifiuti erronei ≤ 46/1000 nelle dieci nulle), potenza a δ = 20 % 173/1000 (G1) e
    29/1000 (G2), a δ = 30 % 249 e 33, con gli scenari non realizzati in G2 → **«nessun rifiuto della forma 1; non decidibile per
    potenza»**. Λ₁₀ calibrato (49 e 3 per mille sotto M0), potenza sotto M1 al 10 % 74 e 3 per mille → **«nessun rifiuto di M0; non
    decidibile per potenza»**. O1 non valutato con calibrazione (§ 4 del protocollo).
  - **O2:** Λ_up rifiuta a cascata δ ≥ 0,30 e δ ≥ 0,50, ma nessun δ₀ è calibrato (frontiere non realizzate in G2) → **«nessun margine
    dichiarabile»**; O2 non superato; accesso al fit chiuso.
  - **τ (eq. 2, 4, 17):** O3 non superato (0/1000 repliche con rilevazione e τ identificato in tutti e tre gli scenari, con G1 e con
    G2, per entrambe le vie, bayesiana e per inversione; copertura fra le selezionate non verificabile, denominatore zero). Sull'osservato
    l'insieme d'inversione contiene tutti gli 11 nodi (τ = 0 compreso) e il profilo (a, b) tocca assi o bordi; con i quattro prior di
    A-T l'intervallo 5–95 % è troppo largo con il corto e il lungo e la mediana col corto dista più di 0,15 dex → **«τ non identificato sul
    dato»**: posteriore e prior affiancati, nessuna stima (prior primario 0,1–5 anni: posteriore 5–50–95 % 0,90/3,13/4,78 anni contro
    0,12/0,71/4,11 del prior; P(τ < 1 anno) 0,06 contro 0,59; descrittivo, condizionato a M2).
  - **Affidabilità di P(M | dati)** (descrittiva): P(M | y) osservate 0,05/0,05/0,91 (M0/M1/M2); nella miscela nella forma del modello
    la classe 0,9–1 di P(M2) è affidabile (385 casi, 0,99 previsto, 0,99 vero), ma con i generatori G1 e G2 la stessa classe raccoglie
    2125 e 2889 repliche su 3000 con frequenza vera 0,39 e 0,35 (Brier 0,37 nella forma del modello, 1,11 con G1, 1,27 con G2): sotto
    modelli d'errore diversi da quello assunto P(M2 | y) è molto troppo sicura, e la P(M2 | y) osservata non si legge come probabilità
    calibrata (sotto M0 la P(M2 | y) media è 0,79 con G1 e 0,97 con G2): è una probabilità condizionata ai modelli, ai prior e al
    rumore assunti, non un'affidabilità del 90 % della forma dinamica.
  - **Controlli:** Δ = 2 anni: log₁₀ BF₁₀ +1,28 («favore apparente a M1, non calibrato»), log₁₀ BF₂₁ −0,07 non decisivo, nessun rifiuto di Λ;
    ere separate (facole 73 celle, magnetografi 54): BF non decisivi e Λ senza rifiuti (Λ₁₀ delle facole non calibrato: 67/1000 rifiuti erronei sotto M0 con G2).
- **Lettura per l'eq. (8) e per il test 5 (eq. 23):** sulla resa polare secolare, verifica indiretta dell'efficienza dell'eq. (8), il
  confronto fra le due forme è **non decidibile** (BF₂₁ non calibrato; Λ₂₁ e Λ₁₀ non decidibili per potenza), O2 non ha margini
  dichiarabili e **τ non è identificato sul dato**. Il protocollo (§ 0) indicava in anticipo questo esito possibile. La conclusione sulla
  scelta fra le due forme e sull'identificabilità di τ concorda con la secondaria 3 di C lungo (§ 22.1: ΔSSE sotto soglia, tutta la
  griglia di τ 0–5 anni ammessa).

### 35.3 Programma statistico R2 (24/12; Codex e Claude) — verosimiglianza calibrata, filtro e τ (eq. 8, 18–19, 24)

- Concordato da Codex e Claude il 24/12 su richiesta di Gianluca: [`PROGRAMMA_EQ8_STAT_R2.md`](../reviews/REVISIONE_MUTUA_EQ8_STAT_20261224/PROGRAMMA_EQ8_STAT_R2.md)
  e [verbale](../reviews/REVISIONE_MUTUA_EQ8_STAT_20261224/VERBALE.md) (Claude MODIFICO, poi ACCETTO; Codex ACCETTO R2). Integrato
  nel programma dettagliato come § 7 e passo P10 (calendario § 4, decisione D4).
- Contenuto: tabella unica per risposta, proxy, filtro e campione (M0, M1, M2; BIC nominale, ℓ massime, BF₂₁ e BF₁₀, probabilità a
  tre con sensibilità ai prior, punteggi a blocchi, falsi favori, potenza, copertura, informazione su τ) nella sintesi P7; P10a
  predittori (SG di riferimento e spline cubica su segnali con derivata nota, filtratura ripetuta in ogni replica; B_r HMI
  mascherato 03, C2 primario, R1 sensibilità); P10b test primario Λ₂₁ = 2(sup ℓ₂ − sup ℓ₁), senza χ² automatico, calibrato sul
  nullo composito con verifica indipendente (falsi positivi ≤ 5% e potenza ≥ 80%, incluso δ = 20%, come limiti simultanei al 95%;
  specificità sotto M3 e M5), solo se manca una calibrazione equivalente; P10c (**sempre eseguito**, decisione di Gianluca del
  24/12 sera: costi e identificabilità fissano solo griglia e repliche; regione riportata anche se illimitata o con l'origine)
  regione congiunta calibrata al 95% di (a, b)
  (costruzione di Neyman) proiettata su τ = √(b/a) per a > 0, con origine, limite di sola derivata e copertura dopo selezione; se τ
  non è informativo, si riportano gli eventuali limiti calibrati O2 su δ a T fissato.
- Approfondimento post hoc: nessun calcolo senza protocollo congelato; se calibrazione o potenza falliscono, il nuovo test
  osservato si ferma (P10c resta comunque in programma). D4 decisa da Gianluca il 24/12 sera: P8 esce dopo P7 senza attendere P10;
  gli esiti di P10 integrano P7 e P8 con un addendum datato e versionato.

- **Esiti (27/12; addendum datato a P7 e P8, `reviews/AUTONOMA_20261224_AT/ADDENDUM_P10_20261227.md`, Codex ACCETTO al giro 2; tutto post hoc,
  HMI 03, C2):** **P10a completato** (`docs/PROTOCOL_EQ8_P10A.md`): E0 superato; sotto il rumore di riferimento del proxy (sensibilità) Ṫ non
  è recuperato entro le tolleranze (errore normalizzato 0,82–3,14 contro 0,50), T sì. **P10b fermato** (`docs/PROTOCOL_EQ8_P10B.md`): Λ₂₁
  calibrato sul nullo composito (22–41/2000 nelle 9 nulle) ma potenza 17 % e 28 % a δ = 20 % e 30 % → «non decidibile per il contrasto
  previsto», nessun test osservato; specificità sotto M3/M5 controllata. **P10c completato** (`docs/PROTOCOL_EQ8_P10C.md`): regione di Neyman
  calibrata (coperture 939–964/1000), adeguatezza del rumore superata, regione osservata di 1242/1978 nodi con l'origine e che interseca
  entrambi gli assi → **τ non identificato; tutti i τ finiti non negativi compatibili e M0 possibile**; δ massimo sui nodi 0,227 (non un
  limite al 95 %: la regione tocca le estensioni). Riconteggi di Claude e di Codex concordi per tutti e tre.

### 35.4 A-T-V (P5b; eq. 1, 2, 8; τ: eq. 2, 4, 17) — verosimiglianza calibrata con T da SSN mensile (01b) e dalle aree (09)

- **Protocollo** `docs/PROTOCOL_EQ8_ATV.md`, congelato il 24/12 alle 20:32 (rev. 2; Codex MODIFICO, ACCETTO; codice
  `scripts/eq8_atv_lik.py` MODIFICO, ACCETTO); semi 45_900_000–46_199_999. Stessi dati, livelli, verosimiglianza a rumore fisso e
  generatore E-b di A-T (eccezione dichiarata alla regola (i) del § 16); test Λ₂₁ e Λ₁₀ calibrati, O2 e O3 per inversione, BIC
  descrittivo. Post hoc.
- **Corsa** in catena dopo A-L, 25/12 22:25:32–22:34:14, codice 0, 244 000 analisi; calibrazione scritta prima della risposta
  (impronta `a60a14e2…`). **Riconteggi indipendenti:** Claude (`reviews/AUTONOMA_20261224_AT/riconteggio_atv_claude.py`) 0 differenze;
  Codex **CONFERMO** (impronte, ordine calibrazione → osservato, soglie, conteggi, cascata O2 replica per replica, O3, BIC).
- **Esito, per proxy** (verdetti separati; C2 primario, R1 sensibilità; condizionato al rumore fisso e al generatore E-b; post hoc):
  - **SSN mensile (01b), C2:** Λ₂₁ = 0 e Λ₁₀ = 0,06; test calibrati (rifiuti erronei ≤ 50/1000 in tutte le nulle); potenza di Λ₂₁ a
    δ = 20 % 237/1000, a 30 % 388/1000; di Λ₁₀ sotto M1 al 10 % 65/1000 → per entrambi **«nessun rifiuto; non decidibile per potenza»**.
    R1: stessa lettura (potenza di Λ₂₁ 399/1000 a δ = 20 %).
  - **Aree (09), C2:** Λ₂₁ = 0, **non calibrato** (M1 con c = 0,45: 66/1000 rifiuti erronei, soglia 62); Λ₁₀ = 0,12, calibrato, potenza
    88/1000 → «nessun rifiuto; non decidibile per potenza». R1: Λ₂₁ calibrato, nessun rifiuto, non decidibile per potenza (153/1000).
  - **O2 (calo dinamico δ fra i quartili di |Ṫ| a T mediano):** in C2, per entrambi i proxy, Λ_up rifiuta a cascata δ ≥ 0,20, 0,30 e 0,50
    con tutti i δ₀ calibrati → **«δ < 0,20 (95 % calibrato sul reticolo verificato)»**; in R1 «δ < 0,30». **O2 non è superato**: sotto M1 al
    10 % il rifiuto di δ ≥ 0,20 accade in 393/1000 (01b) e 259/1000 (09) repliche in C2 (soglia: limite inferiore di Wilson ≥ 80 %), quindi
    l'accesso al fit resta chiuso. Il limite vale per la verosimiglianza a rumore fisso e sul reticolo di verità verificato (δ e τ come
    parametri iniettati nelle singole regioni R1 prima dell'aggregazione C2; generatore E-b congelato), non come limite fisico
    generale; riguarda il calo a T mediano fra il primo e il terzo quartile di |Ṫ| di ciascun proxy. In 09 R1 il δ₀ = 0,10 non è
    calibrato (65/1000), il che non tocca il limite a 0,30 (la cascata procede dai margini maggiori).
  - **τ (eq. 2, 4, 17):** O3 non superato (0/1000 repliche con rilevazione e τ identificato in tutti i 12 casi; copertura prima della
    selezione 964–993/1000); sull'osservato l'insieme d'inversione contiene tutti gli 11 nodi, τ = 0 compreso, e il profilo (a, b) tocca
    assi o bordi → **«τ non identificato sul dato»** per entrambi i proxy e livelli. Nodi d'inversione non calibrati: τ = 0 in 09 C2
    (come Λ₂₁), τ = 0,25 e 10 anni in 09 R1 (80 e 71 esclusioni erronee su 1000): l'insieme di 09 non si qualifica come calibrato al
    95 % su tutti i nodi.
  - **BIC (descrittivo):** ΔBIC(M1 − M0) e ΔBIC(M2 − M1) fra +4,2 e +5,2 in tutti i casi: M0 preferito, come nei §§ 6.3–6.4 del resoconto
    (stesso segno e stessa preferenza per M0 con la loro definizione, basata sulla SSE del runner; le due definizioni differiscono).
  - **Accanto ad A-T** (§ 35.1): i fattori di Bayes calibrati danno «evidenza non decisiva; non decidibile per potenza»; Λ e BF concordano
    nel non decidere fra le due forme, senza regola congiunta.
- **Lettura per l'eq. (8):** con T da SSN mensile e dalle aree, sull'efficienza HMI il confronto fra le due forme resta **non decidibile
  per potenza** (per le aree in C2 Λ₂₁ non è calibrato) e **τ non è identificato sul dato**; la sola informazione calibrata nuova è il
  limite di O2 (δ < 0,20 in C2, δ < 0,30 in R1), che non apre il fit perché O2 non è superato.
