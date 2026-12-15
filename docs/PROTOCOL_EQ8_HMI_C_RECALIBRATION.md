# Equazione (8), protocollo C — ricalibrazione post hoc sul campione HMI

Protocollo congelato il 14/12/2026 dopo il via di Gianluca. Bozza di Claude, revisione e codice di Codex.
Il protocollo segue il fit della variante A sotto la tappa B congelata
([tappa B](EQ8_R1_C2_STAGE_B.md), ricevuta `results/EQ8_HMI/R1/FREEZE_STAGE_B.json`, uscite
`results/EQ8_HMI/R1/OBSERVED/`). Quel fit è risultato «non calibrato» a entrambi i livelli. In R1 la deviazione standard
dei residui medi di cella è 13,9, contro 15,05–22,7 dei generatori. In C2 è 12,3 contro 15,25–22,0, e l'AR(1) è 0,30
contro un massimo di 0,25. Nessun verdetto è stato emesso. Impostazione concordata con Codex (tre punti, 14/12).

## 0. Stato e cecità

- **Post hoc e non cieco.** Le risposte osservate di R1 e C2 sono già state lette (fit della tappa B e riconteggio di
  Codex). Il protocollo C ricalibra soglie e potenza sul rumore dei dati, non cerca un modello migliore. L'esito si
  riporta sempre come «ricalibrazione post hoc sul campione HMI», accanto all'esito «non calibrato» della tappa B, che
  resta l'esito pre-registrato.
- **Che cosa non cambia.** Restano invariati:
  - la domanda (seconda formula, ε_BL = f(T, τṪ)), la variante A (T = √T_syn), w = 7 CR e la scala;
  - campioni, pesi, composizione, modelli M0–M5, M2b e Mχ, griglia di τ, blocchi, guardia e statistiche (rilevazione,
    forma (2), s₀, test 1, previsione 1, margini, profilo di τ);
  - le regole di lettura della tappa B: verdetti, τ con entrambe le condizioni, margini dichiarabili, specificità contro
    M4 di sola crescita.
  Tutto è calcolato dal runner congelato `scripts/eq8_hmi_r1.py` (tappa A), senza modificarlo.
- **Che cosa cambia.** Solo il generatore delle repliche: quello della tappa A era costruito da valori di letteratura,
  il nuovo è empirico, dai residui osservati.
- **Esiti ammessi.** Restano possibili, anche dopo la ricalibrazione:
  - «dinamica non rilevata»;
  - «nessun margine escludibile»;
  - «τ non identificabile»;
  - «non calibrato», se il generatore empirico non riproduce i dati (§ 4).

## 1. Generatore empirico (punto 2 di Codex: struttura del campione preservata)

**Fissi in ogni replica:**
- le 1938 regioni di R1 e le 255 celle di C2;
- predittori HMI osservati, pesi, composizione, rotazioni e lacune, assegnazione regione → cella.

Ogni replica genera una risposta per regione. C2 si ottiene aggregandola con la (13): stesso legame fra R1 e C2 del
fit osservato.

**Media sotto una verità K.**
- Il denominatore D_K è quello del runner (`truth_denominator`), valutato sui predittori osservati: a₁ dà il 10% a T
  mediano; δ, τ, ℓ e κ come nella tappa A.
- I coefficienti di composizione β_K si stimano sui dati osservati con D_K fissato (minimi quadrati pesati, come nel
  runner).
- Media: μ_K = (C β_K)/D_K.

**Residui di partenza.** r = y − (C β₁)/D₁, dal fit M1 sui dati osservati (R1, pesi Φ). Qui D₁ usa il
coefficiente d'ampiezza stimato nel fit M1. Il 10% fissato sopra serve invece alla media sotto gli scenari simulati.
Si scompongono in due parti:
- **componente di cella** u_c, la media pesata per Φ dei residui della cella (CR × emisfero);
- **componente entro cella** εᵢ = rᵢ − u_c(i).

