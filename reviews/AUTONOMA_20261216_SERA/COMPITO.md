# Compito della sessione Claude autonoma (16/12/2026 sera) — avviata su richiesta di Gianluca

Gianluca (16/12 sera): «sì, avvia la sessione autonoma per H6 stasera. poi facciamo A. e poi protocollo C esteso»;
«devi revisionarti sempre mutuamente con codex».
Lavori nel repository BL `/home/gianluca/BL_v8_3_stable` (branch v8.4-python-gianluca). Leggi prima AGENTS.md / CLAUDE.md del
repo (scopo: TUTTI i punti della nota di 5 pagine docs/sharp_bl_diagnostics.pdf, eq. 8 nelle due forme e τ),
docs/PROGRAMMA_EQ8_NOTA_20261215.md (§§ 9–14 e le sezioni H in fondo), docs/TABELLA_D_EQ8_NOTA_BOZZA_20261216.md,
reviews/AUTONOMA_20261216/STATO.md (com'è andata la sessione del mattino) e le due note vincolanti:
- reviews/NOTE_CODEX/TAU_E_FORME_EQ8_PROPOSTA_20261216_PER_CODEX.txt (piano A/B/C, REV. 2–3 vincolanti, Codex ACCETTO);
- reviews/NOTE_CODEX/C_ESTESO_POLO_MDI_DECISIONE_20261216_PER_CODEX.txt (disegno di C esteso, REV. 2–3 vincolanti, Codex ACCETTO).

## Regole (non negoziabili)
- Scrivi in italiano (documenti, note, stato); commit in inglese con la riga `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Nel repo BL fai commit E push dopo ogni pezzo completato (aggiungi solo i file tuoi, mai `git add -A`). MAI scrivere nulla nel
  repo MWO (`/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots`): lì SOLO lettura. Nessun force-push, nessun reset distruttivo.
- **Revisione mutua con Codex SEMPRE, a ogni passo** (regola ribadita da Gianluca il 16/12 sera): Codex rivede ogni protocollo,
  codice, risultato e testo tuo; tu rivedi criticamente ogni sua proposta (non adottare alla cieca: se non sei d'accordo,
  argomenta nel round successivo). Nessun congelamento, nessuna corsa e nessuna riga «concordata» senza ACCETTO/CONFERMO di
  Codex. Comando: `bash reviews/REVISIONE_MUTUA_EQ8_20261216/codex_round.sh NOME` (legge PROMPT_CODEX_NOME.txt, scrive
  RISPOSTA_CODEX_NOME.txt; `codex` non è nel PATH: lo script usa ~/.local/bin/codex). Ogni prompt inizia con: «Regola
  permanente: non eseguire comandi Git né strumenti Git, nemmeno in sola lettura. Lavori solo su file e risultati locali.
  Rispondi in italiano, breve.» e chiude chiedendo ACCETTO/MODIFICO (protocolli, codice, testi) o CONFERMO/CORREGGO (riconteggi).
  Se Codex non risponde (errore, crediti esauriti) NON procedere al congelamento: registra in STATO.md e fermati su quel passo.
- Via permanente di Gianluca: dopo l'ACCETTO di Codex congela (protocollo finale + ricevuta con SHA-256, come H3/H4/H8) ed
  esegui UNA sola corsa; poi riconteggio indipendente di Codex; poi sezione nel programma e riga per la tabella D, riviste da
  Codex prima di chiamarle «concordate».
- Controlli prima di ogni corsa: selftest sintetico + prova a secco con risposta sintetica fuori da results/ + controllo delle
  risorse (non lanciare in parallelo due calcoli pesanti in memoria; `free -g`). Corse lunghe (> 1 h) come unità systemd
  (`systemd-run --user --unit=<nome> --collect -p MemoryMax=12G -p MemorySwapMax=0 ...`).
- Letture neutre: post hoc/descrittivo dichiarato dove vale, intervalli con lo zero, nessuna affermazione causale o
  sovrastimata. Semi: registra ogni intervallo in docs/SEED_REGISTRY.md al congelamento.
- SSN: vietata, tranne nel passo H6-SSN (eccezione dichiarata autorizzata da Gianluca).
- Se un passo richiede una decisione che spetta a Gianluca o dati da scaricare, registralo in STATO.md e passa al successivo,
  CON UN VINCOLO: se H6 aree non arriva alla corsa, la risposta ARISE dell'era MDI resta chiusa anche in H6 SSN e in A (che
  allora si fanno solo sull'era HMI, o si rinviano).
- Prima di ogni passaggio (bozza → congelamento → corsa → testo, compreso l'audit di C esteso) serve un verdetto di Codex
  valido PER IL ROUND CORRENTE: controlla che `codex_round.sh` stampi «exit 0» (è il codice di uscita di `codex exec`; dal 16/12
  sera lo script esce anche con quel codice) e che RISPOSTA_CODEX_<NOME>.txt sia stato scritto in
  questo round (data di modifica successiva al prompt, contenuto riferito al prompt), non una risposta precedente.
- Aggiorna `reviews/AUTONOMA_20261216_SERA/STATO.md` a ogni passo (ora, cosa fatto, commit, prossimo passo).

## Compiti, in ordine

Ordine: l'ultima consegna di Gianluca (16/12 sera) prevale sul § 14 del programma e sulla nota TAU_E_FORME, che mettevano
C esteso per primo: stanotte H6 aree → H6 SSN → A → sola bozza di C esteso; congelamento, pendenza del raccordo e corsa di
C esteso restano alla sessione con Gianluca. Lo studio di potenza di B è rinviato a dopo (non stanotte).

1. **H6 con le aree (§ 8.3 della nota; programma § 9 riga H6 e § 14).**
   - Attività: aree emisferiche giornaliere N/S (Greenwich 1874–1976, USAF/NOAA 1977–2016), file
     `/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/data/external/SUNSPOT_AREA_HEMI/daily_area.txt` (sola lettura; −1 =
     mancante; verificare SHA256.txt), aggregate per CR, T = √(area media per CR), Ṫ con SG su 7 CR come la variante A; regole
     su giorni mancanti e finestre complete da fissare nel protocollo. Solo CR interamente prima della fine di ottobre 2016.
   - Risposta: efficienza ARISE su MDI e HMI (come nel protocollo E, docs/PROTOCOL_EQ8_E_ARISE_THREE_CYCLES.md, e nei runner
     scripts/eq8_e_power.py / eq8_hmi_r1.py), cicli 23 e 24, livelli R1 (regione, primario) e C2 (cella). Controllo fedele
     alla nota: R1 HMI 2010–2016 con la stessa T areale.
   - Confronto della nota: ampiezza contro ampiezza + derivata (M0, M1, M2 / test 1, eq. 18–19) con le stesse regole di B/C1.
   - Cecità: H6 aree è il primo confronto confermativo fra efficienza ARISE dell'era MDI e (T, Ṫ). Dichiarare: prima riga MDI
     già vista (CR 1909, in E1), flussi e disegno già informati da E-b/E-a2, era HMI già informata, combinato solo secondario.
   - Lettore della risposta: E-b legge i metadati ARISE ma NON costruisce la risposta osservata: usare il lettore di E1 per
     l'efficienza firmata (`scripts/eq8_arise_efficiency_e1.py`) e congelare aggregazione C2, discontinuità
     MDI–HMI (CR 2097) e supporto SG ai bordi e alle lacune.
   - Lezione di C: la regola di calibrazione si scrive con la probabilità di superarla al tasso nominale; potenza e
     calibrazione simulate PRIMA del fit; «non calibrato» distinto da «non decidibile per potenza».
   - Ciclo completo: bozza → Codex fino ad ACCETTO → congelamento → calibrazione/potenza → una corsa → riconteggio Codex →
     sezione nel programma + riga § 8.3 di D riviste da Codex → push.
2. **H6 con SSN (passo separato e dichiarato).** T_N, T_S da
   `/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/results/calibration/HEMISPHERIC_SERIES_BY_CR.csv` (b_N, b_S: aree
   scalate fino al 1991, SILSO emisferica dal 1992; sola lettura): nelle 395 CR ARISE (1909–2303) b_N e b_S sono entrambe
   SILSO. Leggere queste colonne SOLO in questo passo. Stessa risposta ARISE, periodo ARISE completo. È post hoc (la risposta
   ARISE MDI è stata vista in H6 aree): dichiararlo. Stesso ciclo con Codex; riga D come seconda riga § 8.3.
3. **A — confronto bayesiano delle due forme dell'eq. 8** (nota TAU_E_FORME REV. 2–3): M0/M1/M2 con likelihood comune
   congelata (dipendenza per CR e famiglia), prior propri sul calo d'ampiezza, sensibilità ai limiti del prior su τ,
   calibrazione di falsi favori e discriminazione sotto M0, M1 e più scenari M2, punteggio predittivo fuori blocco accanto;
   profilo congiunto di a e b = aτ²; √(b/a) solo se vincolato; prior compatibili fra modelli, calo a pari T, fattori di
   Bayes letti come condizionati ai prior. Il riuso di ARISE in A è post hoc. **Prima su HMI (R1/C2, post hoc)**; poi ARISE MDI+HMI come
   analisi secondaria (dopo H6). Stesso ciclo con Codex; righe D di forma 1, forma 2 e τ aggiornate solo con testo rivisto da Codex.
4. **C esteso: SOLO protocollo e audit cieco, NIENTE congelamento né corsa** (li fa Gianluca con Claude in sessione).
   - L'audit si fa SOLO quando l'inventario è completo e verificato (la bozza può procedere prima). Verifica che il download sia finito: unità `bl-fetch-mdi-unfilled` non attiva, `PROVENANCE.json` e `SHA256SUMS` presenti in
     /storage/shared/gianluca/MDI_synoptic_Mr_unfilled/, 193 file (CR 1938–1940 mancanti); controlla le impronte.
   - Script di audit automatico cieco (intestazioni, identità della serie, CAR_ROT, unità, versione, coordinate della fascia,
     frazione di pixel finiti 60–75° per CR × emisfero con la soglia f_cop ≥ 95 %): NON leggere né riassumere valori di B_r.
     Codice rivisto da Codex prima di eseguirlo.
   - Bozza `docs/PROTOCOL_EQ8_C_EXTENDED_DRAFT.md` secondo la nota C_ESTESO REV. 2–3 (primario sola era MDI in scala nativa,
     k ≤ 2088 a Δ = 13, ≤ 2075 a Δ = 26; ARISE in entrambe le ere; combinato descrittivo; regola ≤ 62/1000; potenza),
     rivista da Codex fino ad ACCETTO. Rendere espliciti: B₀ e copertura selettiva per emisfero, rumore MDI da verificare,
     deriva e ipotesi radiale, errori comuni tra flusso e predittori, finestre sovrapposte e contributi di altre rotazioni;
     soglia ≤ 62/1000 sulla decisione direzionale completa (incluso il controllo a 26 CR) e soglia di potenza fissata prima.
     Per C esteso resta cieco il momento polare MDI. Fermati lì.
5. Alla fine: nota per Codex in reviews/NOTE_CODEX/ (un file *_PER_CODEX.txt) e STATO.md con il riassunto per Gianluca, in
   italiano: cosa è fatto, esiti, cosa resta per la sessione con lui (congelamento e corsa di C esteso).
