# B1 — Attribuzione del campo polare Nord debole 2025–26 alle regioni HMI (congelato il 10 dicembre 2026)

Stato: congelato il 10 dicembre 2026 con autorizzazione anticipata di Gianluca del 9 dicembre.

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
  13001 dal CR 2296). **Attuazione (Codex e Claude, 9/12):** E_h per tutti i primari Nord di rango 0 dei CR 2284–2296; coorte per
  emersione = quelli con E_h fra la fine del CR 2284 (T_STOP della Mr) e la fine del CR 2295 (T_STOP della tabella B2); le due
  coorti si confrontano sugli stessi primari Nord di rango 0 e si riportano le HARP entranti e uscenti. ΔB_emersione = somma
  dei c_h dei soli membri iniettati (patch bipolari bilanciabili) dalla corsa principale, con i suoi tempi d'iniezione e il suo
  calendario, controllata con una corsa in avanti delle sole sorgenti della coorte sullo stesso calendario (10⁻¹⁰). Tutto
  descrittivo, senza verdetto. Conteggio sui soli metadati (9/12, nessun contributo calcolato): 290 contro 286; entrano 5
  (12961, 12995, 12997, 13001, 13003, tutte del CR 2296 e già sorgenti comuni), esce 1 (11301).
- **Sorgenti comuni (correzione di Codex del 7/12, `reviews/B1_CODEX_20261207/COPERTURA_B1_PER_CLAUDE.md`):** entrano identiche
  nelle due corse **tutte le iniezioni ammissibili di entrambi gli emisferi con t₀ < T_REC ≤ t₁** (t₀ = fine del CR 2283,
  2024-05-06 11:50:08 TAI; t₁ = T_OBS del CR 2308 di B2, 2026-03-05 17:24:37 TAI), escluse le HARP di W. Censimento sui soli
  metadati: **1.380 primari Nord/Sud in totale, di cui 303 di W e 1.077 sorgenti comuni** (di rango 0: 286 e 1.017), mappe
  locali per tutti; la bozza precedente ne elencava 986 e ometteva i 51 del CR 2284
  (25 N, 26 S) e i 343 primari Sud dal CR 2296 a t₁. Stessa regola sulle ricomparse per W e per le comuni; stesso
  calendario e partizionamento numerico nelle due corse. Per la linearità, il contributo di W si misura comunque con la
  sola coorte W; le sorgenti comuni completano il campo totale simulato e il residuo contro HMI. Prima di t₀ nessuna
  sorgente: tutto è nel fondo.

## 3. Mappa iniziale (fondo)

- **t₀ precede le emersioni da attribuire.** Regola: la mappa iniziale è la sinottica dell'ultimo CR il cui intervallo
  termina prima del minimo di E_h su W. Sui metadati la prima emersione di W cade dentro il CR 2284 (27 maggio 2024), quindi la
  regola sceglie il **CR 2283** (t₀ = 2024-05-06 11:50:08 TAI); il CR 2284 resta una sensibilità con quelle HARP segnalate.
- **Solo osservazioni disponibili fino a t₀** (decisione del 3/12 sulle mappe retrospettive). Primaria: sinottica HMI Mr **non
  riempita** del CR scelto, con i pixel polari non osservati riempiti usando soltanto dati ≤ t₀. Regola (decisa il 4/12, §9.1;
  fissata il 9/12): profilo zonale della **Mr non riempita del CR 2275** (B₀ favorevole di settembre 2023, Nord interamente
  osservato), riga per riga, applicato ai soli pixel mancanti. Nel CR 2283 mancano 12 righe Nord, tutte sopra 79,75° N
  (35.249 pixel), e il CR 2275 le copre tutte. La copertura dei CR 2276–2282 **non è stata controllata** (non scaricati): il
  CR 2275 è una scelta fissata, non il risultato della regola «più recente». Il riempimento entra in B_mod e R, non in ΔB_W
  (linearità). Sensibilità:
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
  sulla grandezza finale di B1**, ΔB_W nella fascia 60–75° N a t₁ (§8). **Correzione di Codex (7/12,
  `reviews/B1_CODEX_20261207/CRITERIO_MAPPA_BIPOLO_B1.md`):** la media della fascia è un altro funzionale del profilo in
  latitudine e non si ricava dai dipoli del pilota (la proposta di Claude di propagare i quantili del dipolo è ritirata).
  Il confronto si fa direttamente nella fascia: per ogni HARP con entrambe le rappresentazioni valide,
  Δb_h = media della fascia di (B_bipolo − B_mappa) a t₁, con lo stesso trasporto, griglia, istante d'iniezione e
  bilanciamento; per linearità i Δb_h si sommano (identità verificata numericamente su profilo e fascia). Si riportano per
  classe di flusso e per classe Hale × Joy: numero di regioni, somma firmata (effetto sul totale) e somma dei valori assoluti
  (quanto la cancellazione nasconde), per ciascun trasporto prefissato. **Tolleranza fissata prima: 0,03 G sul contributo
  aggregato sostituito** (candidata esplicita, non risultato validato); la dispersione fra trasporti si riporta a parte e
  non cambia la soglia. Mappa primaria nel bilancio; bipolo solo dove la mappa manca e la geometria del bipolo è valida.
  Media della fascia su s = sin λ con pesi uguali alla frazione di ogni cella fra sin 60° e sin 75° (somma = sin 75° −
  sin 60°); prototipo `reviews/B1_CODEX_20261207/fascia_polare.py` con selftest.
