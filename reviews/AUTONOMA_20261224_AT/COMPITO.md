# Compito della sessione Claude autonoma A-T + A-L e programma completo P1–P10 (24/12/2026)

**Aggiornamento 24/12 sera — sessione autonoma per tutto il programma.** Gianluca, alla domanda «è tutto automatico?» e alla
proposta di una sessione autonoma unica per il programma: «sì». La sessione autonoma (`avvia.sh`, sorvegliante `sorveglia.sh`,
attese con `attesa_ripresa.sh`) esegue **tutto** `docs/PROGRAMMA_EQ8_20261224.md` (rev. 7, P1–P10): vedi la sezione finale
«Programma completo P1–P10», che prevale sui passi 1–7 dove differisce. I passi 1–3 (A-T: protocollo, codice, congelamento,
corsa armata `bl-at-corsa`) sono già fatti: lo stato è in `STATO.md`.

**Aggiornamento 24/12 ~14:07:** l'avvio autonomo (`avvia.sh`, `sorveglia.sh`) è stato bloccato dai permessi di Claude Code e non
è mai partito. Gianluca: «lavora qui» → il compito si svolge nella **sessione interattiva** di Claude, con le stesse regole; le
parti sul sorvegliante e sulle riprese automatiche valgono solo se in futuro Gianluca lancerà la sessione autonoma.

**Decisione di Gianluca (24/12, ~14:10):** «io lo so che con i dati che abbiamo stimare τ è difficile, ma noi dobbiamo fare analisi
statistica per poter dire forma 1 o forma 2 dell'eq. 8 e τ con una certa significatività, quindi BIC e prior e tutto il resto di
analisi statistica» → «dobbiamo farle entrambe». È il **via ad A-T** (programma § 34, attività 1, decisione che spettava a lui) e il
**via ad A-L** (nuovo: il confronto bayesiano calibrato sulla resa polare secolare). Sorvegliante `bl-sorveglia-at-24dic` ogni 30 min
(rilancia solo dopo un limite d'uso). Nessuno risponde a domande: documenta tutto in `reviews/AUTONOMA_20261224_AT/STATO.md`.

## Regole permanenti (non negoziabili)

- Rispondi e scrivi **sempre in italiano** (commenti nel codice e messaggi di commit possono essere in inglese).
- **Codex non usa mai Git**, nemmeno in sola lettura: ogni prompt per Codex inizia con «Regola permanente: non eseguire comandi
  Git né usare strumenti Git, nemmeno in sola lettura. Lavori solo su file e risultati locali.» Git (commit e push, mai force)
  spetta a Claude.
- **Revisione mutua con Codex** per ogni protocollo, codice, riconteggio e testo: `bash reviews/AUTONOMA_20261224_AT/codex_round.sh NOME`
  (legge `PROMPT_CODEX_NOME.txt`, scrive `RISPOSTA_CODEX_NOME.txt`), fino ad ACCETTO; anche Claude rivede i prodotti di Codex. Se
  Codex non ha crediti: crea `IN_ATTESA_CORSA`, programma la tua ripresa fra 30 minuti con un'unità systemd temporizzata e termina;
  alla ripresa riprova. **Nessuna deroga per autorevisione:** senza l'ACCETTO di Codex non si congela e non si corre (rev. 1, punto 7
  di Codex).
- **Pre-registrazione:** ogni regola nuova in un protocollo nuovo, congelato (ricevuta SHA-256, semi registrati in
  `docs/SEED_REGISTRY.md`, intervalli verificati liberi con grep su `scripts/` e `docs/`) prima di qualunque corsa; via permanente di
  Gianluca dopo l'ACCETTO di Codex (citarla nella ricevuta). La calibrazione si scrive (e se ne stampa l'impronta) **prima** di
  calcolare i fattori di Bayes osservati. Dichiarare sempre lo stato post hoc (le risposte sono già state aperte in A, nel § 6.6 e in C lungo).
- Letture neutre: «non decidibile per potenza», «non calibrato», «evidenza non decisiva» restano distinti; mai «escluso», mai
  «assenza dell'effetto»; ogni probabilità «condizionata ai prior e al modello di rumore».
