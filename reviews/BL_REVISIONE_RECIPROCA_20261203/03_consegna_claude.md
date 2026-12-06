# B1: bozza consolidata di Claude (3 dicembre 2026, consegna delle 17:20)

**Stato.** La bozza non è congelata. Non contiene fit, simulazioni né somme sulle risposte osservate (`d_axial_g`, `s_bl`, `sintilt`). La parte SFT attende la lettura del pilota mappa–bipolo del 4/12 mattina. Per congelare serve il via dell'utente. Il testo sostituisce `01_bozza_claude.md`, recepisce `02_revisione_codex.md` e tiene conto di `RISCONTRO_CODEX_A_CLAUDE.md`. In questa sessione non ho scritto file: salva il supervisore.

## 0. Risposta ai rilievi di Codex

| # | Rilievo di Codex | Esito | Verifica mia | Dove è corretto |
|---|---|---|---|---|
| 1 | Bordi della finestra: le mie date erano spostate di un CR; l'anticipo di «una settimana» non ha base | **Accolto per intero** | La formula `CR_c = 1 + (JD − 2398167,329)/27,2753` (`CALIBRATION_METHODS.md:17-18`) mette l'inizio del CR 2285 intorno al 2 giugno 2024, verso le 15 UT, e la fine del CR 2295 intorno al 29 marzo 2025. Il 6 maggio 2024 cade all'inizio del CR 2284. Il mio JD₀ = 2398140,23 non teneva conto del «+1», quindi l'errore era mio. | §2 |
| 1b | Il CR viene da `floor(key_CAR_ROT)`, non dalla sola `T_REC` | **Accolto** | `run_p1.py:104` | §2 |
| 2 | Il fondo e le ricomparse si possono contare due volte; vanno fissati l'epoca della sinottica e la regola di iniezione; il residuo va scritto R = B_obs − B_mod; la chiusura si verifica solo sui termini simulati | **Accolto** | Lo dice anche `PROTOCOL_SFT_MAP_BIPOLE_PILOT_DRAFT.md:199-200` (doppio conteggio, ricomparse, flusso preesistente) | §5, §6 |
| 2b | Le iniezioni ammesse dipendono da t₁: i CR fino al 2316 descrivono solo la copertura del catalogo | **Accolto** | La mia coorte P «2296–2316» era ambigua | §2 |
| 2c | Il bilancio va tenuto distinto dalla previsione di Wang, che parte dal CR 2303 senza sorgenti | **Accolto e ampliato** | `LITERATURE_STUDY…:15-21` | §6 (sotto-coorti P_a e P_b) |
| 3 | Il riferimento giusto è `measure.py:183-199` (v8.4); va dichiarata la precedenza fra le classi; con `valid_bl=1` restano 158 record, con anche `family_rank=0` ne restano 144 | **Accolto** | Ho letto `measure.py:140-200`: il leading è la polarità più a ovest e `hale = ±1` rispetto a `expected_leading_sign`. 158 torna con i 145 `valid_bl=0` che avevo contato nella mia revisione. Il 144 non l'ho ricontato. | §3 |
| 3b | `FORBIDDEN` appartiene al disegno BQ; per B1 il rinvio viene dal programma | **Accolto** | `bq_design.py:21-22` | §3 |
| 3c | Il segno di `d_axial_g` iniziale, da solo, non identifica le HARP di N1 | **Accolto** | Ho tolto la frase del §1 | §1 |
| 4 | `SFT1D` è globale; il dev run usa `LocalBox` con un limitatore `minmod`, quindi non è lineare; `du_kms` non è u₀; Flow 1 richiede l'eq. 2 di Wang | **Accolto, con un'aggiunta** | Il limitatore è in `sft_local.py:86-107`. In `SFT1D` (`sft_core.py:58-82`) la scelta centrato/upwind dipende solo da η, v e ds, non da b: lo schema è lineare. Il profilo di Wang (erf⁸·erf) non ha la forma `sin λ cos^p λ`. | §6 |
| 5 | `a_N` = Φ_N sopra 60° in 10²² Mx; l'incertezza zero è solo la componente di calibrazione; mancano la fascia 60–75° e l'incertezza osservativa; 0,185 G e 0,21 G sono quantità diverse | **Accolto** | `H1_HEMISPHERIC.py:90,102-103`, `CALIBRATION_PROTOCOL_H1.md:9-19` | §4 |
| m1 | La riga 61 di `progress.log` conferma direttamente la fine della 10558 alle 07:59:26 | **Accolto** | Ho letto la riga 61 | §9 |
| m2 | La sessione diurna è documentata e il piano ammette anticipi a certe condizioni: nessuna infrazione si può dedurre | **Accolto, ritiro il rilievo** | `BL_WORK_PLAN.md:63-66` | §9 |

