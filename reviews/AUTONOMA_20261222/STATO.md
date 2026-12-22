# Stato della sessione autonoma del 22/12

## Registro

- **15:25 — Claude (sessione interattiva):** preparati COMPITO.md, codex_round.sh, avvia.sh, sorveglia.sh. Fit esplorativo
  D-L in corso (unità `bl-dl-d2-esplorativo`, avviata alle 15:03). Pilota sulla scala degli errori copiato qui.
- **15:09 — Claude (sessione autonoma, avvio 1):** letto COMPITO, protocolli D-L rev. 6 e bozza M-AQ rev. 7, driver
  `eq8_d_dynamo.py` / `eq8_dl_dynamo.py`. Passo 1: corsa `bl-dl-d2-esplorativo` in corso (avviata 15:03), nessun prodotto.
  Intanto preparo il protocollo M-AQ (passo 2).
- **15:12 — Gianluca (riportato dalla sessione interattiva):** «mi raccomando revisionatevi mutuamente con codex sempre»: nessun passaggio (protocollo, codice, prova, congelamento, corsa, riconteggio, testo, commit) senza il giro con Codex e il suo verdetto.
- **15:13 — Claude:** analisi descrittiva dichiarata `curtosi_per_blocco.py/.out` (dispersione delle innovazioni di a
  molto diversa fra blocchi, più code pesanti dentro MWO_b0 e MDI; correzione del 15:30, dopo Codex: non «soprattutto»). Scritta la bozza `docs/PROTOCOL_EQ8_D_MAQ_DRAFT.md` rev. 1; round Codex `MAQ_PROT_R1` avviato.
  Intanto scrivo il codice M-AQ (`scripts/eq8_maq_filter.c`, `scripts/eq8_maq_dynamo.py`).
- **15:19 — Claude:** passo 1: corsa `bl-dl-d2-esplorativo` finita alle 15:15 senza errori (Λ_raw = 3,7·10⁻⁸, stabile con
  il secondo seme 1,4·10⁻⁸; M2 = M1 con q = r = 0; τ indefinito). Riconteggio di Claude: nessuna discordanza
  (`claude_riconteggio_dl_d2.py/.out`). Round Codex `DL_D2_RICONTEGGIO` avviato. Passo 2: Codex R1 sul protocollo M-AQ =
  MODIFICO (8 punti, semi da spostare a 44_700_000–44_799_999); preparo la rev. 2. Codice M-AQ scritto, selftest OK.
- **15:23 — Claude:** passo 1: Codex CONFERMO sul riconteggio D-L; § 29.1 e HANDOFF scritti, round `DL_D2_TESTO` in corso.
  Passo 2: Codex **ACCETTO** sulla rev. 2 del protocollo M-AQ (semi 44_700_000–44_799_999). Passo 3: D0 in corso in
  `/tmp/eq8_maq_d0` (cicli, rumore, profili, filtro a particelle fatti; recupero in corso); round codice `MAQ_CODICE_R1`.
- (orari corretti alle 15:26 con `date`: le prime voci erano state scritte con orari stimati in anticipo)
- **15:29 — Claude:** passo 1: Codex **ACCETTO** sul testo § 29.1 e HANDOFF al giro 2 (`RISPOSTA_CODEX_DL_D2_TESTO_R2.txt`);
  verdetto sul commit (`COMMIT_P1`): elenco approvato, due precisazioni recepite (messaggio, questa voce). Commit e push del
  passo 1. Passo 3: Codex MODIFICO sul codice al giro 1 (8 punti), correzioni fatte (divergenza dei punti sigma, riserva
  incompleta registrata, regime senza soglia 0,5, semi dedicati alla prova a secco 90_698_000/90_699_000, criterio congiunto
  locale con uguaglianza esatta delle costanti, riepilogo D1b locale con la regola dei due semi, degenerazioni sullo stesso
  record); selftest OK. D0: recupero ancora in corso.
- **15:30 — Claude:** passo 1 committato e pushato (`daaea8b`). Passo 3: prova a secco completa avviata (unità
  `bl-maq-dry1`, 13 processi, `/tmp/eq8_maq_dry1`, log `/tmp/eq8_maq_dry1.log`, semi fuori registro); D0 recupero ancora in
  corso; profili delle degenerazioni sullo stesso record rifatti con griglia di r più fine.
- **15:53 — Claude:** passo 3: Codex MODIFICO al giro 2 sul codice con un solo rilievo (conteggio della riserva
  incompleta in D1 e nei rifit di stabilità), corretto; registrata nella rev. 3 del protocollo la degenerazione parziale σ –
  s_u,a vista in D0. Prova a secco: D1 ridotto OK (riconteggio mio concorde), D1b ridotto in corso; recupero D0 1/4 fatto.
  Dopo la prova a secco: rifaccio i riepiloghi con il codice finale (ripresa per chiave), poi giro 3 con Codex, congelamento,
  corsa notturna.
