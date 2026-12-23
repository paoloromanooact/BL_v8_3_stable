# Compito della sessione Claude autonoma (22/12/2026 sera): chiusura di D, punti restanti della nota, terza famiglia

> **23/12 17:55 — DECISIONE DI GIANLUCA:** si prova a calibrare D3-R (D3-R2). **NON eseguire il fit esplorativo di D3-R.** Vedi la sezione finale di `STATO.md`.

Gianluca (22/12, 19:50, sessione interattiva), dopo aver letto gli esiti di D-L e M-AQ: «Chiudi D, passa ai punti della
nota di 5 pagine che restano e poi apri una terza famiglia di modelli. revisionati sempre con codex mutuamente».
Sei una sessione autonoma: nessuno risponde a domande; documenta tutto in `reviews/AUTONOMA_20261222_SERA/STATO.md`
(crealo all'avvio). Leggi prima `AGENTS.md` (scopo: tutti i punti della nota `docs/sharp_bl_diagnostics.pdf`, in
particolare eq. 8 nelle due forme e τ), `docs/HANDOFF.md`, il programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` (§§ 23,
27–30) e la tabella `docs/TABELLA_D_EQ8_NOTA_BOZZA_20261216.md`.

## Stato di partenza (non rifare)
- Sessione `AUTONOMA_20261222` finita (FINITO, push `ee91378`). D-L (§ 29) e M-AQ (§ 30) sono entrambi **inadeguati in
  D1** (D-L Z = 23,44 contro 3,39, non calibrato; M-AQ Z = 7,14 contro 3,22, calibrato); D1b non eseguito; τ non stimato.
  Fit esplorativi (deviazioni dichiarate): in entrambi l'ottimo di M2 coincide con M1 (D-L q = r = 0; M-AQ r = 0,
  q = 0,0031). Discrepanze residue di M-AQ: curtosi delle innovazioni di a (1,15) e di b (0,68), autocorrelazione a 1 CR
  delle innovazioni di a (0,088); per blocco curtosi alta in MWO_b0, MWO_b1, MDI.
- Nessuna corsa attiva o programmata. Codice e ricevute di D-L e M-AQ congelati: **non modificare** `scripts/eq8_d_*`,
  `scripts/eq8_dl_*`, `scripts/eq8_maq_*` né i loro protocolli.

## Passi (revisione mutua con Codex a OGNI passaggio: inventario, protocolli, codice, prove, riconteggi, testi, commit)

1. **Chiusura di D (decisione di Gianluca).** Nuovo § 31 del programma: il fit di dinamo D nelle due famiglie eseguite
   (D-L, chiusura primaria letterale; M-AQ, chiusura secondaria) è **chiuso**: entrambe inadeguate in D1, nessun confronto
   protocollare fra le forme, τ non stimato; i fit esplorativi non mostrano un miglioramento di M2 su M1 (Λ non è un test).
   Riga/voce della tabella D del fit di dinamo da «aperta» a «chiusa» con l'esito finale, lettura neutra (nessuna
   affermazione su eq. 8 oltre ciò che i protocolli consentono). Precisa che la terza famiglia (passo 3) è un'estensione
   nuova e separata, che non riapre gli esiti di D-L e M-AQ. HANDOFF aggiornato. Codex fino ad ACCETTO; commit e push.

2. **Punti della nota che restano.** Tutte le sezioni hanno una riga in D, ma molte righe sono ancora «bozza» e alcune
   previsioni sono «aperte». Fai con Codex un **inventario scritto** (`reviews/AUTONOMA_20261222_SERA/INVENTARIO_NOTA.md`):
   per ogni riga in stato «bozza» o con esito «aperto/aperta», classifica
   (a) già risolta: serve solo verificare il testo contro i prodotti e portarla a «concordato» con Codex;
   (b) affrontabile con i dati già sul PC in giorni (mai passi che rispondono fra anni): protocollo congelato dopo l'ACCETTO
       di Codex, corsa (lunga solo di notte), riconteggi indipendenti di Codex e tuo, riga D;
   (c) non affrontabile: limite concreto dei dati, scritto nella riga.
   Controlla in particolare se le righe con sola fonte B (§ 7.2 test 2 sulle fasi, eq. 20; § 7.4 test 4 sull'efficienza
   emisferica, eq. 22; previsioni 2 e 4 del § 11) rispondono davvero alla forma letterale della nota, e le righe di §§ 4–5
   (eq. 11, 12, 14). Ordine: prima ciò che tocca eq. (8) e τ, poi test e previsioni, poi le scelte pratiche (§ 9).
   **Solo ciò che è nella nota** (Gianluca, 21/12): prima HMI, § 8 come complemento; SSN solo nelle eccezioni già
   autorizzate (definizione T = ±√SSN della nota). Alla fine: tabella D con ogni riga «concordato» o con il motivo di non
   decidibilità; nuovo § 32 del programma; HANDOFF; Codex fino ad ACCETTO; commit e push dopo ogni pezzo.

3. **Terza famiglia di modelli di dinamo** (estensione dichiarata, non un punto della nota; § 27.1 resta valido).
   - Prima scrivi con Codex una breve **scelta della famiglia** (`docs/EQ8_D3_SCELTA_FAMIGLIA.md`): perché D-L e M-AQ falliscono
     (code pesanti delle innovazioni di a e b, persistenza a 1 CR di a, mancata calibrazione di D-L), 2–3 candidate e quella
     scelta. Vincolo di Gianluca (§ 27.1): la chiusura deve restare quella **letterale delle eq. (1)–(2) sulla sorgente BL**
     (α₀/(1 + B_φ²) contro α₀/(1 + B_φ² + τ²(∂ₜB_φ)²), B_φ ↔ T = ±√SSN); la novità va nel modo di descrivere rumore e
     osservazioni (per esempio: dinamica D-L con la legge delle osservazioni estesa di M-AQ, innovazioni a code pesanti come
     Student-t, eteroschedasticità per blocco strumentale, persistenza breve dell'errore di a), oppure in una struttura del
     modello motivata dalla nota. Decidi con Codex e motiva; dichiara che la scelta è **post hoc e non cieca**.
   - Protocollo nuovo `docs/PROTOCOL_EQ8_D3_DRAFT.md` → congelato come `docs/PROTOCOL_EQ8_D3.md`, con **tutte le lezioni**
     di D-L rev. 6 e M-AQ rev. 3 (segno, ammissibilità, ripartenze strutturate, riserva, Λ < −1, stop su fit osservato
     instabile, ripresa per chiave, criterio congiunto). **Non togliere statistiche dal criterio d'adeguatezza** per farlo
     passare; stesse statistiche di D-L/M-AQ salvo aggiunte motivate. Semi: un blocco libero in `docs/SEED_REGISTRY.md`
     (dopo 44_700_000–44_799_999), registrato al congelamento.
   - Codice in **file nuovi** (`scripts/eq8_d3_*`), selftest, D0 sui sintetici (recupero, M2 = M1 con r = 0, passo
     dimezzato, regimi, costo), prova a secco completa fuori da `results/`; Codex fino ad ACCETTO; ricevuta di congelamento;
     commit e push.
   - Corsa D1 (+ D1b se D1 passa) **solo fra le 18:00 e le 08:55**, con timer giornaliero e ripresa per chiave come
     `reviews/AUTONOMA_20261222/maq_notte.sh` (unità systemd con `-p MemoryMax=12G -p MemorySwapMax=0`); più notti sono
     ammesse se Codex approva il costo (oltre quattro notti chiedi a Codex e motiva). Riconteggi di Codex e tuoi dopo ogni tappa.
   - D2 (e D3 della tappa solo se «rilevata») come da protocollo. Se D1 non passa: fit osservato M1/M2 come **deviazione
     esplorativa dichiarata prima della corsa**, come per D-L e M-AQ (documento, script separato, Codex ACCETTO; Λ non è un
     test, τ non pubblicabile, esiti del protocollo invariati).
   - Testi: nuovo § 33 del programma, voce della tabella D, HANDOFF; Codex fino ad ACCETTO; commit e push. Poi crea
     `reviews/AUTONOMA_20261222_SERA/FINITO`.

   Puoi preparare la scelta della famiglia e la bozza del protocollo del passo 3 mentre aspetti corse notturne del passo 2,
   ma non congelare il passo 3 prima di aver chiuso l'inventario del passo 2, e **mai due corse pesanti insieme**.

## Attese fra una notte e l'altra
Se devi aspettare una corsa notturna e non hai altro da fare: aggiorna STATO.md, programma un rilancio della sessione con
`systemd-run --user --unit=bl-claude-22dic-sera-ripresa-<AAAAMMGG> --collect --on-calendar='<data> 09:10' -p MemoryMax=12G
-p MemorySwapMax=0 -p StandardOutput=file:<dir>/sessione.jsonl -p StandardError=file:<dir>/sessione.err -E PATH=... -E HOME=...
<dir>/avvia.sh` (archivia prima `sessione.jsonl`/`.err` con data e ora, come fa `sorveglia.sh`), crea il file
`reviews/AUTONOMA_20261222_SERA/IN_ATTESA_CORSA` con data e motivo e termina. Il sorvegliante non rilancia finché esiste
quel file. **Alla ripresa cancellalo per primo.**

## Regole
- **Gianluca, 22/12: «revisionati sempre con codex mutuamente».** Nessun passaggio senza giro con Codex e suo verdetto.
- **Revisione mutua:** `bash reviews/AUTONOMA_20261222_SERA/codex_round.sh NOME` (prompt in
  `reviews/AUTONOMA_20261222_SERA/PROMPT_CODEX_NOME.txt`). Ogni prompt inizia con «Regola permanente: non eseguire comandi
  Git né usare strumenti Git, nemmeno in sola lettura. Lavori solo su file e risultati locali. Rispondi in italiano,
  breve.» e chiede la prima riga esatta «VERDETTO: …». Nessun congelamento senza ACCETTO; rivedi criticamente anche ciò che
  scrive Codex (revisione mutua, due giri se serve).
- **Crediti o limiti esauriti** (Gianluca, 21/12): se Codex risponde con un errore di crediti o di limite, NON procedere
  senza di lui: registra l'ora in STATO.md, aspetta 30 minuti e riprova lo stesso round. Se si interrompe la sessione
  Claude, il sorvegliante la rilancia: all'avvio **leggi STATO.md e riprendi dal passo interrotto**, senza rifare ciò che è
  committato e senza rilanciare corse finite o in corso (`systemctl --user list-units --all 'bl-*'` e i file prodotti).
- Prima di ogni corsa lunga: controllo statico dei nomi, prova breve, risorse (mai due corse pesanti insieme); mai
  committare codice non provato. Aggiorna STATO.md prima e dopo ogni corsa, con l'ora presa da `date`.
- SIGNED solo come dato, mai per calibrare. Letture neutre (intervalli con lo zero, niente «limite» o affermazioni
  causali); nessuna bozza di articolo. Nessun passo che risponda fra anni.
- Italiano nei documenti; commit in inglese con `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`; commit e push
  dopo ogni pezzo, solo i file tuoi, mai `git add -A`, nessun force-push o reset. Repo MWO: sola lettura.
- Errore che non sai risolvere secondo le regole, o decisione vera che spetta a Gianluca: crea
  `reviews/AUTONOMA_20261222_SERA/FERMO_PER_DECISIONE` con il motivo e fermati. A lavoro finito: `FINITO`. In entrambi i
  casi il sorvegliante non rilancia.
