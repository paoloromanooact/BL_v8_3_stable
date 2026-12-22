# Compito della sessione Claude autonoma (22/12/2026): fit esplorativo D-L, poi M-AQ con legge delle osservazioni estesa e suo fit

Gianluca (22/12, sessione interattiva): «committa i risultati D1 e fai pulizia. fai il fit ora e poi fai il modello
alternativo M-AQ revisionandoti mutuamente con codex e poi eseguilo. e poi puoi fare il fit anche con questo modello»;
scelta per M-AQ: **«Legge estesa»** della legge delle osservazioni (vedi sotto); «puoi procedere in autonomia revisionandoti
sempre in qualsiasi passaggio con codex». Sei una sessione autonoma: nessuno risponde a domande; documenta tutto in STATO.md.

## Già fatto dalla sessione interattiva (non rifare)
- `bdd419c`: prodotti di D1 di D-L e riepiloghi di S2 committati. Pulizia: timer `bl-sorveglia-sera` fermato, unità fallite
  azzerate.
- `7b2c26b`: deviazione esplorativa `docs/EQ8_D_L_D2_ESPLORATIVO_20261222.md` + `scripts/eq8_dl_d2_exploratory.py` (Codex
  MODIFICO poi ACCETTO, `reviews/REVISIONE_MUTUA_EQ8_20261222/`). Corsa avviata alle 15:03 come unità
  `bl-dl-d2-esplorativo` (log `reviews/REVISIONE_MUTUA_EQ8_20261222/dl_d2_esplorativo.log`, prodotto
  `results/EQ8_D_L_EXPLORATORY/D2_EXPLORATORY.json`).
- Pilota dichiarato, non cieco (`pilota_scala_errori.py` / `.out` in questa cartella e in REVISIONE_MUTUA_EQ8_20261222): al
  fit M1 di D1, scalando gli sd di osservazione di a (κ_a, solo magnetogrammi) e di b (κ_b): ℓ sale da −3325 a ≈ −3010 con
  κ_a ≈ 0,35 e κ_b ≈ 0,8; acf1 delle innovazioni di a scende da 0,41 a 0,07, sd delle innovazioni di b torna ≈ 1; **ma la
  curtosi delle innovazioni di a cresce (8 → 11)**: le code pesanti restano. Gli sd esterni di a (minimo 0,1495) e σ_b = 1,503
  sembrano sovrastimati e trattati come rumore bianco.

## Passi (revisione mutua con Codex a OGNI passaggio: protocollo, codice, prove, riconteggi, testi)
1. **Fit esplorativo D-L.** Attendi la fine di `bl-dl-d2-esplorativo` (controlla ogni 5 minuti; se fallisce, registra la causa,
   non rilanciare a mano senza Codex). Riconteggio di Codex (CONFERMO/CORREGGO) e tuo indipendente. Testo: programma
   `docs/PROGRAMMA_EQ8_NOTA_20261215.md` nuovo § 29.1 (deviazione esplorativa, Λ_raw/2, stabilità, AIC/BIC descrittivi, τ
   solo interno, regole di lettura della deviazione), HANDOFF; Codex fino ad ACCETTO; commit e push (anche i file del pilota).
2. **M-AQ, protocollo autonomo** `docs/PROTOCOL_EQ8_D_MAQ_DRAFT.md` → congelato come `docs/PROTOCOL_EQ8_D_MAQ.md`.
   Base: §§ 0–2 e 3–9 di `docs/PROTOCOL_EQ8_D_DYNAMO_DRAFT.md` (rev. 7, M-AQ come chiusura secondaria, dichiarata diversa
   dalla nota) con **tutte le lezioni di D-L** (`docs/PROTOCOL_EQ8_D_L.md` rev. 6: convenzione di segno verificata sul
   sintetico, ammissibilità a partenze e punti d'arrivo, ripartenze strutturate, rumore di processo, Λ < −1, stop su fit
   osservato instabile, ripresa notturna per chiave, punti del MODIFICO R5 di Codex su M-AQ in
   `reviews/AUTONOMA_20261221/RISPOSTA_CODEX_D_R5.txt`). **Legge delle osservazioni estesa (scelta di Gianluca):** fattori di
   scala liberi degli sd di osservazione (almeno κ_b per σ_b e κ_a per gli sd dei magnetogrammi; facole a parte o con κ
   proprio: decidi con Codex), limiti dei tempi OU delle discrepanze allargati, eventuale persistenza breve (AR(1)/OU a scala
   di CR) dell'errore di a; si applicano a M1 e M2 allo stesso modo. Affronta esplicitamente la **curtosi** delle innovazioni
   di a (origine per blocco strumentale, da guardare in modo descrittivo e dichiarato; possibili rimedi compatibili col
   filtro, p. es. κ per blocco) e concorda con Codex; **non togliere statistiche dal criterio d'adeguatezza** per farlo
   passare. Dichiara che il protocollo è **non cieco** (scritto dopo D1 di D-L e dopo il pilota) e post hoc.
   Semi: blocco 44_500_000–44_599_999 previsto dalla bozza; verifica che sia libero in `docs/SEED_REGISTRY.md` e registralo
   al congelamento (se occupato, scegli con Codex un blocco libero).
