# Equazione (8) — regioni (R1) e celle rifatte (C2): più modelli, margini e τ

**Bozza del 13 dicembre 2026, non congelata.** Nessuna risposta (tilt, segno Hale, efficienza) è stata letta
per scriverla. Il [pilota P0](#pilota-p0-predittori-giornalieri) usa solo i predittori.
Il protocollo **non è cieco**: sono noti il primo test sulle celle ([C1](PROTOCOL_EQ8_HMI.md), esito indeciso),
il [confronto fisico](EQ8_HMI_PHYSICAL_LAG_RESULTS.md) (a = b = 0) e lo [studio di potenza](EQ8_HMI_POWER_RESULTS.md)
(sotto l'80% anche al 30% di soppressione). Sono note anche le statistiche descrittive per HARP già pubblicate
nel [confronto delle sorgenti](EQ8_HMI_SOURCES_RESULTS.md). [Nota di aprile](sharp_bl_diagnostics.pdf).

Decisioni dell'utente del 13 dicembre: T e dT/dt solo da HMI, senza numero di macchie; passaggio al livello delle singole
regioni; margini a più percentuali; più modelli; τ va identificato, non basta un contrasto; il test a celle si
rifà con un nuovo protocollo; MDI per ora escluso; la premessa SINDy della nota non entra nei testi di questo filone.

## Domanda

A parità di ampiezza HMI T e di composizione (latitudine, flusso, ciclo, emisfero), il contributo al dipolo per unità
di flusso di una regione è minore quando T cambia rapidamente (previsioni 2 e 3 della nota, test 1 e 3)? Se sì, con
quale scala temporale τ? Se no, quale soppressione minima resta esclusa?

## Parte comune

### Predittori HMI

- **T_syn (primario).** Il proxy sinottico mascherato già congelato per C1 e per il confronto fisico. La sensitività è
  il proxy integrale (|Br| ≥ 50 G, 0–40°, emisfero). Valori per CR × emisfero.
- **T_sharp (secondo proxy HMI, sensitività).** È la somma giornaliera di USFLUX delle HARP dell'emisfero, con
  |LON_FWT| ≤ 60° e |LAT_FWT| ≤ 40°, al record delle 12:00 TAI. Per ogni regione si esclude la regione stessa dalla
  somma. Non è indipendente dalla risposta: usa lo stesso catalogo, quindi non può sostituire T_syn come primario.
- **Istante di ciascuna regione.** `T_REC` del record primario P1. A livello di regione, T e il tasso si interpolano
  linearmente fra i centri delle CR adiacenti, che richiedono finestre complete. A livello di cella si usano i
  valori della CR.
- **Tasso su finestra w.** Derivata Savitzky–Golay quadratica su w = 3, 5, 7, 11, 15, 21 CR (82–573 giorni), solo
  con finestre complete; w = 7 è la scelta di C1. Le finestre sotto la rotazione sono escluse (P0).
- **Scala.** Come in C1, ogni predittore si centra sul primo quartile e si divide per la distanza interquartile del
  proprio disegno. Si usano solo i predittori.

### Risposte

- **Primaria, per regione:** e_i = sign(λ_i) · s_bl,i / Φ_i = d_i cos λ_i sin α_i H_i · sign(λ_i), in Mm. Le
  regioni anti-Hale restano con il loro segno. Il peso è Φ_i, così che la media pesata di cella coincide con
  l'efficienza (13) di C1.
- **Riscontri:** e_i senza pesi; sin γ_i · H_i, analogo per regione del proxy minimo (12); residuo di Joy Δα_i (21)
  come controllo del meccanismo, senza imporre una media positiva da quenching.
- **Celle (C2):** le efficienze (13), (14) e (12)/(14) di C1, ricostruite con lo stesso codice dalle regioni.

### Composizione

La latitudine segue la fase del ciclo (diagramma a farfalla) e cambia e_i tramite la legge di Joy, quindi un effetto del
tasso va separato dalla migrazione. Ogni modello include per ciclo × emisfero un livello E_{c,h} e una pendenza
di Joy J_c in (|λ_i| − 15°), più un termine in log Φ_i. A livello di cella entrano la |λ| media pesata per flusso e
il log del flusso medio. Prima del fit si riporta, solo sui predittori, la correlazione parziale del tasso² con |λ|
e con log Φ.

### Modelli (stessa legge di ampiezza nei modelli annidati)

La risposta attesa è g_i / D(t_i), dove g_i contiene la composizione e D ≥ 1 è il denominatore di quenching.

| Modello | D | Parametri di tempo |
|---|---|---|
| M0 piatto | 1 | — |
| M1 ampiezza, forma (1) | 1 + a T² | — |
| M2 dinamico pari, forma (2) | 1 + a T² + b Ṫ_w² | w (finestra) |
| M3 ritardo | 1 + a T(t − ℓ)² | ℓ = 0…6 CR |
| M4 asimmetrico | 1 + a T² + b₊ (Ṫ_w)₊² + b₋ (Ṫ_w)₋² | w |
| M5 memoria | 1 + a T̃_m², con T̃_m media causale esponenziale di T con costante m | m = 1, 2, 3, 5, 8, 12 CR |

Qui (Ṫ)₊ indica crescita di |T| e (Ṫ)₋ declino. I vincoli sono a, b, b₊, b₋ ≥ 0, sulle scale numeriche e con i bordi
del confronto fisico. Si profilano i parametri lineari di g. La stima usa minimi quadrati pesati, con errori HAC
Bartlett fino a 12 CR sulle somme per CR dei contributi allo score. Nord e Sud entrano nello stesso contributo
temporale, come in C1. A livello di regione si riporta come sensitività un modello misto con effetto casuale di cella.

### Scala temporale τ

τ si stima in due modi, e il loro accordo è una verifica della forma (2).

- **τ_a = √(b/a)** in M2, la definizione della nota. È calcolabile solo se a supera il bordo numerico. Con a al
  bordo, τ_a è «non definito», non grande.
- **τ_w,** la finestra del tasso che minimizza la SSE profilata di M2 sulla griglia di w. È la scala su cui il
  tasso «si misura» (nota, § 1), indipendente da a. Si stima anche **τ_m** di M5.
- **Intervallo.** Dal profilo di ΔSSE, con soglia calibrata per simulazione sul disegno (non χ² nominale, a causa
  dei bordi e della dipendenza). Un τ è **identificato** solo se l'intervallo è chiuso da entrambi i lati
  all'interno della griglia. Altrimenti si riportano i limiti che esistono e la dicitura «non identificato».
- La forma (2) è sostenuta solo se b > 0 è rilevato, τ_w è identificato e τ_a, se definito, cade nell'intervallo
  di τ_w.

### Effetto e margini

L'effetto δ è la riduzione relativa dell'efficienza attesa passando dal 1° al 3° quartile di |Ṫ_w|, a T mediano e
composizione mediana, con w = τ_w (w = 7 se τ_w non è identificato). Con intervallo calibrato [δ_inf, δ_sup] e
per ciascun margine m = 5%, 10%, 20%, 30%:

- **soppressione rilevata** se δ_inf > 0 e il guadagno fuori blocco di M2 su M1 e su M3 supera la soglia calibrata,
  anche omettendo a turno ogni blocco (criterio dello studio di potenza);
- **soppressione ≥ m esclusa** se δ_sup < m;
- **insensibile a m** negli altri casi.

Si riporta l'esito per ogni m. Un esito «esclusa» vale per i modelli provati, questo disegno e questi proxy, e non
per un effetto nullo in generale. Si riporta anche il segno opposto (δ < 0, aumento dell'efficienza).

### Confronto fra modelli e verifica

1. Si stimano M0–M5 sul campione intero e si riporta il BIC nominale, con il numero di CR come n efficace,
   sulla stessa risposta e sugli stessi pesi: è una graduatoria descrittiva.
2. La validazione usa blocchi di 12 CR con origine e fascia di esclusione di 3 CR come in C1. Entrambi gli emisferi
   sono tenuti fuori insieme. ℓ, w e m si scelgono sul solo training. Si riportano la SSE fuori blocco per modello,
   il guadagno di ciascun modello su M1 e il guadagno con ciascun blocco omesso.
3. Il blocco che domina la leva in C1 (CR 2280–2291) si riporta a parte. Un vantaggio che vive solo lì è «confinato
   a un episodio».

## R1 — livello di regione

- **Campione.** Campione P1/P2 S di C1 (record primario, `valid_bl = 1`, ≥ 20 pixel per polarità, Φ ≥ 10²¹ Mx,
  cicli 24–25, ciclo non AMBIGUOUS) senza il minimo di tre HARP per cella. Conteggio solo sui predittori:
  **2428 regioni** con T_syn e tasso a w = 7, in 373 celle e 197 CR; 87 di esse stanno in 61 celle con una o due
  regioni. Il conteggio va rifatto per ogni w.
- **Guadagno atteso.** Rispetto a C1, T e il tasso variano anche entro la cella perché ogni regione ha il proprio
  istante. Le regioni della stessa cella condividono però gran parte di T, quindi il numero efficace resta vicino
  a quello delle celle. Lo studio di potenza misura quanto si guadagna, senza presumerlo.

## C2 — celle rifatte

Stesse celle di C1 (≥ 3 HARP, 312 celle) e stessa risposta (13), con i modelli, la composizione, τ, i margini e la
verifica della parte comune. Le differenze da C1 sono il proxy mascherato primario, la composizione nel modello,
M3–M5, τ e i margini. Come sensitività si usano tutte le celle con almeno una regione (373). C2 è dichiarato
non cieco: rianalizza le celle di cui conosciamo l'esito.

## Studio di potenza (prima del congelamento del fit)

Le simulazioni non usano le risposte osservate. Per R1, a differenza del 12 dicembre, nemmeno i residui.

- **Covariate reali:** istanti, emisferi, latitudini, Φ_i, d_i e predittori HMI delle regioni del campione.
- **Generatore della risposta:** γ_i = Joy(λ_i; J_c) + ε_i, con dispersione σ_γ ∈ {15°, 20°, 25°} e code t₄ come
  variante. La frazione anti-Hale vale 4% o 8% ed è indipendente dalla fase. Si aggiunge un effetto di cella
  AR(1) fra CR (φ ∈ {0; 0,5}), con scala pari a 0,1 o 0,2 volte la media di e_i generata (non osservata). I valori di J_c, σ_γ e della
  frazione anti-Hale vengono dalla letteratura e vanno citati nel protocollo congelato. Non si stimano dal campione.
- **Verità:** M0, M1, M3 (ℓ = 3) e M2 con w_vero ∈ {5, 11, 21} CR, con δ ∈ {5%, 10%, 20%, 30%} e τ_a = √(b/a)
  fra 6 e 27 CR, l'intervallo emerso il 12 dicembre.
- **Misure:** potenza e falsi positivi del criterio di rilevazione; frequenza con cui ciascun margine viene escluso
  quando δ = 0; frequenza di τ_w identificato e copertura del suo intervallo; distribuzione di τ_a quando definito.
  Repliche: 199 di calibrazione per verità nulla, 200 di verifica per scenario, intervalli Wilson.
- **Uso:** il risultato decide quali margini sono dichiarabili e se R1 ha senso rispetto a C2. Non cambia le
  regole del fit dopo averne letto le risposte. Se nessuno scenario identifica τ_w nel 50% delle repliche,
  il protocollo congelato lo dice prima del fit e il fit riporta solo i limiti.

## Pilota P0 — predittori giornalieri

Eseguito il 13 dicembre, solo sui predittori (script in `scripts/eq8_hmi_daily_sharp_T.py`, da aggiungere al
congelamento). Somma giornaliera di USFLUX SHARP alle 12:00 TAI, |LON_FWT| ≤ 60°, |LAT_FWT| ≤ 40°: 5995 giorni,
5368 con almeno un record. Su 188 CR per emisfero, in confronto alla serie sinottica:

| Emisfero | r livelli | r livelli smussati (SG 7) | r tassi (SG 7) | Spearman tassi | autocorr. 13 d | autocorr. 27 d |
|---|---:|---:|---:|---:|---:|---:|
| N | 0,956 | 0,961 | 0,940 | 0,906 | −0,29 | +0,23 |
| S | 0,966 | 0,972 | 0,962 | 0,956 | −0,26 | +0,30 |

Le autocorrelazioni sono quelle delle anomalie giornaliere attorno a una media mobile di 81 giorni. Sotto la
rotazione domina la modulazione di visibilità e di longitudine attiva, quindi i tassi su finestre < 1 CR non sono
usabili. Alla cadenza della rotazione i due proxy HMI concordano. I giorni senza record non distinguono ancora
la lacuna di dati dall'assenza di HARP: va risolto prima del congelamento con l'inventario dei T_REC.

## Semi

Riserva proposta: R1 `37_200_000–37_249_999`, C2 `37_250_000–37_299_999`; lo schema interno si fissa con il codice.
Va registrata in `SEED_REGISTRY.md`, che non riporta ancora i semi di C1 (37_130_000–37_172_999) né il seme
20261212 dello studio di potenza.

## Ordine

1. Revisione della bozza (utente; Codex quando torna disponibile).
2. Codice del runner con selftest sintetico che recupera w_vero e δ noti.
3. Studio di potenza (notte, 18:00–09:00).
4. Testo finale del protocollo con i margini dichiarabili; congelamento con SHA-256 di protocollo, codice,
   catalogo e predittori.
5. Un solo fit osservativo per R1 e uno per C2, con riconteggio indipendente.