## 1. Domanda e quantità

La domanda: quanto pesano le regioni HMI del Nord, e in particolare quelle orientate in modo anomalo, nel campo polare Nord debole del 2025–26 descritto da Wang, Jiang e Luo 2026 (arXiv:2512.17359v2).

Le due quantità restano separate in tutto il documento.
- **(a) Diagnosi.** Somma dei dipoli assiali iniziali `d_axial_g` per classe, in G, dipolo geografico con il Nord positivo. È solo descrittiva. Wang mostra che lo stesso dipolo può corrispondere a campi polari diversi (Flow 1 contro Flow 2, circa ±3–4 G dal 2023, valore letto dalla figura). Il segno di `d_axial_g` iniziale non dice quanta parte arriva al polo né quando, quindi non identifica da solo le regioni del surge N1.
- **(b) Attribuzione.** Campo polare all'epoca t₁ prodotto dal trasporto SFT di ciascuna coorte e classe, più il fondo iniziale trasportato, confrontato con la stessa grandezza HMI.

Contesto (Wang, tabella 1): il campo Nord nella fascia 60–75° passa da circa −1,7 G a **−0,72 ± 0,21 G a marzo 2026**. La previsione parte dalla sinottica del CR 2303 senza sorgenti. Wang collega il surge N1 a regioni emerse fra giugno 2024 e marzo 2025, «alcune con polarità anomala», ma non le identifica una per una.

## 2. Finestra e coorti

**Definizione operativa del CR.** CR = `floor(key_CAR_ROT)` del record primario (`run_p1.py:104`). Il primario è il record idoneo più vicino al meridiano centrale entro 30°: `QUALITY ∈ {0, 0x80}`, `USFLUX > 0`, a parità vince il record più antico (`select_records.py:30-34`). La colonna CR indica quindi il **passaggio al meridiano centrale**, non l'emergenza. Nessuna colonna di P1 contiene una data di emergenza.

**Finestra principale: CR 2285–2295.** Il censimento conta **303 record** Nord (299 `primary` + 4 `both`); i 302 `control` restano fuori. Le `T_REC` vanno dal 2 giugno 2024 (HARP 11301) al 28 marzo 2025 (HARP 12976). La finestra coincide quindi entro pochi giorni con il periodo giugno 2024–marzo 2025 indicato da Wang. Tutti i 303 record hanno `cycle_state=DATE` e ciclo 25 (dato di Codex).

