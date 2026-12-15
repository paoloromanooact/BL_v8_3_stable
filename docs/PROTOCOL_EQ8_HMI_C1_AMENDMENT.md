# Equazione (8), emendamento C1 al protocollo C — generatore empirico corretto

Emendamento congelato il 15/12/2026 dopo tre giri di revisione con Codex (MODIFICO, MODIFICO, ACCETTO; `reviews/REVISIONE_MUTUA_EQ8_20261215/`) e il via di Gianluca. Testo di Claude. Richiesta di Gianluca (15/12): «rifai C1 con
il generatore corretto». Il protocollo C ([testo](PROTOCOL_EQ8_HMI_C_RECALIBRATION.md), ricevuta
`results/EQ8_HMI/R1/FREEZE_PROTOCOL_C.json`, esito `results/EQ8_HMI/R1/PROTOCOL_C/SUMMARY_C.json`) resta congelato e
non si modifica. C1 vale per tutto ciò che qui non è detto diversamente.

## 0. Stato e cecità

- **Post hoc e non cieco**, come C. In più, l'esito di C è già noto: R1 e C2 «calibrato», «dinamica non rilevata»,
  τ non identificabile, margini «insensibili a m». Il difetto del § 1 è stato però registrato alle 20:25 del 14/12
  (`reviews/REVISIONE_MUTUA_EQ8_20261214/REVISIONE_CLAUDE_PROTOCOLLO_C_20261214.md`), cioè prima che `SUMMARY_C.json`
  fosse scritto (20:54). La correzione nasce da quel rilievo, non dall'esito.
- **Esiti riportati.** Tre esiti affiancati: tappa B «non calibrato» (pre-registrato), C (post hoc, generatore
  conservativo) e C1 (post hoc, generatore corretto). Prefisso di lettura: «dopo ricalibrazione post hoc (emendamento
  C1)». C1 non sostituisce C: se gli esiti differiscono, si riportano entrambi.
- **Esiti ammessi**, come in C: «dinamica non rilevata», «nessun margine escludibile», «τ non identificabile»,
  «non calibrato».

## 1. Difetto corretto (rilievo 1 della revisione)

In C la replica è y\* = μ + u_c·W + ε·v, con εᵢ = rᵢ − u_c(i) e segni v per famiglia. Le εᵢ hanno media pesata nulla in
ogni cella, ma i segni indipendenti per famiglia rompono quel vincolo: la media di cella della replica riceve un termine
in più, Σ_f(Σ_{i∈f}φᵢεᵢvᵢ)/Σφ. Il rumore entro cella entra così due volte, una dentro u_c e una come media dei segni.

**Verifica sui dati (15/12, senza simulare procedure).** κ = mean(S_c)/mean(u_c²), con
S_c = Σ_f(Σ_{i∈f,c}φᵢεᵢ)²/(Σ_c φ)², vale **0,32** sulle 303 celle di R1 (in media 6,4 famiglie per cella, il 91% delle
celle con più di una famiglia). La varianza delle medie di cella delle repliche era quindi gonfiata di circa un terzo.

**Correzione.** La componente entro cella si ricentra in ogni cella dopo i segni:

ε\*ᵢ = εᵢvᵢ − Σ_{j∈c(i)}φⱼεⱼvⱼ / Σ_{j∈c(i)}φⱼ,

con i pesi φ/mean(φ) di R1 e le celle CR × emisfero del generatore. Così la media di cella pesata della replica è
esattamente μ̄_c + u\*_c, a entrambi i livelli: la (13) di C2 usa gli stessi pesi φ su celle che contengono tutte le
regioni della cella. In una cella con una sola famiglia la correzione è nulla.

## 2. Banda primaria (rilievo 2 della revisione)

Il bootstrap selvaggio dipendente moltiplica residui fissi per W con ρ_W(1) = 1 − 1/L: a residui fissati,
l'autocovarianza di ritardo 1 attesa si riduce di quel fattore (0,83 con L = 6); l'AR(1) campionario dopo il rifit ne
risente in modo analogo ma non identico. Per ridurre l'attenuazione senza rendere W quasi costante:

- **primaria:** selvaggio dipendente con **L = 12 CR** (fattore 0,92);
- **varianti** (sostituiscono le quattro di C, stessi slot 11–30): blocchi mobili di **12** CR (stesse regole di C,
  blocco 12 invece di 6), **L = 6** (la primaria di C), **L = 24**, errore del proxy basso (come in C, con L = 12).

La scelta di L = 12 era già indicata nella revisione del 14/12, prima dell'esito di C.

