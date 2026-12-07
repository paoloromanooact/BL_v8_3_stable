# Controrevisione SFT/BT con Codex: gate BT, memoria, criterio B1

**Limite:** non ho potuto leggere i file in `/tmp/bl_revision_mutua_sft_bt_20261207/`, perché il permesso è stato negato e la sessione non è interattiva. Ho quindi risposto alla risposta di Codex salvata nel repository, `reviews/REVISIONE_MUTUA_20261207/RISPOSTA_CODEX_1_BT_SFT_SECONDO_GIRO.txt`. Se `RISCONTRI_CODEX.md` contiene altro, va ripassato. Non ho aperto `reviews/SFT_VERIFY_RUN_20261207/` né alcun esito delle 48 coppie, e non ho usato Git.

## Gate BT

1. **Il punto 3 di Codex è giusto, ma il problema è più grave.** Il controllo degli ID usa l'insieme degli HARP su tutte le righe, di ogni tipo e stato (`scripts/bt_hmi_verify.py:112-114`). Il punteggio invece usa solo le righe `raw` con stato `ok` (`scripts/bt_hmi.py:47`). `pairs_done` conta le coppie salvate qualunque sia il loro stato (`scripts/sft_observed_dev_run.py:390`). Quindi una sola coppia `raw` con stato diverso da `ok` (`not_evaluable`, `deposition_out_of_range`) supera il gate e poi blocca BT a `bt_hmi_verify.py:165`. Lo fa dopo aver creato la cartella di output (`:163`) e dopo aver già letto le misure (`:164`): l'unico calcolo previsto sulla verifica (§7 del protocollo) va perso senza risultato.
   - **Correzione proposta:** nel gate leggere solo `HARPNUM`, `kind` e `status`. Richiedere 48 righe `raw` uniche con gli ID autorizzati, tutto prima della creazione della cartella.
   - Scrivere ora nel testo BT che le coppie `raw` non `ok` escono dal punteggio di tutti i candidati e vengono contate, come i residui non definiti (`docs/PROTOCOL_BT_HMI_REV2_DRAFT.md:58-60`). Oggi invece bloccano tutto.
2. **Il punto 5 di Codex è giusto, ma va corretto nell'altro script.** Cercare i riepiloghi solo nella cartella della corsa (`bt_hmi_verify.py:39,76`) non copre un `--out` qualsiasi (`scripts/sft_observed_summary.py:343`). Il blocco robusto va messo in `sft_observed_summary.py`: con `--set verification` deve rifiutare se manca il `RESULT.json` di BT, legato all'impronta della ricevuta. Lo script ha già un blocco simile per lo sviluppo (`:350-353`).
   - Va corretto anche il testo: `PROTOCOL_BT_HMI_REV2_DRAFT.md:22-23` promette un controllo con commit antenato che il codice non fa. I riepiloghi non sono tracciati, quindi quel controllo non sarebbe nemmeno possibile.
3. **Il punto 6 di Codex è giusto, ed è bloccante proprio perché il calcolo è uno solo.** La docstring promette `PAIRS.csv` (`bt_hmi_verify.py:11`), ma il programma scrive solo `RESULT.json` (`:173`). Mancano anche:
   - i PIT individuali;
   - le sensibilità con varianza costante e ∝ Δt² (`PROTOCOL_BT_HMI_REV2_DRAFT.md:53-54`);
   - i residui contro Δt, flusso, distanza dal meridiano e strato (`:75-76`).

   Tutto quello che il testo promette va calcolato nell'unico calcolo. Altrimenti servirebbe un secondo passaggio sulla verifica, vietato dalla §7 (`:99-100`).
4. **Selftest.** Vanno aggiunti tre casi di rifiuto:
   - ricevuta del registro SFT errata (come chiede Codex);
   - riga `raw/ok` duplicata insieme a una mancante;
   - coppia `raw` con stato diverso da `ok`.

   Oggi uno stesso caso di prova verifica insieme il seme e i prodotti di sviluppo (`bt_hmi_verify.py:205-206`). Meglio separarli.
5. **Le correzioni già fatte sono valide:** seme letto solo dalla ricevuta (`:161`), ricevuta con entrambi i prodotti di sviluppo (`:40,64`), legame al registro SFT e SHA di `MAIN.csv` (`:106-110`), perdite per modello (`:151`).