3. **Codice M-AQ in file NUOVI** `scripts/eq8_maq_dynamo.py` e `scripts/eq8_maq_filter.c` (partendo da `eq8_d_dynamo.py` e
   `eq8_d_filter.c`): **non modificare** `scripts/eq8_d_dynamo.py`, `scripts/eq8_d_filter.c`, `scripts/eq8_dl_*`: le loro
   impronte sono nella ricevuta congelata di D-L. Selftest, verifiche D0 sui sintetici (recupero con i nuovi parametri di
   osservazione, M1 = M2 con r = 0, passo dimezzato, cicli/regimi, costo), prova a secco completa fuori da `results/`;
   revisione del codice con Codex fino ad ACCETTO; poi congelamento (ricevuta) e commit.
4. **Corsa M-AQ:** D1 (+ D1b se D1 passa) come corsa lunga **solo fra le 18:00 e le 08:55** (unità systemd con
   `MemoryMax=12G -p MemorySwapMax=0`, ripresa per chiave su più notti come `reviews/AUTONOMA_20261221_SERA/dl_notte.sh`); di
   giorno solo prove brevi. Riconteggi di Codex e tuoi dopo ogni tappa osservativa.
5. **Fit di M-AQ:** se D1 e D1b passano, D2 come da protocollo (e D3 solo se «rilevata»). Se D1 non passa, il fit osservato
   M1/M2 di M-AQ si fa come **deviazione esplorativa dichiarata prima della corsa**, come oggi per D-L (documento, script
   separato, Codex ACCETTO, stesse regole di lettura: Λ non è un test, τ non pubblicabile, esiti del protocollo invariati).
6. **Testi:** programma § 30 (M-AQ), voce aperta della tabella D, HANDOFF; Codex fino ad ACCETTO; commit e push.
   Poi crea `reviews/AUTONOMA_20261222/FINITO`.

## Regole
- **Gianluca, 22/12 (ribadito): «mi raccomando revisionatevi mutuamente con codex sempre».** Nessun passaggio senza giro con Codex.
- **Revisione mutua con Codex a ogni passo:** `bash reviews/AUTONOMA_20261222/codex_round.sh NOME` (prompt in
  `reviews/AUTONOMA_20261222/PROMPT_CODEX_NOME.txt`). Ogni prompt inizia con «Regola permanente: non eseguire comandi Git né
  usare strumenti Git, nemmeno in sola lettura. Lavori solo su file e risultati locali. Rispondi in italiano, breve.» e chiede
  la prima riga esatta «VERDETTO: …». Nessun congelamento senza ACCETTO; anche tu rivedi criticamente ciò che scrive Codex.
- **Crediti o limiti esauriti** (Gianluca, 21/12: «se finiscono i crediti a te o codex, aspettate che tornino per ripartire»):
  se Codex risponde con un errore di crediti o di limite, NON procedere senza di lui: registra l'ora in STATO.md, aspetta 30
  minuti e riprova lo stesso round. Se si interrompe la sessione Claude, un sorvegliante la rilancia ogni 30 minuti: all'avvio
  **leggi STATO.md e riprendi dal passo interrotto**, senza rifare ciò che è committato e senza rilanciare corse finite o in
  corso (`systemctl --user list-units 'bl-*'` e i file prodotti).
- Prima di ogni corsa lunga: controllo statico dei nomi, prova breve, risorse (mai due corse pesanti insieme); mai committare
  codice non provato. Aggiorna STATO.md prima e dopo ogni corsa.
- SIGNED solo come dato, mai per calibrare. Letture neutre (intervalli con lo zero, niente «limite» o affermazioni causali);
  nessuna bozza di articolo. Nessun passo che risponda fra anni.
- Italiano nei documenti; commit in inglese con `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`; commit e push dopo
  ogni pezzo, solo i file tuoi, mai `git add -A`, nessun force-push o reset. Repo MWO: sola lettura.
- Errore che non sai risolvere secondo le regole: crea `reviews/AUTONOMA_20261222/FERMO_PER_DECISIONE` con il motivo e
  fermati. A lavoro finito: `reviews/AUTONOMA_20261222/FINITO`. In entrambi i casi il sorvegliante non rilancia.
