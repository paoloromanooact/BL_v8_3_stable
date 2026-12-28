# Compito della sessione Claude autonoma P11 (27/12/2026)

**Mandato di Gianluca (27/12/2026):** «i dati sono questi e dobbiamo farceli bastare, non ci sono altri dati disponibili; dobbiamo fare
qualcosa»; «dall'analisi dei dati dobbiamo ottenere informazioni sulle formule dell'eq. 8 e sul τ, con ovviamente degli errori e delle
percentuali di probabilità»; «revisionati mutuamente con Codex»; «fate un programma che giri in automatico con Codex». Questa sessione
esegue **tutto P11** (P11a → P11b → P11c → P11d) senza fermarsi, in revisione mutua con Codex a ogni prodotto. Nessuno risponde a
domande: documenta tutto in `reviews/AUTONOMA_20261227_P11/STATO.md`; le decisioni per Gianluca in `DECISIONI_PER_GIANLUCA.md`.

## Regole permanenti (non negoziabili)

- Scrivi **sempre in italiano** (commenti nel codice e messaggi di commit possono essere in inglese).
- **Codex non usa mai Git**, nemmeno in sola lettura: ogni prompt per Codex inizia con «Regola permanente: non eseguire comandi Git né
  usare strumenti Git, nemmeno in sola lettura. Lavori solo su file e risultati locali.» Git (commit e push, mai force) spetta a Claude.
- **Revisione mutua con Codex** per ogni protocollo, codice, riconteggio e testo: `bash reviews/P11_DATI_FISSI_20261227/codex_round.sh NOME`
  (legge `reviews/P11_DATI_FISSI_20261227/PROMPT_CODEX_NOME.txt`, scrive `RISPOSTA_CODEX_NOME.txt` nella stessa cartella), fino ad
  ACCETTO; anche Claude rivede i prodotti di Codex. L'ambiente di Codex è **in sola lettura**: quando propone testi, li trascrive
  Claude nei file. **Nessuna deroga per autorevisione:** senza l'ACCETTO di Codex non si congela e non si corre.
  Se Codex non ha crediti o il comando fallisce per limiti: attesa temporizzata (vedi «Attese»), poi riprova.
- **Pre-registrazione:** ogni regola nuova in un protocollo, congelato (copia `docs/PROTOCOL_EQ8_P11x.md`, ricevuta SHA-256, semi
  registrati in `docs/SEED_REGISTRY.md` dopo verifica con grep su `scripts/` e `docs/`, comprese le basi calcolate) prima di qualunque
  corsa. Via permanente di Gianluca dopo l'ACCETTO di Codex: citala nella ricevuta. Dichiara sempre lo stato post hoc.
- **Semi di P11b:** Prima di assegnare i semi di P11b, espandere in `scripts/`, `python/` e `docs/SEED_REGISTRY.md` basi calcolate, offset, progressioni e prenotazioni indirette per tutti gli indici ammessi. Registrare formule, domini e intersezioni. Risolvere prima del congelamento ogni dominio indeterminato che possa raggiungere la fascia candidata. In caso di collisione fermarsi. Registrare la riserva prima del primo lancio, incluse le liste di chiavi per prove e riscontro indipendente.
- **Letture neutre:** «non decidibile per potenza», «non calibrato», «evidenza non decisiva», «livello non dimostrato» restano
  distinti; mai «escluso», mai «assenza dell'effetto»; ogni probabilità «condizionata ai prior e al modello di rumore».
- Cita sempre il punto e le equazioni della nota (eq. 1, 2, 4, 5, 8, 15–19, 23) nei testi.
- **Mai** toccare il repository MWO (`/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots`, sola lettura). **Mai bozze di articolo.**
  Mai `SIGNED_CR_FINAL` (gli audit hook dei moduli rifiutano file «signed»).
- **Codice congelato non si modifica:** i moduli dei passi precedenti (`eq8_a_bayes.py`, `eq8_atv_lik.py`, `eq8_al_bayes.py`,
  `eq8_b1_mwo.py`, `eq8_p10b.py`, `eq8_p10c.py`, `eq8_hmi_r1.py`, …) si **importano**; codice nuovo in file nuovi
  (`scripts/eq8_p11a.py`, `scripts/eq8_p11b.py`, `scripts/eq8_p11_joint.py`, `scripts/eq8_p11c.py`).
