# Pilota HMI del campo azimutale Bφ

**La derivata vettoriale è misurabile nelle finestre del ciclo 25, ma il pilota non supera il criterio di copertura dei due cicli.** Sono state usate 99 sinottiche Bp. Il test non ha letto le efficienze e non stima τ. [Protocollo](PROTOCOL_EQ8_HMI_VECTOR.md) · [Ricevuta finale](PROTOCOL_EQ8_HMI_VECTOR_A1_FREEZE.json)

## Disponibilità e controllo delle copie

Prima del pilota il repository aveva una sinottica vettoriale Bp globale, CR 2284, e un inventario JSOC di 220 record. Il controllo nelle cartelle dati del progetto e negli archivi collegati ha trovato altri 45 FITS con nome Bp, nei tre campioni di ritagli HMI/MDI. Il controllo a campione delle dimensioni mostra ritagli 364×154 e 517×213, rispetto ai 720×360 delle sinottiche vettoriali piccole. Le sinottiche radiali Mr già disponibili sono un'altra misura. Nel download dei 99 record anche CR 2284 è stata ripresa e coincide byte per byte con la copia già presente. La cartella del pilota la riusa tramite collegamento locale e conserva 98 nuovi FITS. La [correzione A1](PROTOCOL_EQ8_HMI_VECTOR_A1.md) riguarda il formato dei percorsi negli archivi JSOC.

## Esito delle soglie predefinite

Fuori dal blocco CR 2280–2291, le otto finestre forniscono 40 centri bersaglio. La copertura finita nella fascia magnetica è completa in tutti i 198 campi rotazione–emisfero controllati. Solo **20 centri in quattro finestre** mantengono il segno orientato atteso in tutte le sette mappe che entrano nella derivata. Appartengono tutti al ciclo 25. Il criterio richiedeva 24 centri e almeno sei finestre.

| Ciclo | Centri validi / bersaglio | Finestre | Riscontro |
|---|---:|---|---|
| 24 | 0 / 20 | CR 2108–2118, 2119–2129, 2137–2147, 2154–2164 | Il campo Bp medio integrale perde il segno atteso in almeno un punto di ciascuna finestra mobile di 7 CR. |
| 25 | 20 / 20 | CR 2243–2253, 2258–2268, 2269–2279, 2301–2311 | Nei dieci centri a variazione più marcata, tutte e due le soglie (25 e 50 G) e almeno cinque omissioni di settore su sei riproducono il segno della derivata integrale. |

Nel ciclo 25, includendo tutte le 20 celle disponibili per emisfero fuori dall'episodio dedicato, la correlazione di rango con la derivata del proxy radiale è 0,50 a Nord e 0,37 a Sud. Con il proxy radiale mascherato è 0,45 a Nord e 0,47 a Sud. Le stime sono descrittive in finestre che condividono mappe fra centri adiacenti.

Nel controllo del Sud a CR 2283–2287 il tasso azimutale è positivo alle tre soglie in tutti e cinque i centri. A CR 2284 e 2285 vale rispettivamente +0,0331 e +0,0367 G/giorno nel campo integrale. Il forte episodio appare anche nel nuovo osservabile, su una scala diversa da quella del proxy radiale. Questo controllo non dimostra l'effetto sul rendimento Babcock–Leighton.

Come controllo descrittivo dopo il risultato, nella sola variante che tiene i pixel |Bp|≥50 G, **9 dei 20 centri del ciclo 24** mantengono il segno atteso in tutti i sette punti, contro zero con il campo integrale e zero con la soglia 25 G. Il risultato dipende dalla definizione del campo debole e non cambia l'esito del criterio congelato. Conviene verificare l'orientazione e il fondo magnetico nel ciclo 24, usando controlli indipendenti di segno e campioni vettoriali, prima di estendere il confronto delle forme fisiche all'efficienza.

La [diagnosi successiva del ciclo 24](EQ8_HMI_VECTOR_ORIENTATION_RESULTS.md) confronta il fondo debole e il campo attivo e verifica il segno con misure SHARP a piena risoluzione.

## Riproduzione

Un calcolo indipendente ha riprodotto le 90 derivate magnetiche dai campi medi per ciascuna delle nove varianti di misura. I FITS restano locali in `results/EQ8_HMI/VECTOR/PILOT/MAPS`, con i metadati JSOC. Per ripetere il pilota in una copia con accesso ai dati:

```bash
.venv/bin/python -B scripts/eq8_hmi_vector.py download --data results/EQ8_HMI/VECTOR/PILOT/MAPS
.venv/bin/python -B scripts/eq8_hmi_vector.py run --data results/EQ8_HMI/VECTOR/PILOT/MAPS --out results/EQ8_HMI/VECTOR/PILOT/VECTOR_PILOT.json
```

L'opzione `run` scrive in percorsi nuovi e non sovrascrive i risultati. La tabella Bp registra la SHA-256 di ciascuna mappa. I file riepilogativi salvati hanno le seguenti impronte.

| File | SHA-256 |
|---|---|
| `VECTOR_BP_BY_CR.csv` | `a1ff8f49cc1098017fd02b828752db3a0db08a42645f6554d139fde8d1c2d8b5` |
| `VECTOR_RATES_BY_CR.csv` | `7b1c39a9c75441be7b2a1731970a30a159b7c9d2afe7a8aeaaa16781fba79d13` |
| `VECTOR_PILOT.json` | `f727c95e74b7fe107420c5a5849f9c0ccfce1927a6e146c9d310bc4cc6ef5554` |
| `BP_JSOC_KEYS.json` | `b9f8c32d8902a33769a1819fa285d22598d31ffb8b283617ff00930ef0d1a8dc` |
