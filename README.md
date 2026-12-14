# SHARP BL — sorgente Babcock–Leighton e quenching del tilt con HMI

**Ultimo aggiornamento:** 11 dicembre 2026. Branch `v8.4-python-gianluca` (porting Python di Gianluca Santagati della
pipeline SHARP BL v8.3 di Paolo Romano). Questo README spiega **che cosa abbiamo fatto, che cosa abbiamo ottenuto, come
si confronta con la letteratura e che cosa si può migliorare**. La parte tecnica (installazione, avvio della pipeline,
parametri) è in [docs/README_TECNICO.md](docs/README_TECNICO.md). Considerazioni e decisioni recenti dell'utente:
[docs/RISULTATI_E_CONSIDERAZIONI.md](docs/RISULTATI_E_CONSIDERAZIONI.md). Piano operativo:
[docs/BL_HMI_WORK_PLAN.md](docs/BL_HMI_WORK_PLAN.md); piano generale: [docs/BL_WORK_PLAN.md](docs/BL_WORK_PLAN.md);
storia dettagliata: [docs/HANDOFF.md](docs/HANDOFF.md).

**Come leggere i numeri.** Ogni risultato ha un'etichetta: *validato* (supera una validazione pre-registrata su
simulazioni), *descrittivo* (stima con intervallo nominale, senza verdetto), *non rilevato*, *superato* (sostituito da
un'analisi successiva). Un intervallo che contiene lo zero non è un limite all'effetto. Le fonti sono indicate con il
file e il commit; i numeri sono quelli delle fonti (virgola decimale come nei documenti).

---

## 1. Domanda scientifica e organizzazione

**Priorità dal 14 dicembre 2026: solo l'equazione (8) della [nota di aprile](docs/sharp_bl_diagnostics.pdf) (5 pagine).** Gli altri filoni (D3–D1, campo polare a più origini, seguiti di B1) sono in pausa. Si lavora con solo HMI, **senza SSN** (nemmeno come verifica). **Variante A, fedele alla nota:** T = √(proxy magnetico HMI), proporzionale a B_φ come T = √SSN nella nota; τ ha il significato della nota. **Variante B:** proxy HMI diretto (∝ B_φ²). **Tutti i test dell'equazione (8) fatti fino al 13/12 (primo test a celle, forme fisiche, potenza) usano la variante B**; la variante A si prepara con il protocollo R1/C2 rev. 3 ([bozza](docs/PROTOCOL_EQ8_HMI_R1_C2_DRAFT.md), [confronto con la nota](reviews/EQ8_NOTA_APRILE_CONFRONTO_20261214.md)), prima A e poi B, con revisione reciproca Claude–Codex.

**Domanda centrale sul quenching (equazione 8).** A parità di ampiezza dell'attività, l'efficienza della sorgente
Babcock–Leighton diminuisce quando l'attività cambia rapidamente? Il confronto è tra un modello dipendente dalla
sola ampiezza, ε_BL = f(T), e un modello che usa anche il tasso di variazione, ε_BL = f(T, τ·dT/dt).
L'efficienza ε_BL = S_BL / ΣΦ si calcola con le equazioni (9) e (13) della nota. La misuriamo dalle regioni SHARP
separatamente per emisfero, su rotazioni di Carrington per allinearci alle sinottiche HMI. Per il confronto del progetto l'ampiezza di T e la sua
derivata si stimano dalle immagini magnetiche HMI. Il primo proxy è il campo radiale non segnato nella fascia
di attività, misurato dalle mappe sinottiche per emisfero. Il termine quadratico in τ·dT/dt dell'equazione 2
predice una soppressione con la grandezza del tasso, sia in crescita sia in declino a pari ampiezza.
[Nota scientifica di aprile 2026](docs/sharp_bl_diagnostics.pdf) · [Disegno e serie magnetica HMI](docs/EQ8_HMI_DESIGN.md)

**Primo test osservativo dell'equazione (8), esito indeciso.** Su 312 celle di 172 rotazioni HMI, il contrasto tra
tasso di variazione alto e basso è −0,380 Mm [−1,294; +0,533] a parità di ampiezza. Aggiungere il tasso riduce
l'errore quadratico medio sui blocchi riservati dello 0,10% nel confronto principale. La verifica sintetica è
superata. [Protocollo congelato](docs/PROTOCOL_EQ8_HMI.md) · [Risultati e riproduzione](docs/EQ8_HMI_RESULTS.md) · [Verifiche di robustezza](docs/EQ8_HMI_ROBUSTNESS.md) · [Pilota a settori complementari](docs/EQ8_HMI_SPLIT_RESULTS.md) · [Pilota con impronte SHARP mascherate](docs/EQ8_HMI_MASK_RESULTS.md) · [Efficienze e altre diagnostiche della nota](docs/EQ8_HMI_SOURCES_RESULTS.md) · [Letteratura e verifica proposta](docs/EQ8_BL_LITERATURE_AND_NEXT_TEST.md) · [Fit delle formule (1) e (2) e verifica JSOC](docs/EQ8_HMI_PHYSICAL_LAG_RESULTS.md) · [Pilota vettoriale Bφ](docs/EQ8_HMI_VECTOR_RESULTS.md)

**Domanda generale** (obiettivi approvati il 25 novembre 2026 da utente, Paolo Romano e Alessandro Bonanno): quanta
parte del campo polare osservato si spiega con la sorgente Babcock–Leighton (BL) misurata nelle regioni attive, con il
suo eventuale quenching, e con quale errore?

Nel piano i pilastri sono due (sorgente BL; quenching); qui il filone 3 (B1, B2, sintesi P) è separato per chiarezza ma
appartiene al pilastro della sorgente BL. Tre filoni:

| Filone | Domanda | Stato all’11 dicembre (in pausa dal 14/12, tranne l'equazione 8) |
|---|---|---|
| **1. Tilt e quenching** | L'attività riduce il tilt delle regioni bipolari? Da che cosa dipende il tilt? | Quenching con l'attività non rilevato (anche in MQ); tilt–flusso entro meno fra regioni +3,81° [+1,30; +6,33] (calibrato); Joy 25 − 24 +1,78° [−1,27; +4,61], concordanza L2 +0,32° e +0,50°; 3e −5,32° [−11,91; +1,27] (indeciso); 3f, con tutte le epoche e la posizione sul disco separata: nessun salto brusco al massimo di flusso (δ = −0,03° [−2,05; +1,77]). Campo locale (proxy ispirata a Jha, fit unico dell'8/12): quenching non rilevato, stima di segno opposto (+3,48° ± 1,39° a 16° fra 2 e 3,5 kG, descrittiva); calo del contrasto a ±50°: nessuna distorsione flusso × longitudine provata riproduce insieme contrasto e calo (3a-a), pendenza entro regione decrescente verso il bordo (3a-b, descrittivo); 3g (evoluzione graduale): non separabile con questo disegno, nessun fit osservato; confronto predittivo: B4 a 30 blocchi chiuso a 29/30, con il blocco 24 ancora fuori dai limiti; nessun confronto osservato D3–D1. |
| **2. Sorgente BL e trasporto** (priorità dal 7/12) | Il bipolo rappresenta la mappa? Il trasporto superficiale (SFT) riproduce l'evoluzione osservata? | Mappa–bipolo chiuso (dipolo a 3 anni: mediana −0,7 %, per tipo di regione); verifica SFT completata su 48/48 coppie. Per i baricentri e il dipolo locale, BT favorisce persistenza e sola rotazione rispetto al trasporto di riferimento, su orizzonti di 1–4,5 giorni. |
| **3. Dalla sorgente al campo polare (P)** | Le regioni misurate costruiscono il campo polare osservato? | B2: confronto con Wang su un punto per emisfero. B1: contributo di −0,105 G al riferimento, con segno sensibile al trasporto. Disegno a più origini congelato, verifica da eseguire. |

Il [confronto con la letteratura](docs/LETTURA_LETTERATURA_QUADRO_20261210.md)
riassume i tre filoni. La [nota dell’11 dicembre](reviews/NOTE_CODEX/ESITI_E_RIPRESA_PER_CLAUDE_20261211.md)
riporta le prove sintetiche B4 e i prossimi passaggi della verifica polare.

**Figure di sintesi (9/12):** `figures/RESULTS_20261209/` — verdetti BT, riepilogo SFT per grandezza, intervalli del tilt (dati in `data/*.csv`).

**Fase attuale: HMI, con il ponte fra strumenti riaperto.** Il 7/12 sono state misurate 13 terne MWO–MDI–HMI del 2010 (MDI − HMI entro circa 1°); BQ-M completo (MWO 1974–2012 + MDI + HMI) dopo la verifica SFT.

**Metodo di lavoro.** Le analisi con protocollo o ricevuta sono pre-registrate: protocollo scritto e congelato (SHA-256 e
commit) prima di guardare i dati (le analisi successive non cieche sono dichiarate come tali), prove sintetiche prima delle stime, riconteggio indipendente degli output, revisione incrociata fra
Codex e Claude, via esplicito dell'utente. Le analisi non cieche sono dichiarate.

---

## In una pagina: tutto quello che abbiamo fatto nel progetto

Ogni riga è un pezzo di lavoro concluso o in corso, con la regola di lettura fissata prima. Etichette: **ottenuto**
(risultato con regola fissata prima), **descrittivo**, **non rilevato**, **indeciso** (intervallo che contiene lo zero o
segnale dipendente dalle scelte), **in corso**, **da fare**. Confronto con la letteratura e novità:
[docs/ARTICOLO_RISULTATI_E_NOVITA_20261207.md](docs/ARTICOLO_RISULTATI_E_NOVITA_20261207.md).

| Filone | Lavoro | Domanda | Risultato chiave | Stato | Dove |
|---|---|---|---|---|---|
| Misura | **Catalogo P1** (porting Python della v8.3 di Paolo Romano) | S_BL, dipolo, tilt, flusso per ogni HARP SHARP 2010–2026 | 14195 record di 7133 HARP; campione S 2485 primari | ottenuto | §2 |
| Misura | **P3, confronto con BARD** | Geometria e convenzioni corrette? | Tilt: distanza assiale mediana 3,4°; leading 97,1 %; ampiezze non calibrate (rapporto flussi 1,67) | ottenuto | §2.1 |
| Misura | **Controlli** (dominanti, morfologia, sensibilità, riproducibilità) | Errori di misura? | Nessun errore macroscopico; il 10 % delle regioni porta il 62–72 % di Σ\|S_BL\| | descrittivo | §2.2 |
| 1 Tilt | **P2, T0–T5** e **P2f** (T3 validato) | Il tilt cala con l'attività? | T1 Joy γ0 = 24,1°; T3 β = −3,59 [−10,58; +3,41] | non rilevato | §3.1–3.2 |
| 1 Tilt | **Q1–Q3** | Joy fra cicli, latitudine, flusso | Q1 +3,27° (validazione non superata) | descrittivo | §3.3 |
| 1 Tilt | **BQ-HMI** (bayesiano, L1/L2, HN20) e **MQ** | Quenching con l'attività emisferica | Contrasto a 16° −0,65° [−1,63; +0,34]; MQ β = −2,25 [−6,6; +2,1]; BIC: M0 favorito | non rilevato, con bassa sensibilità agli effetti moderati | §3.4, §3.6 |
| 1 Tilt | **BQ-D** (R1–R5, appendice A, A3, R4) | Da che cosa dipende il tilt? | A 16° un flusso dieci volte maggiore va con **+2,18 ± 0,95°** a parità di attività (R2); selezione BIC indecisa (R4: 9/20 inconclusivi); A3 senza verdetto | associazione ottenuta; BIC indeciso | §3.5, §3.6 |
| 1 Tilt | **Tilt–flusso giornaliero** (entro contro fra regioni) | Il tilt cresce con il flusso dentro la stessa regione? | **+3,81° [+1,30; +6,33]** entro ±40° (calibrato); a ±50° +1,55°; il calo non è riprodotto dalle distorsioni flusso × longitudine provate (3a-a) | ottenuto (causa del calo aperta) | §3.6 |
| 1 Tilt | **Joy 24–25** (protocollo congelato) + **concordanza L2/MQ** | Il ciclo 25 ha una legge di Joy diversa? | +1,78° [−1,27; +4,61]; L2 +0,32° e +0,50° | ottenuto: compatibile con zero | §3.6 |
| 1 Tilt | **3e** (emendamento E1) | Tilt dopo meno prima del massimo, a parità di flusso | −5,32° [−11,91; +1,27] (copertura misurata 93,8 %); con i pesi di flusso +3,09° | indeciso | §3.6 |
| 1 Tilt | **Campo locale** (proxy ispirata a Jha) | La pendenza di Joy cala con il campo massimo? | R3 e R4 non rilevati; stima di segno opposto: +3,48° ± 1,39° a 16° fra 2 e 3,5 kG, stesso segno in tutte le 5 sensibilità (direzione non pre-registrata: descrittiva) | ottenuto: quenching locale non rilevato | §3.6 |
| 1 Tilt | **Previsione fuori campione** (D3 contro D1, 30 blocchi) | Il flusso migliora la previsione del tilt? | B4 ufficiale a 29/30. Nel blocco 24 sintetico, il nuovo stimatore a 1.024 particelle dà MCSE preliminare 0,557 nat per D1 e 0,093 per D3 | collaudo da completare; potenza e D3–D1 osservato in attesa | §3.6 |
| 2 Sorgente | **Ripetibilità C** | Quanto cambiano le misure in 1–2 ore? | ΔD/S_D 0,0088; tilt 3,13° grezzo | ottenuto | §4 |
| 2 Sorgente | **Mappa contro bipolo** (72 HARP, A1–A3) | Il bipolo rappresenta la mappa nel dipolo futuro? | A tre anni mediana −0,7 % [−26; +13 %]; entro pochi % a flusso basso, ±30 % ad alto | ottenuto | §4 |
| 2 Trasporto | **SFT sull'evoluzione osservata** (24 sviluppo + 48 verifica) | Il trasporto riproduce le mappe HMI 1–4,5 giorni dopo? | Verifica 48/48 (9/12). Riepilogo descrittivo: L² migliorata quasi sempre, flussi per polarità quasi mai (il trasporto toglie ~44 % per polarità conservando il netto; il flusso osservato cresce perché ogni coppia finisce al massimo di USFLUX) | ottenuto (finestre che finiscono al massimo di flusso) | §4 |
| 2 Trasporto | **BT** (confronto bayesiano MP/MR/MS) | Quale modello predice meglio? | Posizioni: MP e MR preferiti a MS (ΔS −66,8 [−109,1; −27,2] e −69,5 [−107,8; −36,3]), MR e MP non distinguibili; dipolo locale uguale | ottenuto (calcolo unico, 9/12) | §4 |
| 3 Polare | **B2**, verifica della previsione di Wang et al. 2026 | La previsione per marzo 2026 è giusta? | Nord −0,65 G contro −0,72 ± 0,21 previsti | ottenuto (un punto per emisfero) | §5.1 |
| 3 Polare | **Versioni delle mappe sinottiche** | Le polfil archiviate usano dati futuri? | Sì: rigenerate per circa un anno → mappe non riempite per le previsioni | ottenuto | §5.2 |
| 3 Polare | **B1**, attribuzione del campo polare Nord 2025–26 | Quanto campo polare spiegano le regioni HMI? | ΔB_W = −0,105 G nel trasporto di riferimento alla CR 2308, con intervallo descrittivo [−1,69; +1,12] G. Le sensibilità cambiano il segno | calcolo valido; attribuzione aperta | §5.3 |
| 3 Polare | **Verifica a più origini** | Il trasporto prevede meglio della persistenza? | Orizzonti di 7 e 13 rotazioni, 140 mappe verificate | disegno congelato; esecuzione da preparare | §5.3 |
| Strumenti | **MDI** (piloti, Q4) | MDI è confrontabile con HMI? | MDI − HMI d_γ −0,21° (20 casi) | descrittivo | §6.1 |
| Strumenti | **MWO 1974–2012** (catalogo, T3) | Quenching su quattro cicli? | β₃ = −4,93 [−10,21; +0,34] | descrittivo | §6.2 |
| Strumenti | **Terne MWO–MDI–HMI** (BQ-M) | I tre strumenti misurano lo stesso tilt? | MDI − HMI \|d_ax\| 0,92°; MWO − HMI 7,83° (regioni deboli 2010) | descrittivo | §6.3 |

---

## 2. Dati e misura (catalogo P1)

- **Dati:** mappe SHARP CEA di HMI (`hmi.sharp_cea_720s`, `Br` e `bitmap` da JSOC), maggio 2010 → settembre 2026:
  inventario dei metadati 8296 HARP; il catalogo misura 14195 record (primari e di controllo) di 7133 HARP; circa 5,69 GB
  di FITS (inventario recente). Usiamo **sia le immagini** (verifica
  mappa–bipolo, SFT) **sia i numeri del catalogo** che ne derivano.
- **Pipeline:** porting Python della v8.3 di Paolo Romano (IDL/SolarSoft), con correzioni: WCS completa (CEA obliqua) e
  grandezze sulla sfera; bitmap ≥ 33 e soglia 100 G; ciclo assegnato dalla latitudine nelle sovrapposizioni 2010–11 e
  2017–21. Il metodo legacy riproduce esattamente la v8.3 sul caso 2024-05-08.
- **Grandezze per HARP:** S_BL = hale_sign·Φ·d·cos λ·sin α (Mx cm); contributo al dipolo assiale
  D = 3/(4πR²) Σ Br sin λ dA (G); D_bal = 3/(4πR²)·Φ̄·(⟨sin λ⟩₊ − ⟨sin λ⟩₋); tilt, flusso, separazione, latitudine.
- **Record primario:** il più vicino al meridiano centrale (|LON_FWT| minimo entro 30°); record di controllo: USFLUX
  massimo entro 60°. Il primario è scelto per posizione: non è all'emersione e può coincidere o no con il record di
  massimo USFLUX osservato (rilevante per §3.5).
- **Protocolli congelati il 3 novembre:** P1 (3983975), P1b (QUALITY 0x80, 8c363c2), P1c (regola del ciclo, non cieco,
  23bc8af), P1d, P1e (sostituisce la sola regola delle ricomparse di P1d; ricomparse candidate: 443 HARP in 373 famiglie; 6,2 %
  segnalati contro 1,2 % con longitudini casuali). Catalogo: `results/P1/P1_SBL_CATALOG_BY_HARP.csv` (120f852). Campione S delle analisi di
  quenching: **2485 record primari HARP**, 210 CR rappresentate in P2 (in BQ: griglia temporale di 221 CR, 394 celle
  CR × emisfero).

### 2.1 Validazione esterna con BARD (P3)
Protocolli P3 (6ffa258), P3b, P3c (non cieco); risultati `docs/P3_RESULTS_C1.md` (9824ac4).
- 999 regioni (circa 69 % di BARD-HMI): distanza assiale mediana del tilt 3,4° [3,1; 3,8]; correlazione circolare
  Fisher–Lee 0,72; polarità leading concorde 97,1 %; separazione Spearman 0,80; |Δλ| 0,21°. BARD-MDI (68): 2,1°.
- **Rapporti dei flussi nostro/BARD: 1,67 (C1 contemporaneo, 999 abbinamenti), 1,82 (C2 controllo, 962), 0,95 (C2
  primario, 829).** L'accordo riguarda soprattutto il ciclo 24.
- **Verdetto:** accordo con BARD su geometria e convenzioni secondo tutti i criteri pre-registrati. **L'ampiezza di
  S_BL, D e Φ non è validata**; il rapporto non è una calibrazione.

### 2.2 Controlli della misura
- **HARP dominanti** (piano f805c5a, risultati 36676a9): 120 HARP; i 20 dominanti per gruppo portano 21,5–35,1 % di
  Σ|S_BL|; valori P1 riprodotti dai FITS entro la precisione macchina; lettura mirata delle 30 schede 25S con seconda
  lettura esterna: compaiono complessi, **nessun errore macroscopico riconosciuto**.
- **Concentrazione:** il 10 % delle regioni porta il 62–72 % di Σ|S_BL|.
- **Morfologia** (21dfe6d, A2 su 24N, 24S, 25N: 90 letture, 30 doppie): accordo 24/30 sulle classi (esattamente alla
  soglia) e 23/27 sull'indicatore C; studio della categoria S sospeso.
- **Fattoriale maschera/geometria/ciclo** (esplorativo): domina la maschera (Φ relativo 0,30; tilt 5,6°); 1702 record
  validi in v8.3 diventano non validi in v8.4.
- **Sensibilità** (`docs/SENSITIVITY_SUMMARY.md`, descrittiva): le ricomparse candidate sono il 9–12 % dei primari validi ma
  portano il 23–26 % di Σ|S_BL|; usare il record di controllo al posto del primario moltiplica S_BL netto per 1,19–1,67
  e Φ per 1,89–2,18 (rapporti dei rispettivi campioni, con selezioni diverse; selezione ed evoluzione confuse).
- **Riproducibilità fase 1** (piano 0f51e61): 5 CSV delle figure P1 identici byte per byte; le altre 107 tabelle non
  ancora verificate.

**Da migliorare:** calibrazione dell'ampiezza (rapporto 1,67 con BARD; ARISE moltiplica i flussi HMI per 1,36); manifesto
SHA di tutte le tabelle; lettura mirata delle dominanti negli altri gruppi (24N, 24S, 25N). ARISE usa 1,36 per portare
flussi e dipoli delle sue sinottiche HMI sulla scala MDI: è un confronto diverso dal nostro rapporto con BARD.

---

## 3. Filone 1 — tilt e quenching

Il **quenching del tilt** è l'ipotesi che più attività riduca il tilt medio (la legge di Joy si appiattisce), limitando
la sorgente BL e quindi il ciclo successivo. Lo abbiamo cercato in tre modi successivi: test frequentisti P2/P2f,
approfondimenti Q1–Q3, confronto bayesiano BQ-HMI e BQ-D.

### 3.1 Test P2 (novembre): T0–T5
Protocollo `docs/PROTOCOL_P2_QUENCHING.md` (7d97267), bootstrap a blocchi di CR. Intervalli nominali al 95 % per T1, T2,
T4, T5; al 97,5 % per T3. T0 è una simulazione con la procedura storica non validata; T3 storico è descrittivo. Risultati
`docs/P2_RESULTS_DESCRIPTIVE.md` (c41fa4c).

| Test | Risultato | Etichetta |
|---|---|---|
| T0 potenza per iniezione | rilevazioni 0,04 / 0,13 / 0,35 a −0,1 / −0,2 / −0,3·γ0; falsi positivi 0,035 | — |
| T1 legge di Joy | **γ0 = 24,1° [20,7; 27,6]**; c24N 25,5, c24S 20,3, c25N 29,2, c25S 21,7 | legge di Joy presente |
| T2 ciclo 25 − ciclo 24 | +3,3° [−4,1; 10,1] | descrittivo |
| T3 quenching con l'attività | β_T −3,6 [−8,0; 1,3] al 97,5 % | superato da P2f |
| T4 latitudine contro attività | β_L −0,63 [−1,10; −0,12], segno opposto alla previsione | descrittivo |
| T5 efficienza della sorgente | β_η −1,5·10⁻²⁶ [−7,5; 4,9]·10⁻²⁶ (circa −0,04 per unità) | descrittivo |

I test P2b–P2e (falsi positivi fino a 31–38/100, poi Monte Carlo AR(1) con falsi positivi 66–93 su 2000) non hanno
superato la validazione; le diagnostiche A–D hanno individuato il ruolo della componente temporale e della leva
(`docs/P2_DECISION_DESCRIPTIVE_FALLBACK.md`, ca30159).

### 3.2 P2f: T3 validato e applicato ai dati
- **Validazione** (protocollo 500c56a, 304000 righe, verifica indipendente 23/23): **T3 supera i criteri negli scenari
  provati** (falsi positivi 1,61–2,97 %, copertura 96,60–98,15 %), ma con **potenza 4,55–11,10 % a −0,2·γ0**. T5 **non
  validato** (falsi verdetti 3,35 % e copertura 96,10 % a −0,3·η̄ nello scenario con salti di 20 CR).
- **T3 sui dati HMI** (8ad8e61, `results/P2F/REAL_T3.csv`): **β̂_T = −3,59° per unità di attività (−0,149·γ0),
  SE 3,12, intervallo [−10,58; +3,41] al 97,5 % nominale: «non deciso», nessun effetto della griglia escluso**. Otto sensibilità tutte negative, tutti gli intervalli
  contengono zero.
- **T5** (approfondimenti T5-D1, T5-D2 con oracolo 54/54, potenza, proxy): lettura compatibile con un ruolo principale
  della componente temporale AR(1); **T5 resta descrittivo**, rinvio operativo (3148a36).
- **Informazione prospettica** (71c7d17): nessuna estensione dei dati risulta «potenzialmente sufficiente» per T5
  (massimo 19,2 % di riconoscimento contro l'obiettivo del 50 %).

### 3.3 Approfondimenti Q1–Q3 (20 novembre)
Protocollo `docs/PROTOCOL_HMI_FOLLOWUPS.md` (255e658). **La validazione di Q1 e Q2 non è superata**
(`docs/HMI_FOLLOWUPS_VALIDATION_RESULTS.md`: Q1 4,57 % di falsi verdetti con AR(1) φ = 0,9; Q2 3,25 % con salti a
gradino); stime **descrittive** (`docs/HMI_FOLLOWUPS_RESULTS.md`, 9dc41ad, riconteggio 19/19):
- **Q1, Joy ciclo 25 − ciclo 24** (finestra a fase confrontabile, 97,5 % nominale): +3,27° [−6,40; +12,94]; la stima
  centrale di k₂₅ − k₂₄ è positiva:
  verso **opposto** a quello atteso dal quenching fra cicli, ma l'intervallo include zero e la riduzione di riferimento
  (−2,3°).
- **Q2, latitudine con fase emisferica:** −0,68° [−1,56; +0,20]; il segno centrale resta negativo nella variante di fase
  emisferica.
- **Q3, Joy contro flusso della regione:** +9,53° per decade di flusso [−1,36; +20,42], non monotono fra i quintili.

### 3.4 BQ-HMI: confronto bayesiano (30 novembre – 2 dicembre)
Modello: γ = k_(c,h)·sin|λ| + componente temporale AR(1) + termine di famiglia + rumore con σ dipendente dal flusso; L1
gaussiano, L2 con residui t₄; MQ aggiunge β·(A_monthly − 1)·sin|λ| (A = attività emisferica mensile normalizzata). Protocollo congelato 187d5d6; nota
`docs/BQ_HMI_FIRST_RESULT_20261130.md`.
- **L1:** ℓ massimizzate −11501,186 (M0, 10 parametri) e −11500,512 (MQ, 11); ΔBIC(MQ − M0) +4,05 / +4,63 / +6,47
  (sensibilità euristica della penalizzazione) → M0 (senza quenching) favorito con tutte le penalità.
- **L2: β = −2,44, intervallo al 95 % [−5,88; +1,06], P(β < 0) = 0,92.**
- **Contrasto dell'attività a 16° (75º meno 25º percentile): −0,65° [−1,63; +0,34]** con la variazione temporale di
  Joy (HN20), −0,64° [−1,55; +0,28] senza.
- **Verdetto concordato:** «il quenching non è rilevato in nessuna delle due specificazioni e la stima è stabile alla
  variante HN20». −1,63° è l'estremo inferiore dell'intervallo credibile, **non un limite superiore all'effetto**.
- **Potenza** (studio L1, 20 repliche per valore): rilevazioni 1/20 a β = 0, 2/20 a −1, 3/20 a −2,5, 13/20 a −5
  (IC binomiale 95 % [0,41; 0,85]).
- **Adeguatezza (P2 predittivo):** «modello non adeguato» per M0 e MQ (persistenza dei residui circa 0,18, p = 0,003; code).
- Sviluppo numerico SMC (risposte simulate, blocco 8, G1, L2): validazione incrociata a 500 particelle (verifica a 320
  estrazioni, ESS 120 e 125).

### 3.5 BQ-D: da che cosa dipende il tilt (2–3 dicembre)
Confronto pre-registrato fra dipendenze: D1 (attività emisferica) contro D3 (flusso della regione a parità di attività),
D6 (pavimento della dispersione). Congelamento 99b3eb8, fase 1 4d45cdb.
- **Fase 1:** ℓ −11500,512 (D1, 11 parametri) e −11496,489 (D3, 12); ΔBIC(D3 − D1) −2,65 / −2,07 / −0,23 (penalità
  euristiche); **β̂ = +9,48 ± 3,34 per decade di flusso**.
- **Controllo sintetico dei falsi positivi (§5):** G_none 0/20, G_a 0/20, ma **G_floor 1 falsa rilevazione + 3 inconclusivi,
  totale conservativo 4/20 contro un massimo di 3/20: soglia non superata**. Per la regola congelata il confronto osservato **non si legge come rilevazione**; la fase 2
  resta chiusa e l'esito è un'**associazione descrittiva** (dbde47f). Potenza: G_l 9/20, G_l_small 1/20.
- **Appendice A** (non cieca, 220bda5): A1 residui t₄ +5,56 [+0,64; +10,49], ma fallisce il controllo predittivo P2; A2a con USFLUX +9,19 ± 2,85; A2b senza HARP
  con più numeri NOAA +6,95 ± 4,55, D1 favorito. **A4** (definizioni della letteratura, 3614626): contrasto alla Will
  +1,34 ± 1,53; pendenza alla Sreedevi +0,76 ± 0,97 °/10²² Mx contro il loro 3,19 ± 0,75: **non robusta**.
- **Analisi R1–R5** (ognuna congelata prima di leggere i tilt, non cieche):
  - R1, meridiano centrale, errori per cluster: **+8,32 ± 3,28 (p 0,015)**; senza HARP multi-NOAA +7,38 ± 4,37 (p 0,098);
  - R2, a classe di fase fissata (rispetto al massimo osservato di USFLUX entro ±60°): +7,90 ± 3,44 (p 0,025), cioè circa +2,2 ± 1,0° a 16° per un flusso dieci volte maggiore;
  - **R3a, record al massimo osservato del flusso: −0,65 ± 4,33, p 0,87** (L1 con 100 partenze −2,98 ± 4,43); R3b
    appaiato −8,88 ± 10,35: differenza incerta, potenza 13 % per una differenza di 8;
  - R4 (D6 contro D7, dispersione modellata in entrambi): calibrazione non superata — sotto il nullo G_floor 0 false
    rilevazioni ma 9/20 confronti numericamente inconclusivi, oltre la soglia di 3; potenza G_l 7/20 — quindi non eseguito
    sui dati;
  - R5: soglie 3e21 Mx +11,57 ± 4,85 e 5e21 Mx +9,84 ± 4,04; senza HARP misurati dopo il massimo +2,29 ± 4,43 (potenza 29 %);
    R5c intercette di fase +7,74 ± 3,40 (p 0,034).
- **A3** (predizione fuori campione D1 contro D3, ricevuta f0f3464c, 189c9fb): eseguito la notte 3→4 dicembre da una copia
  pulita al commit di congelamento (deviazione dichiarata: notte anticipata; nel repository principale il registro dei semi
  era stato esteso dopo il congelamento). Riconteggio: **4 coppie complete su 10, sotto il minimo di 8: nessuna
  classifica**; 6 fallimenti tecnici del controllo di convergenza (ESS o R̂). Il vantaggio predittivo del flusso resta senza
  verdetto e la fase 2 di BQ-D resta chiusa (`reviews/BQ_D_A3_OBSERVED_20261203/RISULTATO_A3.md`).

**Lettura complessiva del filone 1.**
1. **Quenching con l'attività: non rilevato** in tutte le analisi (T3, P2f, BQ-HMI, HN20). Le stime centrali sono
   negative, gli intervalli contengono zero; la potenza con i soli dati HMI è bassa per effetti dell'ordine di 1–2°.
2. **Il tilt cresce con il flusso al meridiano centrale.** La fase 1 di BQ-D è descrittiva (§5 non superato); R1 e R2,
   follow-up **non ciechi** con procedure calibrate sui generatori sintetici provati, danno evidenza positiva
   (p 0,015 e 0,025; senza HARP multi-NOAA p 0,098). Segno **opposto** al quenching locale. Al massimo osservato del
   flusso la stima è −0,65 ± 4,33 (p 0,87), ma il confronto appaiato è troppo impreciso (potenza 13 %) per stabilire
   che l'associazione cambi con il momento della misura. Ipotesi da verificare separando evoluzione, proiezione e
   selezione delle HARP (non un risultato): tilt e flusso crescono insieme durante l'emersione.
3. Con le definizioni di Sreedevi (A4) non riproduciamo la loro ampiezza.

### 3.6 Aggiornamento 4–7 dicembre
- **Tilt–flusso sulle epoche giornaliere** (2217 HARP, ±40°): pendenza entro la regione +5,47° per decade a 16°, fra
  regioni +1,65° (descrittive); **contrasto entro − fra +3,81° [+1,30; +6,33]** (calibrato). A ±50° (2229 HARP) +1,55°
  [−1,24; +4,34]; sulle stesse HARP aggiungere le epoche 40–50° sposta il contrasto di −2,17° [−4,01; −0,32]. **3a-a e 3a-b (9/12, protocollo
  congelato):** nessuna delle distorsioni flusso × longitudine provate riproduce insieme il contrasto a ±40° e il suo calo a
  ±50° (0/500 repliche in tutti gli scenari ancorati); due scenari a contrasto costante riproducono il calo, ma quasi mai il
  contrasto di partenza. Per fasce di |LON| la pendenza entro regione scende (+7,15, +3,53, +2,04 a 0–20°, 20–40°, 40–50°),
  descrittivo. Causa del calo aperta (`results/TILT_FLUX_LON_SYNTH/LETTURA.md`). Prima/dopo di pendenza sulle stesse 104 HARP: +17,20° [−19,47; +53,87].
- **Joy 24–25** (`docs/PROTOCOL_JOY_24_25.md`, nullo critico superato, D1 superata): 25 − 24 a 16° **+1,78° [−1,27; +4,61]**
  (97,5 %); T2 +1,75°; sensibilità: cali di 0,66° e 1,32° rilevati nel 2,2 % e 8,6 % contro l'1,1 % sotto il nullo.
  Concordanza L2 (4 catene, convergenza raggiunta): M0 **+0,32° [−1,66; +2,62]**, MQ **+0,50° [−1,48; +2,79]** con
  β = −2,25 [−6,6; +2,1]. Lettura: `reviews/JOY_24_25_OBSERVED_20261207/LETTURA_CONCORDATA.md`.
- **3e** (emendamento E1 congelato, calibrazione 23 scenari × 2500): sulle 65 HARP appaiabili **−5,32° [−11,91; +1,27]**
  (copertura calibrata 93,8 %, esclusioni dello zero sotto il nullo 6,2 %; geometria simulata ≈ ±0,8°). Cluster −5,32°
  [−10,39; −0,25], supporto largo −9,46° [−16,51; −2,41]; pesi di flusso +3,09°. Indeciso (`reviews/TILT_3E_OBSERVED_20261207/`).
- **Campo locale:** campo massimo su 2485 mappe, proxy radiale ispirata a Jha (lisciatura 3 px, × 1,4; scale non
  equivalenti al LOS); calibrazione: test lineare 61,8 % contro l'effetto di Jha, nullo 3,8 %. **Congelato il 7/12** dopo tre giri di revisione
  mutua con Codex e le ultime due correzioni rivedute da Claude (testo `docs/PROTOCOL_BMAX_LOCAL_QUENCHING.md`, commit
  934207e; ricevuta 76aa0ee con le impronte di 21 moduli, catalogo P1, SILSO, tabelle del campo, vettore iniziale D3 e
  disegno); selftest 13/13. **Esito (fit unico dell'8/12):** R3 e R4 non rilevati; c = +8,42 ± 3,36, cambio di tilt a 16° fra 2 e 3,5 kG +3,48° ± 1,39°,
  stesso segno in tutte le sensibilità; il segno positivo non era un'ipotesi pre-registrata ed è descrittivo; il calo di Jha et
  al. 2020 non si ritrova con questa proxy (scala Br SHARP, non LOS), coerente con Qin et al. 2025
  (`reviews/BMAX_LOCAL_FIT_20261207/LETTURA.md`).
- **Previsione D3 − D1:** i collaudi sintetici B4 hanno chiuso a 19/20 e 29/30. Sul blocco 24,
  4.000 estrazioni per modello non hanno raggiunto la precisione richiesta. Il nuovo SMC temperato è promettente sul
  blocco 25 con risposta nuova, mentre D1 resta impreciso sul blocco 24. I controlli usano quattro repliche per
  configurazione. Il collaudo a 30/30 precede lo studio di potenza e il confronto osservato.
  [Diagnostica sintetica](reviews/NOTE_CODEX/ESITI_E_RIPRESA_PER_CLAUDE_20261211.md#tilt-d3d1)

**Modelli di quenching confrontati e loro parametri (riepilogo).**

| Modello | Parametri | Confronto | Esito |
|---|---|---|---|
| Attività emisferica dentro il ciclo | pendenze di Joy per ciclo × emisfero; MQ aggiunge β (pendenza contro attività); M0: β = 0 | BIC L1 e fit bayesiani L2 | M0 favorito (ΔBIC MQ − M0 da +4,05 a +6,47); L2 β = −2,44 [−5,88; +1,06]; a 16° −0,65° [−1,63; +0,34]; concordanza Joy MQ β = −2,25 [−6,6; +2,1] |
| Flusso della regione a parità di attività | D1 (attività) contro D3 (+ log-flusso); D6/D7 con dispersione dipendente dal flusso | BIC (fase 1), R1–R5, R4, A3 | Associazione positiva (R2: +2,18 ± 0,95° a 16° per decade); BIC: D3 favorito di poco ma calibrazione non superata; A3 senza verdetto; confronto osservato in attesa del collaudo a 30 blocchi |
| Campo locale della regione | a flusso comparabile: nessun effetto; pendenza lineare c; cambio di pendenza h oltre il nodo (2 kG; 2,5 kG in sensibilità) | rapporto di verosimiglianza calibrato | Fit da fare; potenza 62 % per un effetto come quello di Jha; la sola flessione 7 %. I 2,9 kG e l'esponente 5,8 di Jha servono solo a simulare l'effetto: il fit non li stima |
| Forza del ciclo | calo della pendenza media di Joy al crescere della forza del ciclo | con HMI solo 25 contro 24 | +1,78° [−1,27; +4,61] e concordanza L2; la legge contro la forza del ciclo richiede BQ-M |

I parametri di rumore del modello BQ (persistenza fra rotazioni, correlazione fra emisferi, famiglie, dispersione che
cambia con il flusso) servono a stimare bene l'incertezza; i controlli predittivi segnalano ancora persistenza e code nei
residui.

**Il «quando»: prima e dopo il massimo del flusso.** Il 3e è concluso (−5,32° [−11,91; +1,27], indeciso). **3f (9/12,
protocollo congelato, fit unico):** usando tutte le epoche di 2.217 regioni (635 con epoche nelle due fasi) e separando un salto
alla fase dall'andamento liscio con la longitudine, **nessun salto brusco rilevato al massimo di flusso**: δ = −0,03°,
intervallo calibrato [−2,05°; +1,77°] (copertura ≥ 96,4 % su repliche distinte), soglia calibrata sul caso peggiore fra gli
artefatti di disco, potenza 94 % a −3°. Un salto della grandezza del 3e non è compatibile con il modello; un'evoluzione
graduale resta aperta (`results/TILT_3F_FIT/LETTURA.md`). Resta aperto se
il tilt cambi davvero con la fase di evoluzione: dopo il massimo le regioni sono in media 35° più a ovest, quindi fase e
posizione sul disco sono legate. Prossimi passi: controllo sintetico 3a-a sulla posizione; seguito osservativo con epoche a
12 ore e coppie più simmetriche rispetto al meridiano; poi il confronto formale fra modelli sulle stesse coppie (flusso e
posizione in entrambi; uno con un termine dopo il massimo; un terzo con l'interazione flusso × fase per la pendenza). Anche
un BIC favorevole al termine di fase lascerebbe aperta la separazione fra evoluzione e posizione finché tutte le misure
«dopo» sono più a ovest.

### 3.7 Confronto con la letteratura
Fonti: `docs/LITERATURE_SYNTHESIS_20261202.md`, `docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md` (23 articoli letti per
intero), `docs/LITERATURE_UPDATE_TILT_FLUX_20261202.md`.
- **Quenching fra cicli:** Dasi-Espuig et al. 2010 (MW da −0,95 a −0,79 dopo il corrigendum; KK resta −0,93); Jiao, Jiang
  & Wang 2021 (T_lin = −0,00107·S_n + 0,61, r −0,85, fra cicli sulla serie MW+DPD); Jiang 2020; più deboli Işık et al. 2018 (r −0,57) e Yeates 2024 (r −0,50).
  Karak & Miesch 2017: 1–2° di soppressione bastano a limitare la crescita nella loro dinamo 3D (definizione diversa
  dal nostro contrasto interquartile: nessun confronto quantitativo diretto). Nei
  lavori letti nessuno fa un test regione per regione, dentro il ciclo, contro l'attività emisferica: è il nostro
  contributo metodologico.
- **Joy fra cicli con HMI:** Will et al. 2024 (SHARP, tabella 2): 0,34 ± 0,10 °/° nel ciclo 24 e 0,60 ± 0,15 nel 25
  parziale (fit lineare con intercetta, regioni di classe β); si confronta solo il verso delle stime centrali. Il nostro Q1 va
  nello stesso verso (+3,27°, descrittivo).
- **Tilt contro flusso:** stesso segno centrale del nostro: Sreedevi et al. 2024 (Fig. 6a: +3,19 ± 0,75° per 10²² Mx,
  pendenza del rapporto delle medie fino a 7×10²² Mx; A4 trova +0,76 ± 0,97 con la definizione corrispondente e una
  copertura temporale per HARP più rada, compatibile con zero; la scala dei flussi fra cataloghi non è ancora discussa), Nogueira et al. 2026
  (circa 1σ). Nessuna dipendenza: Stenflo & Kosovichev 2012, Will et al. 2024, Schunker et al. 2020. Calo oltre circa
  2 kG del campo massimo: Jha et al. 2020, non ritrovato da Qin et al. 2025. Tubo di flusso sottile (Φ^¼): serve un fit
  esplicito della legge di potenza prima di qualunque confronto quantitativo (Nogueira et al. 2026 giudicano Φ^¼
  incompatibile nel loro campione). **Il ruolo del momento della misura** (§3.5) è un possibile elemento nuovo
  per spiegare questo disaccordo.
- Zeng et al. 2024: numeri non verificati sulla fonte primaria, non usati.

### 3.8 Che cosa si può fare per migliorare (filone 1)
Approvato dall'utente il 3 dicembre, solo dati HMI:
1. **Evoluzione nel tempo di tilt e flusso per ogni regione** (tutti i record di ogni HARP), per verificare l'ipotesi
   dello stadio di emersione.
2. **Joy ciclo 24 contro ciclo 25 validato:** rifare Q1 dentro il modello BQ (che tratta la persistenza temporale) e
   validarlo sulle simulazioni, compreso lo scenario AR(1) φ = 0,9 che aveva fatto fallire Q1.
3. **P1 contro l'attività:** il contributo al dipolo per regione (tilt e separazione insieme), cioè la grandezza che
   conta per la sorgente BL; Jiao et al. 2021 misurano solo il coefficiente di tilt.

Più avanti: **BQ-M** con MDI (ciclo 23) e cataloghi lunghi (dimensione necessaria da stimare con una proiezione che tratti CR, dipendenza e comparabilità strumentale; obiettivo
β ≈ −2,5); fase 2 di BQ-HMI (validazione incrociata, L3); emendamenti R4 e A4; identificabilità; ripetizione del blocco
4 G1-M0.

---

## 4. Filone 2 — sorgente BL e trasporto superficiale

- **Inventario SFT/HMI** (`docs/BL_SFT_HMI_INVENTORY.md`, 8b2efcd): 216 sinottiche polfil locali (CR 2097–2312);
  confronto con codici esistenti (sharps-bmrs, sft-historical, HipFT); scelta di un'implementazione propria.
- **Nucleo SFT** (`python/sharpbl/sft_core.py`): modello 1D in sin λ a volumi finiti, avvezione ibrida, Crank–Nicolson
  con passo limitato per la positività, deposito che conserva flusso e primo momento; riquadro locale 2D (`sft_local.py`).
  Oracoli indipendenti di Codex 20/20; 28/28 prove sintetiche (convergenza massima 6,5·10⁻⁴).
- **Ripetibilità C** (`docs/SFT_HMI_REPEATABILITY_C_REPORT_20261127.md`, corsa 40e89f6, riconteggio 19/19): 82 coppie di
  osservazioni a 1–2 ore; scarti centrati delle differenze fra coppie: **ΔD/S_D 0,00876 [0,00714; 0,01024]**; separazione
  0,1228°; flusso 5,72·10²⁰ Mx; dispersione del tilt 3,13° sulla mappa grezza e 1,26° sui pixel P1. Riferimento empirico
  descrittivo a 1–2 ore, che incorpora evoluzione e possibili errori correlati.
- **Pilota mappa–bipolo** (protocollo rev. 4, 3637250; emendamenti A1–A3): quanto cambia il dipolo assiale futuro se, nello
  stesso SFT, la mappa osservata è sostituita dal bipolo P1? 72 HARP, trasporto dei cicli 21–23 (Whitbread et al. 2018, riportato in Yeates 2020) e griglia 2×2. Dopo le
  interruzioni per memoria del 3/12, la corsa A2 è riuscita e il riconteggio A3 ha superato 24/24 controlli. **Bipolo
  puntiforme, 100 G, trasporto di riferimento, tre anni: differenza mediana −0,71 %, quantili 10–90 % da −26,2 % a +13,4 %**
  (59 rapporti definiti). Per tipo di regione (`reviews/SFT_MAP_BIPOLE_LETTURA_PER_TIPO_20261207.md`): flusso basso
  −0,9/+4,4 %, medio −6,6/+12,3 %, alto −27/+36 %, regioni intense complesse oltre ±100 %. Letteratura: replica ed estensione di
  Yeates 2020 (bipoli +24 % sulla variazione del dipolo) e Luo, Jiang & Wang 2026 (+54–96 %), con il ciclo 25 (più record per
  HARP: estensione futura, il pilota attuale usa i primari).
- **Evoluzione osservata** (SFT contro mappe HMI 1–4,5 giorni dopo; protocollo rev. 5, ricevuta ee3c16b): 72 HARP (24
  di sviluppo, 48 di verifica). **Sviluppo 24/24** e rapporto tecnico (`reviews/SFT_DEV_TECHNICAL_REPORT_20261207/`, letti
  solo i controlli d'implementazione): bordo 72/72; convergenza 39/72 (falliscono solo tilt, separazione e baricentri;
  dipolo, flussi e L² convergono sempre); 63 ore-CPU, picco 12,4 GiB. **Registro delle scelte congelato** (5967f98, 17
  voci). **Verifica cieca completata su 48/48 coppie il 9 dicembre.**
- **BT** (confronto bayesiano persistenza / sola rotazione / trasporto, `docs/PROTOCOL_BT_HMI.md`): **congelato** il 7/12
  (testo 11c857a, ricevuta cc2475b) dopo quattro giri con Codex, prima di aprire la verifica. Primario: posizioni dei
  baricentri; secondario: D_C; t₄ calibrata sullo sviluppo. Prove sintetiche: il modello vero non perde mai. Visto sullo
  sviluppo e dichiarato: il trasporto sbaglia di più le posizioni (0,47° contro 0,32° della sola rotazione per √giorno),
  per la diffusione. Nel calcolo del 9 dicembre, la persistenza e la sola rotazione hanno superato il trasporto di
  riferimento sui baricentri e sul dipolo locale. Fra persistenza e sola rotazione, la differenza non è distinguibile.
- **Efficienza della sorgente:** vedi T5 (§3.2), descrittivo.

Il riepilogo descrittivo delle 48 coppie indica che il trasporto riduce quasi sempre l'errore L² sulla mappa intera,
ma raramente migliora il flusso per polarità. Sui flussi, tutte le coppie terminano al massimo di USFLUX e mostrano
crescita osservata. La prova su un bipolo sintetico indica una perdita dovuta principalmente alla diffusione esplicita
per quel caso. L'attribuzione quantitativa sulle mappe reali resta aperta.
[Sintesi SFT e BT](docs/SINTESI_RISULTATI_20261209.md)

---

## 5. Filone 3 — dal campo delle regioni al campo polare

### 5.1 B2: verifica della previsione di Wang, Jiang & Luo 2026 (arXiv:2512.17359)
`reviews/B2_WANG_CHECK_20261203/` (f3669ff, 49ccee9). Definizioni scritte prima del calcolo: media pesata cos(lat) su
60–75° delle sinottiche HMI polfil, senza fit.

| CR 2308 (marzo 2026) | Previsto (Wang) | Osservato | z | Errore persistenza / previsione |
|---|---|---|---|---|
| Nord | −0,72 ± 0,21 G | **−0,65 G** | +0,34 | 0,68 / 0,07 G |
| Sud | +1,96 ± 0,21 G | **+1,70 G** | −1,23 | 0,07 / 0,26 G |

- La v1 arXiv (19 dicembre 2025) contiene già questi valori: **previsione genuina**. Controlli (mappe non riempite,
  polfil statiche JSOC, varianti di persistenza): esito invariato.
- **Lettura:** a CR 2308 errore assoluto al Nord 0,07 G per Wang e 0,68 G per la persistenza da CR 2303; al Sud 0,26 e
  0,07 G. **Verifica puntuale, un solo punto per emisfero.** I controlli delle versioni e della persistenza sono a
  posteriori e mantengono lo stesso ordinamento degli errori.
- **Che cosa aggiungiamo:** verifica indipendente con il controllo delle versioni delle mappe (§5.2); sorgente misurata
  dalle immagini regione per regione (filone 2); previsioni retrospettive sistematiche (dopo l'SFT); attribuzione B1.
- **Oltre il punto singolo** (concordato con Codex): (1) traiettoria intera di Wang CR 2303–2317 (valori dagli autori
  con l'assenso di Paolo; intanto digitalizzazione della Fig. 4a), solo descrittiva; (2) **previsioni retrospettive** con
  il nostro SFT a 7 e 13 CR, origini ogni 3 CR, errore in gauss per emisfero contro persistenza e sola rotazione
  differenziale, sviluppo sul ciclo 24 e verifica sul 25, protocollo dopo lo sviluppo SFT; (3) altre previsioni
  pubblicate come contorno.

### 5.2 Versioni delle mappe sinottiche
`reviews/MAP_VERSIONS_20261203/`. Le polfil HMI in JSOC sono **rigenerate per circa un anno dopo la rotazione**
(216 copie HMI, ritardo 5–2774 giorni, mediana 388; blocchi ad aprile e ottobre; 88 copie di CR 2097–2187 prodotte a
gennaio 2018; solo le ultime quattro copie DRMS locali hanno un ritardo di circa 5–6 giorni); MDI (193 copie, CR
1938–1940 mancanti) tutte prodotte ad agosto 2018; non esiste un archivio completo delle versioni come emesse. Il riempimento polare usa osservazioni successive:
**le previsioni retrospettive non possono usare le polfil archiviate** senza fuga di informazione dal futuro. Concordato con Codex:
mappe Mr non riempite + riempimento polare con soli dati disponibili all'origine (primario), pixel osservati su supporto
comune (sensibilità), manifest per origine; verificare prima la provenienza delle Mr.

### 5.3 B1 e sintesi P
- **B1, Nord debole:** corsa conclusa il 10 dicembre, con verifiche di linearità e convergenza superate. Alla CR 2308,
  nella fascia 60–75° N, le regioni della finestra contribuiscono **−0,105 G** nel trasporto di riferimento,
  con intervallo bootstrap descrittivo [−1,69; +1,12] G. Il campo modellato è **−3,27 G**, contro **−0,65 G** osservati.
  Il segno del contributo cambia con il trasporto. B1 era dichiarato non cieco rispetto a B_obs.
  [Protocollo B1](docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION.md) · [Lettura e sensibilità](reviews/NOTE_CODEX/B1_ESITO_PER_CLAUDE_20261210.md)
- **Verifica polare a più origini:** disegno congelato l’11 dicembre. Confronta trasporto e persistenza a **7 e 13
  rotazioni** partendo da sinottiche non riempite e usando solo dati disponibili all’origine. Sono state verificate tutte
  le 140 mappe principali. Restano l’implementazione, il collaudo sul ciclo 24 e la ricevuta di esecuzione prima della
  verifica sul ciclo 25. [Protocollo polare](docs/PROTOCOL_POLAR_MULTI_ORIGIN.md)

---

## 6. Altri strumenti (esplorati, poi rinviati)

### 6.1 MDI (cicli 23–24)
- Fattibilità SMARP: documentale plausibile (825362 = preventivo aggregato di tre serie, di cui 640289 record SMARP CEA,
  con possibili doppi conteggi); confronto B sui 20 casi dell'unione dei campioni MDI–HMI: d_γ −0,21°, rapporto dei
  flussi MDI/HMI 1,26 (a 50 G); **nessun esito autorizza un T3 combinato**.
- Pilota dei tilt MDI (d789e15): sinottico − MWO d_ax +1,2°, d_γ +0,2° (n 251); sinottico − disco intero d_γ −0,6°
  [−1,2; −0,2] (n 61). Q4 (precisione prospettica): descrittivo, «marginale» a 50 G. Catalogo MDI completo non avviato.

### 6.2 MWO, catalogo lungo 1974–2012
- Pilota MWO (75e6098): 211 coppie, polarità leading concorde 95,7 %, d_γ −0,69°: variante utilizzabile.
- **T3 su MWO** (corsa R4, 823d29e, 5223 record; validazione con falsi positivi 2,31–2,93 %): **β₃ = −4,93, SE 2,35,
  [−10,21; +0,34] al 97,5 % nominale: descrittivo, nessun verdetto fisico** perché S1 e S2 restano non determinati,
  anche dopo l'accettazione della validazione sintetica (`docs/T3_MWO_FINAL_RESULTS.md`, e6ac79e; 5942 record totali). Joy per ciclo: ciclo 22 N
  24,2 / S 26,6; ciclo 23 N 16,5 / S 22,5.
- Catalogo MWO rilasciato internamente (93f3eb7, verifica 115/115), pacchetto di deposito approvato, **non pubblicato**.
- Con DPD 1974–2016 la semilarghezza dell'intervallo di T3 sarebbe circa 2,7–3 volte più stretta con dispersione
  individuale di 15°, circa 2,0–2,4 volte a 25° (proiezione di fattibilità): base per BQ-M.

### 6.3 Terne MWO–MDI–HMI (BQ-M, 7 dicembre)
Protocollo congelato (07fecb8): 13 terne del 2010 con arco MDI–HMI certificato, tre esposizioni entro un'ora; controllo di
identità superato (NOAA 11068 riprodotta entro 6,6·10⁻¹⁴); una prima corsa invalidata per un errore di chiave DPD (dichiarato).
**MDI − HMI: mediana d_γ −0,52°, |d_ax| 0,92°; MWO − HMI: −1,24°, |d_ax| 7,83°**; leading concorde 13/13; MWO vede il 4–27 %
del flusso HMI. Limite: regioni deboli vicino al minimo del 2010 (`results/BQM_TRIPLES/run_7dcd628/LETTURA.md`). Prossimo
passo: BQ-M con MWO 1974–2012 + MDI ciclo 23 + HMI.

---

## 7. Altri risultati e indice completo

Indice di figure e tabelle con dati, script e commit: [docs/RESULTS_INDEX.md](docs/RESULTS_INDEX.md). In sintesi, oltre a
quanto sopra:
- casi v8.3/v8.4 del maggio 2024 e sensibilità del dipolo istantaneo al bilanciamento ([README_V84.md](README_V84.md));
- proxy compatto di T5: Pearson 0,990 per record e 0,995 per cella sul disegno osservato, con esiti sintetici D1/D2 e di
  potenza ([docs/HMI_QUENCHING_SYNTHESIS.md](docs/HMI_QUENCHING_SYNTHESIS.md));
- fase prospettica A anche per T3: massimo 4,35 % di riconoscimento nelle condizioni del criterio, accanto al 19,2 % di
  T5 ([docs/PROSPECTIVE_PHASE_A_RESULTS.md](docs/PROSPECTIVE_PHASE_A_RESULTS.md));
- risultati descrittivi BQ-HMI per ciclo ed emisfero e stato dei blocchi sintetici a 500 particelle
  ([docs/BQ_HMI_FIRST_RESULT_20261130.md](docs/BQ_HMI_FIRST_RESULT_20261130.md)).

---

## 8. Materiale per articoli

- **Tabella aggiornata dei risultati, del confronto con la letteratura e delle novità (7/12):**
  [docs/ARTICOLO_RISULTATI_E_NOVITA_20261207.md](docs/ARTICOLO_RISULTATI_E_NOVITA_20261207.md).
- **Articolo 1 (filone 1, dopo A3):** quenching e dipendenza dal flusso nelle regioni SHARP di HMI. Punti di forza:
  analisi pre-registrate, potenza dichiarata, quenching non rilevato con intervalli e potenza espliciti, associazione
  tilt–flusso con segno opposto al quenching locale (al massimo osservato del flusso stima −0,65 ± 4,33, confronto
  appaiato inconcludente: il ruolo del momento della misura è un'ipotesi da verificare), confronto con le definizioni
  della letteratura (A4). Da rafforzare con §3.8 punti 1–3. Debolezza: due cicli. Decisione con Paolo Romano e
  Alessandro Bonanno.
- **Articolo 2 (più avanti):** mappa contro bipolo, SFT con errore propagato, previsioni retrospettive del campo polare
  con la verifica di Wang.
- **Catalogo MWO** (§6.2): pacchetto pronto, pubblicazione da decidere.

---

## 9. Struttura del repository

- `python/sharpbl/`: libreria (catalogo, modelli BQ, SFT); `scripts/`: corse, riconteggi, selftest; `idl/`: pipeline v8.3.
- `docs/`: protocolli (`PROTOCOL_*.md`), note dei risultati, letteratura, piani; `results/`: prodotti tracciati;
  `reviews/`: corse osservate, ricevute di congelamento, revisioni di Codex; `literature/`: PDF citati.
- Riprendere il lavoro: [AGENTS.md](AGENTS.md) e [docs/HANDOFF.md](docs/HANDOFF.md). Guida tecnica:
  [docs/README_TECNICO.md](docs/README_TECNICO.md).

**Licenza:** da scegliere dal titolare del codice; il repository non include una licenza open source.