- **Patch con una sola polarità (Codex e Claude, 7/12; `reviews/B1_CODEX_20261207/COPERTURA_USFLUX_PER_CLAUDE.md`):** non si
  iniettano (aggiungerebbero flusso netto, che il trasporto porta ai poli). Il calcolo principale usa le sole patch bipolari
  bilanciabili, con identica regola per W e per le sorgenti comuni. Copertura sui soli metadati USFLUX: escluse 142/286
  regioni di W, **3,00 % del flusso unsigned** (1,486·10²² su 4,953·10²³ Mx), e 512/1.017 sorgenti comuni, **1,25 %**; le
  escluse stanno quasi tutte nei quartili di flusso bassi (quartile più alto di W: 2 regioni, HARP 11583 e 11658). Sotto la
  soglia del 10 % proposta da Claude, l'esclusione si dichiara. Il 3 % misura la copertura in flusso, non il contributo polare
  mancante, che dipende anche da latitudine e geometria: si riportano la classe «geometria non definita» e la copertura per
  flusso, senza imputare a zero il loro dipolo e senza ripartirlo per Hale × Joy. Controllo descrittivo, selezione a
  posteriori dichiarata: 6 epoche con magnetogrammi HMI LOS a disco intero (`MANIFEST_PILOTA_LOS_SEI_EPOCHE.csv`) per vedere se
  la polarità opposta sta fuori dal riquadro SHARP; lo scaricamento è in coda, dopo l'avvio della verifica SFT.
- Sensibilità di sottrazione: partire da una sinottica successiva (CR 2296) e togliere le patch di W. Solo sensibilità, perché
  parte del loro flusso a quel punto si è già dispersa o cancellata.

## 6. Trasporto

- Solutore globale `SFT1D` (`python/sharpbl/sft_core.py`): parametri di riferimento `REFERENCE` (η 466,8 km²/s, Yeates 2020) e
  griglia 2×2 `SENSITIVITY`, già nel codice; τ = ∞ principale. **Nessun parametro si regola sul campo polare Nord**: tutto è
  fissato al congelamento. Griglia N e passo dal preflight di convergenza come nell'emendamento A1 del pilota.
- **Linearità.** SFT1D è lineare a parametri fissi: ΔB_W coincide con la corsa delle sole sorgenti W da campo nullo, e la somma
  delle classi coincide con la corsa di tutta W. Verifica numerica obbligatoria prima dei risultati, su un caso, con stessa
  griglia, stessi passi e stessi istanti di iniezione. **Soglia bloccante 10⁻¹⁰ (§9.3), con scale fissate:** profilo
  max|(B_tutte − B_senza W) − B_W-sole| / max|B_W-sole|; fascia |media della fascia di B_W-sole − Σ_W c_h| / Σ|c_h|; totale
  |media della fascia di B_tutte − (B_fondo + Σ c_h)| / (|B_fondo| + Σ|c_h|). Si riporta anche lo scarto in gauss nella fascia
  60–75° N. Se uno dei tre controlli fallisce, l'esito principale è non valido (la corsa esce con codice 3 e conserva i prodotti).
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
Verifica SFT (48/48) e BT (9/12: sui baricentri a 1–4,5 giorni il trasporto di riferimento prevede peggio della sola rotazione
e della persistenza) entrano qui **solo come descrizione** dell'errore del trasporto locale; non cambiano alcuna regola, soglia
o parametro di B1 (trasporto globale fissato: REFERENCE, griglia 2 × 2, τ).

## 9. Decisioni concordate con Codex (4 dicembre 2026)

1. **Riempimento polare:** profilo zonale più recente ricavato da osservazioni già disponibili a t₀, applicato ai soli
   pixel mancanti; si registrano la mappa sorgente e la sua data.
2. **Istante di iniezione:** T_REC del record primario come principale (è l'istante della mappa iniettata); E_h (primo
   record osservato) come sensibilità sul tempo d'iniezione.
3. **Linearità:** tolleranza relativa 10⁻¹⁰ con norma e scala fissate prima; si confronta anche il residuo in gauss nella
   fascia 60–75° Nord.
4. **Rappresentazione:** mappa M primaria, bipolo B come ripiego dichiarato dove M manca; confronto M contro B sullo stesso
   insieme di HARP disponibili in entrambe.

## 10. Codice (7 dicembre 2026, Claude da solo; Codex senza token)

