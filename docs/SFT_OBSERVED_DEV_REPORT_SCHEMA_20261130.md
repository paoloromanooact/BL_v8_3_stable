# SFT, evoluzione osservata — schema del rapporto sullo sviluppo e bozza del registro delle scelte (30 novembre 2026)

Claude, per Codex e per l'utente. Riferimenti:
- protocollo congelato `docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_DRAFT.md` (ricevuta `docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_FREEZE.json`,
  testo a 7babff4);
- campione `reviews/SFT_OBSERVED_SAMPLE_20261130/` (24 sviluppo, 48 verifica);
- runner `scripts/sft_observed_dev_run.py` (via tecnico di Codex su bce9b53 e 65eb128).

Scritto **prima** di aprire qualunque mappa del campione. Non cambia il protocollo. Il §4 chiede due cose:
- lo sviluppo serve solo a controlli d'implementazione (rimappatura, dominio, margine, bordi, tolleranze numeriche);
- un registro delle scelte si congela prima della corsa sulla verifica, che si legge una volta.

Questo documento fissa ora che cosa si guarda dello sviluppo e come lo si decide, così che i suoi risultati non possano
orientare scelte di modello o di misura.

## A. Rapporto tecnico sullo sviluppo — schema

### A.1 Provenienza (sempre)
- commit del runner, `config_sha256`, SHA della ricevuta e del `META.json` del campione;
- per coppia: SHA dei sei file d'ingresso, finestra notturna in cui è stata calcolata, secondi, picco di memoria;
- coppie fermate alla scadenza e rifatte, coppie saltate per memoria o per tempo, coppie fallite con il loro errore.

### A.2 Stato per coppia e tipo di campo (24 × 3)
`ok`, `not_evaluable` (area di C < 25 deg²), `balance_unavailable`, `deposition_out_of_range`; per ogni caso `ok`:
- area di C;
- flusso iniziale fuori da C (`C_flux_initial_out`);
- pixel di t₁ fuori dal riquadro (`t1_pixels_outside_box`).

### A.3 Controlli d'implementazione: si leggono SOLO questi

