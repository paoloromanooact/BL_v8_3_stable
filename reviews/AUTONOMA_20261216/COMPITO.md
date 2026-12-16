# Compito della sessione Claude autonoma (16/12/2026, dalle 12:25) — avviata su richiesta di Gianluca

Gianluca (16/12): «devi avviare sessioni autonome e revisionarti sempre con codex»; ha chiuso la sessione interattiva.
Lavori nel repository BL `/home/gianluca/BL_v8_3_stable` (branch v8.4-python-gianluca). Leggi prima AGENTS.md / CLAUDE.md del
repo (scopo: TUTTI i punti della nota di 5 pagine docs/sharp_bl_diagnostics.pdf, eq. 8 nelle due forme e τ) e
docs/PROGRAMMA_EQ8_NOTA_20261215.md (§§ 9–12 e le sezioni H3, H4 in fondo).

## Regole (non negoziabili)
- Scrivi in italiano (documenti, note, stato); commit in inglese con la riga `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Nel repo BL fai commit E push dopo ogni pezzo completato. MAI scrivere nulla nel repo MWO
  (`/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots`). Nessun force-push, nessun reset distruttivo.
- **Revisione mutua con Codex SEMPRE**: Codex rivede ogni protocollo, codice e risultato tuo; tu rivedi criticamente ogni sua
  proposta (non adottare alla cieca: se non sei d'accordo, argomenta nel round successivo). Comando:
  `codex exec -C /home/gianluca/BL_v8_3_stable -s read-only -o <RISPOSTA.txt> "$(cat <PROMPT.txt>)" > <log> 2>&1 < /dev/null`
  Ogni prompt inizia con: «Regola permanente: non eseguire comandi Git né strumenti Git, nemmeno in sola lettura. Lavori solo
  su file e risultati locali. Rispondi in italiano, breve.» e chiude chiedendo ACCETTO/MODIFICO (protocolli e codice) o
  CONFERMO/CORREGGO (riconteggi). Prompt e risposte in `reviews/REVISIONE_MUTUA_EQ8_20261216/`.
- Via permanente di Gianluca: dopo l'ACCETTO di Codex congela (protocollo finale + ricevuta con SHA-256, come H3/H4) ed esegui
  UNA sola corsa; poi riconteggio indipendente di Codex; poi scrivi la sezione nel programma e la riga per la tabella D,
  e falla rivedere a Codex (testo finale) prima di chiamarla «concordata».
- Controlli prima di ogni corsa: selftest sintetico + prova a secco con risposta sintetica fuori da results/. Corse brevi
  (minuti) vanno bene ora; corse lunghe (> 1 h) solo come unità systemd dopo le 18:00
  (`systemd-run --user --unit=<nome> --collect -p MemoryMax=12G -p MemorySwapMax=0 ...`).
- Letture neutre: post hoc/descrittivo dichiarato, intervalli con lo zero, nessuna affermazione causale o sovrastimata.
- Niente SSN (vietato salvo H6, non tuo). Semi: registra ogni intervallo in docs/SEED_REGISTRY.md al congelamento.
- Non avviare C esteso (giovedì 17/12, decisione di Gianluca sulla risposta polare MDI).
- Aggiorna `reviews/AUTONOMA_20261216/STATO.md` a ogni passo (ora, cosa fatto, commit, prossimo passo).

## Compiti, in ordine
1. **H4, testo finale.** La sezione H4 in fondo al programma (commit c688cfc) e la nota
   reviews/NOTE_CODEX/EQ8_H4_CHIUSO_20261216_PER_CODEX.txt chiamano «concordato» il testo della riga D, ma Codex non l'ha visto.
   Se `reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H4_TESTO_FINALE.txt` manca o è vuoto, rilancia Codex col prompt
   `PROMPT_CODEX_H4_TESTO_FINALE.txt` della stessa cartella. Adotta (criticamente) le correzioni, round fino ad ACCETTO,
   commit + push.
2. **H2** (§ 10.6 e § 8.4 della nota): sorgente BL cumulata firmata contro variazione successiva del momento polare, nei due
   emisferi, ciclo 24 HMI (programma § 9, riga H2). Bozza `docs/PROTOCOL_EQ8_H2_CUMULATIVE_SOURCE_DRAFT.md`, script
   `scripts/eq8_h2_cumulative_source.py` (selftest, freeze --approval, run, dryrun --out; modello: scripts/eq8_h4_robustness.py).
   Proposta di partenza di Claude (da far rivedere a Codex, che può proporre alternative; non cieco: D già visto in C, SOURCES, B1):
   - Sorgente per regione: `source_flux_mx_cm` di results/EQ8_HMI/SOURCES/SOURCE_AND_JOY_BY_HARP.csv (= Φ d cos λ sin α_Joy · H,
     positiva per regione Joy+Hale normale; 2485 HARP, una riga per HARP, colonna `cycle` 24/25 per data, `cr`, `hemisphere`).
     Hash già fissato nella ricevuta di C (results/EQ8_HMI/C_TEST5/FREEZE_C_TEST5.json): verificarlo.
   - Momento polare: results/EQ8_HMI/C_TEST5/POLAR_MOMENT_BY_CR.csv (D_h, fascia 60–75°, prodotto della corsa C, legato a
     RUN_RECEIPT_C_TEST5.json: verificarlo); D̄ = `dbar(moments, 5)` di scripts/eq8_c_test5.py (media centrata 7 CR, ≥ 5 valide):
     completa CR 2099–2313 in N e S (con 7/7: 8 lacune per emisfero → sensibilità).
   - s_c = +1 ciclo 24, −1 ciclo 25 (come C). Per (ciclo c, emisfero h): s_h(j) = Σ sorgente delle regioni del ciclo c con cr = j;
     S_h(k) = Σ_{j=k0..k} s_h(j), k0 = prima CR del ciclo c nell'emisfero (24: 2096; 25: 2229 N, 2219 S);
     R_h(k; Δ) = s_c·[D̄_h(k+Δ) − D̄_h(k0−1+Δ)]; k_end = ultima CR del ciclo c nell'emisfero (24: 2226 N, 2230 S),
     con k_end + Δ ≤ 2313. Δ = 13 CR primario, 26 controllo, 7 descrittivo (B₀).
   - Statistiche descrittive: resa cumulata finale Y_h = R_h(k_end)/S_h(k_end) (G per 10³³ Mx cm); pendenza per l'origine di R
     su S e R²; differenze N − S; riferimento con il flusso non firmato cumulato ΣΦ (stessa costruzione).
   - Intervalli: blocchi mobili di calendario L = 26 CR (sensibilità 13, 39), N e S insieme, coppie (s_h(j), δ_h(j+Δ)) con
     δ = incrementi di D̄, cumulate ricostruite; 2000 ricampionamenti; semi da 37_700_000 (intervallo libero, verificato).
   - Sensibilità: sorgente senza cos λ (`signed_tilt_source_mx_cm`); D̄ 7/7; fine del ciclo 24 alla CR in cui il flusso del
     ciclo 25 su 7 CR supera quello del 24 (S: 2216; N: 2228 > 2226, nessun effetto); ciclo 25 in corso solo descrittivo
     (collegamento con B1, Nord debole).
   - Nessun verdetto; limiti dichiarati (trasporto, regioni prima di k0, sovrapposizione col ciclo 25, D di fascia ≠ dipolo).
   Poi: revisione mutua → congelamento → corsa → riconteggio Codex → sezione nel programma + riga D rivista da Codex → push.
3. **Poi TUTTO il programma degli H stabilito, in autonomia** (Gianluca, 16/12: «la sessione autonoma deve procedere
   autonomamente con il programma degli H stabilito e deve sempre revisionarsi mutuamente con codex»), nell'ordine del
   programma (docs/PROGRAMMA_EQ8_NOTA_20261215.md §§ 9–11): **H1** (inversione polare, previsione 4 / test 4) insieme a **H7**
   (quadratura di T con segno col momento polare, § 6) → **H5** (cataloghi di tilt, DPD, § 8.2) → **H8** (contributo dipolare
   firmato per BMR, previsione 3) → poi la **tabella D** (una riga per ogni punto della nota) come bozza, rivista da Codex.
   Ogni passo con lo stesso ciclo: bozza → revisione mutua con Codex fino ad ACCETTO → congelamento → una corsa → riconteggio
   Codex → testo e riga D rivisti da Codex → commit + push → STATO.md. Esclusi: **H6** (serie emisferiche; aree e poi SSN,
   decisione di Gianluca) e **C esteso** (giovedì 17/12). Se un passo richiede dati da scaricare o una decisione che spetta a
   Gianluca, registralo in STATO.md e passa al successivo. Corse > 1 h solo come unità systemd dopo le 18:00.
4. Alla fine: nota per Codex in reviews/NOTE_CODEX/ (un file *_PER_CODEX.txt) e STATO.md con il riassunto per Gianluca
   (in italiano) e il promemoria: giovedì 17/12 C esteso, decidere prima con Codex la risposta polare MDI.
