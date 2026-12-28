# STATO della sessione autonoma P11

- **27/12/2026 sera — preparazione (sessione interattiva di Claude).** Piano P11 ACCETTO (Codex giro 2); P11a protocollo rev. 3
  ACCETTO (giro 3); P11b protocollo rev. 3 ACCETTO (giro 3); decisioni di Gianluca: modifica § 16 per P11c–d, accesso diagnostico in
  P11b; commit ffcca03 (pushato). Gianluca: «fate un programma che giri in automatico con Codex» → questa sessione autonoma.
- **Lettore di P11a:** `scripts/eq8_p11a.py` scritto da un agente della sessione interattiva (vedi la voce successiva per l'esito
  delle sue prove). Non è ancora stato rivisto da Claude né da Codex, non è congelato, non ha girato su results/.
- **27/12 ~17:00 — esito dell'agente sul lettore P11a** (`scripts/eq8_p11a.py`, file nuovo unico; nessun file esistente toccato;
  `results/EQ8_P11A/` non esiste). Selftest OK. Prova a secco completa (`dry --out /tmp/claude-1004/p11a_scratch/dryfull --limit 0`,
  30 s, 0,4 GB): riconteggi uguali ai valori salvati in tutti i disegni (P10b, A-T-V, A-L FINE, B1; soglia B1 nodo 4 C2 = 5,103261).
  `freeze`/`run` provati solo in sandbox /tmp (uscite identiche alla prova a secco; rifiuti corretti). Nessuna parte in
  NotImplementedError. **Dichiarare a Codex e nella ricevuta:** la prova a secco completa (sole repliche sintetiche, nessuna risposta
  osservata) è stata eseguita prima del congelamento; i numeri sono in /tmp e non sono esiti ufficiali.
  Scelte dichiarate dall'agente dove il protocollo non è esplicito (anche in `MDE_SUMMARY_P11A.json → declared_choices`): (1) α
  simultaneo della famiglia anche per Λ₁₀; (2) nodi G2 non realizzati di A-L = buchi, contano in m₂; (3) stabilità «incompleta» se
  dopo il nodo stabile non c'è nodo verificabile; (4) arresto storico P10b su C2, R1 e C2sp; (5) «verifiche insufficienti» per varianti
  B1, nodi periferici e curve B1 a c = 0,05/0,20; (6) Λ₁₀ in B1 solo dove esiste ver M0; (7) taglio ≤ 2009 variante (i) con la regola di
  fine di H6 impostando temporaneamente `H.END_DATE` (ripristinato), variante (ii) celle con centro ≤ 31/12/2009; (8)
  `A.S["theta"] = fixed_theta("hmi")`; (9) impronte anche di `python/sharpbl/{__init__,cycle,cycle_boundary,provenance}.py`.
  Diagnostica in processo figlio «spawn» (audit hook di eq8_al_bayes e modifiche di eq8_b1_mwo al runner). Chi importa lo script
  deve usare `PYTHONDONTWRITEBYTECODE=1`. **Queste scelte vanno sottoposte a Codex nella revisione del codice.**
- **Prossimo passo della sessione autonoma:** revisione del codice P11a (Claude, poi Codex fino ad ACCETTO) → copia congelata →
  freeze → run → riconteggi; in parallelo P11b-1.

## Sessione autonoma (avvio 27/12/2026 16:42, «primo avvio»)

- **16:45** — letti COMPITO.md, piano P11, requisito, decisioni, protocolli P11a rev. 3 e P11b rev. 3. Timer `bl-sorveglia-p11`
  attivo e punta a `reviews/AUTONOMA_20261227_P11/sorveglia.sh` (verificato). Macchina libera (carico 0,2; 15 GB disponibili).
  Modifica non registrata in `docs/PROTOCOL_EQ8_P11B_DRAFT.md`: solo l'intestazione (rev. 3, ACCETTO al giro 3), da committare.
  Passo in corso: **P11a, revisione del codice di Claude**.