- Citare sempre i numeri delle equazioni della nota (eq. 1, 2, 4, 5, 8, 15–17, 23) nei testi.
- **Mai** toccare il repository MWO (`/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots`, sola lettura). Mai bozze di articolo.
- **Codice congelato non si modifica**: `scripts/eq8_a_bayes.py`, `scripts/eq8_c_long.py`, `scripts/eq8_e_power.py` (e le loro
  dipendenze con impronta in ricevute) si **importano**; codice nuovo in file nuovi (`scripts/eq8_at_*.py`, `scripts/eq8_al_*.py`).
- **Macchina:** S5 (`bl-s5-continuo` dalle 14:23, prima `bl-s5-ora` dalle 13:57, lock `results/EQ8_SSN/S5_LONG/run.lock`) ha la precedenza e usa 14
  processi su 16. Mentre S5 gira: solo selftest, prove a secco e misure di tempo con **un processo**, brevi (< 15 min). Le corse di
  calibrazione partono solo con S5 finito (`results/EQ8_SSN/S5_LONG/S5_DONE`) o fermo (riga d'arresto in `NIGHT_STATUS`) e lock S5
  libero; mai due corse pesanti insieme. **Ogni corsa A-T/A-L acquisisce il lock S5 e lo tiene per tutta l'esecuzione**, e verifica i
  marcatori di S5 dopo averlo acquisito (rev. 1, punto 7). **Nessuna scadenza e nessuna finestra oraria (Gianluca, 24/12 14:20: «togli le scadenze per le
  simulazioni e falle girare sempre»):** ogni corsa parte appena congelata e con la macchina libera (dopo S5), di giorno o di notte, e
  gira fino alla fine; ripresa per chiave solo dopo un'interruzione.
  Unità systemd con `MemoryMax=12G` e `MemorySwapMax=0`. Prima di ogni corsa: selftest, prova breve, controllo delle risorse
  (`uptime`, `free -g`).
- **Seconda sessione nello stesso repository:** la sessione del 24/12 (`reviews/AUTONOMA_20261224/`, in attesa della fine di S5;
  fa i riconteggi di S5) può ripartire mentre lavori. Non toccare i suoi file né `results/EQ8_SSN/S5_LONG/`, `results/EQ8_HMI/S5_BR_LONG/`.
  Ogni commit sotto lock comune: `flock /home/gianluca/BL_v8_3_stable/reviews/GIT_COMMIT.lock -c 'git add <file elencati> && git commit -m ... && git push origin HEAD'`;
  mai `git add -A`, mai `git add .`; aggiungi solo i tuoi file. Lo stesso lock (`flock reviews/GIT_COMMIT.lock`) vale per ogni
  modifica dei file condivisi: programma (`docs/PROGRAMMA_EQ8_NOTA_20261215.md`, solo il § 35 è di A-T/A-L), tabella D,
  `docs/SEED_REGISTRY.md`, HANDOFF; modifiche puntuali, rileggendo il file subito prima. La regola è registrata anche nello STATO
  della sessione del 24/12, insieme al via di Gianluca ad A-T (rev. 1, punto 7).
- Commit e push dopo ogni passo chiuso; i file `*.jsonl` di sessione e `results/` pesanti non si committano (come nei passi precedenti).

## Contesto (leggi prima)

- Resoconto `reports/RESOCONTO_EQ8_20261223/RESOCONTO_EQ8.pdf` §§ 6.2–6.6 (BIC: M0 30/30; R(τ) quasi piatto; passo A: P(M2)
  0,19–0,36, BF₂₁ 0,92–1,38, posteriore di τ ≈ prior; § 6.6 estensione descrittiva a 15 versioni di T).
- `docs/PROTOCOL_EQ8_A_BAYES.md` (passo A, congelato) e `scripts/eq8_a_bayes.py`; `docs/EQ8_A_ALL_T_VERSIONS.md`,
  `scripts/eq8_a_all_T.py` (come si cambia solo T), `docs/EQ8_A_ALL_T_RECOUNT_CODEX.md`.
- `docs/PROGRAMMA_EQ8_NOTA_20261215.md` § 34, attività 1 (proposta A-T: è la specifica di partenza, già discussa con Codex).
- `docs/PROTOCOL_EQ8_C_LONG.md` (C lungo, congelato) e `scripts/eq8_c_long.py`: celle, generatori G1/G2, secondaria 3 (forme
  dell'eq. 8 sulla resa, frequentista: profilo piatto, τ non identificabile); esito nel programma § 22.1.
- `docs/PROTOCOL_EQ8_E_POWER*.md` / `scripts/eq8_e_power.py` (generatore E-b) e la tabella D.

## Passi

1. **A-T — protocollo** `docs/PROTOCOL_EQ8_AT_DRAFT.md`, dalla proposta del § 34 attività 1, senza restringerla:
   - proxy SSN mensile (01b, segno dopo SG) e aree (09); livello primario **C2 = cella rotazione × emisfero con almeno tre regioni**,
     R1 sensibilità, sullo stesso campione HMI di ciascun proxy: numerosità attese dal § 6.6, **01b 254 celle C2 e 1931 regioni R1,
     09 125 celle C2 e 920 regioni R1**; chiavi e maschere congelate per livello e verificate contro il § 6.6; verosimiglianza,
     rumore fisso, prior (12 combinazioni), griglie e integrazione del passo A importati senza modifiche; **riferimento per entrambi
     i livelli:** mediana delle medie di cella di |T| e quartili delle medie di cella di |Ṫ| sulle righe R1 valide (come il § 6.6);
     selftest: riprodurre i fattori di Bayes descrittivi di 01b e 09 del § 6.6 (oltre a quelli del passo A con la versione 03);
   - generatore E-b riusato, riferimenti d'ampiezza e tasso ricalcolati per proxy; **nelle simulazioni il ricentraggio E-b si fa
     sulle righe originarie, poi si aggrega e si applicano le maschere come nell'analisi osservata**; verità M0, M1 al 10 %, M2 a
     δ = 20 % e 30 %, M2 con τ = 1 anno, M0/M1 con effetto di famiglia; controllo che i τ impliciti cadano nel supporto del prior;
   - **1000 repliche per verità** (soglia 62/1000). **Regole di lettura** (passo A, § 4): «favore a M2» se log₁₀ BF₂₁ > 1 e falsi
     favori ≤ 62/1000 **in ciascuna** delle quattro nulle (M0, M1, M0 con famiglia, M1 con famiglia); «favore a M1» se
     log₁₀ BF₂₁ < −1 e favori erronei ≤ 62/1000 sotto M2 a δ = 20 %; nella banda inclusiva [−1; 1] «evidenza non decisiva», con
     «non decidibile per potenza» se il limite inferiore di Wilson 95 % della discriminazione a δ = 20 % è < 80 %; BF₁₀ con le stesse
     regole e alternativa M1 al 10 %; **dichiarare la forma 1 richiede anche il sostegno calibrato a M1 contro M0**. **Due verdetti
     separati** (SSN e aree), senza regola congiunta;
   - **affidabilità di P(M | dati):** due esercizi distinti: (i) miscela generata **dai prior propri del modello** (P(M) = 1/3, c e τ dai
     prior primari, coefficienti di composizione da una distribuzione dichiarata nel protocollo, coerente col prior piatto: per
     esempio i coefficienti del fit osservato di M0), per classi di P: numerosità, probabilità media prevista, frequenza vera,
     intervallo Monte Carlo; (ii) verifica sotto il generatore E-b (scenari fissi), riportata a parte;
   - **τ sotto M2**, per scenario: copertura dell'intervallo 5°–95°, ampiezza, errore della mediana, frequenza degli intervalli più
     stretti del prior; ripetuto dopo selezione di M2 (con denominatore). **Regola d'identificabilità congelata:** τ è «identificato»
     solo se l'intervallo al 90 % è più stretto del prior (rapporto delle ampiezze in log τ fissato nel protocollo), stabile con i
     quattro prior di τ, e il profilo (a, b = aτ²) non tocca assi né bordi (§ 3 del passo A); altrimenti «τ non identificato»
     anche con buona copertura (un intervallo uguale al prior copre ma non informa);
   - misura di precalcolo, tempo per replica e memoria (1 processo) prima di fissare il costo; semi nuovi liberi.
   Codex fino ad ACCETTO.
2. **A-T — codice** `scripts/eq8_at_bayes.py` (importa `eq8_a_bayes`, `eq8_a_all_T`, `eq8_bic_tau_versions`, `eq8_figures_nota`
   senza modificarli): selftest (con la versione 03 deve riprodurre i fattori di Bayes del passo A), prova a secco su risposta
   sintetica fuori da `results/`, timing. Codex sul codice fino ad ACCETTO. Congelamento (ricevuta, semi registrati, copia
   congelata del protocollo con intestazione).
3. **A-T — corsa** appena la macchina è libera secondo le regole sopra; poi riconteggio indipendente di Claude e di Codex, lettura
   calibrata per proxy e livello, sezione § 35.1 del programma, righe della tabella D (forma 1, forma 2, τ), commit e push.
4. **A-L — protocollo** `docs/PROTOCOL_EQ8_AL_DRAFT.md`: confronto bayesiano **calibrato** delle due forme dell'eq. (8) e posteriore
   di τ sulla resa polare secolare (prima forma dell'eq. 23; celle del primario di C lungo, cicli 14–24, N e S, Δ = 1 primario,
   Δ = 2 controllo). È la versione bayesiana della secondaria 3 di C lungo, su circa dieci cicli: le differenze fra cicli (forma,
   ampiezza, velocità di salita e discesa) sono l'unica leva su τ (resoconto § 6.2). Punti di partenza da discutere con Codex:
   - **media** (secondaria 3 di C lungo): YP_i = Σ_{c,h} α_{c,h} X_{i,ch}, con
     **X_{i,ch} = 1_{i∈ch} · (1 + a T_ref²) · Forms.E_i(a, τ)**, Forms.E_i = Σ_k A_k ε_k / Σ_k A_k, ε_k = 1/(1 + a(T_k² + τ²Ṫ_k²)) per
     CR; il fattore (1 + a T_ref²) rende α la resa quasi statica al riferimento e conta nell'integrazione. M0 (a = 0), M1 (τ = 0), M2.
     Fissare nel protocollo popolazione e pesi di T_ref (mediana delle |T| di cella sul campione primario, pesi dichiarati), unità di
     Ṫ (per anno) e prior dei modelli 1/3. **Prior su α:** preferito un prior proprio comune (gaussiano, dichiarato), che serve
     anche a simulare la miscela; se si tiene quello piatto, stessi coefficienti e stessa misura in tutti i modelli, rango pieno
     verificato, determinante dell'integrazione incluso. Selftest: SSE della secondaria 3 riprodotta **a pesi originali con α
     profilati**; verificare che il caricamento escluda `SIGNED_CR_FINAL` e ogni SSN;
   - **rumore** (la risposta è già stata aperta: post hoc, dichiarato). La covarianza di G1, r_i r_j (1 − |y_i − y_j|/3)₊, è singolare
     quando più celle condividono l'anno: **non si usa come primario**. Primario: **covarianza osservativa di G2 propagata alle rese**
     (differenze che condividono gli estremi polari; fattore facolare comune; gruppi di scala dei magnetografi con le incertezze
     dichiarate) **più una componente solare** con scala positiva e prior proprio dichiarato. G1 come verifica di robustezza.
     Alternativa difendibile, da decidere con Codex nel protocollo: σ²V con p(σ²) ∝ 1/σ² e V definita positiva, comune, con pesi
     relativi motivati e controlli di condizionamento (dichiarando che si riscalano anche gli errori strumentali);
   - **prior di τ:** 0,1–5 anni primario (confrontabilità con il passo A e A-T), sensibilità 1–5 e 1–10 anni con nodi esatti; la
     massa sotto un anno si riporta in blocco (la risoluzione annuale non distingue τ < 1 anno);
   - **calibrazione** sotto **G1 e G2** con le verità di A-T (M0, M1 10 %, M2 δ 20 % e 30 %, M2 τ = 1 anno): G1 generato attorno
     alla media di ciascuna verità, con origine dei residui congelata; in G2 la sorgente di ogni CR è moltiplicata per il fattore
     dell'eq. (8) **prima dell'accumulo** (funzione nuova: quella di C lungo inietta un effetto lineare in |Ṫ|); definire κ, CR
     mancanti e calo effettivo sulla resa. Se G2 mescola cicli o introduce decadimento, la copertura del τ iniettato si legge come
     verifica del recupero della memoria della sorgente. **Verdetto robusto solo se i criteri passano in entrambi i generatori.**
     Stesse regole di lettura, regola d'identificabilità di τ e affidabilità di P(M | dati) di A-T; secondarie dichiarate (ere
     separate, Δ = 2, τ_d = 10 anni in G2);
   - **portata:** l'inferenza riguarda la resa polare dell'eq. (23), indiretta per l'efficienza dell'eq. (8). Esito possibile e
     dichiarato in anticipo: «forme non decidibili, τ non identificato» (C lungo: potenza 23,9 % per γ a −20 % per deviazione standard;
     secondaria 3: tutta la griglia 0–5 anni ammessa).
   Codex fino ad ACCETTO.
5. **A-L — codice** `scripts/eq8_al_bayes.py` (importa `eq8_c_long` e `eq8_a_bayes` senza modificarli; mai leggere SSN né
   `SIGNED_CR_FINAL`: T e Ṫ dalle aree come in C lungo), selftest (verosimiglianza costante → BF = 1 e posteriore = prior; riga c = 0
   di M2 = M0; coerenza con la SSE della secondaria 3 di C lungo), prova a secco, timing; Codex fino ad ACCETTO; congelamento.
6. **A-L — corsa**, riconteggi di Claude e Codex, § 35.2, righe della tabella D, commit e push.
7. **Sintesi per Gianluca** (`reviews/AUTONOMA_20261224_AT/SINTESI_AT_AL.md`, rivista da Codex): per ogni dato (HMI con B_r, SSN,
   aree; resa secolare) che cosa si può dire su forma 1 / forma 2 e su τ **con quale significatività calibrata** (falsi favori,
   potenza, copertura), con una tabella unica accanto al passo A e al § 6.6. Nessuna lettura oltre ciò che la calibrazione consente.
   (Aggiornamento 24/12 sera: la sintesi è il passo P7 del programma; `FINITO` solo alla fine di P10, vedi la sezione finale.)

**Ordine e attese:** A-T e A-L si preparano in sequenza (1 → 2, poi 4 → 5 mentre A-T aspetta la macchina); le corse partono appena
congelate e con la macchina libera. Quando l'unico passo possibile è attendere una corsa (o S5), crea `IN_ATTESA_CORSA` e programma
la ripresa **alla fine della corsa** (unità che attende `systemctl --user is-active` o il file marcatore e ti rilancia, sul modello di
`reviews/AUTONOMA_20261224/attesa_ripresa.sh`, con il tuo lock `reviews/AUTONOMA_20261224_AT/sessione.lock`), poi termina. Se emerge
una decisione che spetta a Gianluca (per esempio un cambio di dati o un esito che cambia il programma), scrivila in
`FERMO_PER_DECISIONE` con le opzioni e fermati.

## Programma completo P1–P10 (24/12 sera; prevale sui passi 1–7 dove differisce)

**Riferimento unico:** `docs/PROGRAMMA_EQ8_20261224.md` rev. 7 (§ 2 passi, § 3 decisioni, § 4 calendario, § 5 catena, § 6 programma
del 17/12 con O1–O3, § 7 programma statistico R2 e P10a–c) e il § 35 di `docs/PROGRAMMA_EQ8_NOTA_20261215.md`. Ogni passo con le sue
condizioni, nell'ordine del programma; le regole permanenti sopra valgono tutte (italiano, Codex senza Git, revisione mutua fino ad
ACCETTO per ogni protocollo, codice, riconteggio e testo, pre-registrazione, codice congelato importato e non modificato, una corsa
pesante alla volta, nessuna scadenza, lock comune per commit e file condivisi compreso il calendario del programma, mai il repository
MWO, mai bozze di articolo, mai `SIGNED_CR_FINAL`). In più: **per ogni corsa riconteggi indipendenti di Claude e di Codex**; in ogni
testo il richiamo al punto e alle equazioni pertinenti della nota.

