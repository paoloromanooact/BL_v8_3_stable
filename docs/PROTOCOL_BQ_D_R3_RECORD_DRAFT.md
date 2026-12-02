# BQ-D R3 — la dipendenza dal flusso sui record al massimo di flusso osservato (BOZZA, non congelata)

2 dicembre 2026, Claude, con l'impostazione di Codex (due verifiche separate). Si congela con una ricevuta locale prima di
leggere i tilt; i tilt dei record di controllo sono già stati letti in A4 (non cieca).

**Non cieca, dichiarato:** scritta dopo A4 (sui record di controllo D2 in L1: S3 −2,98 ± 4,43 e S4 −2,00 ± 4,14, ottimi non
confermati), R1 (+8,32 ± 3,28, p = 0,015; bootstrap 0,012) e R2 (+7,90 ± 3,44, p = 0,025).

## Domanda

In A4 il passaggio dal record primario (il più vicino al meridiano centrale, |LON_FWT| ≤ 30°) al record di controllo
(USFLUX massimo entro ±60°) ha dato stime negative con ottimi non confermati. Sono un problema numerico, un effetto della
distanza dal meridiano (proiezione), o una vera differenza fra i due record?

## R3a — verifica numerica (record di controllo, stesse HARP di S3/S4 di A4)

- **Stima senza ottimizzazione:** OLS con errori robusti come R1 (D3 e D2 sui record di controllo; ℓ dal flusso P1 e, in
  variante, da USFLUX), wild cluster bootstrap come R2. Non dipende da partenze né da ottimi.
- **L1 con più partenze:** D2 come S3/S4 di A4 con 100 partenze (le 20 di BQ-D più 80 da un seme registrato); si riporta
  se l'ottimo è confermato e il valore di β̂_ℓ all'ottimo.
- Lettura: descrittiva (A4 era descrittivo); «ottimo confermato» o «non confermato» come in BQ-D.

## R3b — confronto vicino al meridiano (stesse HARP nei due ruoli)

- **Sottoinsieme:** HARP valide in entrambi i ruoli, senza HARP con più numeri NOAA, con il record di controllo entro
  |LON_FWT| ≤ 30°, cioè nella stessa fascia di distanza dal meridiano del primario.
- **Confronto appaiato:** β̂_ℓ (D3, OLS con errori robusti, bootstrap come R2) sui record primari e sui record di controllo
  delle stesse HARP; differenza con errore da un unico fit impilato con interazioni per ruolo e gruppi CR × emisfero comuni.
- **Lettura:** se sui record di controllo vicini al meridiano la stima torna positiva e compatibile con il primario, la
  differenza di A4 si attribuisce alla distanza dal meridiano (descrittivo); se resta negativa, la dipendenza dal flusso
  dipende dal momento della misura.

**Numerosità (metadati, 2 dicembre):** delle 1937 HARP comuni, il record di controllo è entro 30° dal meridiano per 262,
entro 40° per 476, entro 50° per 954 (in 2 HARP controllo e primario coincidono). Con 262 HARP l'errore di β̂_ℓ sarebbe
circa 2,7 volte quello di R1: R3b a 30° avrebbe poca potenza. **Scelta aperta per la revisione:** soglia principale a 40°
(o 50°, dove gli effetti di proiezione cominciano a contare), con 30° come sensibilità; in alternativa, sui record di
controllo, la distanza dal meridiano come covariata della pendenza (β_ℓ e un termine |LON|·s), senza sottoinsieme.

## Calibrazione

Per i test di R3b con lettura (differenza fra ruoli e β̂_ℓ sui controlli vicini al meridiano): generatori del §5 sul disegno
dei record di controllo del sottoinsieme, wild cluster bootstrap, soglia ≤ 16 rifiuti su 200 nei nulli; semi da registrare
nella zona libera (36_497_500 in poi) prima della corsa.

## Da fare

Codice e selftest, revisione di Codex, ricevuta con via dell'utente. Costo: minuti di giorno.