- **16:46** — revisione di Claude del lettore P11a: nessuna obiezione bloccante (cr = floor(x) nel catalogo MWO, quindi centro =
  cr + 0,5 nella variante (ii)); `selftest` OK. Giro 1 di Codex sul codice lanciato (`PROMPT_CODEX_P11A_CODICE_R1.txt`).
  In parallelo due agenti: dimostrazione E1/H6 (→ `P11B1_EQUIVALENZA_E1_H6.md`, `scripts/eq8_p11b_bipoles.py`) e selettore P11b-1
  (→ `scripts/eq8_p11b.py`, prove solo in /tmp). Io: espansione dei semi per la fascia 874_000_000–874_999_999.
- **16:47–16:50 — P11a congelato ed eseguito.** Codex sul codice: MODIFICO al giro 1 (3 punti: controllo l/j delle righe proxy P10b,
  (b, k) = (0, 0) per mix/taud A-L, DECLARED_CHOICES e PRE_FREEZE nella ricevuta; applicati), **ACCETTO al giro 2**
  (`RISPOSTA_CODEX_P11A_CODICE_R2.txt`; conferma anche che le due varianti del taglio MWO coincidono perché l'ultima cella C2 ≤ 2009 è
  alla CR 2059). Copia congelata `docs/PROTOCOL_EQ8_P11A.md`; `freeze` → `results/EQ8_P11A/FREEZE_P11A.json` sha256 8d53547b…;
  corsa `bl-p11a-corsa` 36 s, success; RUN_RECEIPT sha256 3fe3abcc…; prodotti: MDE 9342b478…, NULLS d94c781e…, SUMMARY 933f3938…,
  DESIGN fbe74271…, B1_LAMBDA 9f616cdc…. Riconteggio indipendente di Codex lanciato (`PROMPT_CODEX_P11A_RICONTEGGIO_R1.txt`);
  riconteggio di Claude con script separato in corso. Espansione dei semi P11b scritta (`P11B_SEMI_ESPANSIONE.md`, nessuna collisione).
- **17:00–17:10 — P11a CHIUSO.** Riconteggio di Claude (`scripts/eq8_p11a_recount_claude.py`) 0 differenze; riconteggio
  indipendente di Codex **CONFERMO** (`RISPOSTA_CODEX_P11A_RICONTEGGIO_R1.txt`); testo degli esiti `ESITO_P11A.md`: Codex MODIFICO
  al giro 1 (punti 2–6 applicati), **ACCETTO al giro 2**. Esito: nessun MDE80 decisionale; HMI 03 C2 non decidibile per potenza.
- **17:05 — agente E1/H6 concluso:** `P11B1_EQUIVALENZA_E1_H6.md` + `scripts/eq8_p11b_bipoles.py` (17 controlli superati):
  equivalenza **non dimostrata** come fattore costante esatto (vale solo al primo ordine con k = 1, scarti fino a 0,7 % HMI e 1,5 %
  MWO su bipoli artificiali) → MDI non ammissibile per P11c salvo diverso parere di Codex. Da sottoporre a Codex nella revisione di P11b-1.
- **Analisi dei costi di P11b-3 (in corso):** misure su HMI: REML R1 0,125 s per valutazione (n = 1938), C2 0,10 s (Σ_C2 costruita
  da R1); Precomp 1441 nodi 2,5 s (R1), 0,23 s (C2). Con la procedura § 6 letterale (blocchi, G0+G1, alternanze REML su R1 in ogni
  replica) la stima è ~0,5 h per replica HMI e ~16 h per MWO R1 (n ≈ 5350): il pilota sarebbe fuori dal tetto di 48 h di diversi
  ordini di grandezza. Da documentare e discutere con Codex (revisione del § 6 prima del congelamento).
- **17:20 — P11b-1, codice del selettore** (`scripts/eq8_p11b.py`, agente; prova a secco /tmp/claude-p11b/dry1_review): HMI 03
  ammissibile; MWO ≤ 2009 ammissibile su C2 (519 celle, 37/37 addestramenti); MDI ARISE inammissibile (una sola cella del ciclo 24,
  addestramenti dei blocchi 3–5 sotto 100 celle; S_MDI/S_MWO = 0,006) → **scelta MWO** (anche indipendentemente dall'equivalenza).
  Riscontro con P11a: tagli (i), (ii) identici a DESIGN_P11A.csv. Punto aperto: rango R1 nell'ultimo addestramento MWO (ciclo 24
  parziale). Revisione di Codex lanciata (`PROMPT_CODEX_P11B1_CODICE_R1.txt`).
