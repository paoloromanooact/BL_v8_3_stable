# Passo E-b, emendamento: scelte di implementazione e due correzioni prima della corsa

Stato: **congelato con la ricevuta `results/EQ8_E/POWER_E_B/FREEZE_E_B.json`** (corsa automatica della notte 15→16/12/2026, via di Gianluca: «fai E-b», «senza il mio intervento»); revisioni di Codex: controllo dei falsi positivi e seconda corsa ACCETTO, ricentratura e taratura su R1 ACCETTO, ripresa corretta dopo il secondo giro. Testo scritto da Claude il 15/12 Completa il § 3 di
[PROTOCOL_EQ8_E_ARISE_THREE_CYCLES.md](PROTOCOL_EQ8_E_ARISE_THREE_CYCLES.md) (congelato per E-a con E-a2; le sezioni di E-b
restano soggette a questo congelamento). Codice: `scripts/eq8_e_power.py`. Da congelare dopo la revisione di Codex, prima di
qualunque replica (via di Gianluca del 15/12: «fai E-b»).

## 1. Correzione del controllo dei falsi positivi (§ 3.5), prospettica

Il testo dice «limite superiore Wilson 95% della rilevazione ≤ 10%». Con 200 repliche passa solo con al più 11 rilevazioni
(5,5%): se il tasso vero fosse il 5% nominale, il controllo fallirebbe nel 30% dei casi. È lo stesso difetto che ha reso il
test 5 (passo C) «non calibrato». **Nuovo controllo:** per ogni nulla, il **limite inferiore** di Wilson al 95% della
rilevazione è ≤ 5% (nessuna evidenza di eccesso sul nominale). Con 200 repliche passa con al più 16 rilevazioni: probabilità
di superarlo 97,6% a tasso vero 5%, 20,7% a 10%, 0,2% a 15%. Scritto prima di qualunque replica di E-b.

## 2. Sensibilità descrittive in una seconda corsa

Le sensibilità **obbligatorie** (rumore × 2, φ = 0,4, quattro salti strumentali) corrono con il primario. Le
**descrittive** (rumore × 0,5, φ = 0, errore dei predittori, selezione per flusso, generatore di letteratura) non entrano
nella regola e corrono dopo, con lo stesso codice esteso e i semi di § 4 (k = 400 + r, appaiati), previa revisione di Codex.
Motivo: costo (circa 28 s per replica sui quattro disegni; primario e obbligatorie ≈ 7–8 ore su 14 processi).

## 3. Scelte di implementazione (non cambiano le regole)

- **Campione:** 2176 regioni ARISE con ciclo assegnato e tutti i predittori finiti (ciclo 23: 588; 24: 845; 25: 743); solo
  HMI 1580. C2: 351 celle a tre cicli, 258 solo HMI (entrambi ≥ 100, quindi eseguiti).
- **Ciclo:** gruppi di semestri con meno di 15 regioni anche dopo l'unione decisi per data (caso senza dati nella finestra).
- **Predittori:** T₀–T₆ dai T₇ di E-a2, R₇ = Ṫ di E-a2, M_κ dalla serie grezza T = √A di E-a2 (attraverso il cambio di
  strumento, come da § 3.1); lo script verifica che T₀ e R₇ ai centri CR coincidano bit per bit con E-a2.