**Prova del solo generatore (15/12, dichiarata).** Sotto la nulla M1, 200 repliche per configurazione, solo fit M1 e
statistiche di riproduzione (nessuna statistica di rilevazione, margine o τ), semi 90 000 000 + r fuori registro perché
di sola prova:

| Configurazione | R1 sd_cell (media; 2,5–97,5%) | R1 ar1 | C2 sd_cell | C2 ar1 |
|---|---|---|---|---|
| osservato | 13,88 | 0,163 | 12,28 | 0,300 |
| C (L = 6, senza ricentratura) | 15,5 (12,9–19,0) | 0,102 | 14,4 (11,9–17,7) | 0,141 |
| L = 6 con ricentratura | 13,3 (10,5–17,3) | 0,129 | 11,8 (9,2–15,2) | 0,208 |
| **L = 12 con ricentratura (C1)** | 13,2 (9,8–17,2) | 0,139 | 11,8 (8,6–15,5) | 0,227 |
| L = 24 con ricentratura | 13,4 (9,2–18,4) | 0,143 | 11,8 (8,4–15,7) | 0,233 |

La ricentratura riporta la sd sulla scala osservata (un 4% sotto per i gradi di libertà del fit M1). L'AR(1) resta
attenuato anche con L = 12, specie in C2 (media 0,227 contro 0,300 osservato): la serie dei residui osservati ha più
persistenza di quanta il selvaggio ne trasmetta. La prova riguarda solo M1. Il controllo del § 4 di C resta quello
fissato e lo decide la corsa. La scelta di banda e varianti si congela ora; i disaccordi fra varianti si riportano.

## 3. Altre modifiche (rilievi 5 e 6)

- **Ripresa.** Se l'ultima riga di `REPLICATES.jsonl` non termina con un a capo (corsa uccisa durante la scrittura),
  viene scartata prima di riprendere; lo si stampa nel log. Nessun'altra riga si tocca.
- **Riepilogo.** `SUMMARY_C1.json` contiene, per livello, il verdetto della tappa B, quello di C (riletto da
  `SUMMARY_C.json`, nella ricevuta) e quello di C1, con il prefisso di lettura.

## 4. Invariati

Domanda, variante A, w = 7, campioni, pesi, modelli, statistiche, scenari e slot (31), fasi e numero di repliche (7991),
regole di soglia, di dichiarazione e di specificità, controlli del § 4 di C (riproduzione 2,5–97,5% su 200 repliche,
`method="lower"`/`"higher"`; adeguatezza min–max sulle repliche di verifica centrali), runner congelato
`scripts/eq8_hmi_r1.py` non modificato.

**Molteplicità (rilievo 3, dichiarato).** La riproduzione combina 8 controlli marginali, 4 per livello (sd e AR(1)
per M1 e M2). In R1 M1 e M2 osservati coincidono (a = 0), ma gli intervalli simulati restano distinti. L'adeguatezza min–max è quasi circolare con un generatore costruito sugli stessi residui.

## 5. Semi

Intervallo `37_450_000–37_499_999`, verificato libero il 15/12 e da registrare in `docs/SEED_REGISTRY.md` al
congelamento: seme = 37_450_000 + 1000·slot + r, con r = 0–198 in calibrazione e r = 200–399 in verifica (massimo 37_480_399); un seme
per risposta appaiata R1/C2.

## 6. Ordine

1. Revisione di Codex di questo testo e di `scripts/eq8_hmi_protocolC1.py` (copia di `eq8_hmi_protocolC.py` con le
   sole modifiche sopra; `diff` fra i due).
2. Selftest: `.venv/bin/python -B scripts/eq8_hmi_protocolC1.py selftest` (verifica anche media pesata nulla della
   componente entro cella in ogni cella R1 e C2 e lo scarto della riga troncata).
3. Via di Gianluca, `freeze-c1 --approval «…»` (verifica prima che la ricevuta C combaci con i file, che il META di C
   leghi la corsa a quella ricevuta e che `SUMMARY_C.json` abbia R1 e C2 con 7991 repliche ciascuno) → `results/EQ8_HMI/R1/FREEZE_PROTOCOL_C1.json` (impronte di questo
   testo, del codice C1, del protocollo, codice, ricevuta e riepilogo di C, delle ricevute A/B e delle esportazioni).
4. Corsa: `power --procs 12` → `results/EQ8_HMI/R1/PROTOCOL_C1/`, poi `summary` → `SUMMARY_C1.json` (circa 2,5 ore,
   come C).
5. Riconteggio di Codex e nota con i tre esiti affiancati.