**Perturbazione (primaria): bootstrap selvaggio dipendente** (Shao 2010).
- Componente di cella: u*_c = u_c · W_h(t).
  - W_h(t) è un processo gaussiano stazionario sulle CR, per emisfero, con media 0, varianza 1 e autocorrelazione data
    dal nucleo di Bartlett con banda L = 6 CR: Cov(W(t), W(t+k)) = max(0, 1 − |k|/L).
  - I due emisferi usano processi indipendenti. Il processo è una media mobile normalizzata di L gaussiane
    indipendenti, costruita sul calendario intero prima di escludere le lacune. La perturbazione mantiene la scala
    locale dei residui e introduce dipendenza fra rotazioni vicine. La riproduzione dell'AR(1) si verifica in § 4.
- Componente entro cella: ε*ᵢ = εᵢ · vᵢ, con moltiplicatori di Rademacher v condivisi da tutte le regioni della stessa
  famiglia (`family_id`), indipendenti fra famiglie.
- Replica: y*ᵢ = μ_K,i + u*_c(i) + ε*ᵢ.

**Sensibilità del generatore (varianti, come nella tappa A).**
- **Blocchi mobili** (Politis & Romano), al posto del selvaggio dipendente:
  - la serie (u_N(t), u_S(t)) si ricampiona a blocchi di 6 CR consecutive (N e S insieme);
  - si coprono le CR di destinazione con blocchi non sovrapposti, accorciando l'ultimo se necessario. Per ogni blocco
    si estrae con probabilità uniforme un'origine fra quelle con valori disponibili per tutte le celle di destinazione.
    Se manca il donatore alla CR sorgente, si usa il primo valore successivo dello stesso emisfero entro il blocco
    sorgente. Un'origine che lascia una cella senza donatore è inammissibile. Il calendario e le lacune di
    destinazione restano fissi;
  - la componente ricampionata si ricentra sulla media esatta delle origini ammissibili per ciascuna posizione nel
    blocco di destinazione ed emisfero. Nel selvaggio dipendente u_c resta senza centratura, perché
    E[W] = 0 dà già media nulla a residui fissati;
  - εᵢ come sopra.
- **Banda** L = 3 e L = 12 CR.
- **Errore del proxy** (punto 3 di Codex): oltre alla risposta ricampionata, il predittore T_syn osservato riceve
  l'errore AR(1) della tappa A in G (η basso, 0,5 G, φ = 0,25), prima della radice. È la sola variante che tocca T e Ṫ.
  L'incertezza del proxy resta una sensibilità separata, non entra nella calibrazione centrale.

## 2. Scenari (punto 1 di Codex: calibrare l'intero confronto)

| Slot | Verità | Fasi |
|---|---|---|
| 0–4 | M0; M1; M3 ℓ = 3; M5 κ = 3; M5 κ = 8 (nulle) | calibrazione 199 + verifica 200 |
| 5–8 | M2 a δ = 5, 10, 20, 30% | calibrazione 199 + verifica 200 |
| 9 | M2 di solo tasso, δ = 20% | verifica 200 |
| 10 | M4 di sola crescita, δ = 20% (specificità della forma (2)) | verifica 200 |
| 11–30 | per ciascuna delle 4 varianti: M1 + M2 ai 4 margini | verifica 200 |

I nulli sono i cinque della tappa A: il controllo dei falsi positivi vale per questi scenari simulati, e la conclusione
si circoscrive a questi valori di ℓ e κ (Codex, 14/12).

Soglie e decisioni come nel runner:
- soglie al massimo dei quantili 95% dei cinque nulli; soglie dei margini sotto δ = m; soglia di τ dalle verità
  dinamiche;
- margini dichiarabili con Wilson superiore ≤ 5% ed esclusione a δ = 0 ≥ 80%, al centro e in ogni variante;
- forma (2) dichiarabile solo se il limite superiore Wilson bilaterale al 95% della probabilità di dichiarare la forma (2)
  sotto M4 di sola crescita è ≤ 10%, come nella tappa B;
