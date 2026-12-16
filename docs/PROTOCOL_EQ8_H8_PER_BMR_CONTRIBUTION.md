# Equazione (8), passo H8 — previsione 3 della nota: contributo dipolare firmato per BMR nelle fasi di crescita e declino rapidi

**Congelato il 16/12/2026** (ricevuta `results/EQ8_HMI/H8_PER_BMR/FREEZE_H8.json`) con il via permanente di Gianluca
(15/12: «sì, via permanente dopo l'ACCETTO di Codex»); revisioni di Codex: MODIFICO, MODIFICO, ACCETTO al terzo giro
(`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H8_R1..R3.txt`). Testo identico alla bozza rev. 3
(`docs/PROTOCOL_EQ8_H8_PER_BMR_CONTRIBUTION_DRAFT.md`).

**BOZZA rev. 3** (Claude, sessione autonoma del 16/12/2026; rev. 2 recepisce i cinque punti del MODIFICO del primo giro
di Codex, `reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H8_R1.txt`; rev. 3 i due del secondo, `RISPOSTA_CODEX_H8_R2.txt`), da
rivedere con Codex prima del congelamento (via permanente di
Gianluca dopo l'ACCETTO di Codex). Passo H8 del programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` (§ 11): «contributo
dipolare firmato per BMR (Φᵢ dᵢ cos λᵢ sin αᵢ Hᵢ, non normalizzato per flusso) a pari T, distinguendo fasi di crescita e di
declino rapidi; protocollo breve, dati R1 HMI esistenti». Nota `docs/sharp_bl_diagnostics.pdf`, § 11, previsione 3: «the
signed dipole contribution per BMR should be reduced during epochs of rapid rise or decline» (contributo per BMR ridotto
nelle epoche di crescita o declino rapido); eq. (3) e (9) per il contributo per regione.

## 0. Stato e cecità

**Post hoc, descrittivo.** Il contributo per regione (`source_flux_mx_cm`) è in SOURCES; R1/C1 hanno già usato la sua
versione normalizzata per flusso (efficienza eᵢ) contro T e Ṫ («dinamica non rilevata», C1). La versione non normalizzata
contro la fase di crescita o declino non è mai stata calcolata. Nessuna SSN.

## 1. Dati (impronte verificate prima della corsa)

- Regioni: `results/EQ8_HMI/SOURCES/SOURCE_AND_JOY_BY_HARP.csv` ristretto al campione di R1/C (`COMMON_SAMPLE.csv`,
  `common_integral` e ruolo primary/both: 2304 HARP). **L'unità osservata è la HARP, usata come proxy della BMR.** Impronte di
  catalogo, campione comune, `MASKED_ACTIVITY.csv` e `scripts/eq8_c_test5.py` verificate contro la ricevuta di C
  (`FREEZE_C_TEST5.json`); nessun prodotto polare entra in H8.
- Risposta per BMR: yᵢ = `source_flux_mx_cm` = Φᵢ dᵢ cos λᵢ sin αᵢ,Joy Hᵢ (Mx cm), **non normalizzata**; in unità di
  10³⁰ Mx cm.
- Predittori (variante A, come C e H1): T_h(k) = SG₇(√max(T_syn, 0)) e Ṫ_h(k) con segno (derivata SG della serie senza
  segno) alla CR k = `cr` della regione e nel suo emisfero (`MASKED_ACTIVITY.csv`, metodo `unmasked`; impronta fissata in C).
  Righe senza T o Ṫ definiti escluse e contate.

## 2. Modello e statistica

**Fasi:** crescita se Ṫ > 0, declino se Ṫ < 0 (Ṫ = 0: esclusa e contata). **Modello primario** (OLS, pesi uguali: ogni
BMR conta uno, come chiede la previsione «per BMR»):
yᵢ = Σ indicatori ciclo × emisfero + β₁ Tᵢ + β₂ Tᵢ² + γ_g |Ṫᵢ| 1[crescita] + γ_d |Ṫᵢ| 1[declino] + εᵢ.
A pari T (termini in T e T²), γ_g e γ_d misurano come cambia il contributo per BMR con la rapidità di crescita e di
declino. **Previsione 3:** γ_g < 0 e γ_d < 0.
**Effetto in unità fisiche:** E_g = γ_g·(q₇₅ − q₂₅) di |Ṫ| nella fase di crescita, ed E_d analogo, in 10³⁰ Mx cm per HARP:
la variazione del contributo per HARP passando dal primo al terzo quartile della rapidità nella fase. Nessuna percentuale
su ȳ (instabile vicino a zero). Si riporta il supporto di T per ciclo × emisfero (minimo e massimo).
**Intervalli:** bootstrap a blocchi mobili di calendario di **26 CR** (N e S insieme, come C), rifit in ogni replica,
2000 repliche, percentili 2,5 e 97,5 (descrittivi, **non calibrati**); si contano le repliche in cui manca almeno un gruppo
ciclo × emisfero e quelle con rango incompleto. Semi default_rng(37_730_000 + 100·k), intervallo
**37_730_000–37_739_999** registrato al congelamento.
**Lettura descrittiva, senza verdetto** (gli intervalli non sono calibrati; una calibrazione con risposte sintetiche sul
disegno HMI servirebbe per un verdetto inferenziale e non è parte di H8): per fase, «intervallo descrittivo interamente
negativo / interamente positivo / con lo zero»; per le due fasi insieme: «entrambe negative (nel verso della previsione 3)»,
«fasi discordanti», «almeno una positiva e nessuna negativa (verso opposto)», «una sola negativa, l'altra con lo zero»,
«entrambe con lo zero». Si riportano stime e segni.

**Descrittivo a pari T:** terzili di T (sul campione); in ogni terzile e fase, media di y per |Ṫ| nel quartile alto della fase
contro il resto, con il numero di regioni e di CR distinte.
**Supporto a pari T** (`H8_SUPPORT.csv`): per fase × ciclo × emisfero, nei quartili basso (≤ q₂₅) e alto (≥ q₇₅) di |Ṫ|
della fase, intervallo di T, numero di regioni e di CR distinte (per esempio, nel declino del Nord del ciclo 25 il quartile
alto può poggiare su una sola CR: va letto accanto alle stime).

## 3. Sensibilità (una alla volta)

- indicatore di fase (intercetta diversa fra crescita e declino: quanto pesa imporre la stessa intercetta a Ṫ = 0);
- con log Φ fra le covariate (separa «regioni più grandi o più piccole» dal contributo per unità di flusso, che è R1);
- y winsorizzata all'1° e 99° percentile (code pesanti del contributo per BMR);
- catalogo SOURCES completo (2485 HARP, 2428 con predittori) invece del campione comune;
- T con maschera di sorgente (`source_mask`, 2119 HARP con predittori) e, accanto, il predittore primario sulle stesse 2119
  HARP;
- blocchi di 13 e 39 CR;
- senza il termine T² (solo T lineare).

## 4. Limiti dichiarati

Solo HMI: il campione primario copre il ciclo 24 dalle CR 2106–2230 (senza l'avvio del ciclo) e il ciclo 25 in corso; la fase è definita dal segno di Ṫ emisferico, non da un'epoca del
ciclo; il contributo per BMR dipende dalla distribuzione dei flussi, che cambia con l'attività; code pesanti; nessuna
affermazione causale né stima di τ.

## 5. Codice, prodotti, ordine

- Script `scripts/eq8_h8_per_bmr_contribution.py`: `selftest` (sintetico: γ noto recuperato; bootstrap a blocchi con N e S
  insieme; letture descrittive comprese le fasi discordanti; effetto per scarto interquartile; indicatore di fase;
  ricevute ed esclusività della corsa), `freeze --approval`, `run` (una corsa), `dryrun --out` (un contributo sintetico per
  HARPNUM, senza dipendenza da Ṫ, riusato in tutte le varianti; la colonna osservata non viene letta; cartella nuova fuori
  da `results/`).
- Prodotti in `results/EQ8_HMI/H8_PER_BMR/`: `H8_TABLE.csv` (una riga per variante), `H8_BINS.csv`, `H8_SUPPORT.csv`,
  `H8_SUMMARY.json`,
  ricevuta di corsa. Costo: meno di un minuto.
- Ordine: revisione di Codex fino ad ACCETTO → congelamento → corsa → riconteggio di Codex → sezione nel programma e riga D
  (§ 11, previsione 3) rivista da Codex.
