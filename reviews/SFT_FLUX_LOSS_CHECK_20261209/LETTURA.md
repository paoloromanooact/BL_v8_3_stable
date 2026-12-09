# Flussi per polarità nella verifica SFT: controllo descrittivo a posteriori (Claude, 9 dicembre 2026)

Controllo fatto **dopo** aver visto il riepilogo SFT e BT, dichiarato come tale; nessun verdetto, nessuna regola cambiata.
Dati: `reviews/SFT_VERIFY_RUN_20261207/MAIN.csv` (48 coppie, gap mediano 3,1 giorni); numeri in `OUTPUT.txt`.

**Correzione di una frase precedente.** Nel riepilogo di oggi avevo scritto che la diffusione porta flusso «sotto la soglia
della patch». Le osservabili principali sono invece **integrali senza soglia** sull'area C (registro SFT §3; il taglio a
100 G è solo una variante, `obs100_*`). Quella spiegazione non vale per il risultato principale ed è ritirata.

**Cosa si vede (tipo raw; balanced uguale):**
- Il flusso osservato su C **cresce in tutte le 48 coppie** fra t₀ e t₁ (mediana +106 %, q10–q90 da +21 % a +471 %):
  persistenza e trasporto lo sottostimano sempre (emersione non modellata).
- Il trasporto di riferimento **toglie in mediana il 44 % del flusso positivo e il 42 % di quello negativo** su C
  (q10 −97 %, q90 −28 %); il flusso netto cambia di meno dell'1 % del flusso non firmato. La sola rotazione toglie il 5 %.
- La perdita **non cresce con il gap** (Spearman −0,04 fra 1,5 e 4,5 giorni) e cambia poco con η (rapporto mediano delle
  perdite η 350 / η 466,8 = 0,92). Correzione di Codex: il rapporto 350/466,8 = 0,75 non è un riferimento quantitativo per
  l'integrale di polarità a tempo finito; il dato motiva una prova, non misura il contributo numerico.

**Lettura prudente:** le due polarità perdono quantità simili e il netto resta quasi invariato, quindi il segno è quello di una
**cancellazione fra polarità opposte** dentro C, più che di un'uscita di flusso da C. La perdita è già quasi completa a 1,5
giorni e poco sensibile a η: compatibile con la cancellazione rapida della struttura mista a piccola scala (fisica o
numerica alla scala della griglia), non con una diffusione che cresce nel tempo. Il meccanismo non è verificato. Poiché il
flusso vero cresce, ogni perdita peggiora l'errore: per questo il trasporto non migliora quasi mai i flussi per polarità
rispetto alla persistenza. Non dice nulla sul flusso che arriva ai poli: lì conta il flusso netto a grande scala, che qui
si conserva entro l'1 %.

**Seguito concordato con Codex (9/12):** dopo B4, prova sintetica di convergenza come diagnostica separata
(`reviews/NOTE_CODEX/SFT_FLUSSI_RISPOSTA_CODEX.txt`): con η = 0 la sola rotazione contro una traslazione esatta; con η > 0 la
griglia di produzione contro griglie più fini a η e tempo fissati. Dirà quanto fidarsi della perdita simulata alla
risoluzione di produzione; attribuire una quota del 44 %/42 % richiederebbe poi la convergenza su mappe reali.

**Fase delle coppie (Codex, 9/12, `reviews/NOTE_CODEX/SFT_FASE_COPPIE_RISPOSTA_CODEX.txt`):** il secondo istante è sempre il
massimo di USFLUX entro ±60°, per la regola di selezione del controllo. La crescita del flusso osservato su C in tutte le
coppie è quindi in buona parte una conseguenza della selezione: tutte le finestre finiscono al massimo osservato (42/48
iniziano prima del 90 % del picco, 6/48 dopo, 0/48 interamente dopo il massimo). Tutti i risultati SFT e BT valgono per
finestre che terminano al massimo di flusso; la fase dopo il picco (quella di Gottschling et al. 2022) non è coperta e
richiederebbe un campione nuovo con un protocollo congelato prima.

**Esito della prova di griglia (9/12, `reviews/SFT_GRID_TEST_20261209/LETTURA.md`):** su un bipolo sintetico la perdita del
trasporto di riferimento è quasi invariata a 0,06°, 0,03° e 0,02° (79,7 % in 1,5 giorni): è dominata dalla diffusione
esplicita del modello, non dalla griglia. Senza diffusione la griglia di produzione toglie il 4,1 % (0,2 % a 0,02°). Un solo caso
sintetico: non attribuisce la quota osservata sulle 48 coppie.
