# B1 — Attribuzione del campo polare Nord debole 2025–26 alle regioni HMI (BOZZA, non congelata)

Bozza di Claude, 4 dicembre 2026, aggiornata il 7 dicembre (pilota mappa–bipolo chiuso, errore accettabile), con il via dell'utente alla stesura. Riparte dalla bozza consolidata del 3 dicembre
(`reviews/BL_REVISIONE_RECIPROCA_20261203/03_consegna_claude.md`, §§1–8) e dalla consegna di Codex (`03_consegna_codex.md`),
e recepisce le decisioni del 4 dicembre concordate con Codex. Nessun calcolo sulle risposte osservate prima del congelamento;
il congelamento richiede il via esplicito dell'utente e la ricevuta con SHA-256. Pilastro: sorgente BL → campo polare (filone 3).

## 1. Domanda e quantità

Quanta parte del campo radiale medio Nord nella fascia 60–75° (stessa definizione di B2: eq. 4 di Wang, Jiang & Luo 2026,
media areale) all'epoca t₁ si spiega con il trasporto delle regioni HMI Nord della finestra W, a parità di fondo e di
trasporto? Grandezza: ΔB_W(t) = B_mod(t | fondo + tutte le sorgenti) − B_mod(t | fondo + tutte le sorgenti tranne W),
nella fascia 60–75° N. Lo stesso per ogni classe della §4. Il residuo osservativo è R(t) = B_obs(t) − B_mod(t).

## 2. Coorte e date

- **W (censimento):** i 303 record primari Nord (`role` ∈ {primary, both}) dei CR 2285–2295, con CR = floor(`key_CAR_ROT`)
  del record selezionato vicino al meridiano centrale (censimento verificato da Codex il 3/12). La finestra si riferisce al
  **passaggio al meridiano centrale**, non all'emersione.
- **Date di emersione, verificate a parte dai record al meridiano:** per ogni HARP, E_h = istante della prima riga oraria dei
  metadati SHARP (`data/sharp/metadata`) con `LON_FWT` finita. Emersione sul disco se la longitudine a E_h è > −60°
  (`first_seen_on_disk = 1`); altrimenti «emersa sul lato nascosto» e E_h è solo il **primo record osservato**, data operativa
  con sensibilità separata (§5). Si riportano: distribuzione del ritardo T_REC − E_h (Codex: mediana 95 h, massimo 221 h sulla
  prima riga oraria), numero di HARP emerse sul lato nascosto, e il confronto fra la coorte per meridiano (303) e la coorte per
  emersione nella stessa finestra di date (i 7 record di bordo già noti: 11287, 11315 dal CR 2284; 12995, 12961, 13012, 13015,
  13001 dal CR 2296).
- **Altre sorgenti** (entrano identiche nelle due corse): primari Sud della stessa finestra; P_a = primari Nord dei CR 2296–2303;
  P_b = primari Nord dal CR 2304 con T_REC ≤ t₁ (bozza 3/12, §2). Prima di t₀ nessuna sorgente: tutto è nel fondo.

## 3. Mappa iniziale (fondo)

- **t₀ precede le emersioni da attribuire.** Regola: la mappa iniziale è la sinottica dell'ultimo CR il cui intervallo
  termina prima del minimo di E_h su W. Si attende il CR 2284 (fine verso il 2 giugno 2024); se qualche HARP di W ha E_h dentro
  il CR 2284, la regola porta al CR 2283, e il CR 2284 resta una sensibilità con quelle HARP segnalate.
- **Solo osservazioni disponibili fino a t₀** (decisione del 3/12 sulle mappe retrospettive). Primaria: sinottica HMI Mr **non
  riempita** del CR scelto, con i pixel polari non osservati riempiti usando soltanto dati ≤ t₀. Proposta di regola di
  riempimento (da decidere con Codex): profilo zonale della più recente sinottica Mr ≤ t₀ in cui quelle latitudini sono
  osservate (per il Nord, il periodo di B₀ favorevole di settembre 2023), applicato ai soli pixel mancanti. Sensibilità:
  (i) pixel osservati su supporto comune; (ii) sinottica JSOC `Mr_polfil` dello stesso CR, dichiarando che il suo riempimento
  usa anche dati successivi a t₀.