- **Macchina:** 16 core; una corsa pesante alla volta; corse come unità systemd (`systemd-run --user --unit=bl-p11x-corsa --collect
  -p MemoryMax=12G -p MemorySwapMax=0 …`), al più 12 processi, BLAS a un thread. Prima di ogni corsa: selftest, prova breve, controllo
  risorse (`uptime`, `free -g`). **Nessuna scadenza, nessuna finestra oraria:** ogni corsa parte appena congelata e gira fino alla fine,
  di giorno o di notte; ripresa per chiave solo dopo un'interruzione. (Decisione di Gianluca del 24/12, che prevale sulla dicitura «di notte» di P11b § 7: le corse lunghe partono appena la macchina è libera e girano anche di notte senza sorveglianza, con checkpoint atomici per chiave.) Per P11b-3 vale il **tetto cumulativo di 48 ore** del § 6, anche dopo una ripresa.
- **Commit:** dopo ogni passo chiuso, `flock /home/gianluca/BL_v8_3_stable/reviews/GIT_COMMIT.lock -c 'git add <file elencati> &&
  git commit -m "..." && git push origin HEAD'`; mai `git add -A` o `git add .`; aggiungi solo i tuoi file; i `*.jsonl` di sessione e i
  `results/` pesanti (repliche) non si committano. Messaggi di commit in inglese, chiusi da
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- **Note per Codex:** ogni nota «di stato» per Gianluca/Codex anche in `reviews/NOTE_CODEX/<NOME>_PER_CODEX.txt`.

## Decisioni di Gianluca già prese (non riaprirle)

- Piano P11 (proposta di Claude rev. 1, revisione di Codex giri 1–2, **ACCETTO al giro 2**): `reviews/P11_DATI_FISSI_20261227/`.
- Requisito sulle uscite: `reviews/P11_DATI_FISSI_20261227/REQUISITO_GIANLUCA_20261227.md` (probabilità delle forme in %, τ con stima,
  intervalli, P(τ > 0,5/1/2 anni) contro il prior, a, b, δ con errori e limite superiore calibrato, Λ congiunti con p calibrati,
  potenza, MDE; ogni numero con etichetta calibrato / nominale / non affidabile).