- **16:45 — Claude:** prova a secco: D1b ridotto a 19/41 coppie (≈ 30 min per coppia in parallelo, tutte stabili finora);
  stima D1 + D1b reali ≈ 45–60 h (quattro notti): da decidere con Codex prima del congelamento. Script di riserva
  `scripts/eq8_maq_d2_exploratory.py` in bozza (passo 5, solo se D1 non passa; non usato).
- **17:34 — Claude:** prova a secco `/tmp/eq8_maq_dry1` finita senza errori (D1 20 record adeguato e calibrato; D1b 41
  coppie + 3 rifit, nessun fit fallito o instabile; «non calibrato» atteso con 3 record per famiglia); riepiloghi rifatti col
  codice finale; mio riconteggio di D1 concorde. D0 completo (recupero 4/4). Costo: ≈ 27 min per coppia in parallelo →
  D1 + D1b ≈ 45–60 h (quattro notti): proposta a Codex nel giro 3 (`MAQ_CODICE_R3`, in corso).
- **17:38 — Claude:** passo 3 chiuso: Codex MODIFICO al giro 3 (D0: q̂ = 0 in entrambi i record M2; script
  notturno con errore se la validazione D1b fallisce), recepito; **ACCETTO al giro 4** su codice, protocollo e sequenza di
  congelamento (deroga della quarta notte approvata). **M-AQ congelato:** `docs/PROTOCOL_EQ8_D_MAQ.md` rev. 3, ricevuta
  `results/EQ8_D_MAQ/FREEZE_MAQ.json` (verificata), semi 44_700_000–44_799_999 registrati (44_5… annotato da evitare). D0 e
  prova a secco copiati in `MAQ_D0/` e `MAQ_DRY1/`. **Passo 4:** timer `bl-maq-notte` (ogni giorno alle 18:00,
  RuntimeMaxSec 14 h 55 min → 08:55, MemoryMax 12G, MemorySwapMax 0) con `maq_notte.sh` (ripresa per chiave; stato in
  `results/EQ8_D_MAQ/NIGHT_STATUS`). Prima corsa stasera alle 18:00: D1 ≈ 2,5 h, poi D1b se D1 passa (≈ 4 notti in tutto).
  Script di riserva del passo 5 `scripts/eq8_maq_d2_exploratory.py` in bozza, non committato, non rivisto.
- **18:02 — Claude:** passo 4: corsa notturna partita alle 18:00:29 (unità `bl-maq-notte.service`, D1: fit osservato di
  M1 in corso). Passo 5 preparato in anticipo, solo per il caso «D1 non procede»: bozza `docs/EQ8_D_MAQ_D2_ESPLORATIVO.md` e
  `scripts/eq8_maq_d2_exploratory.py`, round Codex `MAQ_ESPL_R1`.
- **18:04 — Claude:** passo 5 preparato: Codex MODIFICO (3 punti) poi **ACCETTO** al giro 2 su
  `docs/EQ8_D_MAQ_D2_ESPLORATIVO.md` e `scripts/eq8_maq_d2_exploratory.py` (usati solo se D1 non procede). Commit della
  deviazione prima di qualunque corsa (round `COMMIT_P5`).
- **18:05 — Claude:** D1: fit osservato di M1 finito (ℓ = −2792,62, stabile, nessuna partenza fallita; bordi μ,
  λ_u,a, s_w,a, κ_b); 200 repliche in corso (fine attesa ≈ 20:30). Deviazione esplorativa committata (`5d28adf`).
- **19:23 — Claude:** D1 di M-AQ finito alle 19:22: **modello inadeguato** (Z = 7,14 contro 3,22), tappa calibrata (0
  fit falliti/instabili/sostituiti); `D1_NON_PROCEDE` creato dallo script, D1b non si esegue. Mio riconteggio: nessuna
  discordanza (`claude_riconteggio_maq_d1.out`). Round Codex `MAQ_D1_RICONTEGGIO` avviato. Passo 5: fit esplorativo
  avviato (unità `bl-maq-espl`, log `maq_d2_esplorativo.log`, prodotto `results/EQ8_D_MAQ_EXPLORATORY/`), deviazione
  committata prima (`5d28adf`).
- **19:31 — Claude:** Codex sul riconteggio di D1: numeri confermati, CORREGGO solo sulla lettura (recepito in
  `claude_riconteggio_maq_d1.out`). Fit esplorativo finito alle 19:31: Λ_raw = 5,2·10⁻⁸, stabile (6,6·10⁻⁸), M2 = M1 con
  r = 0, q = 0,0031, τ̂ interno 0. Mio riconteggio: nessuna discordanza. Round `MAQ_ESPL_RICONTEGGIO` avviato.
- **19:35 — Claude:** Codex CONFERMO sul fit esplorativo; testi (§ 30, voce aperta della tabella D, HANDOFF) scritti,
  Codex **ACCETTO** al primo giro. Timer `bl-maq-notte` fermato. Commit finale (round `COMMIT_FINALE`), poi FINITO.
- **19:36 — Claude:** Codex ACCETTO sul commit finale. Commit e push, poi `FINITO`. Compito completato: passi 1–6.