## Limite di memoria

6. **L'interpretazione della nota è corretta.** `--mem-gb` è un budget complessivo sulla stima dei job attivi (`scripts/sft_observed_dev_run.py:458-464`). Una coppia stimata oltre il budget non parte nemmeno da sola (`:459-463`).
7. **Il controllo mattutino descritto nella nota non si può fare da dove dice.** La nota parla di righe `skip_memory` «nel log» (`NOTA_ESECUZIONE_MEMORIA.md:8`). Però `note()` scrive solo in `progress.log`, dentro la cartella riservata (`sft_observed_dev_run.py:437,462`). Nel log del launcher arriva solo il riepilogo finale con `pairs_missing` (`:747`).
   - **Proposta:** controllare ogni mattina solo `pairs_missing` nel log del launcher. In alternativa, consentire in modo dichiarato un `grep` su `skip_memory|skip_time|killed_deadline` in `progress.log`: contiene solo HARP e stime di memoria, nessuna misura.
8. **Commento del launcher («14 GiB each», `lancia_verifica_sft.sh:2-3`).** Non modificarlo mentre la corsa è attiva: bash legge lo script mentre lo esegue, quindi un'aggiunta o modifica può alterare l'esecuzione in corso. Per ora basta la nota; il commento si corregge a corsa finita.

## Criterio B1 (errore accettabile mappa → bipolo)

9. **Grandezza e orizzonte non coincidono.**
   - Il pilota misura il dipolo dopo 3 anni, con 4 regioni per cella e valori solo indicativi (`reviews/SFT_MAP_BIPOLE_LETTURA_PER_TIPO_20261207.md:6`).
   - B1 usa ΔB_W nella fascia 60–75° N a t₁ = CR 2308, cioè circa 1–2 anni dopo W (`PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION_DRAFT.md:69,96`).
   - Propagare i quantili del dipolo presuppone che dipolo e campo nella fascia siano proporzionali. La nostra nota di letteratura avverte che non è garantito (`docs/LITERATURE_STUDY_POLAR_SFT_SCALING_20261202.md:65`).
   - Serve una trasposizione dichiarata, oppure una lettura nuova (con nota) dei prodotti del pilota sulla fascia a t₁.
10. **La parte (a) della soglia è circolare.** «Metà della dispersione di ΔB_W fra i quattro trasporti» (`:70-71`) richiede corse B1, mentre la regola va fissata «prima di qualunque corsa B1» (`:72`). Proposta: tenere solo la soglia fissa (b), 0,03 G. È già prudente, perché sta sotto σ_HMI ≈ 0,059 G (`LITERATURE_STUDY_POLAR_SFT_SCALING_20261202.md:17-18`).
11. **L'aggregazione non è definita.** I quantili sono asimmetrici: per il flusso medio −6,6/+12,3 % (`:67`). C'è quindi una distorsione positiva che si somma in modo coerente fra le regioni. Va fissato come combinare:
    - distorsione mediana sommata con il segno, più dispersione in quadratura;
    - oppure, più prudente, somma dei |q|.
12. **Due ambiguità da chiudere nel testo.**
    - «Per una classe» (`:70`): le classi di B1 sono Hale × Joy (§4, `:46-52`), quelle del pilota sono di flusso 1–3. La regola va riferita alle classi di flusso, con il controllo su ΔB_W totale e per ciascuna classe Hale × Joy.
    - Effetto pratico della regola: la mappa M è già primaria e il bipolo B entra solo dove M manca (`:58-59,73`). Quindi la regola non cambia la stima principale, serve a qualificare il ripiego. Va scritto esplicitamente.
    - Va anche detto cosa succede alle regioni di classe 3 senza mappa, o con `valid_bl = 0`: in quei casi il bipolo non è rappresentativo.

**Sintesi:** le correzioni BT già fatte valgono, ma il gate non è ancora pronto. I punti 1, 2 e 3 vanno chiusi prima di scrivere il testo definitivo e la ricevuta di BT. Per la memoria cambia solo il modo di fare il controllo mattutino (punto 7). Il criterio B1 va riscritto sui punti 9–12 prima di proporlo a Codex come regola.
