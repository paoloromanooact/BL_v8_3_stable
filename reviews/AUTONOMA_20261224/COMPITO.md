# Compito della sessione Claude autonoma del 24/12/2026: D3-R2 (calibrazione del metodo di fit di D3-R)

Avviata dalla catena `bl-claude-24dic-catena` **appena finiscono la diagnosi notturna e la sessione serale** (Gianluca, 23/12:
«fai tutto in sequenza invece di lasciare stacchi»); sorvegliante `bl-sorveglia-24dic` ogni 30 min, rilancia solo dopo un limite
d'uso. **Niente attese a orario fisso:** ogni passo parte appena il precedente è chiuso. Gianluca ha chiuso la sessione interattiva il 23/12 alle 18:10 chiedendo di «procedere in
automatico». Nessuno risponde a domande: documenta tutto in `reviews/AUTONOMA_20261224/STATO.md`.

## Regole permanenti (non negoziabili)

- Rispondi e scrivi **sempre in italiano** (commenti nel codice e messaggi di commit possono essere in inglese).
- **Codex non usa mai Git**, nemmeno in sola lettura: ogni prompt per Codex inizia con «Regola permanente: non eseguire comandi
  Git né usare strumenti Git, nemmeno in sola lettura. Lavori solo su file e risultati locali.» Git (commit e push, mai force)
  spetta a Claude.
- **Revisione mutua con Codex** per ogni protocollo, codice, riconteggio e testo: `bash reviews/AUTONOMA_20261224/codex_round.sh NOME`
  (legge `PROMPT_CODEX_NOME.txt`, scrive `RISPOSTA_CODEX_NOME.txt`), fino ad ACCETTO. **Se Codex non ha crediti** (out of credits,
  usage limit): **aspetta Codex** (Gianluca, 23/12: le revisioni si fanno appena Codex è disponibile): crea
  `IN_ATTESA_CORSA`, programma la tua ripresa fra 30 minuti con un'unità systemd temporizzata e termina; alla ripresa riprova.
  Solo se Codex è ancora assente alle 12:00 del 24/12 fai un'**autorevisione documentata** (`AUTOREVISIONE_CLAUDE_<NOME>.md`)
  e procedi, segnando in STATO.md che Codex dovrà verificare a posteriori.
- **Pre-registrazione:** ogni regola nuova in un protocollo nuovo, congelato (ricevuta SHA-256, semi registrati in
  `docs/SEED_REGISTRY.md`) prima di qualunque corsa; via permanente di Gianluca dopo l'ACCETTO di Codex (o l'autorevisione sopra).
- **Mai** toccare il repository MWO (`/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots`, sola lettura). Mai bozze di articolo.
- Corse lunghe solo di notte (avvio dalle 18:00, arresto entro le 09:00), mai due corse pesanti insieme; unità systemd con
  `MemoryMax=12G`, `MemorySwapMax=0`. Prima di ogni corsa lunga: selftest, prova breve, controllo delle risorse.
- Commit e push dopo ogni passo chiuso (`git push origin HEAD`, mai `git add -A`); i file `*.jsonl` di sessione non si committano.

## Contesto (leggi prima)

- `docs/PROGRAMMA_EQ8_NOTA_20261215.md` §§ 33, 34, 34.1; `docs/PROTOCOL_EQ8_D3.md` (D3-R, congelato); `scripts/eq8_d3_dynamo.py`
  (congelato: **non modificarlo**, si importa e si sostituisce a tempo di esecuzione come negli altri passi);
  `reviews/AUTONOMA_20261222_SERA/STATO.md` (fine: decisione di Gianluca del 23/12 17:55 ed esito dei riconteggi di D1).
- D1 di D3-R: «non calibrato» per un problema numerico del fit sui record simulati (27 fit falliti su 187 alle 17:45; nelle
  repliche fallite tutte le partenze di L-BFGS-B falliscono); fit osservato di M1 riuscito e stabile. **Il fit esplorativo di
  D3-R non è stato eseguito e non va eseguito**: D3-R2 deve restare alla cieca rispetto al confronto M1/M2 sui dati osservati.
- Diagnosi notturna su soli record sintetici: `scripts/eq8_d3r2_diagnosi.py`, unità `bl-d3r2-diagnosi`, risultati in
  `reviews/D3R2_DIAGNOSI_20261223/` (`DIAGNOSI_<r>.json`, `DIAGNOSI_RIEPILOGO.jsonl`, `diagnosi.log`, `STATO_DIAGNOSI`):
  11 repliche (8 fallite: 3 4 38 32 49 56 69 71; instabile: 16; riuscite: 0 1), rimedi S1 (partenza dal parametro generatore),
  S2 (successo rilassato: arresto anomalo accettato con punto ammissibile e verosimiglianza finita), S3 (16 partenze).