- **μ₀:** numeratore di M1 pooled sulle righe osservate del nostro R1 (`results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv`,
  pesi del runner, T₀ di quel file); Φ_med = mediana di `phi_mx` di quelle righe. Valori: b₀ = 4,971 Mm, b_J = 0,517 Mm/°,
  b_Φ = 3,569 Mm (l'ampiezza di M1 pooled va a zero; serve solo il numeratore).
- **σ(Φ):** stesse righe, composizione del runner (C0–C7), cella = CR × emisfero; nucleo dei contrasti con SVD e verifica
  K·X ≈ 0 (Codex; la QR senza pivot poteva sbagliarlo); profilo su q = −1…0,5 a passi di 0,01: q = 0,13, s₀ = 20,52 Mm
  (rango 1630; controllo descrittivo, metà pendenza 0,10).
- **Φ̃:** riferimento «nostro Φ» = `phi_mx` del catalogo nel campione comune integrale.
- **Soglie:** dalle repliche di calibrazione di tutte e nove le verità (le M2 senza validazione incrociata, come nel runner);
  le obbligatorie usano le soglie del primario dello stesso disegno e livello.
- **Copertura «non verificata»** (zero repliche con τ identificato) conta come controllo non soddisfatto.
- **Margini dichiarabili:** regola della tappa A (falsa esclusione con Wilson sup ≤ 5% e frequenza **puntuale**
  dell'esclusione a δ = 0, verità M1, ≥ 80%), nel primario e in ognuna delle sei obbligatorie, per disegno e livello.
- **Verdetti riportati:** rilevazione, τ identificato, rilevazione con τ identificato, forma 2, previsione 1, eq. 19,
  copertura e margini, con Wilson.
- **Ripresa e riepilogo (Codex):** una replica è finita solo con tutte le sue righe (nove verità × ogni livello); il
  riepilogo verifica ricevuta, metadati e l'insieme esatto delle chiavi, senza duplicati, prima di soglie e verdetti.
- **Taratura:** se la bisezione parte ma manca un punto fuori fascia su un lato, il limite di quel lato è 0 o 400.

## 4. Atteso dichiarato (solo predittori, prima delle repliche)

La leva non cresce con il ciclo 23: dispersione di Ṫ entro quintili di T 3,22·10⁻³ (tre cicli) contro 3,26·10⁻³ (solo HMI);
correlazione T²–Ṫ² entro ciclo × emisfero 0,18 contro 0,20. Il guadagno atteso viene solo dalla numerosità (+38% di regioni).

## 5. Arresto del generatore e correzione (15–16/12 notte, prima di qualunque replica)

**Che cosa è successo.** La taratura come scritta (§ 3.2 (ii), bersagli 13,9 Mm e 0,16 sulle regioni ARISE dell'era HMI)
si è fermata sulla regola già prevista: con v = 0 il solo rumore regionale dava già 15,12 Mm, sopra la fascia. Sullo stesso
nostro R1, dove i bersagli sono stati misurati, il rumore regionale indipendente con s₀ = 20,5 Mm dà 14,37 Mm a v = 0: un
rumore regionale indipendente della misura stimata entro cella rende le medie di cella più disperse di quanto si osservi.
È lo stesso difetto corretto da C1 per il generatore di C (rumore entro cella contato due volte nelle medie di cella).

**Correzione (come C1).** (a) Il rumore regionale si **ricentra entro cella** con i pesi Φ di R1:
ε*ᵢ = σᵢεᵢ − Σ_{j∈c(i)} Φⱼσⱼεⱼ / Σ_{j∈c(i)} Φⱼ (celle CR × emisfero), così la media pesata di cella della replica è
esattamente μ̄_c/D + u_c, a entrambi i livelli; tutta la variabilità fra celle passa dalla componente AR(1) (v, φ).
(b) La taratura di (v, φ) si fa **sul nostro R1 HMI** (righe osservate, composizione e pesi del runner, verità M1 con a₁ al
10% al T mediano delle celle di R1, ricentratura con i pesi Φ di R1), dove i bersagli 13,9 Mm e 0,16 sono stati misurati;
i valori si applicano poi ad ARISE. Stessi semi di taratura (k = 0–199), stesse regole di ricerca. Nessuna risposta ARISE.
Verifica rapida (20 repliche, φ = 0,3): v = 0 → 0,96 Mm; v = 200 → 13,94 Mm; AR(1) ≈ 0,28 a φ = 0,3, ≈ 0 a φ = 0.