- **Disponibilità:** in locale ci sono le `Mr_polfil` dei CR 2282–2285 (`/storage/shared/gianluca/MWO_project/sunpy/data/`) e
  le Mr non riempite solo dei CR 2302–2320 (`/storage/shared/gianluca/HMI_synoptic_Mr_unfilled/`): le Mr non riempite dei
  CR 2283–2284 e della mappa di riempimento vanno scaricate da JSOC, con manifest e SHA-256, prima del congelamento.
- Il fondo è la mappa mediata in longitudine e trasportata senza sorgenti (τ = ∞; τ = 10 e 5 anni come sensibilità).

## 4. Classi (calcolate solo dopo il congelamento)

Come nella bozza del 3/12, §3, e nella consegna di Codex: Hale/anti-Hale (`hale_sign`) × Joy/anti-Joy (al Nord anti-Joy =
`sintilt < 0`) con banda di indeterminazione |sin α| < sin 5° (sensibilità 0° e 10°); classi a parte per geometria invalida
(`valid_bl = 0`, iniettate comunque), tilt indeterminato, Hale indeterminato (`cycle_state = AMBIGUOUS`). Iniezione principale:
patch intera dei record con `family_rank = 0`; sensibilità (B) emersione fresca (`family_rank = 0` e `first_seen_on_disk = 1`)
e (C) con le ricomparse candidate `family_rank > 0`.

## 5. Sorgenti: rappresentazione e istante di iniezione

- **Regola di scelta fissata prima della lettura del pilota mappa–bipolo:** primaria la mappa M (patch P1 alla soglia 100 G,
  depositata in s come nel pilota, §4 del suo protocollo), perché porta la distribuzione misurata del flusso; per le regioni
  in cui M non è disponibile (`deposition_out_of_range`, mappa assente) si usa il bipolo puntiforme B, con conteggio dichiarato.
  **Si riportano sempre entrambe** (tutta W con M e tutta W con B). Il pilota quantifica la differenza fra le due, non sceglie.
- **Istante:** il campo iniettato è quello misurato al record primario, quindi l'istante principale è il suo T_REC (campo e
  tempo coerenti, come P1). Sensibilità: iniezione allo stesso campo a E_h (primo record osservato, la data operativa proposta
  da Codex per le emersioni sul lato nascosto). **Punto da decidere:** Codex ha proposto E_h come data operativa; qui E_h serve
  per la coorte per emersione e come sensibilità. Per il campo polare a 1–2 anni l'effetto di qualche giorno dovrebbe essere
  piccolo, ma va misurato e non presunto.
- **Aggiornamento 7 dicembre (pilota A2 chiuso, lettura per tipo `reviews/SFT_MAP_BIPOLE_LETTURA_PER_TIPO_20261207.md`):** a tre
  anni il bipolo riproduce il dipolo della mappa entro −0,9/+4,4 % (q10/q90) per il flusso basso, −6,6/+12,3 % per il medio,
  −27/+36 % per l'alto, oltre ±100 % in alcune regioni intense complesse. Proposta da verificare (Codex, 7/12): bipolo
  ammissibile per le classi di flusso 1–2, mappa per la classe 3. **Prima di farne una regola si fissa l'errore accettabile
  sulla grandezza finale di B1**, ΔB_W nella fascia 60–75° N a t₁ (§8): proposta, la sostituzione mappa → bipolo è ammessa
  per una classe se lo scarto atteso che porta su ΔB_W è minore del più grande fra (a) metà della dispersione di ΔB_W fra i
  quattro trasporti e (b) 0,03 G (circa 5 % del campo osservato al Nord nel 2026, −0,65 G in B2). Lo scarto atteso si stima
  propagando i quantili del pilota con i dipoli delle regioni di W nella classe, prima di qualunque corsa B1. La regola
  resta comunque una sensibilità: si riportano sempre entrambe le rappresentazioni.
