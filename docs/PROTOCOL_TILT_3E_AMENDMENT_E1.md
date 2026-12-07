# 3e — tilt dopo meno prima del massimo a parità di flusso: emendamento E1 (lettura del fit osservato)

Stato: **congelato** il 7 dicembre 2026 (ricevuta `docs/PROTOCOL_TILT_3E_AMENDMENT_E1_FREEZE.json`), scritto da Claude dopo
la calibrazione di produzione, con tre giri di revisione di Codex (via tecnico al terzo) e il via di Gianluca, **prima**
di leggere un solo tilt osservato del 3e. Regole del disegno: `reviews/NOTE_CODEX/3E_ESITO_CONCORDATO.txt` e
`3E_PROGRAMMA_ACCETTAZIONE_FINALE_CODEX.txt`; codice `scripts/tilt_3e_prepost.py`, calibrazione
`scripts/tilt_3e_calibrate.py`.

## 1. Grandezza e campione

- Media, a peso uguale fra le HARP appaiabili, del tilt orientato **dopo meno prima** del massimo orario osservato di
  USFLUX (entro ±60°, QUALITY 0/0x80; l'epoca del massimo è «prima»), allo stesso flusso P1 entro HARP:
  x* = punto medio dell'intersezione positiva dei due intervalli osservati di log10 P1; interpolazione fra epoche
  consecutive entro 24 h che racchiudono x*; media uniforme degli attraversamenti validi di ciascuna fase; nessuna
  estrapolazione. In gradi di livello, senza divisione per decade.
- Epoche giornaliere a ±40° (`EPOCHS.csv` del giornaliero, SHA in `tilt_3e_prepost.EPOCHS_SHA`), famiglie riservate
  escluse. Identità del censimento: 2.217 HARP con almeno due epoche (17 delle 2.234 hanno un'unica epoca), 104 con
  almeno due flussi distinti per fase, 70 con intersezione positiva, **65 appaiabili** (65 famiglie, 26 blocchi), 19 con
  supporto comune ≥ 0,10 dex. Il fit non parte se l'identità non torna.
- **Il contrasto combina tempo e longitudine:** in tutte le 65 HARP l'epoca «dopo» è più a ovest (ΔLON da +19,87° a
  +66,03° con gli stessi pesi del tilt). Fase e verso del passaggio sul disco sono accoppiati nel campione.

## 2. Procedura del fit osservato

- Stima: la media delle 65 differenze per HARP.
- **Intervallo principale:** bootstrap per famiglia (le due fasi della stessa HARP insieme), pivot simmetrico al 95 %
  (quantile 0,95 di |C* − C|), **B = 399 come nella calibrazione** (la proposta iniziale B = 999 di `tilt_3e_prepost.B_FIT`
  non si usa: l'intervallo deve essere quello calibrato). Seme 36_829_900, registrato in
  `docs/SEED_REGISTRY_ADDENDUM_20261207_3E.md`.
- **Sensibilità calibrate** (stesse regole della calibrazione): bootstrap per cluster (emisfero × blocco di 10 CR);
  sottoinsieme a supporto comune ≥ 0,10 dex, per famiglia e per cluster.
- **Sensibilità non calibrate, descrittive** (regole fissate qui):
  - quasi-simmetria: HARP con |L_prima + L_dopo| ≤ 10° e ≤ 20°, dove L_fase è la longitudine LON_FWT interpolata con gli
    stessi pesi del tilt;
  - massimo escluso: si tolgono le epoche giornaliere entro 12 h dal massimo orario, poi si **ricalcolano** fase,
    appaiabilità, x* e interpolazioni con le stesse regole (le HARP appaiabili possono cambiare);
  - pesi di flusso: media pesata con w_h ∝ 10^{x*_h} (flusso P1 al punto di appaiamento), normalizzata; bootstrap per
    famiglia con gli stessi pesi (rapporto delle somme pesate);
  - 12 h: archivio stratificato `reviews/BL_HANDOFF_CODEX_20261205/fit_12h/EPOCHE_TILT.csv` (P1 e tilt orientato già
    misurati; 40 HARP appaiabili su 48 nel censimento concordato), stesse regole su x = log10 phi_mx, peso uguale per HARP
    (pesi di inclusione dello strato ignorati, dichiarato); confronto 12 h contro 24 h sulle HARP appaiabili in entrambi i
    disegni.
  - **Sottoinsiemi piccoli:** intervallo solo con almeno 3 HARP e almeno 2 gruppi di ricampionamento (come nella
    calibrazione); con 1–2 HARP si riporta la sola stima; con 0 si scrive «non calcolabile». Sotto 10 HARP la stima si
    segnala come instabile.
- Si riportano anche: numero di HARP, di famiglie e di cluster; **ΔLON medio per ogni variante**, sulle stesse HARP e con
  gli stessi pesi della variante (pesi di flusso compresi; per la differenza 12 h − 24 h non si riporta).
- **Confronto appaiabili contro altre HARP del bacino** (concordato il 6/12, solo covariate, nessun tilt): distribuzioni
  (mediana, quartili) del **massimo di log10 P1 fra le epoche giornaliere del bacino** (|LON| ≤ 40°; non è il P1
  all'ora del massimo orario di USFLUX), della |latitudine| media e della durata (giorni fra la prima e l'ultima epoca
  del bacino) per le 65 appaiabili e per le altre 2.152.

## 3. Calibrazione (corsa del 7/12, `reviews/TILT_3E_CALIBRATION_20261207/`)

23 scenari × 2.500 repliche, semi comuni a tutti gli scenari (36_820_000 + r), 57.500/57.500 complete, nessuna non
valida. In ogni replica si perturbano USFLUX orario e P1 giornaliero e si ricalcolano massimo, fase, appaiabilità e
interpolazioni sul bacino prima del taglio; i tilt sintetici usano fase e flusso veri. Incertezza Monte Carlo: la
semiampiezza dell'intervallo al 95 % è circa ±1 punto per proporzioni vicine al 6 % (intervalli di Wilson riportati
fra parentesi); per gli scarti si riporta l'errore standard Monte Carlo.

| Intervallo per famiglia | Esito |
|---|---|
| Copertura del bersaglio strutturale (nullo semplice N0) | 93,8 % [92,7; 94,6] |
| Esclusione dello zero sotto il nullo semplice N0 | 6,2 % [5,4; 7,3], circa metà per verso |
| Esclusione dello zero sotto gli altri nulli senza geometria (code t4, shock di blocco, ρ 0,8, eterogeneità, pendenze per fase, trend non lineare, rumore di flusso doppio) | 5,4–7,3 % |
| Distorsione geometrica più forte simulata (TO±, e TO+ con flusso apparente FB) | contrasto strutturale ±0,82–0,83°; esclusioni dello zero fino all'8,0 % |
| Altre distorsioni (TS±, FB, pendenza comune) | ≤ 0,02° |
| Scarto della stima dal bersaglio strutturale perturbato (N0) | +0,013°, errore standard Monte Carlo 0,049° |
| Attenuazione da rumore su flusso e fase | bersaglio perturbato ≈ 0,957 × livello vero (6° → 5,74°) |
| Potenza nel verso atteso | 14 % a 2°, 38 % a 4°, 68 % a 6°, 89 % a 8°, 97,5 % a 10°, 99,96 % a 14° (2.499/2.500) (−4°: 37 %, −6°: 67 %) |
| Deviazione standard della stima | 2,46° |

Ingressi della calibrazione (ancore del 3a, rumore del giornaliero, codice, impronta del disegno) fissati dal suo
`MANIFEST.json`, il cui SHA entra nella ricevuta di E1; il fit verifica che l'impronta del disegno coincida con quella
del manifest.

Cluster: copertura 91,6–93,7 %, esclusioni sotto i nulli senza geometria 6,2–8,4 %, con la geometria TO fino al 9,1 %. Supporto comune ≥ 0,10 dex, bootstrap per famiglia: copertura 91,7–93,2 %,
potenza 30 % a 6°, 64 % a 10°.

## 4. Lettura, fissata prima del fit

1. **Misura principale:** il contrasto osservato in gradi con il suo intervallo per famiglia, come **risultato
   descrittivo con la calibrazione esplicita**: si scrive che l'intervallo ha copertura misurata del 93,8 % e che sotto il
   nullo semplice esclude lo zero nel 6,2 % delle repliche (non il 5 % nominale).
2. **Geometria accanto al fit, non sottratta:** le distorsioni simulate più forti producono circa 0,8° di contrasto e
   portano le esclusioni dello zero fino all'8,0 %. Vale per gli scenari simulati: un contrasto osservato più grande non
   basta da solo ad attribuire la differenza alla fase, perché il campione accoppia fase e longitudine e la geometria
   reale può differire da quella simulata.
3. **Sensibilità senza soglie rigide:** potenza 38 % a 4°, 68 % a 6°, 89 % a 8°. Un intervallo che contiene lo zero non
   esclude effetti di qualche grado; non si fissa una soglia di «effetto escluso».
4. Le sensibilità del §2 si riportano tutte, senza sceglierne una a posteriori; un esito diverso fra principale e
   sensibilità si descrive, non si risolve.
5. Nessun confronto diretto con +17,20° del giornaliero: quello è un contrasto di pendenza per decade su 104 HARP, non un
   livello a parità di flusso.

## 5. Non cecità (dichiarata)

Sono noti, prima del fit: i risultati del giornaliero tilt–flusso (contrasto entro meno fra +3,81° a ±40°; confronto
prima/dopo di pendenza sulle stesse 104 HARP +17,20° [−19,47; +53,87]); le proiezioni di potenza sul pilota (SE 4,83–6,03°
giornaliero); la calibrazione del §3; il censimento delle 65 HARP con ΔLON (solo metadati, flussi e longitudini).
L'archivio a 12 h è **già stato usato** con i suoi tilt per il fit delle pendenze del 5/12 (`fit_12h/RISULTATO_FIT.json`):
la sensibilità a 12 h non è cieca. Dal selftest del codice (solo covariate e tilt sintetici) sono noti anche: i conteggi
delle varianti (24 HARP con quasi-simmetria ≤ 10°, 23 con il massimo escluso, 40 appaiabili a 12 h, 17 comuni), i ΔLON
medi (35,3° principale) e le mediane delle covariate (log10 P1 massimo 21,65 contro 22,02; |latitudine| 18,9° contro
16,1°; durata 5 giorni in entrambi). Nessun
tilt osservato del 3e è stato letto: il codice legge le epoche con una lista di colonne senza `sintilt` e `tilt_deg`. La
ricevuta del giornaliero ha `freeze_commit` vuoto (dichiarato nel programma del 6/12).

## 6. Codice, ricevuta e cancelli

- Codice del fit: `scripts/tilt_3e_fit.py` (importa `tilt_3e_prepost.py` senza modificarlo); seme del bootstrap
  osservato 36_829_900, registrato in `docs/SEED_REGISTRY_ADDENDUM_20261207_3E.md`; un solo generatore per tutti gli
  intervalli, nell'ordine fisso del codice.
- Ricevuta `docs/PROTOCOL_TILT_3E_AMENDMENT_E1_FREEZE.json`: SHA di questo testo; SHA del codice (`tilt_3e_fit.py`,
  `tilt_3e_prepost.py`, `tilt_within_harp.py`, `bq_design.py`, `run_p2.py`); SHA degli ingressi (EPOCHS.csv del
  giornaliero, archivio 12 h, catalogo P1, CSV SILSO emisferico, manifest della calibrazione); impronta dei metadati
  orari; seme; `freeze_commit` come SHA completo di 40 caratteri, antenato di HEAD e contenente questo testo; non cecità.
- Prima di leggere un solo tilt, `--check` e `--fit` verificano: ricevuta e SHA; albero tracciato pulito (fallisce anche
  se il controllo di stato non riesce); identità del censimento giornaliero; impronta del disegno uguale a quella della
  calibrazione; censimento a 12 h (40 appaiabili, 17 comuni con le 65). Un solo `--fit`.
- Revisione di Codex e via di Gianluca prima del congelamento.
