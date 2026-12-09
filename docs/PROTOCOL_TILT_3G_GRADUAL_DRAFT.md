# 3g — Il tilt evolve gradualmente nel tempo? (seguito del 3f, HMI, bozza)

Stato: **bozza**, 9 dicembre 2026, Claude. Nessun tilt osservato usato. Da rivedere, calibrare e congelare con il via di
Gianluca. Pilastro: quenching / tilt (il «quando»). **Non cieca:** noti il 3e, il 3f (nessun salto brusco al massimo di
flusso: δ = −0,03° [−2,05; +1,77]), il 3a, il 3a-a/3a-b.

## 1. Il limite di identificabilità (da dichiarare prima di tutto)

Dentro una regione il tempo e la longitudine crescono insieme in modo quasi lineare: LON ≈ LON₀ + ω (t − t₀), con ω ≈ 13°
al giorno (più la rotazione differenziale). Con gli effetti fissi per regione, quindi, **un cambiamento lineare del tilt nel
tempo non si distingue da un andamento lineare con la longitudine** (una asimmetria est–ovest della misura). Il 3g non stima
una «velocità» media di evoluzione del tilt: la dichiara non identificabile con questo disegno.

Sono invece identificabili, attraverso la variazione **fra regioni** della longitudine a cui avvengono, le forme del tempo
che non sono lineari:
- un **cambio di velocità al massimo di flusso** (cerniera nel tempo): a regione fissata è una cerniera a una longitudine
  diversa da regione a regione, quindi non assorbita da LON e LON² comuni (come il salto del 3f);
- una **curvatura nel tempo dall'emersione** (τ², con τ = tempo dalla prima epoca osservata E_h): LON² contiene un termine
  2·LON₀·ω·τ che cambia da regione a regione, quindi τ² resta separabile in parte.

## 2. Modelli (stesso campione, stimatore ed effetti fissi del 3f; minimi quadrati, distribuzioni calibrate)

- **M0** (come il 3f): y ~ x + LON + LON², con x = s (ℓ − ℓ̄_h).
- **Mh:** M0 + κ · (t − t_max)₊ (giorni dopo il massimo; κ in gradi al giorno: cambio di velocità dopo il massimo).
- **Mq:** M0 + q · τ² (τ in giorni dall'emersione; curvatura).
- Sensibilità descrittiva: Mh e Mq insieme; finestra ±40°.

## 3. Identificabilità prima della calibrazione (nessun tilt)

Fattore di inflazione della varianza di (t − t_max)₊ e di τ² dopo effetti di regione, LON, LON² e pendenza col flusso;
correlazione entro regione con LON e LON²; quota di regioni che contribuiscono (epoche su entrambi i lati del massimo per
Mh; almeno tre epoche per Mq). **Se il fattore supera 10, quel termine si dichiara non separabile e non si calibra.**

## 4. Calibrazione (macchina del 3f invariata)

- Nulli: N0, artefatti di disco del 3a (scenari ancorati), distorsioni flusso × longitudine del 3a-a; **in più** un nullo
  con un andamento lineare nel tempo puro (che il modello deve assorbire senza segnalare Mh o Mq), a 0,3 e 0,6 gradi al giorno.
- Alternative: κ = −0,5, −1, −2 gradi al giorno dopo il massimo; curvatura q tale che il tilt cambi di 3° e 6° fra il primo e
  il quinto giorno.
- Soglia sul caso peggiore fra i nulli (come T* del 3f); intervalli dagli errori simulati con segno, caso peggiore, verificati
  su repliche distinte; regola di separabilità: potenza ≥ 80 % all'alternativa intermedia.

## 5. Lettura (da fissare prima del fit)

«Cambio di velocità al massimo rilevato» o «curvatura rilevata» solo sopra la soglia calibrata, con stima e intervallo;
altrimenti «non rilevato» con la potenza. In ogni caso: una velocità media di evoluzione **non** è misurabile con questo
disegno (§1), e nessuna attribuzione fisica oltre ciò che le simulazioni coprono.

## 6. Da fare

Diagnostica di identificabilità (§3, minuti); codice (estensione del 3f, stessi controlli); calibrazione; revisione; via di
Gianluca; un solo fit.

## 7. Diagnostica di identificabilità (9 dicembre 2026, nessun tilt; `reviews/TILT_3G_IDENT_20261209/`)

Dopo effetti di regione, LON, LON² e pendenza col flusso (τ dalla prima epoca della regione nel campione, come
approssimazione di E_h, dichiarata):
- **tempo lineare:** fattore di inflazione 100,5 a ±50° (94,6 a ±40°), correlazione entro regione con LON 0,995: **non
  identificabile**, come previsto dal §1;
- **cambio di velocità al massimo (cerniera):** fattore 4,4 a ±50° (4,2 a ±40°), resta il 23 % della sua variabilità;
  635 regioni con epoche su entrambi i lati del massimo: **separabile**, si calibra;
- **curvatura τ²:** fattore 12,0 a ±50° (9,95 a ±40°), oltre la soglia di 10 nel campione principale: **dichiarata non
  separabile** per la regola del §3; non si calibra (a ±40° solo come nota descrittiva, al limite).

Conseguenza: il 3g si riduce al **cambio di velocità al massimo di flusso** (Mh). Prossimo passo: codice (estensione del 3f)
e calibrazione con i nulli del §4, compreso l'andamento lineare nel tempo puro.

## 8. Calibrazione (9 dicembre 2026, solo tilt sintetici; `results/TILT_3G_CALIBRATION/`) — esito: non separabile

27 scenari × 500 repliche (seme 37_100_000). I nulli nuovi chiesti dal §4 e da Codex non danno problemi: l'andamento lineare
nel tempo puro è assorbito (κ medio +0,003 e +0,017 gradi al giorno, falsi positivi 0 %) e così le pendenze in longitudine
diverse da regione a regione (κ medio −0,01; 0 %). **Le distorsioni flusso × longitudine del 3a-a invece imitano un cambio
di velocità al massimo:** con l'ampiezza ancorata a₁, FLw sposta κ di ±1,08 gradi al giorno e FLa di ±0,39, quanto
l'alternativa centrale (κ = −1). La soglia sul caso peggiore diventa T* = 98,0 (scenario FLw_p1) e la potenza a κ = −1 scende
al 3 % (100 % solo a −2). **Per la regola del §4 il cambio di velocità al massimo non è separabile, con questo disegno, da una
distorsione flusso × longitudine dell'ampiezza provata: il fit osservato non si fa.**

Solo come descrizione (non è la regola): togliendo i nulli del 3a-a la soglia sarebbe 9,06 (C4) e la potenza 66 % a −0,5 e
100 % a −1 gradi al giorno (verificato sulle repliche). Il 3g resterebbe utilizzabile solo con un argomento indipendente che limiti l'ampiezza della
distorsione flusso × longitudine (oggi a₁ è una scala di sensibilità, non una stima): da discutere, non da decidere qui.

**Chiusura (9 dicembre 2026, via di Gianluca):** il 3g si archivia come non separabile con questo disegno; nessun fit osservato,
nessuna revisione del disegno dopo la calibrazione. Voce in `docs/RISULTATI_E_CONSIDERAZIONI.md` §10.1.
