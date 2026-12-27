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
