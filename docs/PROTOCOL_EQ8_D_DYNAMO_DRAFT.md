# Equazione (8), passo D — fit globale di dinamo con le due forme dell'eq. (8) e τ globale

**BOZZA rev. 7 (rev. 6: Claude, sessione autonoma del 21/12/2026; rev. 7: Claude, sessione interattiva)**, scritta a partire dalla proposta di Codex
(`reviews/AUTONOMA_20261221/D_PREPARAZIONE/PROPOSTA_D_PER_CLAUDE.md`, audit `AUDIT_D.json`, prototipo `d_synthetic.py`), da
rivedere con Codex fino ad ACCETTO. Programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` §§ 22–23 (D dopo C lungo, S2 e
Kodaikanal). Nessun fit osservativo prima del congelamento, della verifica di adeguatezza e dello studio di potenza. Rev. 2: recepiti i nove punti del MODIFICO di Codex (`reviews/AUTONOMA_20261221/RISPOSTA_CODEX_D_R1.txt`): equivalenza Rayleigh–Van der Pol solo deterministica; livello del filtro verificato anche in due nulli perturbati; regole numeriche di D0 fissate; criterio congiunto d'adeguatezza con ampiezze e accoppiamento a–b; potenza dell'intera sequenza; dominio e cicli senza ciclo limite; adeguatezza di M2 prima di «rilevata»; D3 calibrato lungo la griglia e dopo la selezione; scale WSO come S27; audit SIGNED confermato da Codex. Rev. 3: i sette punti del secondo giro (`RISPOSTA_CODEX_D_R2.txt`): livello alterabile dal filtro (§§ 4, 9); simulatore, esclusioni e fit instabili (D0); lisciatura, cicli e accoppiamento con campionamento irregolare (D1); alternative irrealizzabili e potenza con D2b (D1b); copertura dopo tutti i criteri di D2 con numerosità minima e τ̂ fra due nodi (D3). Limiti di q e r allineati ai limiti a priori di S25 (B₀ ∈ [3; 30]). Rev. 4: i cinque punti del terzo giro (`RISPOSTA_CODEX_D_R3.txt`): criterio congiunto d'adeguatezza continuo (max|z|) con 200 repliche e verifica del tasso di rifiuto sui nulli indipendenti; esito con tutte le alternative irrealizzabili; stabilità di Λ anche nelle repliche selezionate; profilo q = 0 calibrato e limite di r = 2 in D3; copertura dal fit vincolato al nodo e τ̂ fuori griglia. Rev. 5 (`RISPOSTA_CODEX_D_R4.txt`): statistiche non definite e varianza nulla nel criterio congiunto; convergenza di una partenza solo con il successo dichiarato dall'ottimizzatore. Rev. 6 (`RISPOSTA_CODEX_D_R5.txt` e prova a secco): criterio congiunto «non calibrato» con soglia non finita o meno di 20 repliche; uguaglianza esatta per le statistiche costanti e stessa esclusione nel leave-one-out; limite del 5% sulle divergenze in ogni famiglia; potenza solo da famiglie calibrate; controlli D0 completi prima della ricevuta; un riavvio di ogni partenza dal proprio punto d'arrivo; codice di D3 scritto e congelato (terza ricevuta) solo se D2 rileva.

**Rev. 7 (Claude, sessione interattiva, 21/12 pomeriggio) — chiusura primaria letterale delle eq. (1)–(2).** Decisione di
Gianluca (programma §§ 27–27.1): «quello che volevi fare lo puoi fare va bene, però dobbiamo attenerci anche a quello presente
nella nota». Il modello primario di D diventa **D-L** (§ 1bis): α_eff delle eq. (1)–(2) moltiplica la **sorgente BL** di un
modello ridotto di Babcock–Leighton con ritardi di trasporto. Il modello M-AQ dei §§ 1–2 diventa la **chiusura secondaria**,
dichiarata come diversa da quella della nota. Tutto il resto (legge delle osservazioni § 4, regole numeriche, tappe D0–D3,
esiti, semi) vale per D-L con le sostituzioni del § 1bis; dove contrasta, vale il § 1bis.

## 1bis. Modello primario D-L: le eq. (1)–(2) sulla sorgente BL

In anni; a = flusso polare (10²² Mx, scala HMI), b = toroidale (√SSN firmato, eq. 5 della nota: B_φ ↔ T = ±√SSN):

```
da/dt = α_eff · b_d − a/τ_a + σ ξ(t)          (sorgente BL ritardata, decadimento poloidale, fluttuazioni della sorgente)
db/dt = −ω · a_d − b/τ_b                       (effetto Ω ritardato, decadimento toroidale)
M1 (eq. 1):  α_eff = α₀ / (1 + q b_d²)
M2 (eq. 2):  α_eff = α₀ / (1 + q (b_d² + τ² ḃ_d²)) = α₀ / (1 + q b_d² + r ḃ_d²),   r = q τ²
```

- **Ritardi** (tempo di trasporto della sorgente BL verso i poli, T_BL, e del flusso poloidale verso la tachoclina, T_Ω),
  come nei modelli ridotti BL con ritardo (Wilmot-Smith et al. 2006; Hazra, Passos & Nandy 2014). Per usare il filtro di
  Kalman esistente, ogni ritardo è una **catena lineare di n stadi** (ritardo distribuito Erlang di media T e forma n, «linear
  chain trick»): x₁' = (n/T)(x_in − x₁), …, x_n' = (n/T)(x_{n−1} − x_n); b_d = x_n della catena di b, a_d = x_n della catena
  di a. **n = 4** fisso (sensibilità n = 8, ritardo più concentrato).
- **ḃ_d** è la derivata del toroidale ritardato, ḃ_d = (n/T_BL)(x_{n−1} − x_n), già nello stato: nessuna derivata numerica dei
  dati (il ruolo di τṪ nell'eq. 2, con Ṫ valutato all'istante in cui la sorgente agisce).
- **Segni:** α₀ > 0, ω > 0 nella convenzione in cui a e b alternano con il ciclo; il segno della sorgente segue l'eq. (3)
  (contributo dipolare di Joy). Parametri: α₀, ω, τ_a, τ_b, T_BL, T_Ω > 0; q, r ≥ 0; σ ≥ 0. M2 con r = 0 coincide con M1.
- **Scala:** a e b sono nelle unità dei dati; q ha unità 1/(√SSN)², r anni²/(√SSN)², τ = √(r/q) in anni solo dove q è
  separato da zero (O3). La combinazione α₀ω fissa la scala del ciclo; il prodotto è identificabile più dei singoli (dichiarato).
- **Dominio iniziale (da fissare in D0 sui sintetici, prima del congelamento):** T_BL, T_Ω ∈ [0,5; 8] anni; τ_a, τ_b ∈ [1; 30]
  anni; α₀, ω ∈ intervalli che producono periodi 8–15 anni nel modello linearizzato; q ∈ [0; 0,12] come M-AQ; r ∈ [0; 2];
  σ ∈ [0; σ_max]. Configurazioni senza oscillazione o divergenti si escludono come nel § 4.
- **Degenerazione armonica (§ 2):** vale anche qui per ḃ_d; si mantiene il pareggiamento d'ampiezza delle alternative.
- **Stato del filtro:** (a, b, catena di b, catena di a, u_b, u_a, c_j): 2 + 2n + 2 + J componenti. Il codice C del filtro
  si estende a stato di dimensione variabile; D0 verifica il nuovo filtro come il precedente (verosimiglianze M1 = M2 per
  r = 0, passo dimezzato, recupero dei parametri, confronto descrittivo col filtro a particelle).
- **Che cosa dice un esito:** una preferenza per M2 in D-L è una preferenza, nella famiglia D-L adeguata e con la potenza
  misurata, per la forma letterale dell'eq. (2) rispetto all'eq. (1) sulla sorgente BL. Resta condizionata al modello (ritardi
  a catena, decadimenti lineari, rumore additivo sulla sorgente) e post hoc.
- **Secondaria:** M-AQ (§§ 1–2), con le stesse tappe, riportata accanto e mai al posto di D-L.

## 0. Punti della nota, domanda, stato

- **Punti:** § 1, eq. (1) (quenching di sola ampiezza) ed eq. (2) (quenching dinamico con τ); § 2, eq. (4), χ = τ ∂ₜB_φ;
  § 3, eq. (8) nelle due forme, ε = f(T) contro ε = f(T, τṪ), e la stima di τ; § 12, sintesi (confronto dei modelli di sola
  ampiezza con quelli dinamici). D risponde a questi punti **su scala globale e attraverso un modello dinamico**: è
  complementare alla misura diretta dell'efficienza BL (B, C1, A, B1, C, C lungo, S2–S3), non la sostituisce.
- **Domanda:** la serie accoppiata toroidale (b) e poloidale (a) 1874–2026 preferisce, in una famiglia dinamica adeguata,
  una saturazione che dipende anche dalla velocità di variazione (forma 2) rispetto a una di sola ampiezza (forma 1)? Con
  quale potenza? τ globale è identificabile?
- **Post hoc.** Le serie sono già state usate nel ramo SINDy del repository MWO (S0–S39, in particolare S25, S36, S39) e in
  C lungo. Nessun esito di D è confermativo.
- **SIGNED solo come dato.** `SIGNED_CR_FINAL` è l'osservazione di b e non entra in nessuna calibrazione: le scale della
  serie poloidale sono quelle esterne, già fissate dalla calibrazione del repository MWO, e non si ritoccano. Prima del
  congelamento si verifica (audit, § 3) che nessun coefficiente di calibrazione della serie poloidale usato qui sia stato
  stimato con SIGNED. **SINDy resta separato:** D riusa solo la definizione del modello M-AQ con decadimento (S25,
  emendamento A1), i limiti a priori di S25 come limiti del dominio e la varianza di osservazione di b di S36; nessun
  risultato SINDy entra come informazione a priori.

## 1. Modello e chiusura fisica (dichiarata)

In anni; a = flusso polare (10²² Mx, scala HMI), b = toroidale (√SSN firmato), v = Ω a:

```
db = v dt
dv = [ −kΩ b + (μ/D − λ) v ] dt + Ω σ dW
M1 (forma 1):  D = 1 + q b²
M2 (forma 2):  D = 1 + q (b² + τ² v²) = 1 + q b² + r v²,   r = q τ²
```

k, Ω, μ, λ > 0; q, r ≥ 0; σ ≥ 0. M2 con r = 0 coincide con M1 (stessi parametri, stessa legge del rumore e delle
osservazioni). Nel fit M2 è parametrizzato in (q, r); τ = √(r/q) solo dove q è separato da zero (§ 6, O3).

**Chiusura (rev. 1, Claude):** M-AQ è una riduzione in forma normale. Il termine smorzato non è la sorgente BL −k b ma
l'eccitazione netta μ a = (μ/Ω) ḃ. Al terzo ordine:

```
b̈ = −kΩ b + (μ − λ) ḃ − μ q b² ḃ − μ r ḃ³
```

M1 dà il termine di Van der Pol (b² ḃ), M2 aggiunge un termine di Rayleigh (ḃ³). Due conseguenze:
- **nel caso deterministico** un oscillatore di Rayleigh in b equivale a un Van der Pol nella sua derivata ḃ ∝ a (con il
  rumore dinamico l'equivalenza non è esatta); l'informazione che distingue le due forme sta quindi nella **forma d'onda
  congiunta di a e b** e nella variabilità da ciclo a ciclo, non nella sola b;
- una preferenza per M2 **non identifica** il quenching dinamico della sorgente BL scritto nelle eq. (1)–(2) della nota.
  La chiusura letterale (sorgente α_BL(b, ḃ)·b con ritardi di trasporto, come nei modelli ridotti BL con ritardo) richiede
  un filtro per equazioni con ritardo: **non si esegue in D**; la scelta di farla è registrata come decisione per Gianluca.
  τ di D è un parametro efficace globale, distinto dal τ della sorgente per BMR e dal tempo di trasporto.

## 2. Degenerazione su un'orbita armonica (verificata da Codex)

Su b = A sin ωt, v = Aω cos ωt si ha v² = ω²(A² − b²) e 1 + q(b² + τ²v²) = C + q(1 − τ²ω²) b², C = 1 + qτ²ω²A²: per
τω < 1 lo stesso μ/D si ottiene con un modello statico (μ' = μ/C, q' = q(1 − τ²ω²)/C). Identità verificata (scarto massimo
1,1·10⁻¹⁶). Le due forme si distinguono solo grazie alla variazione del tasso a pari ampiezza (cicli di forma, ampiezza
e velocità diverse, prodotta dal rumore dinamico) e alla forma d'onda congiunta (§ 1). Per questo le alternative dello
studio di potenza hanno **ampiezza pareggiata** a quella del modello nullo (invarianza (b, v) → c(b, v), (q, r) → (q, r)/c²),
così che la potenza non venga dalla banale differenza d'ampiezza.

## 3. Dati (audit di Codex, impronte verificate al congelamento)

| Osservabile | File (repository MWO, sola lettura) | Conteggio |
|---|---|---:|
| b | `results/MWO/DATA/SIGNED_CR_FINAL_AND_AUDIT_ALTERNATIVE.csv`, `SIGNED_CR_FINAL`, CR 275–2312 | 2038 CR |
| a, facole (prima della CR 1516) | `results/calibration/F2_FACULAE_ANNUAL.csv` | 58 anni, 1907–1966 (1913, 1963 assenti) |
| a, magnetogrammi ≥ 60° | `results/calibration/POLOIDAL_SERIES_FOR_SINDY_BY_CR.csv`, CR 1516–2312 | 787 CR (761 composite, 26 WSO locale) |
| a interpolati | stessa fonte, `source = interpolated` | 10 CR, esclusi |

Tempo in anni giuliani (come SINDy); ogni osservazione al proprio istante. Errori di a: facole
σ = √[(k_F F_se)² + s_res²] (componente indipendente) e fattore comune σ_k/k_F = 0,0473; magnetogrammi 0,1495 (S36),
max(0,1495, incertezza del riempimento) per WSO; fattori di scala per blocco strumentale come S27 (blocchi MWO dei cicli 20–23, MDI, MWO ciclo 24 se presente, riempimento
WSO con fattore proprio; HMI = 1), c_j ~ N(1, s_j²) con s_j = `total_rel/1,96`, facole s = σ_k/k_F, WSO s = valore MWO del
ciclo 21 (regola S27); sensibilità conservativa s_j = `total_rel`. b: σ_b = 1,503 (S36). **Audit
SIGNED (Codex, D_R1):** verificati `CALIBRATION_METHODS.md`, S1, W1–W5, G2 e F2 del repository MWO: le scale poloidali
sono stimate con flussi magnetici, WSO e facole, non con SIGNED; i confini dei blocchi seguono le date dei minimi SILSO
(solo come calendario, dichiarato).

## 4. Legge delle osservazioni

```
b_obs = b + u_b + e_b,        e_b ~ N(0, σ_b²)
a_obs = c_j v/Ω + u_a + e_a,  e_a ~ N(0, σ_a,i²)
```

- u_b, u_a: discrepanze OU indipendenti (varianza stazionaria s_b², s_a² e scala ℓ_b, ℓ_a in anni), **stimate**, le
  stesse in M1 e M2 (primario). Limiti: s ∈ [0, 2σ], ℓ ∈ [0,05; 3] anni. Sensibilità: senza discrepanze (rumore bianco,
  come S36).
- c_j: fattori di scala dei blocchi strumentali come **stati statici aumentati** con media 1 e deviazione standard esterna
  fissata (§ 3), cioè marginalizzati nel filtro con la stessa regola nei due modelli; nessuna scala stimata si pubblica.
- **Quasi-verosimiglianza:** filtro di Kalman unscented sullo stato aumentato (b, v, u_b, u_a, c_j), propagazione esatta
  agli istanti delle osservazioni (Heun sui punti sigma con passo ≤ 0,02 anni; rumore di processo aggiunto in modo
  lineare; OU discretizzati esattamente). Il filtro è un'approssimazione e **può alterare sia la potenza sia il livello**: la soglia di Λ è
  calibrata simulando dal nullo e rifacendo i fit con lo stesso filtro, e il livello è verificato nel nullo stimato e in
  due nulli perturbati (D1b). È una verifica **locale**, non globale, dichiarata. In D0 lo si confronta, solo descrittivamente, con un filtro a particelle su record
  sintetici.
- **Ottimizzazione:** L-BFGS-B nel dominio (limiti di S25 per k ∈ [0,02; 0,12], μ ∈ [0; 0,5], Ω ∈ [1,2; 2,0], σ ∈ [0; 0,6], λ ∈ [0; 0,5]; q ∈ [0; 0,12], che
  contiene i B₀ ∈ [3; 30] di S25; r ∈ [0; 2], che contiene τ fino a 8 anni per q fino a 0,03; OU: s_b ∈ [0; 3], s_a ∈ [0; 0,5]; limiti di § 4
  per le discrepanze), 8 partenze (sequenza di Sobol con seme fisso) più, per M2, l'ottimo di M1 con r = 0: così ℓ₂,max ≥
  ℓ₁,max per costruzione (Λ < 0 per errore numerico si pone a 0 e si conta). Un ottimo sul bordo si registra.
- **Regole numeriche (fissate in D0, prima del congelamento):** stato iniziale del filtro b ~ N(b_obs,1, σ_b² + 10²),
  v ~ N(0, 5²), u ~ N(0, s²) stazionario, c_j ~ N(1, s_j²); L-BFGS-B con ftol 1e-10, gtol 1e-6, al più 500 iterazioni per
  partenza, poi **un riavvio** dal punto d'arrivo con le stesse opzioni (L-BFGS-B può fermarsi presto su creste piatte: nella
  prova a secco il riavvio porta la seconda partenza all'ottimo); una partenza **converge** solo se l'ottimizzatore dichiara
  successo al riavvio; verosimiglianza non finita o traiettoria divergente (|b| > 200 o |v| > 200 in un punto sigma) → penalità
  +10¹⁰ e partenza contata come fallita; un fit è **riuscito** se almeno una partenza converge; un fit è **stabile** se la
  migliore e la seconda migliore partenza convergono entro 0,5 di log-verosimiglianza (altrimenti si registra «instabile»).
  Repliche con fit falliti si escludono e si contano; con più del 5% di repliche fallite in una famiglia la tappa è «non
  calibrata». I fit «instabili» restano nelle statistiche (escluderli distorcerebbe la calibrazione) e si contano; con più
  del 10% di fit instabili in una famiglia la tappa è «non calibrata (metodo instabile)».
- **Simulatore (D0, fissato):** Heun stocastico con passo ≤ 0,01 anni, transitorio deterministico di 300 anni da (b, v) =
  (5, 0) e 100 anni con rumore (regola di S25), poi gli istanti degli eventi; discrepanze OU dal loro stato stazionario;
  fattori c_j estratti una volta per record da N(1, s_j²); rumori bianchi d'osservazione con le σ del § 3. Una
  simulazione che diverge (|b| > 200) si scarta, si conta e si sostituisce con il seme successivo riservato alla famiglia
  (offset + 500 + r); con più del 5% di divergenze la famiglia è «irrealizzabile» (per D1 e per i nulli: «non calibrato»).
  Una famiglia senza fit riusciti è «non calibrata». **Stabilità di Λ osservato:** i due fit osservati si ripetono con 8 partenze di Sobol nuove (seme diverso);
  se Λ cambia di più di 0,5, Λ_obs è «instabile» e non dà verdetto.
- **Dominio:** configurazioni che divergono nella simulazione (|b| > 200) sono escluse dal dominio. Ampiezza di
  riferimento: con μ > λ l'ampiezza del ciclo limite deterministico; con μ ≤ λ (nessun ciclo limite, oscillatore
  eccitato dal rumore) la deviazione standard di b su una simulazione di 10 000 anni, dichiarata; il pareggiamento delle
  alternative (§ 2, D1b) usa la stessa definizione.

## 5. Tappe, nell'ordine

**D0 — codice e verifiche numeriche (prima del congelamento).** Selftest: M1 = M2 con r = 0 (verosimiglianze identiche);
riproducibilità; passo dimezzato (differenza di log-verosimiglianza < 0,5 sui dati sintetici); recupero dei parametri su
record sintetici generati da M1 e da M2 sulla griglia osservativa vera; confronto filtro unscented–particelle su 5 record;
costo per fit. Prova a secco completa su risposta sintetica fuori da `results/`.

**D1 — adeguatezza del nullo (dopo il congelamento; prima tappa osservativa).** Fit di M1 sui dati osservati. Statistiche
d'adeguatezza sulle innovazioni standardizzate del filtro, per b e per a: deviazione standard, autocorrelazioni a 1, 2, 6
e 13 CR (per a: ai primi passi disponibili), curtosi; più statistiche di forma dei cicli. **Lisciatura e cicli:** b lisciata con media mobile centrata su 13 CR; un semiciclo
va da un cambio di segno di b lisciata al successivo (b è firmata e cambia segno a ogni ciclo); un cambio di segno a meno
di 3 anni dal precedente si scarta; si usano solo i semicicli completi nella finestra. Per semiciclo: massimo di |b|
lisciata, durata, tempo di salita (dal cambio di segno al massimo). Statistiche: media e deviazione standard dei massimi,
durata media, rapporto medio salita/discesa, correlazione fra massimo e tempo di salita. Le stesse statistiche su **200**
record simulati da M1 al parametro stimato e **rifittati** (non plug-in), più le statistiche di **accoppiamento a–b su griglia annuale** (il campionamento poloidale è irregolare: annuale fino al
1966, per CR dopo): medie per anno civile di a_obs e di b_obs (anni con almeno un'osservazione di a e 13 di b); ḃ annuale
= differenza centrata delle medie annuali di b; rapporto std(a)/std(b), correlazione fra a e ḃ annuali, ritardo (in anni,
da −6 a +6) di massima correlazione fra a e b annuali. **Criterio congiunto (rev. 4, continuo):** per ogni statistica
z = (osservato − media delle repliche)/deviazione standard delle repliche; Z = max|z| sulle statistiche; la soglia è il
quantile 95% della stessa Z calcolata per ciascuna replica rispetto alle altre 199 (media e deviazione standard senza la
replica). M1 è **adeguato** se Z osservato ≤ soglia. **Statistiche non definite e varianza nulla (rev. 5):** l'elenco delle
statistiche è fisso (quelle sopra); una statistica non definita in più del 5% delle repliche si esclude e si elenca (non è
definita in modo affidabile sotto il modello); per le altre, un valore osservato non definito dà |z| = ∞ (è una
discrepanza, non si scarta); media e deviazione standard si calcolano sui valori definiti; con deviazione standard nulla
z = 0 se il valore coincide esattamente con la costante, altrimenti ∞. Le stesse regole valgono nel leave-one-out (con
l'esclusione ricalcolata sulle altre repliche) e in D2b. Con soglia non finita o meno di 20 repliche valide il criterio è
**«non calibrato»** e la tappa che lo usa non dà verdetto (in D1: D si ferma con «non calibrato»; nelle approssimazioni di
D1b la replica conta come non adeguata). (Un criterio su p empirici con 100 repliche e 20 statistiche avrebbe
soglia pari al p minimo possibile e non scarterebbe mai.) **Verifica del criterio** (in D1b, descrittiva): sui 200 nulli
indipendenti di verifica, statistiche sotto il proprio fit M1 e stesso Z rispetto alle repliche di D1; si riporta il
tasso di rifiuto con Wilson: limite superiore > 10% → «criterio troppo severo», nessun rifiuto → «criterio
inefficace», dichiarati accanto all'esito di D1. Se M1 non è adeguato, D si ferma: esito «modello inadeguato», nessun Λ
osservato e nessuna lettura delle due forme. Nessuna statistica dinamica (M2, Λ) si calcola in D1.

**D1b — calibrazione e potenza (prima del fit di M2 osservato).**
- Nullo: 200 record da M1 al parametro stimato (bootstrap parametrico), fit di M1 e M2, Λ = 2(ℓ₂ − ℓ₁); soglia Λ* =
  quantile 95%. Verifica su 200 record indipendenti: frequenza di Λ > Λ* con limite superiore di Wilson ≤ 10%. **Livello
  anche in due nulli perturbati** (l'approssimazione del filtro può alterare il livello, non solo la potenza): i parametri
  M1 rifittati sulle repliche di D1 con q̂ al 10° e al 90° percentile, 200 record ciascuno, stesso criterio. Se una
  verifica fallisce: «non calibrato», nessun verdetto.
- Alternative: M2 ad ampiezza pareggiata con τ = 1, 2, 3, 5 anni (q, r ricalcolati per avere la stessa ampiezza
  deterministica del nullo), 100 record ciascuna; si riportano δ* = r v*²/(1 + q b*² + r v*²) a b* = 10, v* = 3 e la
  potenza. **Criterio di potenza:** limite inferiore di Wilson ≥ 80% all'alternativa con il τ più piccolo che dà δ* ≥ 20%;
  se nessuna delle quattro arriva a δ* ≥ 20%, all'alternativa con δ* massimo, dichiarato. **Alternative irrealizzabili:**
  se il pareggiamento dell'ampiezza richiede q o r fuori dal dominio, o la configurazione diverge, l'alternativa è
  «irrealizzabile», si riporta e si esclude; il criterio si applica alle restanti. La potenza si legge solo su una famiglia
  alternativa **calibrata** (fit falliti ≤ 5%, instabili ≤ 10%, divergenze ≤ 5%); altrimenti «potenza non adeguata». Se **tutte** le alternative sono
  irrealizzabili: «potenza non valutabile», e D2 riporta Λ_obs solo come «non decidibile per potenza». **Potenza dell'intera
  sequenza:** per ogni replica dell'alternativa si calcolano anche le statistiche d'adeguatezza di M1 rifittato e il
  criterio congiunto con le repliche di D1 come riferimento (approssimazione dichiarata: niente bootstrap annidato); la
  potenza che conta è la frazione con M1 «adeguato», Λ > Λ* **e M2 «adeguato»** (D2b, approssimato: statistiche della
  replica sotto il proprio fit M2, criterio congiunto rispetto alle altre 99 repliche della stessa alternativa, che sono
  estratte da un M2 vero), **con Λ stabile** (le repliche con Λ > Λ* si rifittano con il seme di Sobol della stabilità e
  contano come rilevazioni solo se Λ cambia di al più 0,5, come per Λ_obs), insieme alla potenza del solo Λ.

**D2 — confronto osservato (una volta).** Fit di M2 sui dati e Λ_obs, solo se D1 e le verifiche di D1b sono superate.
**Adeguatezza di M2 (D2b):** se Λ_obs > Λ*, prima di dichiarare la dipendenza si ripete il criterio congiunto di D1 per M2
(100 record simulati da M2 al parametro stimato e rifittati con M2; semi 44_550_000 + r). Letture: «dipendenza dal tasso
rilevata nella famiglia M-AQ» se Λ_obs > Λ*, M2 adeguato e potenza adeguata; «Λ oltre soglia, M2 inadeguato» se M2 non è
adeguato (nessun verdetto); «non rilevata» se
Λ_obs ≤ Λ* e potenza adeguata; con potenza insufficiente Λ_obs si riporta come «non decidibile per potenza», senza
verdetto. BIC e AIC solo descrittivi.

**D3 — τ (O3), solo se D2 dà «rilevata».** Profilo su τ ∈ {0; 0,25; 0,5; 1; 2; 3; 5; 8} anni (r = qτ², tutto il resto
riottimizzato; τ = 0 è M1), più il profilo a q = 0 (solo r) come caso limite esplicito, **calibrato come un nodo della
griglia** (100 record dal fit osservato vincolato a q = 0). **Soglia calibrata lungo la
griglia:** per ciascun τ di griglia 100 record **indipendenti** simulati da M2 al parametro osservato vincolato a quel τ,
soglia = quantile 95% della differenza di profilo al τ vero. **Copertura dopo la selezione:** record simulati dal **fit osservato di M2 vincolato al nodo** di griglia più vicino a τ̂
in scala logaritmica (dichiarato; l'insieme contiene il τ vero se contiene quel nodo); se τ̂ > 8 anni o il massimo del
profilo è a q = 0, τ̂ è «fuori griglia»: copertura non verificabile e «τ non identificabile»; si tengono solo i record
che superano **tutti** i criteri di D2 (M1 adeguato, Λ > Λ* con Λ stabile, M2 adeguato con la regola approssimata di D1b,
fit stabili);
lotti di 100 fino a 400 record, finché i selezionati sono almeno 50; con meno di 50 selezionati dopo 400 record: «τ non
identificabile (copertura non verificabile)». Frazione di insiemi che contengono il τ vero ≥ 90% (limite inferiore di
Wilson ≥ 80%) e precisione (estremo superiore/inferiore ≤ 3). Insiemi che toccano τ = 0, q = 0 o il limite di r (r = 2) si
registrano come troncati. τ si pubblica solo se copertura e
precisione sono verificate e l'insieme è interno alla griglia; altrimenti «τ non identificabile», con l'insieme e δ*.

## 6. Esiti distinti

(i) dipendenza dal tasso rilevata con test calibrato in una famiglia adeguata; (ii) non rilevata con potenza misurata;
(iii) non decidibile per potenza; (iv) non calibrato; (v) modello inadeguato. τ separatamente (pubblicato o «non
identificabile»). Ogni esito è condizionato alla chiusura M-AQ (§ 1) e non trasforma gli esiti indecisi delle misure BL
dirette in una conferma del meccanismo.

## 7. Sensibilità (descrittive, solo dopo il primario)

Senza discrepanze OU; campionamento annuale (prima osservazione di ogni anno per ciascun proxy, errori comuni conservati);
finestra dal 1907 (inizio delle facole). Nessuna soglia del primario vale nelle sensibilità.

## 8. Semi, costi, prodotti

- Semi: intervallo **44_500_000–44_599_999** (da verificare libero e registrare al congelamento): D1 repliche
  44_500_000 + r; nullo calibrazione 44_510_000 + r, verifica 44_520_000 + r, nulli perturbati 44_525_000 + r e 44_527_000 + r;
  alternative 44_530_000 + 1000·j + r; D3 44_560_000 + 1000·g + r (g indice di griglia), copertura 44_570_000 + r; D2b
  44_550_000 + r; partenze di Sobol 44_590_000 (stabilità di Λ_obs 44_590_001). Prove a secco 90_450_000 + scarti, fuori registro.
- **Implementazione:** il filtro e l'integrazione sono scritti in C (libreria condivisa compilata con gcc, chiamata con
  ctypes; sorgente nel repository, impronta nella ricevuta); Python per ottimizzazione, simulazione e riepiloghi. D1 +
  D1b richiedono circa 2 600 fit: il costo per fit si misura in D0; se D1 + D1b superano 12 ore su 14 processi, i numeri di
  repliche si rivedono con Codex **prima** del congelamento.
- Costo da misurare in D0; corse lunghe fra le 18:00 e le 09:00 come unità systemd (`MemoryMax=12G`, `MemorySwapMax=0`).
- **Ricevute per tappa:** la prima ricevuta (`FREEZE_D.json`) congela protocollo, codice C e Python, input e semi di D1 e
  D1b; il codice di D2, D2b e D3 si scrive dopo, si fa rivedere da Codex e si congela con una seconda ricevuta prima di D2
  (stesso protocollo, che non cambia). Nessun Λ osservato prima della seconda ricevuta. Il codice di D3 si scrive solo se
  D2 dà «rilevata» e si congela con una terza ricevuta dopo revisione di Codex, prima di qualunque profilo osservato.
- **Controlli D0 prima della prima ricevuta** (sintetici, `D0_CHECKS.json` fuori da `results/`, poi copiato nella ricevuta):
  recupero dei parametri e Λ su due record da M1 e due da M2 (τ = 3 anni, ampiezza pareggiata) sulla griglia osservativa;
  confronto della log-verosimiglianza del filtro unscented con un filtro a particelle bootstrap (4000 particelle, tre semi)
  su cinque record al parametro vero. Descrittivi: servono a documentare l'approssimazione, non decidono.
- Prodotti in `results/EQ8_D_DYNAMO/`: `D1_ADEQUACY.json`, `D1B_REPLICATES.jsonl`, `D1B_SUMMARY.json`, eventuali `D2_FIT.json`,
  `D3_TAU.json`, ricevute. Riconteggio indipendente di Codex dopo ogni tappa osservativa.

## 9. Limiti dichiarati

Un solo Sole e circa 13 cicli; serie poloidale prima del 1967 annuale e indiretta (facole); proxy toroidale da macchie,
non il campo toroidale; chiusura fenomenologica (§ 1); filtro approssimato (potenza e livello, verificati solo localmente); dati già visti (§ 0).
