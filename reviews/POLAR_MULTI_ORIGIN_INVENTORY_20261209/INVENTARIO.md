# Verifica polare a più origini: inventario degli ingressi (Claude, 9 dicembre 2026)

Solo metadati, elenchi di file e copertura in pixel delle sinottiche: nessun campo polare previsto o confrontato, nessun
risultato. Serve a scrivere il protocollo (da venerdì 11, dopo B1) partendo da ciò che c'è. Piano di riferimento:
`docs/RISULTATI_E_CONSIDERAZIONI.md` §4, punto 2 (origini ogni 3 CR, orizzonti 7 e 13 CR, MAE in gauss per emisfero contro
persistenza e sola rotazione, incertezza a blocchi ≥ 13 CR, sviluppo sul ciclo 24, verifica sul ciclo 25).

## 1. Origini possibili (ogni 3 CR, bersaglio dentro lo stesso ciclo)

| Insieme | Orizzonte | Origini | Intervallo delle origini | Ultimo bersaglio |
|---|---|---|---|---|
| Sviluppo, ciclo 24 (CR 2097–2224) | 7 CR | 41 | 2097–2217 | 2224 |
| Sviluppo, ciclo 24 | 13 CR | 39 | 2097–2211 | 2224 |
| Verifica, ciclo 25 (CR 2225–2316) | 7 CR | 29 | 2225–2309 | 2316 |
| Verifica, ciclo 25 | 13 CR | 27 | 2225–2303 | 2316 |

Il limite del ciclo 24/25 a CR 2224/2225 (minimo di dicembre 2019) è provvisorio e va fissato nel protocollo: il progetto
non ha un confine globale fra CR (`results/P1/CYCLE_BOUNDARY_FITS.csv` assegna il ciclo alle singole regioni per
latitudine; precisazione di Codex). Le finestre di origini successive si
sovrappongono molto (3 CR di passo contro 7–13 di orizzonte): sulla verifica restano circa 91 CR, cioè circa 7 blocchi
non sovrapposti da 13 CR, la cui indipendenza va giustificata. **L'incertezza della verifica sarà larga**; va detto nel protocollo prima di vedere i numeri.

## 2. Ingressi disponibili e mancanti

| Ingresso | Disponibile in locale | Manca |
|---|---|---|
| Sorgenti: catalogo P1 (`results/P1/P1_SBL_CATALOG_BY_HARP.csv`) | 7.133 primari, CR 2096–2316 (2010-05-01 → 2026-09-27); solo il CR 2227 senza primari; ciclo 24: 3.540 (N 1.868, S 1.672; mediana 31 per CR); ciclo 25: 3.580 (N 1.737, S 1.843; mediana 45 per CR) | — |
| Mappe SHARP delle sorgenti (`data/sharp/fits`) | 14.195 file Br, uno per record del catalogo | — |
| Mappe iniziali e bersagli: **Mr non riempite** (`/storage/shared/gianluca/HMI_synoptic_Mr_unfilled/`) | 12 rotazioni: 2275, 2283, 2284, 2302–2310 | **minimo per il calendario proposto: 140 rotazioni distinte di origine e bersaglio, 7 già locali e 133 da scaricare** (circa 2,8 GB), più quelle per il riempimento iniziale; per la copertura continua 2096–2316 circa 212 (circa 4,4 GB). Spazio libero su /storage 2,7 TB (ricalcolo di Codex, verificato) |
| Mr_polfil (`/storage/shared/gianluca/MWO_project/sunpy/data/`) | 216 rotazioni HMI, 2097–2312, senza buchi | — (non usabili come mappe iniziali: il riempimento usa dati fino a circa un anno dopo, §6 di RISULTATI) |
| Metadati SHARP orari (`data/sharp/metadata`) | 197 mesi, 2010-05 → 2026-09 | — |

## 3. Copertura della fascia 60–75° nelle Mr non riempite

Nelle 12 Mr locali (settembre 2023 → aprile 2026, quindi tutte le stagioni di B₀) la fascia 60–75° è **osservata al 100 %**
in entrambi gli emisferi; i pixel mancanti stanno solo nelle righe sopra circa 80° (da 0 a 15 righe per emisfero, secondo la
stagione). Conseguenze, da confermare sulle rotazioni da scaricare:
- il bersaglio (media della fascia 60–75°, stessa definizione di B2) si misura sulle Mr non riempite **senza riempimento e
  senza dati futuri**;
- il riempimento serve solo per la calotta sopra circa 80° della mappa iniziale, con la regola di B1 (profilo zonale della
  sinottica più recente con quell'emisfero osservato, solo dati ≤ origine).

## 4. Domande da decidere nel protocollo (non decise qui)

1. **Sorgenti nella finestra di previsione.** (a) Iniettare le regioni osservate fra origine e bersaglio («previsione con
   sorgenti note»: verifica il trasporto, non la previsione dell'emersione); oppure (b) nessuna sorgente dopo l'origine
   (previsione vera, come la persistenza); oppure entrambe, dichiarando quale è la principale. Pesa sul confronto con Wang
   et al. 2026, che va letto per sapere come trattano le sorgenti future.
2. **Bersaglio:** Mr non riempita al CR di arrivo (proposta, per il §3) contro Mr_polfil.
3. **Trasporto:** solutore globale `SFT1D` con i parametri di riferimento e la griglia 2 × 2 fissata, come B1; nessun
   parametro regolato sul campo polare. BT riguarda il trasporto locale a pochi giorni e non entra qui.
4. **Rappresentazione delle sorgenti:** mappa primaria e bipolo dove la mappa manca, come B1.
5. **Errore e incertezza:** MAE in gauss per emisfero; differenze appaiate contro persistenza e sola rotazione; bootstrap a
   blocchi ≥ 13 CR; con circa 7 blocchi sulla verifica, intervalli larghi da dichiarare prima.
6. **Scaricamento:** almeno le 133 Mr non riempite mancanti per il calendario (più le mappe per il riempimento iniziale), o la
   serie continua (circa 212), da JSOC con manifest e SHA-256, prima del congelamento (come B1).

## 5. Prossimi passi proposti

Dopo B1: scaricamento delle Mr non riempite con manifest; controllo della copertura della fascia 60–75° su tutte; bozza del
protocollo con le decisioni del §4; revisione con Codex; congelamento con il via di Gianluca; poi sviluppo sul ciclo 24 e
verifica sul ciclo 25.