- τ identificabile con ≥ 80% in almeno uno scenario dinamico centrale.

Ogni replica calcola R1 e C2 sulla stessa risposta: 7991 repliche in tutto, circa 7,6 s ciascuna. Con 12 processi
servono circa 1,5 ore, dopo la fine della potenza della variante B.

## 3. Semi

Intervallo `37_400_000–37_449_999`, verificato libero nel repository il 14/12 e registrato in `docs/SEED_REGISTRY.md`
con il congelamento:
- seme = 37_400_000 + 1000·slot + r (calibrazione);
- seme = 37_400_000 + 1000·slot + 200 + r (verifica).

## 4. Controlli fissati prima della corsa

- **Riproduzione del rumore.** Nelle repliche di verifica centrali della nulla M1, la deviazione standard e l'AR(1) dei
  residui medi di cella (M1 e M2, R1 e C2) devono contenere i valori osservati fra il 2,5° e il 97,5° percentile.
  Il 2,5–97,5% è un intervallo diagnostico marginale per ciascuna statistica. Se almeno un controllo fallisce, il
  protocollo C è a sua volta «non calibrato» a quel livello e non emette verdetti. Quantili su 200 repliche con
  `numpy.quantile(method="lower")` per il 2,5° e `method="higher"` per il 97,5° (l'intervallo più largo fra quelli
  ammessi dalle repliche).
- **Adeguatezza del fit osservato.** Si usa la stessa regola della tappa B, con l'intervallo minimo–massimo delle
  repliche di verifica centrali del generatore empirico.
- **Riepiloghi.** Una riga per seme con R1 e C2 appaiati. I semi devono coincidere con il piano, compresi slot e fase.
   Il META lega la corsa alla ricevuta C. Il riepilogo rilegge le statistiche osservate già pubblicate nella tappa B
   con le nuove soglie e registra entrambi gli esiti.

## 5. Lettura

Si riportano entrambi gli esiti: tappa B «non calibrato» (pre-registrato) e protocollo C (post hoc). Le formulazioni
sono quelle della tappa B, con il prefisso «dopo ricalibrazione post hoc». R1 è primario, C2 è la replica.

Il disaccordo fra le varianti di generatore si riporta. Un esito vale solo per le ipotesi del generatore empirico: i
residui di M1 sono presi come rumore e il proxy come misurato. Se il fit M1 osservato contiene un effetto non modellato,
questo entra nel rumore. Per questo una mancata rilevazione non esclude effetti non rappresentati dai modelli provati.

## 6. Dopo C

ARISE: confronto regione per regione con eᵢ e test con risposta alternativa, solo se l'abbinamento della stessa regione
a uno stadio evolutivo comparabile è possibile (schede in corso). Valori ARISE chiusi finché quel confronto non è
definito. MDI rinviato.

## 7. Ordine

1. Revisione di Codex della bozza.
2. Codice: `scripts/eq8_hmi_protocolC.py`, che importa il runner congelato, con selftest sintetico.
3. Revisione del codice.
4. Via di Gianluca e congelamento con ricevuta.
5. Corsa, dopo la potenza della variante B. Da BL, `.venv/bin/python -B scripts/eq8_hmi_protocolC.py selftest`
   prova il codice su risposte sintetiche. Dopo il via e il salvataggio del protocollo finale come
   `docs/PROTOCOL_EQ8_HMI_C_RECALIBRATION.md`, `freeze-c --approval «testo dell'approvazione»` crea
   `results/EQ8_HMI/R1/FREEZE_PROTOCOL_C.json` con le impronte del protocollo, del codice, delle ricevute A/B
   e delle esportazioni osservate. `power --procs 12` calcola o riprende la campagna. `summary` richiede tutti i semi
   previsti e scrive `results/EQ8_HMI/R1/PROTOCOL_C/SUMMARY_C.json`. Entrambi verificano la ricevuta C prima di procedere.
6. Riepilogo, fit riletto con le nuove soglie e riconteggio di Codex.