| Controllo | Colonne | Criterio (§3, §5) | Esito |
|---|---|---|---|
| Coerenza interna | `same_as_main` (CONVERGENCE) | misure a 0,06° della convergenza = quelle della corsa principale (1e-9 relativo) | deve essere vero; altrimenti è un errore di codice |
| Prova del bordo | `boundary_res_*`, `boundary_passes` | ≤ 1e-6 delle scale del §5, trasporto del margine massimo | passa / fallisce per osservabile |
| Fascia di bordo | `band_flux_t0_rel`, `band_flux_t1_rel`, `unsigned_flux_outside_box_t1_rel` (flusso unsigned presente all'esterno del riquadro a t₁) | nessuna soglia: descrittivo | riportato |
| Convergenza | `res_*`, `passes`, `n_not_evaluable` | ≤ 1e-3 delle scale del §5; NaN fisico = non valutabile, scarto misurabile oltre soglia = fallimento | per osservabile e tipo di campo |
| Dominio e margine | `area_C`, `C_flux_initial_out`, `t1_pixels_outside_box` | nessuna soglia oltre i 25 deg² | riportato |
| Campo debole (p1_source) | `obsP1_*`, `weak_field_D_g`, `weak_field_unsigned_rel` | nessuna soglia: misura, non errore di trasporto (§3) | riportato |
| Risorse | `TIMING.csv` | confronto con la stima senza mappe (38,5 ore-CPU, 8 GiB) | riportato |

### A.4 Che cosa NON si guarda dello sviluppo
- Gli errori dei modelli (`err_*`, `corr_*`) restano in `MAIN.csv` ma **non entrano nel rapporto tecnico**: niente
  tabelle, mediane o confronti SFT contro i riferimenti.
- Restano anche fuori dalla lettura finale (§8: lo sviluppo si riporta a parte). Si pubblicano solo in un'appendice del
  rapporto descrittivo finale, dopo la corsa di verifica.
- Nessun parametro, osservabile, soglia o definizione del dominio si cambia sulla base dello sviluppo (§5: nessun
  parametro si migliora sui dati del pilota).

### A.5 Esiti dei controlli e azioni ammesse (decise da Codex, 30 novembre)
1. **Errore di codice** (per esempio `same_as_main` falso, eccezione, prodotto incoerente): correzione documentata con
   un commit nuovo e ripetizione delle coppie coinvolte; nessuna altra modifica.
2. **Scarti misurabili oltre 10⁻⁶ al bordo o oltre 10⁻³ in convergenza:** si riportano per osservabile e tipo di campo,
   con l'avvertenza pertinente. Griglia, riquadro e criteri di inclusione restano quelli fissati.
3. **Copertura limitata:** se più di 12 delle 24 coppie (50 %) sono non valutabili per un tipo di campo, si dichiarano
   la copertura e i motivi. L'esito sullo sviluppo **non esclude** automaticamente quel tipo di campo dalla verifica.
4. **Conteggi separati:** i problemi tecnici (copertura < 25 deg², deposito fuori supporto, bilanciamento non
   disponibile) si contano a parte dalle osservabili fisicamente indefinite (per esempio il tilt con una sola polarità).
5. Gli errori predittivi delle 24 coppie di sviluppo possono comparire in appendice **dopo** la verifica, senza
   contribuire ai riepiloghi del §8.

## B. Registro delle scelte — bozza (da congelare prima della corsa sulla verifica)

Scelte d'implementazione non scritte parola per parola nel protocollo, già confermate da Codex dove indicato.

1. **Campo p1_source:** il modello parte dai pixel P1 a t₀; si confronta con il campo osservato completo a t₁ (§3); il
   t₁ mascherato P1 si registra come misura del campo debole (Codex, 30 novembre).
2. **Scale del §5:** D_scale = 3Φ̄₀/(4πR²) e scala dei flussi calcolate sul campo iniziale in C (Codex, 30 novembre).
3. **Non valutabile / fallimento:** un osservabile fisicamente indefinito (per esempio il tilt con una sola polarità) è
   non valutabile; uno scarto misurabile oltre soglia è un fallimento (Codex, 30 novembre).
4. **Prova del bordo:**
   - trasporto del margine massimo (η = 466,8 km²/s, D_u = 0,041 km/s), stesso passo temporale nei due domini, riquadro
     allargato di m_λ e m_φ in celle intere;
   - fascia = celle entro un margine direzionale dal bordo del riquadro;
   - flusso fuori = flusso unsigned presente all'esterno del riquadro a t₁ (Codex, 30 novembre).
5. **Convergenza:**
   - griglia a 0,03° con gli stessi bordi di quella a 0,06° e passo temporale pari a metà di quello scelto dallo schema
     a 0,03°;
   - C raffinato 2 × 2;
   - norma L² della differenza con il campo a 0,03° aggregato in modo conservativo a 0,06°;
   - tutti e tre i tipi di campo, solo trasporto di riferimento (Codex, 30 novembre).
6. **Deposito:**
   - lineare in sin λ e in longitudine sui centri delle celle (`sft_local.deposit`);
   - a t₀ un pixel fuori dal supporto dà `deposition_out_of_range`, senza ritagli;
   - a t₁ i pixel fuori dal riquadro si escludono e si contano.
7. **Riquadro di simulazione:** estensione dei centri dei pixel a t₀ ± 2 margini (§3), sul ramo di longitudine del primario.
8. **Campo bilanciato:** se una polarità è vuota il caso è `balance_unavailable`; nessuna riscalatura silenziosa.
9. **Maschera avvezionata** (diagnostica dell'emersione, solo campo raw): preimmagine di 4 × 4 sottopunti per cella,
   RK4 a 100 passi, rotazione e flusso meridiano di riferimento senza diffusione, cella coperta con almeno 8 su 16.
10. **Esecuzione:**
    - notti esclusive, fino a 3 processi a un thread, tetto di memoria 9 GiB, memoria disponibile ≥ 10 GiB all'avvio;
    - le coppie in corso alla scadenza si fermano e si rifanno;
    - si riprende solo con configurazione, ricevuta, campione e input identici.
11. **Codice:** `scripts/sft_observed_pilot.py` resta invariato (è nella ricevuta); il calcolo per coppia è
    `pair_main` del runner. Il commit del runner usato sullo sviluppo è lo stesso della verifica, salvo correzioni di
    errori di codice registrate secondo A.5.1.

12. **Quantili del §8:** differenze appaiate con pesi N/n, quantile pesato «inverted CDF» (il più piccolo valore la cui
    frequenza cumulata pesata raggiunge q).
13. **Associazioni del §8:** Spearman non pesato, con il numero di coppie valide; ρ indefinito con meno di tre coppie o
    con una variabile costante.
14. **Covariata del meridiano (§7):** distanza del centro della patch, |circ(CRVAL1 − CRLN_OBS)| dal keys.json a t₁.

## C. Che cosa manca prima della corsa sulla verifica (codice, da scrivere e rivedere)

Il runner oggi ammette solo lo sviluppo. Per la verifica servono:
1. un comando separato che ammetta solo le 48 HARP di verifica, con lo stesso calcolo per coppia e la ricevuta del
   registro delle scelte (SHA) controllata all'avvio;
2. il riepilogo del §8, oggi solo abbozzato in `sft_observed_pilot.summarise`. Mancano:
   - il confronto per strato (dt × molteplicità), oltre al totale;
   - i quattro trasporti della griglia 2 × 2, non solo quello di riferimento;
   - l'associazione di Spearman anche con il flusso P1 rimisurato, separata da quella con USFLUX;
   - polarità leading e segno di D confrontati a parte;
   - la distanza dal meridiano a t₁ come covariata;
3. la scala di ripetibilità osservata del §7, dalle coppie ravvicinate escluse dal campione, oppure la dichiarazione
   «errore non stimato». **Confronto di copertura (Codex, 30 novembre, solo metadati):**
   - le 82 coppie C sono disponibili, nessuna è fra le 72 HARP del pilota, SHA dei 164 keys.json verificati, intervalli
     T_OBS fra 1 e 2 ore;
   - la distanza mediana dal meridiano a t₀ è 48,0° nel bacino C contro 0,17° nel bacino SFT eleggibile; flusso e
     latitudine hanno mediane simili.

   C resta quindi un riferimento empirico a 1–2 ore, con copertura del disco molto diversa: nel rapporto si tiene
   separato dalla stima dell'errore a 1–4,5 giorni;
4. il riconteggio indipendente dei riepiloghi.

**Stato al 30 novembre, sera (dopo le decisioni di D):**
- **C.2 e C.4 fatti.** Riepilogo `scripts/sft_observed_summary.py` e riconteggio indipendente
  `scripts/sft_observed_summary_recount.py`: selftest sintetico 9/9. Copre:
  - denominatori e pesi per strato, confrontati con la forza bruta a pesi interi;
  - i quattro trasporti;
  - casi mancanti tecnici separati da quelli fisicamente indefiniti;
  - avvisi di bordo e di convergenza e avviso di copertura;
  - polarità leading e segno di D;
  - associazioni con USFLUX, con il flusso P1 e con la distanza dal meridiano;
  - «errore non stimato» senza tabella di ripetibilità;
  - rifiuto dello sviluppo prima della verifica.

  Prova di compatibilità con l'uscita reale del runner su coppie sintetiche: riconteggio senza differenze.
- Scelte d'implementazione del riepilogo, **confermate da Codex** e aggiunte al registro B (voci 12–14):
  - quantili delle differenze appaiate pesati con N/n, definizione «inverted CDF»;
  - Spearman non pesato come descrizione del campione, con il numero di coppie valide; ρ indefinito con meno di tre
    coppie o con una variabile costante;
  - «distanza del centro della patch» dal meridiano centrale a t₁ = |circ(CRVAL1 − CRLN_OBS)| dal riferimento WCS del
    keys.json (colonna `patch_centre_meridian_dist_t1`), distinta dalla posizione pesata per il flusso LON_FWT.
- Restano da fare C.1 (comando per la sola verifica) e C.3 (ripetibilità del §7).

## D. Decisioni di Codex (30 novembre)
1. A.3 e A.4 confermati.
2. A.5 come sopra (il 50 % è un avviso di copertura, non un'esclusione).
3. Il riepilogo del §8 (C.2) e il suo riconteggio si scrivono **adesso** e si provano sui sintetici **prima** della
   corsa sullo sviluppo: denominatori e pesi per strato, differenze appaiate per i quattro trasporti, casi mancanti.
   Dopo lo sviluppo si chiude il registro delle scelte e lo si congela prima di aprire le 48 coppie di verifica. Per
   la ripetibilità si segue il §7, compreso l'esito «errore non stimato».