- Sensibilità di sottrazione: partire da una sinottica successiva (CR 2296) e togliere le patch di W. Solo sensibilità, perché
  parte del loro flusso a quel punto si è già dispersa o cancellata.

## 6. Trasporto

- Solutore globale `SFT1D` (`python/sharpbl/sft_core.py`): parametri di riferimento `REFERENCE` (η 466,8 km²/s, Yeates 2020) e
  griglia 2×2 `SENSITIVITY`, già nel codice; τ = ∞ principale. **Nessun parametro si regola sul campo polare Nord**: tutto è
  fissato al congelamento. Griglia N e passo dal preflight di convergenza come nell'emendamento A1 del pilota.
- **Linearità.** SFT1D è lineare a parametri fissi: ΔB_W coincide con la corsa delle sole sorgenti W da campo nullo, e la somma
  delle classi coincide con la corsa di tutta W. Verifica numerica obbligatoria prima dei risultati, su un caso, con stessa
  griglia, stessi passi e stessi istanti di iniezione: max|ΔB_W − B_W-sole| ≤ 10⁻¹⁰ · max|B_W-sole| (soglia da confermare).
  Conseguenza da dichiarare: il fondo e il suo riempimento polare non cambiano il contributo attribuito, entrano solo nel totale
  B_mod e quindi in R.
- Il solutore locale 2D (`sft_local.py`) usa minmod e non è lineare: non entra in B1; se in futuro servisse, la proprietà va
  verificata a parte.
- Limite: lo sviluppo SFT (24/24 coppie, rapporto tecnico del 7/12) e la verifica sulle 48 coppie (dal 7/12) misurano il
  trasporto locale a 1–4,5 giorni su riquadri: non validano il trasporto globale fino ai poli. L'errore del trasporto
  locale misurato dalla verifica (e da BT) entra in §8 come descrizione, non come calibrazione del trasporto globale.

## 7. Confronto osservato

B_obs nella fascia 60–75° N per CR, con la stessa misura di B2 (`reviews/B2_WANG_CHECK_20261203/B2_POLAR_BANDS_BY_CR.csv`).
t₁ principale: CR 2308 (lo stesso bersaglio di B2); serie CR 2285–2312 descrittiva. Si riportano ΔB_W(t₁) per classe, B_mod,
B_obs, R, e la frazione ΔB_W / (B_mod(t₁) − B_fondo(t₁)) come descrittiva.

## 8. Incertezze

Bootstrap sulle regioni dentro ogni classe (seme nuovo da registrare in `docs/SEED_REGISTRY.md` al congelamento); dispersione
fra i quattro trasporti e i τ; M contro B; istante di iniezione; mappa iniziale e riempimento (per B_mod e R). Nessun livello di
significatività senza calibrazione: le quantità sono descrittive, gli intervalli includono lo zero quando lo includono.

## 9. Decisioni concordate con Codex (4 dicembre 2026)

1. **Riempimento polare:** profilo zonale più recente ricavato da osservazioni già disponibili a t₀, applicato ai soli
   pixel mancanti; si registrano la mappa sorgente e la sua data.
2. **Istante di iniezione:** T_REC del record primario come principale (è l'istante della mappa iniettata); E_h (primo
   record osservato) come sensibilità sul tempo d'iniezione.
3. **Linearità:** tolleranza relativa 10⁻¹⁰ con norma e scala fissate prima; si confronta anche il residuo in gauss nella
   fascia 60–75° Nord.
4. **Rappresentazione:** mappa M primaria, bipolo B come ripiego dichiarato dove M manca; confronto M contro B sullo stesso
   insieme di HARP disponibili in entrambe.

Restano da fare prima del congelamento: scaricamento delle Mr non riempite (CR 2283–2284 e mappa di riempimento) con
manifest; regola sull'errore accettabile mappa → bipolo (§5, proposta del 7/12) da concordare con Codex; esito della
verifica SFT e di BT come descrizione dell'errore di trasporto locale; codice e selftest; revisione Codex; via dell'utente.
(Pilota mappa–bipolo: chiuso il 6–7/12, riconteggio A3 24/24.)
