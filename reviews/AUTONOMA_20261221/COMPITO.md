# Compito della sessione Claude autonoma (21/12/2026) — punti della nota con SSN e Kodaikanal

Gianluca (21/12): «sì, finisci C lungo e poi i punti con SSN. per Kodaikanal che si fa? completiamo tutto. la tua proposta va
bene. […] potremmo fare un programma che gira in automatico va bene?»; «devi guardare la nota di 5 pagine pdf. quella è il
nostro obiettivo».

**Obiettivo:** completare i punti della nota di aprile (`docs/sharp_bl_diagnostics.pdf`, 5 pagine) che non sono stati ancora
eseguiti come la nota li scrive. La nota è l'obiettivo; ogni passo deve rispondere a un suo punto, citato per sezione ed
equazione. C lungo (test 5, prima forma dell'eq. 23, 1907–2016) lo porta a termine la sessione interattiva di Claude: **non
toccare** `scripts/eq8_c_long.py`, `docs/PROTOCOL_EQ8_C_LONG*`, `results/EQ8_C_LONG/`.

Lavori nel repository BL `/home/gianluca/BL_v8_3_stable` (branch v8.4-python-gianluca). Leggi prima:
- `AGENTS.md` / `CLAUDE.md` del repo;
- la nota `docs/sharp_bl_diagnostics.pdf` (tutte e 5 le pagine);
- `docs/PROGRAMMA_EQ8_NOTA_20261215.md`, in particolare §§ 9, 11, 16, 21, 22, 23;
- `docs/TABELLA_D_EQ8_NOTA_BOZZA_20261216.md` (una riga per ogni punto della nota);
- la consegna di Codex `reviews/REVISIONE_MUTUA_EQ8_20261221/SILSO_MENSILE/` (PER_CLAUDE.md, prepara_silso.py,
  SILSO_MENSILE_T_TDOT.csv, AUDIT_SILSO_MENSILE.json): serie SILSO V2.0 mensile emisferica 1992–2026 preparata da Codex,
  **da rivedere** prima dell'uso;
- i protocolli già congelati da riusare come modello: `docs/PROTOCOL_EQ8_H6_SSN.md` (SSN a cadenza CR),
  `docs/PROTOCOL_EQ8_TEST5_RECAL.md` (soglie simulate), `docs/PROTOCOL_EQ8_C_TEST5_POLAR_YIELD.md`,
  `docs/PROTOCOL_EQ8_C_EXTENDED.md`, i protocolli B/C1 per le forme dell'eq. (8).

## Passi, in quest'ordine

**Avvio e calendario (dopo la revisione di Codex del compito, 21/12).**
- Puoi scrivere subito protocolli e codice e farli rivedere. **Congelamenti e corse** di S1–S3 partono solo dopo la chiusura
  documentata di C lungo: la sessione interattiva crea il file `reviews/AUTONOMA_20261221/C_LUNGO_CHIUSO` dopo il riconteggio
  di Codex. L'assenza del processo `eq8_c_long.py` non basta.
- Corse brevi (meno di 30 minuti) anche di giorno; corse lunghe solo fra le 18:00 e le 09:00.

**S1 — §§ 3, 6 e 10.1 (eq. 5, 15–17): T = ±√SSN mensile e quadratura.**
- Rivedi con Codex la serie SILSO mensile (calendario dei minimi, segni di ciclo, lisciatura SG su 7 mesi, finestre che
  attraversano un minimo). Decidi con Codex le correzioni.
- Quadratura (eq. 15): fase di T = ±√SSN per emisfero rispetto al campo polare (momento polare HMI di fascia 60–75° già usato in
  H7; per il periodo 1992–2010 il polo emisferico composito H1 del repository MWO, sola lettura). Descrittivo, post hoc,
  dichiarato. Riporta Ṫ e χ = τṪ solo condizionato ai τ dichiarati (τ resta indeterminato).
- Fissa nel protocollo, prima di guardare: criterio di quadratura, allineamento temporale, trattamento dei cambi di segno.
  Riporta fase e copertura separatamente per HMI e per il composito H1.

**S2 — eq. (8) nelle due forme con T = ±√SSN mensile (§§ 2–3, 7.1, 10.4–10.5, 11.1).**
- Stesso confronto M0/M1/M2 (e M_χ) già fatto col proxy magnetico, ma con T e Ṫ dalla SSN mensile come scrive la nota.
  **Primario:** l'efficienza HMI aggregata per mese civile (`EFFICIENCIES_BY_MONTH.csv`), con esiti distinti per Nord e Sud;
  R1/C2 per rotazione come secondari.
- Regole del § 16 del programma, entrambe le correzioni:
  - (i) il generatore deve riprodurre i residui osservati (verificalo prima);
  - (ii) soglie simulate fin dall'inizio, con il guadagno dinamico calibrato anche contro ritardo (M3) e memoria (M5).
  Verifica fuori blocco a famiglie separate, potenza prima del fit, accesso al fit con O1 o O2, τ pubblicato solo con O3.
  Riusa il codice veloce `scripts/eq8_fast.py` e il runner congelato, senza modificarli.
- Dichiara che H6 SSN (cadenza CR, risposta ARISE) è già stato fatto ed è risultato «non calibrato»: questo passo è distinto
  (mensile, risposta HMI, definizione letterale della nota).

**S3 — § 7.5 e § 11.5, eq. (23) seconda forma: resa con l'integrale di SSN al denominatore.**
- YP = ΔD_polar(t + Δ) / ∫ SSN dt sulla finestra sorgente, per emisfero, sui disegni di C (HMI) e di C esteso (MDI, ciclo 23)
  con la regola ricalibrata del test 5 (soglie simulate, 25 congiunti, verifica ≤ 62/1000, potenza).
- Integra la SSN giornaliera grezza SILSO sui confini esatti delle finestre sorgente.
- Controlla in anticipo, con Codex: copertura comune, unità ed esposizione, segni, rapporti instabili vicino ai minimi.
- Verifica la calibrazione anche simulando il numeratore sotto un nullo senza soppressione dinamica, con la stessa SSN nel
  denominatore e nei predittori: è il controllo dell'associazione indotta dalla SSN usata due volte (come K3 di C lungo).

**K — § 8.2, Kodaikanal.**
- Cerca in rete un catalogo pubblico di tilt di Kodaikanal (per esempio i tilt da luce bianca di Kodaikanal usati da
  Dasi-Espuig et al. 2010, A&A 518, A7, o cataloghi successivi), con licenza e provenienza chiare.
- Prima del test verifica date, latitudini, convenzione del tilt e sovrapposizione con predittori emisferici adatti. I cataloghi
  storici di Kodaikanal finiscono intorno al 1987, prima della SSN emisferica SILSO (1992): per T usa le aree emisferiche
  (1874–2016, come H6 aree e C lungo), senza SSN. Documenta il limite di copertura anche se il catalogo è scaricabile.
- Se esiste: scaricalo in `/storage/shared/gianluca/KODAIKANAL/` con `SHA256.txt` e `PROVENIENZA.md`, poi esegui il test 3 della nota
  (§ 7.3, eq. 21: residui di Joy contro T o χ) come H5 ha fatto per MWO e DPD, con protocollo, revisione, congelamento, corsa e
  riconteggio.
- Se non esiste o non è scaricabile: documenta in STATO.md e nella riga D che cosa hai cercato, dove, e il limite esatto.

Per ogni passo: protocollo → revisione di Codex fino ad ACCETTO → congelamento con ricevuta SHA-256 → UNA corsa → riconteggio
indipendente di Codex (CONFERMO) → sezione del programma (§ 24 in poi) e riga della tabella D riviste da Codex → commit e push.

## Regole (non negoziabili)

- Scrivi in italiano (documenti, note, stato); commit in inglese con la riga `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Nel repo BL fai commit E push dopo ogni pezzo completato. Aggiungi solo i tuoi file, mai `git add -A`. Nessun force-push, nessun
  reset distruttivo. Il repo MWO si legge soltanto: non scriverci MAI.
- **Revisione mutua con Codex SEMPRE, a ogni passo.** Codex rivede ogni protocollo, codice, risultato e testo; tu rivedi
  criticamente ogni sua proposta e argomenti nel round successivo se non sei d'accordo.
  - Comando: `bash reviews/AUTONOMA_20261221/codex_round.sh NOME`, che legge `PROMPT_CODEX_NOME.txt` e scrive
    `RISPOSTA_CODEX_NOME.txt` nella stessa cartella.
  - Ogni prompt inizia con: «Regola permanente: non eseguire comandi Git né usare strumenti Git, nemmeno in sola lettura. Lavori
    solo su file e risultati locali. Rispondi in italiano, breve.» e chiude chiedendo la prima riga esatta «VERDETTO: ACCETTO» o
    «VERDETTO: MODIFICO» (protocolli, codice, testi) oppure «VERDETTO: CONFERMO» o «VERDETTO: CORREGGO» (riconteggi).
  - Prima di ogni passaggio serve un verdetto valido per il round corrente: lo script stampa «exit 0» e la risposta è stata
    scritta in questo round.
  - Se Codex non risponde (errore, crediti esauriti) NON congelare: registra in STATO.md e fermati su quel passo.
- **SSN:** in S1–S3 la SSN è usata perché è la definizione letterale della nota; è un'eccezione alla regola «nessuna SSN»
  autorizzata da Gianluca il 21/12 («sì, finisci C lungo e poi i punti con SSN»), da dichiarare in ogni protocollo. Non usare
  `SIGNED_CR_FINAL` del repository MWO per calibrare nulla.
- Via permanente: dopo l'ACCETTO di Codex congela ed esegui una sola corsa; poi riconteggio di Codex.
- Controlli prima di ogni corsa: selftest sintetico, prova a secco con risposta sintetica fuori da `results/`, controllo delle
  risorse (`free -g`; non lanciare calcoli pesanti mentre gira `eq8_c_long.py` della sessione interattiva: controlla con
  `pgrep -f eq8_c_long.py`). Corse oltre 1 h come unità systemd (`systemd-run --user --unit=<nome> --collect -p MemoryMax=12G
  -p MemorySwapMax=0 ...`).
- Letture neutre: post hoc o descrittivo dove vale, intervalli con lo zero, nessuna affermazione causale o sovrastimata.
- Semi: un intervallo libero nuovo per ogni passo, verificato con grep e registrato in `docs/SEED_REGISTRY.md` al congelamento
  (39_000_000–39_099_999 è di C lungo: non usarlo; proponi da 44_000_000 in su).
- Nessuna bozza di articolo.
- Se un passo richiede una decisione che spetta a Gianluca, registralo in STATO.md e passa al successivo.
- Aggiorna `reviews/AUTONOMA_20261221/STATO.md` a ogni passo: ora, cosa è stato fatto, commit, prossimo passo.
- A fine lavoro scrivi in STATO.md un riepilogo per Gianluca, in italiano semplice: per ogni punto della nota, che cosa è stato
  fatto e l'esito.

## Ripresa del 21/12 pomeriggio (dopo la pausa per il limite d'uso)

- Stato ereditato (vedi STATO.md e programma §§ 24–25): S1 e S3 congelati, eseguiti e riconteggiati da Codex durante la
  pausa (CONFERMO); testi rivisti da Claude (ACCETTO), commit `9d675af`. `C_LUNGO_CHIUSO` presente.
- **Da fare, in quest'ordine:**
  1. **S2:** recepire il MODIFICO di Codex sulla rev. 2 (`RISPOSTA_CODEX_S2_R2.txt`: blocco emisferico del fit), fino ad
     ACCETTO; poi congelamento, corsa (se oltre 30 minuti, dopo le 18:00 come unità systemd), riconteggio, testo.
  2. **K (Kodaikanal):** protocollo del test 3 sul catalogo NOAA (1906–1987, senza polarità: limite da dichiarare), T dalle
     aree emisferiche; revisione, congelamento, corsa, riconteggio, testo.
  3. **D (fit di dinamo, programma § 22):** parti dalla proposta di Codex `D_PREPARAZIONE/PROPOSTA_D_PER_CLAUDE.md` (audit e
     prototipo sintetico). Rivedila criticamente (in particolare la chiusura fisica del modello, la degenerazione analitica
     su un'orbita armonica, l'uso di SIGNED solo come dato e mai per calibrare), concorda con Codex il protocollo con studio
     di potenza sintetico prima di ogni fit osservativo, e procedi con le stesse regole.
- Fai commit e push di ogni pezzo (Codex non usa Git). Aggiorna STATO.md a ogni passo. Il riepilogo finale per Gianluca va in
  STATO.md, punto per punto della nota.
