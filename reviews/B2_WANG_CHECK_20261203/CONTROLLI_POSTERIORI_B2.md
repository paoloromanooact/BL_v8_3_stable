# B2 — controlli a posteriori (dichiarazione, 3 dicembre 2026, sera; scritta prima di calcolarli)

Sono controlli **a posteriori**: li ho decisi dopo aver visto l'esito principale di B2. Non sostituiscono quell'esito.
Il confronto principale resta quello preregistrato in `DEFINIZIONI_B2.md`: CR 2308, mappe polfil locali, fascia 60–75°,
persistenza CR 2303. Nessun fit, nessuna soglia nuova. Le modifiche di Codex sono in `CODEX_CORREZIONI_20261203/RISPOSTA_CODEX.txt`.

Già visti prima di scrivere questo file:
- la media dei CR 2302–2304, calcolata a mano dalla tabella di B2;
- le intestazioni e la differenza massima (0,6 G) tra le due versioni della CR 2303 (`CORREZIONI_B2.md`, C3).

## Ingressi
- **Polfil locali:** `hmi.synoptic_mr_polfil_720s.<CR>.Mr_polfil.fits`, CR 2302–2310. Sono le stesse di B2.
- **Mappe non riempite (Mr):** `hmi.Synoptic_Mr.<CR>.fits`, CR 2302–2310. Scaricate il 3/12/2026 da
  `jsoc1.stanford.edu/data/hmi/synoptic/` in `/storage/shared/gianluca/HMI_synoptic_Mr_unfilled/`. I FITS restano fuori dal repository.
- **Polfil dell'archivio statico JSOC:** `hmi.Synoptic_Mr_polfil.<CR>.fits`, stessa origine, per i CR scaricati con successo.
- Lo SHA-256 e la DATE di ogni file sono registrati nei prodotti.

## Quantità
Per ogni CR, emisfero e fascia (60–75° principale, 60–70° descrittiva):

| Nome | Definizione |
|---|---|
| `B_polfil_local` | come in B2 |
| `f_obs` | frazione di pixel finiti nella mappa Mr |
| `B_Mr_obs` | media di Mr sui soli pixel finiti |
| `B_polfil_local_samemask` | media della polfil locale sulla stessa maschera di pixel finiti di Mr |
| `B_polfil_jsoc` | media della polfil statica JSOC, se disponibile |

Tutte le medie sono aritmetiche sulla griglia in seno della latitudine, come in B2.
- Si registrano anche N_EXTRAP, S_EXTRAP e DATE di ogni mappa.
- **Allineamento:** CRPIX, CRVAL, CDELT, CTYPE, forma e CAR_ROT devono coincidere tra Mr e polfil. Se non coincidono, lo script si ferma.
- **Copia locale contro JSOC:** differenza massima e media nella fascia, e uguaglianza delle maschere NaN.

## Persistenza (sensibilità)
Oltre a CR 2303 locale, che resta il riferimento principale, si riportano:
- (a) CR 2303 nella versione JSOC del 2025-11-08, plausibilmente quella disponibile a Wang;
- (b) la media dei CR 2302–2304. Questa include CR 2304, successiva all'inizializzazione di Wang: è solo una sensibilità.

Per ciascuna si riporta |oss(CR 2308) − persistenza| accanto a |oss − previsione|, per Nord e Sud.

## Lettura
- È descrittiva.
- Se `B_Mr_obs` e `B_polfil_local_samemask` differiscono da `B_polfil_local` di molto meno di 0,21 G, il riempimento non cambia il confronto.
- Altrimenti lo si riporta come limite, senza correggere l'esito principale.
