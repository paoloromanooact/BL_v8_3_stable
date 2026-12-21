# Compito della sessione Claude autonoma (21/12/2026 sera): chiusura di S2, poi D

Gianluca (21/12): «noi dobbiamo fare quello che è presente nella nota»; poi: «quello che volevi fare lo puoi fare va bene,
però dobbiamo attenerci anche a quello presente nella nota»; «revisionatevi sempre con codex». Programma §§ 27 e 27.1: prima
si chiude S2 (ultimo punto della nota), poi D come estensione dichiarata, con la chiusura letterale delle eq. (1)–(2).

**S2** = § 10.4–10.5 e § 12 della nota (`docs/sharp_bl_diagnostics.pdf`) nella forma letterale: efficienza BL mensile HMI
contro T = ±√SSN mensile e χ = τṪ, Nord e Sud separati, eq. (8) nelle due forme. Protocollo congelato
`docs/PROTOCOL_EQ8_S2_SSN_FORMS.md`, codice `scripts/eq8_s2_ssn_forms.py`, ricevuta `results/EQ8_SSN/S2_FORMS/FREEZE_S2.json`.
Storia: `reviews/AUTONOMA_20261221/STATO.md` (S2 dalle 14:15) e programma § 27.

## Passi
1. **Fine di S2, verificata davvero** (`POWER_DONE` viene creato anche se la corsa fallisce): la corsa è finita solo se
   `power.log` termina con il messaggio di completamento del codice senza traceback, `summary.log` non contiene errori e i
   riepiloghi esistono e si leggono; nessun processo `eq8_s2_ssn_forms.py` attivo. Se la corsa è fallita, oppure alle **09:00**
   del 22/12 non è ancora finita, crea `FERMO_PER_DECISIONE` con il motivo e fermati (nessun rilancio). Verifica che l'unità `bl-s2-power-ora` (avviata alle 16:50 su richiesta di Gianluca, al posto del timer delle 18:05) sia finita: `results/EQ8_SSN/S2_FORMS/POWER_DONE` presente, `power.log` e `summary.log`
   senza errori, riepiloghi scritti. Se la corsa è ancora in corso, attendi (controlla ogni 10 minuti, al massimo fino alle
   09:00). Se è fallita, NON rilanciare: registra la causa in STATO.md e fermati.
2. Riconteggio di Codex dei riepiloghi (calibrazione, potenza, accesso al fit per emisfero) con verdetto CONFERMO/CORREGGO,
   poi il tuo riconteggio indipendente con codice tuo.
3. Solo per gli emisferi con accesso effettivo secondo il protocollo: `fit` (una sola volta), poi riconteggio di Codex e tuo.
   Nessun accesso: nessun fit, si registra «fit non ammesso».
4. Sezione del programma (§ 28) e righe della tabella D (§ 10.4, § 10.5, § 12/eq. 24, forme dell'eq. 8, τ, § 7.1 e
   previsione 1 del § 11), riviste da Codex fino ad ACCETTO. Ogni voce della nota chiusa con l'esito ottenuto o il motivo
   della non decidibilità; τ stimato solo se O3 è soddisfatto. Togli dalle righe i rimandi a D come «prossimo passo» della nota.
6. **Dopo S2: fit di dinamo D-L** (programma § 27.1). Il protocollo è già scritto e accettato da Codex per l'implementazione:
   `docs/PROTOCOL_EQ8_D_L_DRAFT.md` rev. 3 (round D_L_R1–R4 in `reviews/AUTONOMA_20261221/`). Le eq. (1)–(2) della nota
   agiscono sulla sorgente BL all'emersione; la sorgente arriva ai poli attraverso una catena di ritardo. Da fare: codice
   (filtro C esteso a stato variabile, driver Python, partendo da `scripts/eq8_d_filter.c` e `scripts/eq8_d_dynamo.py` di M-AQ
   senza rompere M-AQ), verifiche D0 sui sintetici (ciclo limite, profili delle degenerazioni, recupero, filtro a particelle,
   costi), revisione del codice con Codex fino ad ACCETTO, congelamento (prima ricevuta), poi D1–D1b come corsa lunga fra le
   18:00 e le 09:00. Se D0 richiede modifiche ai limiti o alle repliche, concordale con Codex prima del congelamento. M-AQ resta
   secondaria e non si esegue prima di D-L.

## Regole
- Italiano nei documenti; commit in inglese con `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`; commit e push dopo
  ogni pezzo, solo i file tuoi, mai `git add -A`, nessun force-push o reset. Repo MWO: sola lettura.
- **Revisione mutua con Codex a ogni passo:** `bash reviews/AUTONOMA_20261221/codex_round.sh NOME` (prompt in
  `reviews/AUTONOMA_20261221/PROMPT_CODEX_NOME.txt`). Ogni prompt inizia con «Regola permanente: non eseguire comandi Git né
  usare strumenti Git, nemmeno in sola lettura. Lavori solo su file e risultati locali. Rispondi in italiano, breve.» e chiede
  la prima riga esatta «VERDETTO: …».
- **Crediti o limiti esauriti (Gianluca, 21/12: «se finiscono i crediti a te o codex, aspettate che tornino per ripartire»).**
  Se Codex risponde con un errore di crediti o di limite («out of credits», «usage limit», «rate limit»), NON procedere senza
  di lui: registra l'ora in STATO.md, aspetta 30 minuti (`sleep 1800` in un comando in background o in un ciclo) e riprova lo
  stesso round, finché risponde. Se si interrompe la sessione Claude (limite d'uso), un sorvegliante la rilancia ogni 30
  minuti: all'avvio **leggi STATO.md e riprendi esattamente dal passo interrotto**, senza rifare ciò che è già committato e
  senza rilanciare corse già finite o in corso (controlla `systemctl --user list-units 'bl-*'` e i file prodotti).
- Aggiorna STATO.md **prima e dopo ogni corsa** (comando, unità, ora) e, dopo, verifica ricevute, prodotti e assenza di processi.
- Qualunque errore che non sia un limite di crediti o d'uso e che non sai risolvere secondo le regole: crea
  `FERMO_PER_DECISIONE` con il motivo e fermati.
- **Fine lavoro o fermata voluta:** quando hai finito tutto, crea `reviews/AUTONOMA_20261221_SERA/FINITO`; se devi fermarti per
  una decisione di Gianluca, crea `reviews/AUTONOMA_20261221_SERA/FERMO_PER_DECISIONE` con il motivo. In entrambi i casi il
  sorvegliante non ti rilancia più.
- Nessun altro passo fuori dalla nota oltre a D (§ 27.1). Letture neutre; nessuna bozza di articolo.
- Aggiorna `reviews/AUTONOMA_20261221_SERA/STATO.md` a ogni passo.
