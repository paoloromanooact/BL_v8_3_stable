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
- **L1 con più partenze:** D2 come S3/S4 di A4 con 100 partenze (le 20 di BQ-D più 80 da `default_rng(36_497_500)`); si
  riporta se l'ottimo è confermato e il valore di β̂_ℓ all'ottimo; se tutte le partenze falliscono o danno valori non
  finiti, «ottimo non confermato».
- Lettura: descrittiva (A4 era descrittivo); «ottimo confermato» o «non confermato» come in BQ-D.

## R3b — confronto vicino al meridiano (stesse HARP nei due ruoli)

- **Sottoinsieme principale:** HARP valide in entrambi i ruoli, senza HARP con più numeri NOAA, con il record di controllo
  entro **|LON_FWT| ≤ 40°** (476 HARP appaiate). **Sensibilità fissate ora, prima dei fit:** 30° (262 HARP) e 50° (954).
  L'aggiustamento continuo per la distanza dal meridiano (termine |LON|·s sui record di controllo, senza sottoinsieme)
  resta un controllo descrittivo.
- **Quantità da riportare:** la **differenza fra i coefficienti del flusso** sui due record delle stesse HARP,
  Δβ_ℓ = β̂_ℓ(controllo) − β̂_ℓ(primario), con un'incertezza che tiene conto dell'appaiamento: un unico fit impilato con
  le colonne di D3 interagite con il ruolo, e gruppi del bootstrap definiti sui due record insieme (la stessa HARP e lo
  stesso blocco CR × emisfero del primario nello stesso gruppo), così la correlazione fra i due record della stessa HARP
  resta dentro il gruppo.
- **Lettura (revisione di Codex):** si riportano la differenza appaiata Δβ_ℓ e il suo intervallo. Con una potenza del 13 % a
  una differenza vera di 8 gradi per decade, un esito compatibile con zero **dice poco e non sostiene da solo la
  spiegazione per proiezione**; una differenza negativa oltre l'incertezza indicherebbe che la dipendenza dal flusso
  dipende dal record usato.
  Limitare la longitudine riduce il peso della proiezione, ma il confronto include sempre il cambiamento della regione
  fra i due istanti (dichiarato).

**Numerosità (metadati, 2 dicembre):** delle 1937 HARP comuni, il record di controllo è entro 30° dal meridiano per 262,
entro 40° per 476, entro 50° per 954 (in 2 HARP controllo e primario coincidono). Con 262 HARP l'errore di β̂_ℓ sarebbe
circa 2,7 volte quello di R1: R3b a 30° avrebbe poca potenza. **Scelta fatta il 2 dicembre:** 40° principale; 30° e 50° sensibilità; aggiustamento continuo descrittivo.

## Calibrazione

Per i test di R3b con lettura (differenza fra ruoli e β̂_ℓ sui controlli vicini al meridiano): generatori del §5 sul disegno
dei record di controllo del sottoinsieme, wild cluster bootstrap, soglia ≤ 16 rifiuti su 200 nei nulli; semi da registrare
nella zona libera (36_497_500 in poi) prima della corsa.

## Calibrazione eseguita (2 dicembre, prima di ogni ricevuta, nessun dato letto)

`reviews/BQ_D_R3_CALIBRATION_20261202`: disegno impilato a 40°, generatori del §5 con latenti di rotazione ed emisfero
condivisi e una famiglia per HARP, semi 36_497_600 + 200·g + rep, wild cluster bootstrap. Rifiuti della differenza su 200:
G_none 11, G_a 9, G_l 12, G_l_small 16 (al limite), G_floor 10: **calibrato**. **Potenza sotto G_diff (differenza vera
di 8 gradi per decade): 26/200 (13 %)**. R3b a 40° rileva solo differenze molto grandi; un esito «non distinguibile» sarà
poco informativo. R3a (record di controllo, 1937 HARP) resta la parte più informativa.

## Da fare

Codice e selftest, revisione di Codex, ricevuta con via dell'utente. Costo: minuti di giorno.
