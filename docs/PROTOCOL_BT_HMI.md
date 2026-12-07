# BT-HMI — confronto bayesiano del trasporto sulle coppie SFT (testo definitivo)

Stato: **congelato** il 7 dicembre 2026 (ricevuta `docs/PROTOCOL_BT_HMI_FREEZE.json`), dopo il via tecnico di Codex
(revisione finale, secondo giro) e il via di Gianluca, prima del lancio della verifica SFT e senza alcun accesso alle 48 coppie. Scritto da Claude il 7 dicembre 2026 dalla rev. 1 di Codex (`docs/PROTOCOL_BT_HMI_DRAFT.md`) e
dalla rev. 2 (`docs/PROTOCOL_BT_HMI_REV2_DRAFT.md`), con tre giri di revisione di Codex lo stesso giorno
(`reviews/REVISIONE_MUTUA_20261207/`). Codice: `scripts/bt_hmi.py`, `scripts/bt_hmi_verify.py`. Seme del bootstrap della
verifica: 36_845_000 (`docs/SEED_REGISTRY_ADDENDUM_20261207_BT.md`). Pilastro: sorgente BL e trasporto (filone 2).

**Vincolo di tempo:** va congelata **prima di aprire qualunque prodotto della verifica SFT** sulle 48 coppie (corsa dal 7/12
sera, 4–5 notti). Così le stesse 48 coppie restano cieche anche per BT (rev. 1, §1).

## 0. Domanda e limiti (invariati dalla rev. 1)

Sulle coppie primario → controllo del pilota SFT (1–4,5 giorni, controllo al massimo di USFLUX), quale modello predice
meglio la mappa osservata a t₁: persistenza (MP), sola rotazione differenziale (MR), trasporto superficiale (MS)?
Valutazione predittiva condizionata a questa popolazione selezionata; non è una verifica del campo polare, della sorgente
integrata o dell'assenza di emersione, e un vincitore è relativo ai candidati.

## 1. Dati e separazione (decisione 1 della rev. 1)

- **Sviluppo (24 coppie, già calcolate):** usate per calibrare il modello d'errore di BT (§4). Per BT si leggono anche i
  residui dei modelli sullo sviluppo; per l'SFT descrittivo restano fuori dalla lettura finale come da schema A.4: il
  registro SFT è già congelato (5967f98), quindi questi residui non possono più cambiare scelte SFT. Dichiarato.
- **Verifica (48 coppie):** cieca per BT. Nessun prodotto della corsa di verifica (`reviews/SFT_VERIFY_RUN_20261207/`) si
  apre e il riepilogo SFT della verifica non si esegue prima del **calcolo** BT. Regola verificabile (Codex, 7/12): il
  riepilogo SFT della verifica si scrive solo in `reviews/SFT_VERIFY_SUMMARY_<data>/`; il runner di BT rifiuta se esiste
  già una cartella `reviews/SFT_VERIFY_SUMMARY*` o un prodotto riassuntivo nella cartella della corsa. Il riepilogo SFT si
  lancia solo con `reviews/SFT_VERIFY_TOOLS_20261207/lancia_riepilogo_sft.sh`, che rifiuta finché un risultato BT sulla
  stessa MAIN.csv non è committato e fissa la destinazione. Il cancello di BT rifiuta anche se una cartella
  `reviews/SFT_VERIFY_SUMMARY*` compare nella storia Git. **Rischio residuo dichiarato:** lo script del riepilogo SFT è
  congelato nel registro e non si può modificare; una sua chiamata diretta fuori dal lanciatore leggerebbe la verifica.
  Regola procedurale per Claude, Codex e l'utente: nessuna chiamata diretta di `sft_observed_summary.py` sulla verifica e
  nessuna apertura di `reviews/SFT_VERIFY_RUN_20261207/` prima del risultato BT committato. Prima di leggere
  misure il runner controlla anche: corsa legata alla ricevuta del registro SFT, impronta di MAIN.csv uguale al suo META,
  righe raw = esattamente le 48 HARP autorizzate, senza duplicati.