- **17:30 — costi di P11b-2/3** (`P11B_COSTI.md`): Woodbury su R1 (MWO 0,3 s per valutazione REML contro 5,5 s densa); procedura
  letterale del § 6 ≈ 4,5 h per replica MWO → ~1200 volte il tetto di 48 h; proposta di rev. 4 (ristima in C2 a forma chiusa per
  replica, scelta per blocchi solo su sottoinsieme, bande ridotte) inviata a Codex (`PROMPT_CODEX_P11B_COSTI_R1.txt`).
- **17:50 — P11b rev. 4.** Codex sui costi: MODIFICO con testi sostitutivi per §§ 4, 6, 7 (ristima REML in C2 a forma chiusa per
  replica con la famiglia scelta sul dato; bande con parametri di blocco osservati fissi, scenari 1–5 × M0/M1; controllo di stabilità
  descrittivo su 32 verifiche; 109 941 repliche con 7 scenari). Codex su P11b-1: MODIFICO (regola del rango R1 per addestramento,
  riscontro HMI nativo dopo il congelamento, NOAA ARISE non applicabile, cicli MDI da `cyc_m`, prove più severe) e ACCETTO del
  verdetto E1/H6 («non dimostrata», MDI inammissibile) con 4 correzioni di forma. Trascritto tutto in `docs/PROTOCOL_EQ8_P11B_DRAFT.md`
  (rev. 4); **Codex ACCETTO della trascrizione** (`RISPOSTA_CODEX_P11B_REV4_R1.txt`). Correzioni di codice affidate agli agenti
  autori (selettore; bipoli/dimostrazione). Decisione informativa D1 in `DECISIONI_PER_GIANLUCA.md`.
  Prossimo: modulo condiviso `scripts/eq8_p11_joint.py` (rumore G0/G1 R1 Woodbury e C2 forma chiusa, REML/addestramento, operatori
  fuori blocco, statistiche, Λ congiunti, generatori dei 13 scenari).
- **18:00** — commit eee264a (rev. 4 P11b). Agente del modulo congiunto avviato. Decisione **D2** scritta (rumore nelle repliche di
  P11c: raccomandazione A); serve prima del congelamento di P11c. Inizio bozza del protocollo P11c.
- **18:15** — bozza `docs/PROTOCOL_EQ8_P11C_DRAFT.md` rev. 1 (Claude) inviata a Codex (giro 1). In corso: agente selettore
  (correzioni P11b-1, freeze1/choose), agente bipoli (correzioni di forma E1/H6), agente modulo congiunto.