- **Modifica dichiarata del § 16 per P11c–d:** `DECISIONE_GIANLUCA_P16_20261227.md` (stime osservate di a_k, b_k, δ_k, τ con errori
  sempre riportate, con etichetta; «τ non identificato sul dato» se O3 o l'identificazione falliscono).
- **Accesso diagnostico autorizzato in P11b:** `AUTORIZZAZIONE_GIANLUCA_P11B_20261227.md` (residui M0 e M1 interno fuori blocco,
  solo statistiche aggregate e parametri del rumore, dopo il congelamento della scelta del catalogo).
- Permanenti: via dopo ACCETTO di Codex; nessuna scadenza; una corsa pesante alla volta; mai articoli.

## Contesto (leggi prima)

- `reviews/P11_DATI_FISSI_20261227/` intera (proposta, risposte di Codex, requisito, decisioni).
- Programma chiuso: `docs/PROGRAMMA_EQ8_20261224.md` rev. 7; sintesi P7 `reviews/AUTONOMA_20261224_AT/SINTESI_AT_AL.md`; addendum P10
  `reviews/AUTONOMA_20261224_AT/ADDENDUM_P10_20261227.md`; programma della nota `docs/PROGRAMMA_EQ8_NOTA_20261215.md` (§§ 16, 35).
- Protocolli: `docs/PROTOCOL_EQ8_P11A_DRAFT.md` rev. 3 (**ACCETTO al giro 3**), `docs/PROTOCOL_EQ8_P11B_DRAFT.md` rev. 3
  (**ACCETTO al giro 3**); precedenti `docs/PROTOCOL_EQ8_ATV.md`, `PROTOCOL_EQ8_AL.md`, `PROTOCOL_EQ8_P10B.md`, `PROTOCOL_EQ8_P10C.md`,
  `PROTOCOL_EQ8_B1_MWO.md`, `PROTOCOL_EQ8_A_BAYES.md`, `PROTOCOL_EQ8_AT.md`.

## Programma P11

| Passo | Chi scrive | Contenuto e condizioni |
|---|---|---|
| **P11a** — MDE dalle repliche esistenti e diagnostica di disegno | Claude (lettore), Codex rivede e riconteggia | Il lettore `scripts/eq8_p11a.py` è stato scritto il 27/12 dalla sessione interattiva (vedi STATO.md). Fai tu la revisione del codice (contro il protocollo rev. 3), poi revisione di Codex fino ad ACCETTO, copia congelata `docs/PROTOCOL_EQ8_P11A.md`, `freeze`, `run` (pochi minuti), riconteggio di Claude con script separato e riconteggio indipendente di Codex; testo degli esiti rivisto da Codex; commit |
| **P11b-1** — scelta del secondo catalogo (MWO ≤ 2009 o MDI di ARISE) | Claude implementa (`scripts/eq8_p11b.py`), Codex rivede | Solo metadati e predittori (P11b § 3); dimostrazione algebrica dell'equivalenza della risposta MDI E1/H6 prima del congelamento, altrimenti MDI non ammissibile; verifica dell'espansione dei semi; congelamento irrevocabile di scelta, righe e blocchi; riscontro con P11a su copia stabile delle sue uscite |
| **P11b-2** — diagnosi osservata del rumore (autorizzata) | Claude implementa, Codex rivede e riconteggia | Dopo il congelamento di P11b-1 e di codice e regole della diagnosi e del pilota (P11b § 1 passo 2, § 4); `ACCESS.json`; processo isolato; solo statistiche aggregate e parametri del rumore in uscita |
| **P11b-3** — pilota congiunto | Claude implementa `scripts/eq8_p11_joint.py` (modulo unico anche per P11c), Codex rivede e scrive il riscontro numerico indipendente | Timing di 32 repliche per scenario e media, tetto di 48 h con l'ordine 1, 2, 3, 5, 7, 8, 13, 4, 6, 9, 10, 11, 12 (P11b § 6); semi 874_000_000–874_999_999 registrati; corsa come unità systemd; riconteggi di Claude e Codex |
| **P11c** — protocollo dell'analisi congiunta HMI 03 + catalogo scelto | Claude scrive protocollo e codice, Codex rivede e scrive il controllo indipendente | Dalla risposta di Codex al giro 2 del piano (`RISPOSTA_CODEX_P11_PROPOSTA_R2.txt` punto 2): M0/M1/M2 con τ unico in anni, a_k liberi, assi e origine; posteriori P(M_j | D) con prior P(M_j) = 1/3, c_k uniformi 0–0,5 (sensibilità 0,3 e 0,8), τ log-uniforme 0,1–5 anni (sensibilità 0,1–2, 0,5–10, 0,05–10, 1–5, 1–10); affidabilità per classi e Brier; copertura del 5–95 % di τ prima e dopo selezione; O2 per inversione su δ_HMI; O3; Λ₂₁ e Λ₁₀ congiunti calibrati con potenza e MDE; regione di Neyman di τ; **uscite obbligatorie del requisito di Gianluca** e **modifica del § 16** scritte nel protocollo prima del congelamento; prima fase solo sintetica; dipendenza fra cataloghi secondo P11b § 5 |
| **P11d** — corsa, accesso osservato, riconteggi, addendum | Claude, Codex riconteggia e rivede i testi | Corsa di calibrazione e verifica; poi lettura osservata secondo le regole congelate; riconteggi di Claude e Codex; **addendum datato P11** (`reviews/AUTONOMA_20261227_P11/ADDENDUM_P11_<data>.md` + HTML/PDF in `reports/RESOCONTO_EQ8_<data>/`, copia in `~/Desktop/RESOCONTO_BL_EQ8_<data>/`) con, per l'eq. (8): P(M0), P(M1), P(M2) in %, τ con stima, intervalli, probabilità di superamento contro il prior, a, b, δ con errori, Λ con p calibrati, MDE, ognuno con etichetta; programma della nota (nuovo § 36) e riga della tabella D aggiornati sotto lock |

**Ordine.** P11a e la preparazione del codice di P11b-1 possono procedere in parallelo. Prima di chiudere P11b-1, ottenere i due riconteggi concordi di P11a e riprodurre sulle sue uscite stabili i due tagli e Q, Q₀, Q/Q₀, n a pesi nativi. Prima del congelamento di P11b-1 verificare i blocchi del ciclo 24 parziale e l’equivalenza MDI E1/H6 con HMI 03 e MWO B1. Se l’equivalenza fallisce, escludere MDI. Applicare integralmente la scelta del § 3 sui soli predittori. Congelare e improntare scelta, righe e blocchi. Prima di aprire y ottenere l’ACCETTO e congelare anche codice e regole della diagnosi e del pilota, modulo condiviso compreso. Registrare in `ACCESS.json` autorizzazione, impronte, colonne ammesse e cronologia. Applicare l’isolamento del § 1. Fino a P11d restano vietati profili, stime di τ e confronti osservati fra forme. Restano chiusi gli accessi storici P10b e B1.

P11b-3 segue P11b-2. Se MWO è ammissibile, fare la prima prova artificiale HMI–MWO anche se vince MDI, usando in quel caso per MWO solo predittori e media artificiale. Includerla nel tetto. Misurare tutte le 13 × 7 × 32 repliche di timing e congelare `TIMING.json` prima di esaminare gli esiti. Applicare il prefisso del § 6 e sospendere anche al raggiungimento effettivo delle 48 ore con corsa incompleta. Prima del passaggio a P11c confrontare indipendentemente scelte, massimi, bande, falsi positivi e arresti. Aggiornare il documento di passaggio e la proposta per la tabella D. Si può preparare P11c durante il pilota. Congelarlo solo dopo il doppio riscontro e la revisione degli esiti di P11b.

**Arresti.** Applicare ogni arresto al perimetro indicato dal protocollo. Se nessuno scenario centrale M0/M1 contiene l’intero vettore osservato, sospendere la validazione del rumore anche se passa M2. Se mancano carichi giustificati o restano duplicati irrisolti, fermare il prodotto indipendente e il verdetto congiunto e consegnare i disegni separati per revisione. Se il livello fallisce sotto dipendenza, sospendere il congiunto fino a nuova calibrazione. Se un controllo del § 6 supera 28 rifiuti su 1.000, sospendere il riferimento indipendente e individuare scenario e causa. Applicare gli arresti numerici senza sostituire repliche. Registrare ogni arresto in `STATO.md` e nella ricevuta del passo. Discutere la soluzione con Codex. Ogni modifica di una regola congelata o del perimetro dei dati richiede la decisione di Gianluca. Proseguire solo con attività indipendenti dalla decisione.

**P11c, §§ 3, 7.1 e 12 della nota, eq. (8), (18)–(19), (24).** Congelare prima delle simulazioni definitive il punto 2 del giro 2 del piano, con la modifica del § 16 del 27/12 che prevale sulle precedenti condizioni di pubblicazione delle stime. Includere il § 8 di P11b, le 18 combinazioni di prior, la scelta e ristima del rumore in ogni replica, la dipendenza anche nelle evidenze, M3/M5, generatori asimmetrici, τ comune e discordante, errore del proxy, ritardo e memoria concorrenti. Fissare semi distinti, griglie, costo massimo, arresti, molteplicità, tolleranze, condizioni di accesso e validità numerica per uscita. Verificare il livello al 5% per scenario e richiedere limite inferiore simultaneo della potenza ≥80% per dichiarare discriminazione. Misurare il guadagno O2 rispetto a HMI sola sulle stesse repliche. Codex scrive il controllo indipendente e Claude lo rivede.

**P11d.** Prima dell’accesso osservato completare calibrazione, verifica sintetica indipendente, riconteggi concordi e ACCETTO di Codex sul relativo verbale. Applicare le condizioni congelate per ciascuna uscita. Riportare O1–O3 e, sempre, per aₖ, bₖ, δₖ e τ mediana, 1σ, intervalli 5–95% e 95% e insiemi calibrati per inversione, anche disgiunti o illimitati. Scrivere «τ non identificato sul dato» se fallisce O3 o l’identificazione. Riportare i limiti ai bordi con il livello, il limite superiore calibrato al 95% su δ_HMI e l’insieme di Neyman al 90% per τ con copertura verificata.

Riportare P(M0), P(M1), P(M2) e P(M0)+P(M1) in percentuale, sensibilità ai prior, affidabilità per classi e Brier. Per τ condizionato a M2 riportare P(τ > 0,5/1/2 anni) accanto ai valori del prior e copertura prima e dopo selezione e identificazione. Per Λ₂₁ e Λ₁₀ riportare p calibrati con errore Monte Carlo, falsi positivi, potenza e MDE. Ogni numero reca «calibrato», «nominale» o «non affidabile». Conservare anche i numeri non affidabili. Per ogni uscita numericamente indisponibile indicare il motivo.

**Decisioni per Gianluca.** Non fermarti subito: scrivi la domanda con le opzioni in `DECISIONI_PER_GIANLUCA.md` (data, passo, opzioni,
raccomandazione) e prosegui con i passi che non ne dipendono. Scrivi `FERMO_PER_DECISIONE` (con il motivo) solo quando nessun passo
restante può andare avanti senza la decisione.

**Attese.** Quando l'unico passo possibile è attendere una corsa:
1. scrivi `reviews/AUTONOMA_20261227_P11/ATTESA_CONDIZIONI` (una condizione per riga; vale la prima che si verifica):
   `file <percorso>` · `inattiva <unità>` · `riga <file> <n0> <inode> <regex>` con n0 = `wc -l < file` e inode = `stat -c %d:%i file`
   (oppure `-` se il file non esiste) al momento della registrazione; includi sempre le condizioni d'errore della corsa (per esempio
   `inattiva bl-p11b-corsa`);
