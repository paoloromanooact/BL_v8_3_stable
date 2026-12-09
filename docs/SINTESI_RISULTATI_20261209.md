# Sintesi dei risultati BL-HMI al 9 dicembre 2026 (nota, non bozza di articolo)

Testo di sintesi preparato con Codex e rivisto da Claude il 9 dicembre (correzioni chieste dall'utente). Nessun calcolo
nuovo: ogni numero viene dai file citati in `docs/RISULTATI_E_CONSIDERAZIONI.md` e nel README. Figure:
`figures/RESULTS_20261209/`. Le citazioni di letteratura vanno ricontrollate sulle fonti prima di usarle fuori da questi
appunti (verificate da Codex solo Gottschling et al. 2022 e Yeates 2020).

## 1. Tilt e quenching — quanto si riduce il tilt quando cresce l'attività?

**Quenching con l'attività emisferica: non rilevato.** β = −2,44 [−5,88; +1,06], pari a un contrasto di −0,65° [−1,63°;
+0,34°] a 16° fra attività bassa e alta (75º − 25º percentile). Sensibilità bassa: per β = −2,5 la procedura gaussiana rileva
l'effetto in 3 simulazioni su 20, quindi «non rilevato» non vuol dire «assente».

**Fra cicli (la domanda di Dasi-Espuig et al. e Jiao et al.):** Joy ciclo 25 − ciclo 24 a pari fase, +1,78° [−1,27°; +4,61°]
nel fit principale e +0,32° [−1,66°; +2,62°] con le code pesanti (L2): entrambe compatibili con zero. Sensibilità bassa: cali di
0,66° e 1,32° rilevati nel 2,2 % e nell'8,6 % delle simulazioni, contro l'1,1 % sotto il nullo.

**Campo locale, a parità di flusso:** il test preregistrato cercava un calo e non lo rileva; la stima ha segno **opposto**,
+3,48° ± 1,39° a 16° fra 2 e 3,5 kG, ed è un'associazione descrittiva. Il test aveva potenza 62 % per un effetto della taglia
usata per rappresentare Jha et al. (21 % a metà effetto): un effetto così è un po' sfavorito, con misure del campo diverse
(SHARP CEA radiale contro magnetogrammi LOS) e grandezze diverse (tilt a 16° contro coefficiente di Joy).

**Due risultati vanno oltre «inconclusivo».**
- Entro ±40° la pendenza tilt–flusso **entro la stessa regione** supera quella **fra regioni** di +3,81° [+1,30°; +6,33°] a 16°
  per decade di flusso (unica stima calibrata di quel confronto). A ±50° il contrasto scende a +1,55° [−1,24°; +4,34°], e
  sulle stesse regioni lo spostamento appaiato aggiungendo le epoche fra 40° e 50° è −2,17° [−4,01°; −0,32°]. **La causa
  dell'attenuazione non è nota:** nessuna delle distorsioni flusso × longitudine provate nel 3a-a riproduce insieme il
  contrasto e il suo calo. Il risultato vale quindi per la finestra principale.
- Il 3f stima il salto del tilt al massimo di flusso della regione in −0,03° [−2,05°; +1,77°], con 94 % di potenza per un
  salto di −3°: esclude un salto brusco della taglia suggerita dal 3e (−5,32° [−11,91°; +1,27°], sensibile ai pesi e alla
  posizione sul disco). Il 3g lascia aperta l'evoluzione graduale: con questo disegno non è separabile dalla posizione sul
  disco.

**Che cosa aggiungiamo.** Ai confronti fra cicli di Dasi-Espuig e Jiao, un test sui tilt magnetici HMI fra i cicli 24 e 25 con
sensibilità misurata, e un test entro il ciclo con l'attività emisferica. Ai lavori di Schunker e Sreedevi sull'evoluzione e
sul flusso, la separazione entro/fra regione e un vincolo specifico sul salto al picco. Il test sul campo locale a flusso
comparabile non riproduce il calo di Jha (segno opposto, descrittivo); Qin et al. non trovano dipendenza dal campo massimo.
Resta da dimostrare se il flusso migliora la previsione del tilt fuori campione: lo dirà il confronto osservato D3–D1, dopo
il collaudo B4-30, la potenza e il congelamento.

## 2. Sorgente e trasporto — il risultato più forte

**La risposta sulla previsione locale dipende dalla grandezza osservata.** Sulle finestre di 1–4,5 giorni che terminano al
massimo osservato di USFLUX (regola di selezione: nessuna coppia dopo il massimo, 42/48 iniziano prima del 90 % del picco):
- **Verdetto BT preregistrato**, sulle 48 coppie di verifica: sui baricentri il trasporto di riferimento perde contro la
  persistenza, ΔS −66,8 [−109,1; −27,2], e contro la sola rotazione, −69,5 [−107,8; −36,3]; persistenza e rotazione non si
  distinguono. Il dipolo locale dà lo stesso ordinamento. È un verdetto predittivo con campione e orizzonte definiti.