- **18:25** — dimostrazione E1/H6 rev. 2 (correzioni di Codex punti 5–6 applicate dall'agente): controesempio in testa
  (G(δ) = 1,001270 a 10°, 1,005095 a 20°), originali obbligatori nello script con impronte (sha256 857db81e…), 19/19 controlli superati.
  Verdetto invariato: non dimostrata, MDI inammissibile. Da far riscontrare a Codex insieme al codice P11b-1 (giro 2).
- **18:35** — selettore P11b-1 corretto (agente): regola R1 per addestramento (MWO 5349/5355 predizioni R1, blocco 36 ridotto, 0/6),
  freeze1/choose implementati e provati in /tmp; scelta MWO. Giro 2 di Codex lanciato (`PROMPT_CODEX_P11B1_CODICE_R2.txt`).
- **18:50** — P11c: Codex MODIFICO al giro 1 (11 punti con testi); rev. 2 scritta (testi di Codex integrali + reticolo comune di 205
  verità per le inversioni, matrice delle nulle 17/6, miscele 18 combinazioni, semi 875 M, costo ~216 000 repliche ≈ 45 h); giro 2 lanciato.
- **17:18–17:25 (ora reale; le ore precedenti in questo file erano stimate in eccesso di ~1 h) — P11b-1 CHIUSO.** Codex ACCETTO al
  giro 2 su selettore e dimostrazione E1/H6 rev. 2. Protocollo P11b rev. 4 congelato: `docs/PROTOCOL_EQ8_P11B.md`. Primo `freeze1`
  (17:19) fermato dopo i prodotti e prima della ricevuta (guardia di lettura sui prodotti in results/): prodotti spostati in
  /tmp/claude-p11b/freeze_tentativo1_fallito; correzione di una riga (`allow` dei prodotti) **ACCETTO di Codex al giro 3**;
  `freeze1` ripetuto alle 17:20: `results/EQ8_P11B/FREEZE_P11B1.json` sha256 1ef6f15e…; CHOICE 4550e846…, DESIGN 5e0ea140…,
  FOLDS 338d94a4…, MATCH_AUDIT 29521ba4…, MEMBERS 2cbd392e…; `choose`: **MWO** («MWO ammissibile, MDI non ammissibile»).
  Riscontro HMI a pesi nativi (`P11A_NATIVE_HMI.json`): **match True** (n = 255, Q = 1,5100322605e-12 = P11a). Nota: il sottocomando
  congelato non metteva il generatore E-b nella lista positiva prima dell'impronta: eseguito importando il modulo congelato e
  aggiungendo solo `allow(GENERATOR_EB)` (script invariato, impronta verificata); dichiarato.

## Ripresa 27/12/2026 21:05 (rilancio del sorvegliante dopo il limite d'uso; sessioni 18:05, 19:05, 20:05 terminate subito per limite)

- **21:05** — `IN_ATTESA_CORSA` assente. Stato verificato con Git: ultimo commit 9971023 (P11b-1 congelato, P11c rev. 2). Non committati:
  `scripts/eq8_p11_joint.py` (modulo congiunto, agente interrotto alle 17:27), `RISPOSTA_CODEX_P11C_PROTOCOLLO_R2.txt` (Codex
  **MODIFICO al giro 2** su P11c, 10 punti: soglia/p di Λ, reticolo 201 verità e fibre, 500 calibrazioni e verifica di copertura, O2 e
  HMI sola con 28 coppie di confine, nulle 21/6, alternative/O3, miscele ed etichette, semi 875 M a intervalli contigui, costo sul
  manifest). Selftest del modulo congiunto (MEMBERS congelato): **2 controlli falliti** (`joint_strong_M2_recovered` sul giocattolo,
  `real_designs_dense_vs_fast` NaN su MWO R1); `MEMBERS_DEFAULT` punta ancora a /tmp.
- **21:15** — due agenti: (1) completamento del modulo congiunto + driver del pilota `scripts/eq8_p11b3_pilot.py` (timing, run a
  lotti con tetto 48 h, summarize, freeze); (2) driver della diagnosi P11b-2 `scripts/eq8_p11b2_diag.py` (processo isolato, ACCESS.json,
  solo aggregati in uscita, GeneratorParams privato). Nessuna risposta osservata letta. Io: P11c rev. 3 sui punti del giro 2.
  Prossimo: revisione di Claude dei due driver → Codex fino ad ACCETTO → congelamento P11b-2/3 (FREEZE_P11B2) → `run` diagnosi.
- **21:30 — P11c rev. 3 (bozza) ACCETTO di Codex al giro 3** (`RISPOSTA_CODEX_P11C_PROTOCOLLO_R3.txt`): testi del giro 2 (punti 2–10)
  trascritti integralmente; 201 verità di base, 21 nulle Λ₂₁ / 6 M0 Λ₁₀, soglia 990°/999, semi 875 M a intervalli contigui, costo
  da rimisurare sul manifest. **Congelamento sospeso** fino a: D2 di Gianluca, doppio riscontro e revisione di P11b, costo sul
  manifest espanso, ACCETTO sul codice P11c, controllo indipendente di Codex. Riscontro dei semi 874 M di Codex in corso.
- **21:45 — semi P11b.** Riscontro indipendente di Codex (`RISPOSTA_CODEX_P11B_SEMI_R1.txt`): formula iniettiva (378 811 chiavi,
  massimo 874_990_999), nessuna collisione con prenotazioni; tre difetti nel modulo congiunto (preparazione artificiale con f = 1 invece
  di f = 0, `streams` senza controllo di fascia, SeedSequence da intero estratto in [0, 2⁶²)) → inoltrati all'agente del modulo;
  due script BQ con basi libere (`bq_cv_psi_smc.py`, `bq_full_posterior.py`) → risolti con riserva esplicita e divieto nel registro
  (nota 7). Riserva 874 M e prenotazione 875 M scritte in `docs/SEED_REGISTRY.md` (prima del primo lancio). Da far confermare a
  Codex insieme alla revisione del codice P11b-2/3.

## Ripresa 28/12/2026 ~10:15 (rilancio manuale di Claude interattivo, su richiesta di Gianluca)

- La sessione del 27/12 21:05 ha chiuso il turno alle ~21:20 mentre due sotto-agenti lavoravano (modulo congiunto + pilota
  P11b-3; driver diagnosi P11b-2): sono stati interrotti alla chiusura del processo. Il sorvegliante ha scritto FERMO (21:35)
  non vedendo un limite d'uso; archiviato come `FERMO_PER_DECISIONE_20261228_101522`.
- **D2 decisa da Gianluca: opzione A** (vedi `DECISIONI_PER_GIANLUCA.md`). Il congelamento di P11c resta subordinato agli altri
  prerequisiti già elencati (doppio riscontro e revisione di P11b, costo sul manifest, ACCETTO sul codice, controllo di Codex).
- **Regola aggiunta (Claude interattivo):** non terminare mai il turno mentre ci sono sotto-agenti in esecuzione: attendi le loro
  notifiche; se l'attesa è lunga, lavora in primo piano o usa `IN_ATTESA_CORSA` con ripresa programmata. Verifica prima lo stato
  dei file lasciati a metà (`scripts/eq8_p11_joint.py`, `scripts/eq8_p11b3_pilot.py`, `scripts/eq8_p11b2_diag.py`).

## Sessione autonoma 28/12/2026 10:15 («primo avvio» dopo la ripresa manuale)

- **10:20** — `IN_ATTESA_CORSA` assente; ultimo commit bfb87da. Verifica dei file lasciati a metà: `scripts/eq8_p11_joint.py`
  **selftest OK** (tutti i controlli, compresi `joint_strong_M2_recovered` e `real_designs_dense_vs_fast_le_1e-8`; 29 s;
  `MEMBERS_DEFAULT` = `results/EQ8_P11B/MEMBERS.csv`). `scripts/eq8_p11b2_diag.py`: selftest **fallisce** (interfaccia
  disallineata: scrive npz, il modulo congiunto legge JSON `P11B_GENERATOR_PARAMS_V1` con impronta attesa).
  `scripts/eq8_p11b3_pilot.py`: **assente**. Due agenti: (1) allineamento e completamento del driver P11b-2 (selftest, dry con
  risposte artificiali); (2) driver del pilota P11b-3 (selftest, prova breve di timing in /tmp, proiezione del costo). Nessuno
  dei due legge risposte osservate né modifica il modulo congiunto. Io: revisione di Claude del modulo congiunto contro P11b §§ 4–7,
  poi giro 1 di Codex sul modulo.
- **10:24 — Codex sul modulo congiunto, giro 1: MODIFICO** (`RISPOSTA_CODEX_P11B_JOINT_CODICE_R1.txt`, 6 bloccanti + 3). Punto 1
  (perimetro): il file privato dei generatori avrebbe esportato beta_num, c_m1 (stima osservata di c!) e residui individuali,
  vietati dal § 1 passo 2. Soluzione di Claude dentro il protocollo: file `P11B_NOISE_PARAMS_V2` con soli parametri del rumore,
  adozione, aggregati e `mean_sha256`; la parte di media si ricalcola nel processo isolato (`attach_mean` → `observed_mean_part`,
  ultimo passo di `train_m1` a rumore fissato) con verifica d'impronta; il pilota genera le repliche nel processo isolato. Punti 2–9
  applicati (τ comuni con M2x: 381 τ, ~16 600 nodi per catalogo, profilo ~3,3 s a replica; parità e bordi in joint_lambda; coppie al
  taglio; bande; MEMBERS senza cache e riscontro diretto con DESIGN/FOLDS; semi interi; adozione a conteggio intero). Selftest OK
  (61 controlli). Agenti informati della nuova interfaccia. Giro 2 di Codex lanciato (diff in `DIFF_P11B_JOINT_R1_R2.diff`).
- **10:36–10:45 — modulo congiunto ACCETTO di Codex al giro 3.** Giro 2: MODIFICO (1 punto: rifiuto ricorsivo della parte di media
  annidata e caricamento dagli stessi byte verificati; accettata la separazione rumore/media senza revisione del perimetro, con
  rilettura registrata in ACCESS.json e ricostruzione nel processo isolato). Testo trascritto; selftest OK (62 controlli, 186 s);
  **giro 3 ACCETTO** (`RISPOSTA_CODEX_P11B_JOINT_CODICE_R3.txt`). sha256 del modulo accettato: cd6f4d9d9490fae7…
  (si congela con FREEZE_P11B2 insieme ai driver). In attesa dei due agenti (driver P11b-2 e P11b-3).
- **11:00–11:35 — driver completi.** P11b-2 (`scripts/eq8_p11b2_diag.py`): selftest 51/51; dry con risposte artificiali sui
  disegni reali 22,5 min (8 processi), 106 fit convergenti, 77 coordinate di banda; stress del § 5 richiesti per ragioni strutturali.
  P11b-3 (`scripts/eq8_p11b3_pilot.py`, nuovo): selftest 33/33; prova di timing in /tmp (8 processi, macchina carica) ~30 s per
  replica → 60,4 h proiettate per sette scenari (pessimistica: a macchina scarica la ristima C2 MWO costa 2,1/4,6 s G0/G1; a un
  processo ~9 s per replica → ~23–30 h a 12 processi). Decide il timing ufficiale. Modifica al modulo dopo l'ACCETTO: profilo a
  blocchi anche con XN memorizzato (identico bit per bit; da far vedere a Codex con i driver). Revisione di Claude dei due driver:
  nessuna obiezione bloccante. Ritocchi in corso (agenti): TIMING ufficiale improntato in ACCESS.json prima di aprire y; uso diretto
  di jd.profile nel pilota. Prossimo: giro 1 di Codex sui due driver (`PROMPT_CODEX_P11B23_DRIVER_R1.txt`).
- **11:45–12:00 — Codex sui driver, giro 1** (`RISPOSTA_CODEX_P11B23_DRIVER_R1.txt`): profilo a blocchi del modulo **ACCETTO**;
  diag **MODIFICO** (bloccante: messaggio d'errore con c_m1 nel log del figlio; timing più severo; nota dei prodotti al taglio;
  concorda con il ciclo 24 «possibile»); pilota **MODIFICO** (bloccanti: proceed deve richiedere bande e dipendenza; provenienza del
  timing e arresto senza sostituzione; freeze3 contro la ricevuta conclusa di P11b-2; poi controllo numerico sulla griglia più fine,
  scadenza cumulativa, contenuti di STATUS/NUMERIC). Correzioni affidate agli agenti autori con i testi esatti.

- **28/12 15:03 — PAUSA (Gianluca):** prima lo studio del quenching dinamico locale (sessione interattiva), poi P11. Timer `bl-sorveglia-p11` fermato; nessun passo P11 interrotto a metà (sessione ferma per limite d'uso dalle 14:35). Riprendere ricreando il timer transitorio (rimosso all'arresto): `systemd-run --user --unit=bl-sorveglia-p11 --on-calendar='*:05,35' /bin/bash /home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261227_P11/sorveglia.sh`.