**Il passo 4 sopra è superato dove il programma P1 ha già deciso:** prior proprio comune su α; rumore primario G2 propagato alle rese
più componente solare con prior proprio, G1 come robustezza; le alternative elencate nel passo 4 (prior piatto su α, σ²V) non sono
più opzioni del protocollo A-L.

| Passo | Chi lo fa | Note |
|---|---|---|
| P1, P2 — A-L | questa sessione | protocollo come nel programma P1 (bayesiano più verosimiglianza: Λ₂₁ e Λ₁₀ calibrati, O2 e O3 per inversione, O1 predittivo a parte, BIC e R(τ) descrittivi), codice, prove, congelamento dopo ACCETTO |
| P3 — pilota B_φ R2 | questa sessione | protocollo congelato `docs/PROTOCOL_EQ8_BPHI_GRID_R2.md`, ricevuta in `reviews/PILOTA_BPHI_20261224/`; riconteggio di Codex. **Non creare mai file `PER_CLAUDE_*` in `reviews/PILOTA_BPHI_20261224/`** (risvegliano l'altra sessione): prompt e risposte di Codex restano in questa cartella |
| P4 — esiti di S5 | **NON questa sessione** | della sessione `reviews/AUTONOMA_20261224/` (D0, unità `bl-claude-24dic-attesa`): non toccare i suoi file né `results/EQ8_SSN/S5_LONG/`, `results/EQ8_HMI/S5_BR_LONG/` |
| P5 — esiti di A-T | questa sessione | dopo la fine di A-T (vedi «Catena»); se A-T termina con errore: diagnosi con Codex, nessun rilancio senza ACCETTO |
| P5b — A-T-V | questa sessione | protocollo e codice **appena A-L è congelato** (programma P5b), congelamento dopo ACCETTO, corsa in catena dopo A-L |
| P6 — esiti di A-L | questa sessione | riconteggi di Claude e Codex, § 35.2, righe D |
| P7 — sintesi | questa sessione | dopo A-T-V e i suoi riconteggi e dopo P4 (vedi «P4 → P7»); `SINTESI_AT_AL.md`, tabella unica del programma P7 |
| P8 — resoconto | questa sessione | D4 decisa: dopo P7, senza aspettare P10; entrambi i PDF, copia nella cartella del Desktop |
| P9 — bibliografia | questa sessione | in parallelo, priorità bassa |
| P10a | questa sessione | dopo P7 e i riconteggi della catena; **Codex propone** la specifica dei predittori, Claude la rivede; sempre eseguito |
| P10b | questa sessione | **Claude propone**, Codex rivede; si salta solo se P7 documenta una calibrazione equivalente di Λ₂₁ sullo stesso campione HMI 03 e con lo stesso disegno |
| P10c | questa sessione | **Claude propone**, Codex rivede; sempre eseguito (programma § 7, rev. 7) |

Gli esiti di P10 entrano in un addendum datato e versionato a P7 e P8, che distingue per ciascun passo «completato» da «fermato» (con
il motivo d'arresto, per esempio «non calibrato» o «non decidibile per potenza» in P10b).

**Catena (programma §§ 2 e 5).** S5 → A-T → A-L → A-T-V, una corsa pesante alla volta. A-L parte solo con: protocollo e codice
congelati dopo ACCETTO; A-T terminato con codice 0 (riga «A-T terminato con codice 0» in `at_corsa.log`); `RUN_RECEIPT_AT.json`
presente e impronte dei prodotti verificate contro i file; nessuna riga d'arresto nel log di A-T; lock di S5 acquisito e tenuto per
tutta la corsa. A-T-V alle stesse condizioni rispetto ad A-L (codice d'uscita 0, ricevuta e impronte, nessun arresto, lock S5). Se il
predecessore è già finito al congelamento, la corsa parte subito alle stesse condizioni. Le unità di corsa si armano con uno script
sul modello di `at_attende_s5.sh` che verifica queste condizioni dopo aver acquisito il lock e scrive il codice d'uscita nel proprio
log. **Durante S5, P2 e P3 usano in tutto un solo processo aggiuntivo** (mai due prove contemporanee). Se un anello fallisce
(S5 senza `S5_DONE` e unità ferma, A-T o A-L con codice ≠ 0 o senza ricevuta), registra esito e diagnosi in STATO.md prima di
sbloccare qualunque passo successivo; gli anelli a valle restano fermi; un errore di S5 spetta all'altra sessione (P4).

**P4 → P7.** P7 parte solo quando lo STATO.md dell'altra sessione registra la chiusura dei riconteggi di S5 con ACCETTO di Codex e i
prodotti esistono (riepiloghi di S5 e commit). Se l'altra sessione si ferma (`reviews/AUTONOMA_20261224/FERMO_PER_DECISIONE` o
`FINITO`) senza quella chiusura, scrivilo in `DECISIONI_PER_GIANLUCA.md` e prosegui con i passi indipendenti.

**Decisioni di Gianluca (§ 3 del programma).** D1 dopo P7; D2 dopo P7–P8; D3 quando A-T, A-L o A-T-V danno un favore calibrato o un τ
identificato; ogni cambio di dati o di programma appena emerge. Non fermarti subito: scrivi la domanda con le opzioni in
`DECISIONI_PER_GIANLUCA.md` (data, passo, opzioni, raccomandazione) e prosegui con i passi che non ne dipendono. Scrivi
`FERMO_PER_DECISIONE` solo quando nessun passo restante può andare avanti senza la decisione.

**Attese.** Quando l'unico passo possibile è attendere una corsa o l'altra sessione:
1. scrivi `ATTESA_CONDIZIONI` (una condizione per riga; vale la prima che si verifica):
   `file <percorso>` · `inattiva <unità>` · `riga <file> <n0> <inode> <regex>` con n0 = `wc -l < file` e inode = `stat -c %d:%i file` (oppure `-` se il file non esiste)
   **al momento della registrazione**; l'ultima riga può anche non avere l'a capo;
   includi sempre anche le condizioni d'errore di **ogni** anello ancora pendente (per esempio `inattiva bl-s5-continuo`,
   `riga results/EQ8_SSN/S5_LONG/NIGHT_STATUS <n0> <inode> errore|mi fermo|fallit`, `inattiva bl-at-corsa`);
2. `u=bl-claude-at-attesa-$(date +%Y%m%d_%H%M%S); echo "$u" > reviews/AUTONOMA_20261224_AT/ATTESA_ID; touch reviews/AUTONOMA_20261224_AT/IN_ATTESA_CORSA`;
3. `systemd-run --user --unit="$u" --collect -p MemoryMax=12G -p MemorySwapMax=0 -E PATH="$HOME/.local/bin:/usr/bin:/bin" -E HOME="$HOME" /home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261224_AT/attesa_ripresa.sh "$u"`,
   poi verifica con `systemctl --user is-active "$u"` che l'unità sia attiva (altrimenti cancella `IN_ATTESA_CORSA` e registra
   l'errore); registra l'attesa in STATO.md e termina.
Alla ripresa (`avvia.sh` scrive il motivo in `MOTIVO_RIPRESA`): cancella `IN_ATTESA_CORSA`, leggi `MOTIVO_RIPRESA` e STATO.md,
riprendi dal passo interrotto. Se un'attesa resta senza processo, il sorvegliante (ogni 30 min) rilancia la sessione in modo
«recupero». Se Codex non ha crediti: attesa con un'unità temporizzata (`u=bl-claude-at-crediti-$(date +%Y%m%d_%H%M%S)`, scrivi `ATTESA_ID` = `$u` e `IN_ATTESA_CORSA`, poi `systemd-run --user
--unit="$u" --on-active=30min --collect ... avvia.sh recupero "$u" "crediti Codex"`; `recupero` agisce solo con quell'ID).

**Fine.** `FINITO` solo dopo l'addendum di P10 (P10c completato o fermato con motivo) con ACCETTO di Codex, P8 consegnato e P9
chiuso; aggiorna il calendario § 4 del programma con gli orari reali a ogni passo chiuso (modifica puntuale sotto lock).