- **Riepilogo SFT descrittivo** (non un verdetto): il trasporto migliora quasi sempre l'errore L² della mappa intera e quasi
  mai i flussi per polarità. **Cautela su L²:** lo smoothing può ridurre l'errore L² quando una struttura prevista è
  disallineata rispetto a quella osservata, quindi il miglioramento in L² può venire in parte dalla diffusione e non da
  capacità predittiva; il contrasto con baricentri e flussi lo rende plausibile.
- **Flussi per polarità:** le misure sono integrali senza soglia sull'area C. Il flusso osservato cresce in tutte le coppie
  (mediana +106 %, in buona parte per la selezione), mentre il trasporto toglie in mediana il 44 % del positivo e il 42 % del
  negativo, con il netto conservato entro l'1 %. **Prova di griglia** (un bipolo sintetico): la perdita del trasporto completo
  su C è quasi invariata sulle tre griglie provate (79,7 % e 76,2 % in 1,5 giorni; da 0,06° a 0,02° cambia di 0,03 punti),
  quindi è dominata dalla diffusione esplicita del modello e non dalla discretizzazione; sull'intero riquadro il trasporto
  toglie circa il 75,7 % a entrambe le polarità conservando il netto, e il ritaglio su C contribuisce alla differenza fra
  le due polarità. Senza diffusione la griglia di produzione toglie il 4,1 % (0,16 % a 0,02°, 0,03 % la rotazione esatta). Attribuire una quota del 44 %
  richiederebbe la convergenza su mappe reali.

**Che cosa aggiungiamo.** Gottschling et al. 2022 hanno verificato lo SFT locale sui primi giorni delle regioni e trovano
applicabilità dopo il 90 % del picco di flusso; il nostro campione copre invece la fase di crescita. Il contributo specifico è
il confronto preregistrato con due riferimenti semplici sulle stesse coppie, che mostra perché il giudizio cambia passando dalla
mappa ai baricentri, al dipolo e ai flussi. Mappa contro bipolo: Yeates 2020 misura un effetto aggregato sul dipolo di fine
ciclo e mostra già la dispersione per regione (53 su 1090 di segno opposto); noi aggiungiamo quantili per classe di flusso
e per tipo a tre anni: il bipolo riproduce il dipolo della mappa entro
−0,9/+4,4 % (q10/q90) a flusso basso, −6,6/+12,3 % a flusso medio e −27/+36 % a flusso alto, con le discrepanze maggiori
nelle regioni intense e complesse. Sono statistiche diverse.

**Restano:** la discussione esplicita dell'errore osservativo (la ripetibilità a 1–2 ore non lo stima da sola); un campione
nuovo con protocollo proprio per misurare la capacità predittiva dopo il picco; la convergenza su mappe reali se si vuole
attribuire la perdita di flusso. Il catalogo P1 e il confronto con BARD (distanza assiale mediana 3,4°, leading 97,1 %)
sostengono geometria e convenzioni; la calibrazione assoluta dell'ampiezza di flusso, dipolo e sorgente resta aperta.

## 3. Campo polare — il traguardo del progetto resta aperto

B2 è una verifica indipendente: al CR 2308 il Nord misurato è −0,65 G contro −0,72 ± 0,21 G previsti da Wang et al. 2026;
errore assoluto 0,07 G contro 0,68 G della persistenza. Al Sud la persistenza è più vicina all'osservato. È un punto per
emisfero. B1 aggiungerà la misura di attribuzione: quanto cambia il campo a 60–75° N al CR 2308 includendo o togliendo la
coorte W, e quanto varia fra trasporti e rappresentazioni fissati. **B1 non è cieco rispetto a B_obs** (noto da B2): il
numero nuovo è ΔB_W, non il confronto con l'osservato. Per la previsione polare su più origini restano le verifiche a 7 e 13
rotazioni.

## 4. In termini di articoli (valutazione, nessuna stesura)

Il contributo già difendibile è SFT/BT, purché si spieghi il punto L² e si dichiari la fase coperta (crescita fino al
massimo). Il filone tilt ha risultati propri e aspetta D3–D1 per chiudere la domanda predittiva. Il bilancio del campo
polare, la domanda generale approvata il 25 novembre con Paolo Romano e Alessandro Bonanno, richiede ancora B1, la
propagazione delle incertezze e una verifica polare su più origini.