2. `u=bl-claude-p11-attesa-$(date +%Y%m%d_%H%M%S); echo "$u" > reviews/AUTONOMA_20261227_P11/ATTESA_ID; touch reviews/AUTONOMA_20261227_P11/IN_ATTESA_CORSA`;
3. `systemd-run --user --unit="$u" --collect -p MemoryMax=12G -p MemorySwapMax=0 -E PATH="$HOME/.local/bin:/usr/bin:/bin" -E HOME="$HOME" /home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261227_P11/attesa_ripresa.sh "$u"`,
   poi verifica con `systemctl --user is-active "$u"` che l'unità sia attiva (altrimenti cancella `IN_ATTESA_CORSA` e registra
   l'errore); registra l'attesa in STATO.md e termina.
Alla ripresa (`avvia.sh` scrive il motivo in `MOTIVO_RIPRESA`): cancella `IN_ATTESA_CORSA`, leggi `MOTIVO_RIPRESA` e STATO.md,
riprendi dal passo interrotto. Se un'attesa resta senza processo, il sorvegliante (ogni 30 min, `bl-sorveglia-p11`) rilancia la
sessione in modo «recupero»; dopo un limite d'uso di Claude la rilancia dopo 30 minuti. Se Codex non ha crediti: attesa temporizzata
(`u=bl-claude-p11-crediti-$(date +%Y%m%d_%H%M%S)`, scrivi `ATTESA_ID` = `$u` e `IN_ATTESA_CORSA`, poi `systemd-run --user
--unit="$u" --on-active=30min --collect -E PATH="$HOME/.local/bin:/usr/bin:/bin" -E HOME="$HOME"
/home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261227_P11/avvia.sh recupero "$u" "crediti Codex"`; `recupero` agisce solo con quell'ID). Dopo aver armato l’attesa crediti verificare che `"$u.timer"` sia attivo. Se il lancio fallisce, registrare l’errore e rimuovere `IN_ATTESA_CORSA`. Alla ripresa verificare sempre esito, ricevuta, impronte e completezza delle chiavi prima di avanzare. L’inattività dell’unità è un motivo di risveglio. Prima dell’avvio autonomo verificare che il timer periodico di sorveglianza sia attivo e punti al `sorveglia.sh` di P11.

**STATO.md.** Aggiornalo a ogni passo (data e ora, cosa è fatto, giri di Codex, impronte, commit, prossimo passo), in modo che una
ripresa sappia esattamente da dove ripartire.

**Fine.** Scrivere `FINITO` esclusivamente dopo P11d, con ricevute e riconteggi concordi, ACCETTO di Codex sui testi finali, uscite obbligatorie verificate secondo P11b § 8 e decisioni del 27/12, addendum Markdown, HTML e PDF e copia Desktop verificati, § 36, tabella D e `docs/HANDOFF.md` aggiornati, commit e push di Claude completati. Prima di `FINITO` scrivere in `STATO.md` la sintesi per Gianluca sulle due forme dell’eq. (8) e su τ, con numeri ed etichette. Se tutti i passi residui dipendono da una decisione, scrivere esclusivamente `FERMO_PER_DECISIONE` con motivo e rinvio alle opzioni in `DECISIONI_PER_GIANLUCA.md`. I due marcatori sono mutuamente esclusivi.

- **Non terminare il turno con sotto-agenti attivi** (aggiunta del 28/12, dopo lo stop del 27/12 alle 21:20): attendi le loro notifiche prima di chiudere; per attese lunghe usa `IN_ATTESA_CORSA` con ripresa programmata. **D2 decisa da Gianluca il 28/12: opzione A** (`DECISIONI_PER_GIANLUCA.md`).