`scripts/b1_polar_attribution.py`, selftest sintetico 22/22 (`reviews/B1_SELFTEST_20261207.log`). Per linearità ogni contributo
è c_h = g(t_h) · b_h, con g il funzionale «media della fascia a t₁» riportato all'indietro con la trasposta esatta dei passi
in avanti sullo stesso calendario (tutti gli istanti d'iniezione della variante, identico con e senza W); verificato contro
corse in avanti (linearità sul profilo intero e sulla fascia, 10⁻¹⁰). Controllo sui soli metadati reali: W 303 record (286 di
rango 0), sorgenti comuni 1.077 (1.017 di rango 0), totale 1.380 come nel censimento di Codex; prima emersione di W il 27
maggio 2024, dentro il CR 2284, quindi la regola del §3 sceglie il CR 2283 (t₀ = 2024-05-06 11:50:08 TAI); 88 HARP di W emerse
sul lato nascosto. **Scelte d'implementazione dichiarate (da rivedere):** (a) pixel mancanti al Sud (nessuno nel CR 2283):
media zonale dei pixel osservati della riga, 0 se la riga è vuota; (b) sensibilità «solo pixel osservati» = media zonale dei
soli pixel osservati di ogni riga; (c) iniezione a E_h e coorte (B) solo per W (il contributo attribuito dipende solo da W);
coorte (C) con le ricomparse per W e per le comuni; (d) classi di flusso per mappa contro bipolo = terzili della popolazione
del pilota; (e) convergenza: N 1600 e passo dimezzato su ΔB_W, fondo e B_mod, criterio |Δ| ≤ max(10⁻³ |fine|, 10⁻⁴ G),
descrittivo; (f) bootstrap 2.000 repliche, seme 36_975_000 (da registrare al congelamento); (g) N = 800 come il pilota;
(h) sensibilità di sottrazione dal CR 2296 = trasporto delle patch di W dalla fine del CR 2296 (lineare, non serve la mappa).
Manifest con SHA-256 dei file SHARP letti e degli ingressi.

**Decisioni di Codex sulle scelte (a)–(h) (7/12 sera, tramite Gianluca), applicate:** (a)–(e), (g), (h) confermate;
(a) si riporta quante righe vuote vanno a zero; (b) si chiama «media zonale dai soli pixel osservati», con le righe vuote a
zero dichiarate; (e) i due tagli dei terzili si registrano nel META, la tolleranza di 0,03 G resta descrittiva; (f) **la
convergenza diventa bloccante per ΔB_W principale**: N 1600 e passo dimezzato devono passare entrambi, altrimenti la
diagnosi si salva e l'esito principale è marcato non valido; (g) gli intervalli descrivono la variabilità del ricampionamento
entro la coorte; (h) sensibilità con le patch reiniettate alla fine del CR 2296 (spostare l'iniezione può cambiare il
contributo). **Allineamenti:** il controllo di linearità è obbligatorio (esito principale non valido se fallisce; la corsa
esce con codice 3 e conserva i prodotti); la serie descrittiva CR 2285–2312 si produce (`SERIES_CR2285_2312.csv`): modello
a ogni T_OBS con le sorgenti iniettate fino a quell'istante; T_OBS dalla tabella B2 (CR 2290–2312) e dalle intestazioni delle
Mr_polfil locali (CR 2285–2289); B_obs solo dove B2 l'ha misurato (CR 2290–2312). **Serie oltre il CR 2308 (Codex, 9/12):** per i punti dal CR 2309 al
2312 entrano anche le sorgenti comuni con t₁ < T_REC ≤ T_OBS del punto (172 regioni, file SHARP già sul disco); servono
solo alla serie descrittiva e non entrano nel risultato principale al CR 2308 né nel contributo attribuito a W. Il lettore
registra nel manifest anche `keys.json` (geometria). Selftest 27/27.

**Stato al 9/12 (revisione reciproca, `reviews/B1_AUTOREVISIONE_20261209/ESITO_CONCORDATO.md`):** fatti lo scaricamento
delle Mr non riempite dei CR 2275, 2283 e 2284 (7/12, `reviews/B1_CODEX_20261207/MANIFEST_ACQUISITO_20261207.csv`, SHA-256
ricontrollate il 9/12), il codice e il selftest (29/29 con la coorte per emersione), la verifica SFT e BT; la regola mappa →
bipolo è chiusa (0,03 G descrittivi, mappa primaria). Restano: addendum del seme 36_975_000 (libero), via dell'utente,
ricevuta con SHA-256.
(Pilota mappa–bipolo: chiuso il 6–7/12, riconteggio A3 24/24.)

## 11. Non cecità dichiarata (9 dicembre 2026)

B_obs al CR 2308 nella fascia 60–75° N è già noto dalla tabella di B2 (stessa misura), quindi B1 **non è cieco rispetto a
B_obs**. R va calcolato con B_mod, che non è mai stato calcolato sui dati osservati. ΔB_W, i contributi per classe e
ΔB_emersione non sono mai stati calcolati sulle regioni osservate. Sui dati reali sono stati letti solo metadati
(coorti, date, copertura in flusso) e la copertura in pixel delle sinottiche.