**Sensibilità ai bordi** (sostituisce la mia proposta 2286–2296, che nasceva dall'errore di un CR):
- bordi spostati di ±1 CR: le coorti del CR 2284 e del CR 2296 si riportano a parte. Lo spostamento a 2286–2296 toglie 31 HARP e ne aggiunge 40, per 312 in tutto (conteggi di Codex);
- finestra di calendario 1 giugno 2024–31 marzo 2025 su `T_REC`: aggiunge 7 primari dei CR 2284 e 2296, per 310 in tutto (conteggio mio; la ripartizione 2 + 5 non è verificata riga per riga).

**Coorti** (l'epoca t₁ è definita al §6):

| Coorte | Definizione | Ruolo |
|---|---|---|
| **F, fondo** | Sinottica a t₀ = fine del CR 2284 (vedi §5) | Corsa senza sorgenti |
| **W, finestra** | Primari Nord (`primary` o `both`) dei CR 2285–2295 | Coorte principale, divisa in classi (§3) |
| **P_a** | Primari Nord dei CR 2296–2303 | Sorgenti già contenute nella sinottica da cui parte Wang |
| **P_b** | Primari Nord dal CR 2304 con `T_REC` ≤ t₁ | Sorgenti assenti nella previsione di Wang |
| **S, Sud** | Primari Sud con `T_REC` fra t₀ e t₁ | Termine separato (cancellazione all'equatore) |
| **R, residuo** | R = B_obs − B_mod | Non è una corsa: contiene il flusso fuori dalle HARP, le emersioni mancanti e gli errori del modello |

I CR dal 2310 al 2316 entrano solo per epoche successive a marzo. La serie osservata arriva al CR 2312, quindi oltre quel CR non c'è confronto.

## 3. Selezione e classi (solo metadati; la classificazione osservata si calcola dopo il congelamento)

**Filtri e coperture nella W** (fonte: Codex e la mia revisione):
- `valid_bl=1`: 158 su 303;
- con anche `family_rank=0`: 144;
- candidate ricomparse (`recurrence_of` non vuoto): 17;
- strati: `NOAA_NUM=0`: 208; `NOAA_NUM>1`: 19.

Le due righe `both` che ho ispezionato (HARP 11441 e 12234) sono unipolari, con `valid_bl=0`.

**Regola di copertura.** Nell'attribuzione (b) le regioni con `valid_bl=0` **si iniettano lo stesso**, in una classe «non valido BL»: il loro flusso esiste e non deve finire in R. Le classi Hale/Joy si definiscono solo sui record con `valid_bl=1`. Il bilancio riporta i conteggi e il flusso di ogni classe, comprese le sorgenti escluse.

**Classi (tabella 2 × 3, più due classi esterne; la precedenza è esplicita):**
1. `valid_bl=0` → «non valido BL».
2. `cycle_state` AMBIGUOUS → «Hale indeterminato». Nella W la classe è vuota, perché tutti i record sono DATE; serve per P e S.
3. Asse di polarità: Hale se `hale_sign=+1`, anti-Hale se `hale_sign=−1`. Il leading è la polarità più a ovest (`measure.py:183-191`).
4. Asse del tilt, **valido anche per le anti-Hale**:
   - Joy se `sintilt > sin 5°`;
   - anti-Joy se `sintilt < −sin 5°`;
   - tilt indeterminato altrimenti.

   La soglia è da fissare prima del calcolo, con sensibilità a 0° e a 10°. Al Nord, con la convenzione leading→following, anti-Joy equivale a `sintilt < 0` (`geometry.py:100-119`).

Così un'anti-Hale con tilt quasi nullo cade nella cella «anti-Hale, tilt indeterminato», senza ambiguità. Le celle anti-Hale/Joy e anti-Hale/anti-Joy danno segni opposti del contributo al dipolo, quindi vanno tenute distinte.

**Avvertenza sul ciclo.** Il segno Hale atteso viene dal ciclo assegnato per data. Un'eventuale regione residua del ciclo 24 a bassa latitudine risulterebbe anti-Hale. Propongo di riportare a parte le anti-Hale con |λ| < 10°.

**Rinvio.** La classificazione usa variabili di risposta (`sintilt`, `hale_sign`), quindi per il programma concordato si calcola solo dopo il congelamento. La lista `FORBIDDEN` di `bq_design.py` riguarda il disegno BQ e qui non è la fonte del vincolo.

## 4. Misura della calotta e serie osservata

- **Misura principale per B1:** flusso netto sopra 60° N, la stessa grandezza della serie MWO (`a_N` = Φ_N(60°) in 10²² Mx, `H1_HEMISPHERIC.py:90`), calcolata sull'SFT per ogni CR.
- **Misura secondaria:** media areale 60–75° N come nell'eq. 4 di Wang, per il collegamento con B2. Sulla griglia uniforme in s = sin λ di `SFT1D`, è la media semplice delle celle fra sin 60° e sin 75°.
- **Fascia descrittiva osservata:** Φ(60°) − Φ(70°) sullo stesso prodotto, dichiarata come approssimazione e non equivalente alla 60–75°. Per la 60–75° vera serve una soglia a 75° e una nuova riduzione delle mappe: è un dato mancante, e la verifica tocca a B2 (Codex).
- **Incertezza osservativa:** l'incertezza di H1 è solo quella relativa di calibrazione (|a| × `k_total_rel_uncertainty`) e vale zero per HMI con k = 1. Manca un'incertezza osservativa per CR, che va dichiarata come limite. Lo 0,185 G del hindcast di Wang (§3.1) va tenuto distinto dallo ±0,21 G della tabella 1.
- **Fattori confondenti della serie:** dipendenza dall'angolo B₀ (fra ottobre e marzo il polo Nord è visto peggio) e riempimento polare. La serie 2303–2312 non è monotona: al CR 2310 risale vicino ai valori di ottobre. Se esistono, citare le frazioni `north_valid_fraction` dell'output POLFIL.
- **Possibile confusione numerica:** `a_S` al CR 2303 vale −0,7206 × 10²² Mx. Coincide per caso con −0,72 G di Wang, ma è un'altra grandezza, in altre unità e per l'altro emisfero.
- **Unità:** B in G, Φ in Mx, D in G. Il fattore HMI → MDI non si applica.

## 5. Fondo iniziale e regola di iniezione (da fissare prima del calcolo)

- **t₀ = fine del CR 2284**, intorno al 2 giugno 2024. Mappa: sinottica HMI del CR 2284 con i poli riempiti. Non si usa la sinottica del CR 2285, che contiene già la coorte W. La sensibilità usa il CR 2283. **Non ho verificato che la mappa sia disponibile in locale**: i revisori non accedono alle mappe, quindi la verifica spetta a Claude in sessione interattiva o all'utente.
- **Fondo:** la mappa a t₀, mediata in longitudine e trasportata senza sorgenti. Decadimento con τ = ∞, come in Wang, e con τ = 10 e 5 anni come sensibilità. Eredita l'incertezza del riempimento polare legata a B₀.
- **Rischio di doppio conteggio** (rilievo 2 di Codex): una patch iniettata può contenere campo già presente nel fondo o portato da sorgenti precedenti (ricomparsa non riconosciuta, plage residua). `family_rank=0` riduce il rischio ma non lo elimina. Opzioni da scegliere prima del congelamento:
  - **(A, principale)** iniezione della patch intera di ogni record con `family_rank=0`, con il flusso preesistente incluso e dichiarato, come in P1;
  - **(B, sensibilità)** sottoinsieme «emersione fresca»: `family_rank=0` e `first_seen_on_disk=1`;
  - **(C, sensibilità)** inclusione delle ricomparse candidate con `family_rank>0`, per vedere quanto conta escluderle;
  - la forma della sorgente (mappa, bipolo, bilanciata) si sceglie **dopo il pilota**.
- **Istante di iniezione:** la `T_REC` del record primario.

## 6. Bilancio del trasporto

**Solutore.** Per B1 si usa `SFT1D` (`sft_core.py:58`): è globale fra i due poli in s = sin λ, usa Crank–Nicolson ed è lineare in b. Il `LocalBox` del dev run non va usato, perché il suo limitatore `minmod` non è lineare e non ha i poli.

Aggiunta mia, ragionata ma non verificata nel codice: con flussi e diffusione assialsimmetrici la componente media in longitudine (m = 0) evolve da sola. Le misure di calotta, che sono medie in longitudine, sono quindi esatte nel modello 1D. Il modello 1D però non dice nulla sulla struttura in longitudine del surge.

**Bilancio:**

B_mod(t₁) = B_F(t₁) + Σ_classi ΔB_W,c(t₁) + ΔB_P_a(t₁) + ΔB_P_b(t₁) + ΔB_S(t₁)

R(t₁) = B_obs(t₁) − B_mod(t₁)

- Ogni ΔB è una corsa con campo iniziale nullo e solo la propria sorgente.
- **Controllo di chiusura:** la somma delle corse separate deve coincidere con la corsa unica entro la tolleranza numerica. R non entra nel controllo.
- **Confronto con Wang:** la somma B_F + ΔB_W + ΔB_P_a + ΔB_S trasportata fino al CR 2303 è lo stato da cui parte la previsione di Wang. ΔB_P_b è la parte che Wang non contiene. Questo bilancio resta distinto dalla previsione senza sorgenti, che appartiene a B2.

**Epoca t₁.** Marzo 2026 cade a cavallo dei CR 2308 (centro intorno al 5 marzo) e 2309 (centro intorno al 1° aprile); il passaggio fra i due è intorno al 18–19 marzo. Il modello si media su ciascun CR come la serie osservata e si riportano entrambi. Si inietta solo con `T_REC` ≤ fine del CR considerato. La serie completa arriva al CR 2312.

**Trasporto:**
- i quattro trasporti del dev run: η ∈ {350; 466,8} km²/s, `du_kms` ∈ {0,025; 0,041}, p = 2,33. `du_kms` è il coefficiente di `sin λ cos^p λ`, non u₀;
- Flow 1 di Wang (η = 450, u₀ = 13 m/s, profilo erf⁸·erf) **richiede codice nuovo**, quindi un protocollo e una revisione prima dell'uso. Fino ad allora resta una sensibilità prevista ma non disponibile.

**Incertezze:** bootstrap sulle regioni dentro ogni classe, con un seme nuovo da registrare; dispersione fra i trasporti; sensibilità di fondo e iniezione (§5). Per l'incertezza osservativa vedi §4.

## 7. Bordi e distorsioni di selezione (da verificare a parte)

1. **Meridiano centrale ed emergenza.** Il primario è misurato vicino al meridiano centrale. `first_seen_on_disk` indica solo che la prima longitudine registrata supera −60° e non dà una data di emergenza. Secondo Codex il primo record orario precede il primario di circa 3 giorni in mediana e di 8 giorni e 8 ore al massimo; non l'ho ricontrollato. Le regioni emerse sul lato nascosto sono misurate già evolute.
2. **Ricomparse e flusso preesistente:** vedi §5, opzioni A–C.
3. **Bordi della finestra:** ±1 CR, finestra di calendario, regioni a cavallo di due CR (§2).
4. **Emisfero.** Si assegna da `lat_mean_deg` misurata sulla maschera (`run_p1.py:105`). Le regioni vicine all'equatore si contano a parte (per esempio la HARP 11448, a circa 1,8°).
5. **Flusso fuori dalle HARP:** finisce in R.
6. **Sud:** le regioni anomale del Sud vicine all'equatore agiscono sul Nord attraverso la coorte S.
7. **Copertura di `valid_bl`:** 145 record su 303 non hanno una geometria BL valida. Il loro peso nel bilancio va mostrato e non nascosto.

## 8. Limiti

- Il dev run è parziale: 19 coppie su 24. Convergenza: 31 casi superati su 57 con stato `ok`; bordo: 57 su 57. Nel controllo precedente i fallimenti di convergenza riguardavano tilt, separazione e baricentri, non D, flussi o L2. Il trasporto non è validato sulle coppie riservate.
- L'attribuzione vale solo dentro il modello: R contiene tutto ciò che il modello non spiega.
- Wang non identifica le regioni anomale, quindi manca un confronto diretto regione per regione.
- Mancano la serie HMI in G sulla fascia 60–75° e un'incertezza osservativa per CR.
- Flow 1 non è implementato.
- Non è verificato che la sinottica del CR 2284 sia disponibile in locale.

## 9. Inventario dei 19 prodotti SFT (`BL_wt_sft/reviews/SFT_DEV_RUN_20261201/`)

**META.json:**
- `partial`, set `development`, `config_sha256` 0cb72361…;
- `boundary_passes` 57/57, `convergence_passes` 31/57;
- mancano 2735, 3845, 4383, 4549 e 9519.

Codex ha verificato gli SHA-256 **sui byte** di 19 JSON, 3 CSV e 6 file sorgente: tutti coincidono. Gli hash della ricevuta e dei metadati del campione non sono stati ricalcolati.

| HARP | sha256 | h | RSS (MB) | Sessione |
|---|---|---|---|---|
| 384 | d8d050b6 | 2,94 | 6701 | notte 2→3 |
| 833 | 7efc92af | 3,41 | 6731 | notte 2→3 |
| 1641 | e3708386 | 0,27 | 1607 | notte 1→2 |
| 2109 | 2a2b0284 | 2,07 | 4029 | notte 1→2 |
| 3012 | f872b1c4 | 1,37 | 3129 | notte 1→2 |
| 3291 | 14738e3e | 3,71 | 8060 | notte 2→3 |
| 4131 | b55991ac | 1,17 | 2238 | giorno 2/12 |
| 4580 | 6010071a | 10,61 | 12747 | notte 1→2 |
| 4888 | 657d9e21 | 3,03 | 6752 | notte 2→3 |
| 5944 | 4af113c5 | 1,67 | 4472 | notte 1→2 |
| 7602 | f59dfd79 | 2,35 | 4005 | notte 1→2 |
| 9200 | 9e9b7a48 | 0,82 | 2470 | notte 1→2 |
| 9220 | 22c7905b | 0,30 | 1611 | giorno 2/12 (tentativo notturno fermato alle 09:00, nulla salvato) |
| 9904 | 1f9e268d | 1,51 | 3449 | notte 1→2 |
| 10358 | 670205e0 | 0,89 | 2200 | giorno 2/12 |
| 10466 | 9d043741 | 1,58 | 3243 | giorno 2/12 |
| 10558 | 0af9e832 | 0,88 | 2685 | notte 2→3, fine alle 07:59:26 (`progress.log:61`) |
| 12341 | 162e4168 | 0,28 | 1482 | notte 1→2 |
| 13009 | 854e320c | 1,70 | 3488 | notte 1→2 |

Cronologia: 10 + 4 + 5 = 19 coppie. La somma delle durate dei processi è circa 40,6 h.

**Rilievi operativi rivisti:**
- La sessione diurna del 2/12 (15:12–17:16, 4 coppie) è registrata in `progress.log:37-45`. Il piano ammette anticipi a precise condizioni (`BL_WORK_PLAN.md:63-66`). **Ritiro** il dubbio sull'autorizzazione: lo STATO del 3/12 semplicemente non la cita.
- Il registro serale mostra due armamenti e un solo avvio documentato. Resta da confermare, ma ha rilevanza solo per il resoconto operativo.
- Le cinque coppie mancanti hanno `skip_time` in entrambe le notti (righe 55–59 per la notte 2→3). Per la notte dal 5/12 servono le stime dello script e il margine di 1,3–2,5 volte.

## 10. Archiviazione (la fa Claude in sessione interattiva, non qui)

Il piano resta quello della bozza, con tre correzioni:
- gli hash di META sono sui byte e non serve una forma canonica;
- servono due depositi distinti, sviluppo SFT e pilota mappa–bipolo, anche nella stessa mattinata (riscontro di Codex, D3);
- se la sessione interattiva delle 17:47 non avviene, il deposito si riprende nella finestra diurna successiva e le consegne locali restano intatte.

Si copia, non si sposta: il worktree serve alla ripresa delle cinque coppie. Poi si confrontano gli hash fra partenza e arrivo, e dopo le cinque coppie si fa una seconda archiviazione verificando che i 19 hash siano invariati.

## 11. Punti D1–D4 (concordati con Codex)

- **D1:** ordine B1 → B2; la parte SFT di B1 si legge dopo il pilota. La preparazione dei dati di B2 può procedere in parallelo.
- **D2:** censimento sui CR 2285–2295 del record primario, definiti con `floor(key_CAR_ROT)` (passaggio al meridiano centrale, non emergenza). Bordi a ±1 CR e finestra di calendario come sensibilità.
- **D3:** le cinque coppie nella prima notte libera dal 5/12, dopo la lettura del pilota. La notte 4→5 è di A3.
- **D4:** diagnosi e attribuzione restano separate, con fondo esplicito, chiusura lineare sui soli termini simulati e R come differenza osservata.

## 12. Disaccordi residui e questioni aperte

**Disaccordi residui (minori):**
1. **Sensibilità 2286–2296.** Codex la mantiene come sensibilità; nella mia revisione proponevo di eliminarla. Nel consolidamento resta solo dentro lo spostamento simmetrico di ±1 CR, non come «allineamento a Wang», che non serve più.
2. **Bastano i dati 1D?** Per le misure di calotta, che sono medie in longitudine, ritengo `SFT1D` sufficiente. Codex non si è espresso. Il ragionamento va verificato da un revisore prima del congelamento.

**Questioni aperte per l'utente:**
- disponibilità della sinottica HMI del CR 2284 con poli riempiti;
- scelta fra le opzioni di iniezione A, B e C del §5;
- soglia della banda di tilt indeterminato (5°);
- se e quando implementare Flow 1 (codice nuovo, quindi protocollo);
- convenzione per «marzo 2026» (CR 2308 o 2309) e incertezza osservativa per CR, in comune con B2.

## Sintesi per l'utente

- **Censimento confermato da entrambi:** 303 record primari Nord nei CR 2285–2295, che corrispondono entro pochi giorni al periodo giugno 2024–marzo 2025 di Wang. La mia bozza sbagliava i bordi di un CR (errore mio nella formula); l'ho corretto e ho tolto la sensibilità 2286–2296 nata da quell'errore.
- **Inventario SFT confermato:** 19 coppie su 24, hash verificati da Codex sui byte. Ritiro il dubbio sulla sessione diurna del 2/12, che il piano consente.
- **Modifiche principali al metodo B1:**
  - il trasporto per l'attribuzione usa `SFT1D`, globale e lineare, e non il solutore locale del dev run;
  - il fondo parte dalla sinottica del CR 2284;
  - le coorti successive alla finestra sono divise in prima e dopo il CR 2303, per il confronto con Wang;
  - le regioni senza geometria BL valida (145 su 303) si iniettano lo stesso in una classe a parte;
  - le classi formano una tabella polarità × tilt con precedenza esplicita.
- **Per congelare servono decisioni tue:** mappa iniziale, regola di iniezione, soglia del tilt, Flow 1 ed epoca di marzo. Nessun calcolo sulle risposte osservate è stato fatto.

## Resoconto dei controlli realmente eseguiti

**File letti in questa sessione:**
- documenti di lavoro: `PROGRAMMA.md`, `STATO_3_DIC_PER_CODEX.txt`, `01_bozza_claude.md`, `02_revisione_codex.md`, `02_revisione_claude.md`, `RISCONTRO_CODEX_A_CLAUDE.md`, `CENSIMENTO_LOCALE.json`, `CONTROLLO_CODE.md`, `coordinamento.log`. `03_consegna_codex.response` era vuoto;
- codice BL: `run_p1.py:85-114`, `measure.py:110-200`, `select_records.py:1-45`, `recurrence.py:100-133`;
- codice SFT: `sft_core.py:1-90`, `sft_local.py:60-129`;
- documenti BL: `progress.log:30-61`, `BL_WORK_PLAN.md:30-54`, ricerche in `BL_WORK_PLAN.md` e in `PROTOCOL_SFT_MAP_BIPOLE_PILOT_DRAFT.md` (righe 190–204), `LITERATURE_STUDY_POLAR_SFT_SCALING_20261202.md:1-30`;
- MWO: `CALIBRATION_METHODS.md:1-30`, `H1_HEMISPHERIC.py:1-124`, `CALIBRATION_PROTOCOL_H1.md:1-20`.

**Calcoli a mano:** inizio dei CR 2285 e 2296, centro del CR 2308 e 6 maggio 2024 con la formula di `CALIBRATION_METHODS.md`. I risultati coincidono con Codex.

**Non fatto:**
- non ho ricontato 144, 31/40, 312 né la ripartizione 2 + 5;
- non ho ricalcolato gli hash;
- non ho letto il PDF di Wang né `geometry.py` in questa sessione (i dati vengono dalla mia revisione precedente e da Codex);
- non ho verificato la mappa del CR 2284;
- nessuna somma sulle risposte osservate, nessun fit, nessuna simulazione;
- nessun accesso a Git, credenziali o configurazioni, nessun file scritto, nessuna nuova sessione avviata.

**Connettori:** ho usato solo file locali. I connettori claude.ai Gmail e Google Drive restano da autorizzare nelle impostazioni dei connettori di claude.ai e fino ad allora non sono disponibili. Qui non servivano.