- Campo principale: **mappa grezza** (come l'SFT); bilanciato e p1_source solo sensibilità.
- **Righe ammesse (fissato prima):** BT valuta le righe raw con stato `ok`; le righe raw con un altro stato noto
  (`not_evaluable`, `balance_unavailable`, `deposition_out_of_range`) sono non valutabili per BT e si contano, per tutti i
  candidati; uno stato sconosciuto rifiuta la corsa. Gli ID ammessi si leggono dai soli identificatori e stati, prima di
  caricare qualunque misura, e devono stare fra le 48 HARP autorizzate.

## 2. Candidati (decisione 5)

MP, MR e **MS = trasporto di riferimento** (η = 466,8 km²/s, D_u = 0,025 km/s; Yeates 2020). Gli altri tre membri della
griglia 2 × 2 si riportano a parte con lo stesso punteggio, **senza scegliere il migliore e senza miscele**. Parametri
fisici mai riadattati; inizializzazione dalla mappa a t₀ per tutti.

## 3. Osservabili (decisione 2)

- **Primario — posizioni delle polarità:** vettore di 4 componenti, spostamento osservato meno previsto dei baricentri
  positivo e negativo, in coordinate locali tangenti al baricentro iniziale della regione (est–ovest come differenza
  circolare di longitudine × cos λ, nord–sud come differenza di latitudine), in gradi di arco. Non definito se una
  polarità manca a t₁ nel modello o nell'osservazione: la coppia esce dal punteggio primario per **tutti** i candidati
  (stesso insieme), con il conteggio delle perdite.
- **Secondario — dipolo locale D_C** (scalare, in G), punteggio separato; atteso poco discriminante (protocollo SFT §6).
- Diagnostici senza punteggio: flussi, tilt, separazione, L².
- Nessun prodotto di likelihood indipendenti fra osservabili della stessa mappa.

## 4. Modello d'errore (decisioni 3 e 4)

Densità di lavoro, calibrata solo sullo sviluppo, per ogni candidato m e coppia i:

  r_i = y_i(t₁) − T_m(y_i(t₀)) ~ t₄(0, s_m² (Δt_i / 1 g) I + Σ_num,i)

- **s_m**: scala propria di ciascun candidato (gradi per √giorno per il primario, G per √giorno per D_C), con prior
  semi-normale di scala 5° (primario) e 2 × la mediana di |D_C(t₀)| dello sviluppo (secondario); posteriore sulle 24
  coppie di sviluppo calcolata su griglia. Riportata per ogni candidato: un modello non può «comprarsi» il punteggio
  gonfiando la varianza senza che si veda.
- **Crescita con il ritardo ∝ Δt** (varianza lineare nel tempo, come una diffusione): scelta dichiarata; sensibilità con
  varianza costante e ∝ Δt².
- **Σ_num**: errore di discretizzazione, diagonale e **uguale per tutte le coppie** (la verifica non ha prova di
  convergenza): quantile 0,9 di |res| delle componenti di posizione nella convergenza dello sviluppo (longitudine × cos λ₀).
  Valori: 0,0004°, 0,0001°, 0,0011°, 0,0007°, trascurabili rispetto agli scarti fisici; per D_C trascurabile.
- **Coppie con residuo non definito** (una polarità assente nella previsione o nell'osservazione) non entrano nella
  calibrazione di quel candidato e, nella verifica, escono dal punteggio di tutti i candidati (contate). Sullo sviluppo:
  MP 0, MR 0, MS 2.
- t₄ per le code (residui con emersione e cancellazione non modellate); ν = 4 fisso.
- C (ripetibilità a 1–2 ore) non entra nel punteggio: copertura del disco diversa (registro SFT, voce 17). Si riporta
  come confronto descrittivo con la scala dell'errore iniziale.
- La selezione del controllo al massimo di USFLUX condiziona i residui: densità di lavoro dichiarata, non likelihood
  meccanistica.

## 5. Punteggio e lettura (decisione 6)

- Per candidato: S_m = Σ_i log p_m(r_i | sviluppo), densità predittiva integrata sulla posteriore di s_m, sulle coppie di
  verifica con primario definito per tutti i candidati.
- Differenze ΔS(MS − MP), ΔS(MS − MR), ΔS(MR − MP); incertezza con bootstrap per componenti del grafo di indipendenza
  della verifica (famiglie e sovrapposizioni, come nel campione SFT), 2.000 repliche, seme da registrare.
- **Verdetti (fissati ora):** «A preferito a B» se l'intervallo al 95 % di ΔS(A − B) esclude lo zero dal lato positivo;
  «B preferito» se lo esclude dal lato negativo; altrimenti «non distinguibili». Nessun «vincitore» assoluto.
- Adeguatezza assoluta per candidato, su un **raggio comune** (Codex, 7/12): norma euclidea del residuo (gradi per le
  posizioni, G per D_C). PIT per coppia = frazione di raggi simulati dalla predittiva (scala estratta dalla posteriore,
  residuo t₄ con varianza s²Δt + Σ_num; 4.000 estrazioni, generatore default_rng((36_845_001, i))) minori o uguali al raggio
  osservato; copertura delle regioni centrali al 50 % e al 90 % = quota di PIT ≤ 0,5 e ≤ 0,9.
- Diagnostici dei residui, descrittivi e senza soglie: correlazione di Spearman del PIT e della log-densità con Δt, rapporto
  USFLUX (campione), rapporto del flusso P1 (p1_phi_t1 / p1_phi_t0 della corsa) e distanza del centro della patch dal
  meridiano centrale a t₁ (keys.json, come il riepilogo SFT); log-densità media per strato (dt × molteplicità).
- Strati e trasporti secondari: descrittivi.

## 6. Prove prima del congelamento (sintetiche)

Su coppie sintetiche costruite dalle mappe di sviluppo: (a) verità MS + rumore → MS preferito con la frequenza attesa; (b)
verità MP o MR → il candidato vero non perde; (c) emersione non modellata aggiunta → nessuna preferenza spuria
sistematica; (d) polarità che scompare → esclusione coerente per tutti; (e) residui a code pesanti; (f) identità a Δt = 0.
Riportare potenza e falsi verdetti; nessuna vittoria obbligatoria di MS.

**Esito (7/12, `scripts/bt_hmi.py --selftest`, 200 repliche per scenario, `reviews/BT_HMI_SELFTEST_20261207/`):** coppie
sintetiche = coppie di sviluppo ricampionate (24 per la calibrazione, 48 per la «verifica»), osservato = previsione del
modello vero + rumore t4 con la scala di MS stimata sullo sviluppo. Nei confronti con il modello vero, il vero è
preferito in 194–200 casi su 200 e **non perde mai** (0 falsi verdetti contro il vero su 800 confronti con verità MS);
con il 20 % di coppie con spostamento a code pesanti di una polarità (emersione non modellata) l'esito non cambia. I
confronti fra due modelli entrambi falsi danno esiti variabili (per esempio MR − MP con verità MS: MR preferito 123/200).
Limite: le differenze fra i candidati vengono dalle coppie reali di sviluppo, quindi la prova misura la capacità del disegno
di riconoscere il vero con quel rumore, non la realtà della verifica. Prove (d) e (f) coperte dalla regola delle coppie non
definite e dalla densità a residuo nullo.

## 7. Cancelli

Codice BT e selftest approvati; ricevuta BT (SHA del testo, del codice, di tutti i prodotti di sviluppo letti — MAIN.csv e
CONVERGENCE.csv —, del META del campione, **seme**, via) congelata prima di aprire la verifica; il seme si legge solo dalla
ricevuta; output conservati prima della lettura: `RESULT.json` (punteggi, verdetti, copertura, coppie perse per modello,
sensibilità della crescita della varianza ∝ Δt⁰ e Δt², trasporti secondari) e `PAIRS.csv` (per coppia e candidato:
log-densità predittiva e PIT, primario e secondario); riconteggio indipendente; un solo calcolo sulla verifica.

## 8. Non cecità dichiarata

**Visto sullo sviluppo prima del congelamento (dichiarato):** posteriore della scala delle posizioni, mediane MP 0,36°,
MR 0,32°, **MS 0,47°** per √giorno: sui baricentri il trasporto di riferimento va peggio della sola rotazione e della
persistenza. Spiegazione fisica scritta ora, prima della verifica: con η = 466,8 km²/s la lunghezza di diffusione in
3,5 giorni è √(4ηt) ≈ 24 Mm ≈ 2°; la diffusione dell'SFT, pensata per il flusso disperso su mesi, allarga in pochi giorni
le regioni intense e sposta i baricentri misurati su C anche di 1°. Stesso profilo di rotazione in MR e MS
(`omega_rel_deg_day`), quindi non è un errore di codice. Sulla verifica ci si aspetta quindi MR ≥ MS sulle posizioni: un
esito diverso andrebbe letto alla luce di questa aspettativa dichiarata.


Noti: P1/P1d, pilota mappa–bipolo, controllo C, rapporto tecnico dello sviluppo (soli controlli d'implementazione) e, per
BT, i residui dei modelli sulle 24 coppie di sviluppo. Non noti: qualunque misura delle 48 coppie di verifica.