## Passi

0. **Stato.** Controlla `systemctl --user list-units --all 'bl-*'`, `reviews/D3R2_DIAGNOSI_20261223/STATO_DIAGNOSI`, la fine di
   STATO.md della sessione serale e `results/EQ8_D3/` (D1_ADEQUACY.json, D1_NON_PROCEDE). Se la diagnosi è ancora in corso,
   crea `IN_ATTESA_CORSA`, programma la tua ripresa con un'unità systemd che **attende la fine della corsa** (ciclo di attesa su
   `systemctl --user is-active`, come `catena.sh`) e ti rilancia subito dopo, e termina.
1. **Lettura della diagnosi.** Per ciascuna replica: perché falliscono le partenze (messaggio di L-BFGS-B, ammissibilità,
   violazione di ω, verosimiglianza), quali rimedi recuperano il fit e con quale log-verosimiglianza rispetto al parametro
   generatore; le 2 repliche riuscite servono da controllo (un rimedio non deve cambiarne il risultato). Scrivi la sintesi in
   `docs/EQ8_D3R2_DIAGNOSI.md` e falla rivedere a Codex. Se nessun rimedio funziona, registralo: D3-R resta «non calibrato»,
   chiudi D3 nel § 33 senza fit esplorativo e passa al punto 6.
2. **Protocollo D3-R2** (`docs/PROTOCOL_EQ8_D3R2_DRAFT.md`): cambia **solo il metodo di fit** secondo la diagnosi; modelli,
   legge delle osservazioni, statistiche d'adeguatezza, soglie, criteri, numero di repliche e sequenza D1 → D1b restano quelli di
   D3-R; nuovo intervallo di semi libero (verifica con grep su `scripts/` e `docs/`, registra al congelamento); il fit osservato
   di M1 si rifà con il nuovo metodo (solo M1, nessun M2). Dichiara che è una revisione post hoc del metodo decisa dopo D1 di
   D3-R su dati sintetici, senza lettura di fit osservati di M2. Codex fino ad ACCETTO.
3. **Codice** `scripts/eq8_d3r2_dynamo.py`: importa `eq8_d3_dynamo` senza modificarlo e sostituisce `fit` (e ciò che serve) a
   tempo di esecuzione; percorsi `results/EQ8_D3R2/`; selftest; prova a secco ridotta su record sintetici fuori da `results/`
   con semi di prova; timing per stimare D1. Codex sul codice fino ad ACCETTO.
4. **Congelamento** (ricevuta, semi registrati, copia congelata del protocollo con intestazione) e **avvio di D1 di D3-R2 subito**
   se si è nella finestra notturna (18:00–08:55) e la macchina è libera, altrimenti alle 18:00, con un'unità systemd (arresto alle
   08:55, ripresa per chiave la sera stessa alle 18:00, lock comune con D3). Se D1 procede, D1b nelle notti successive (precedenza su S5). Commit e push.
5. **S5** (congelato, timer `bl-s5-notte` armato): oggi la sua condizione aspetta il fit esplorativo di D3-R, che non si farà.
   Riallinea la condizione di `reviews/AUTONOMA_20261221/s5_notte.sh` a D3-R2 (S5 parte solo quando D3-R2 è chiuso: D1 non
   procede, o D1b concluso), con revisione di Codex; non far mai girare S5 insieme a D3-R2.
6. **Testi:** § 34.2 del programma (esito della diagnosi, D3-R2, calendario), riga D3 della tabella D se cambia, STATO.md.
   Commit e push. Pilota B<sub>φ</sub> (Codex, timer delle 09:30): se Codex chiede la revisione di Claude sulla specifica della nuova
   prova (file `PER_CLAUDE_*` in `reviews/PILOTA_BPHI_20261224/`), rivedila e rispondi con un file; non avviarla tu.
7. **In sequenza, senza stacchi:** con D1 di D3-R2 avviato, crea `IN_ATTESA_CORSA` e programma la tua ripresa **alla fine di D1**
   (unità che attende la fine della corsa e ti rilancia), poi termina. Alla ripresa: riconteggi di D1 (Claude e Codex), poi
   subito D1b se D1 procede (ripresa alla sua fine) oppure chiusura di D3-R2 (§ 33, tabella D), poi **S5** (condizione del timer
   riallineata al punto 5: parte da solo appena D3-R2 è chiuso), poi i riconteggi di S5 alla sua fine. Continua così finché il
   programma del § 34 non richiede una decisione di Gianluca (A-T, nuova famiglia, articolo): allora scrivi `FERMO_PER_DECISIONE`. Se resta una decisione che spetta a Gianluca, scrivila in
   `FERMO_PER_DECISIONE` con le opzioni e fermati.
