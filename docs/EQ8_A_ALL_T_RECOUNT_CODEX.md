# Equazione (8) della nota di aprile — riconteggio indipendente di τ e probabilità della forma dinamica

23 dicembre 2026. Pilastro quenching Babcock–Leighton. Estensione descrittiva post hoc del passo A, con risposta HMI, prior e rumore fissati come dichiarati in [EQ8_A_ALL_T_VERSIONS.md](EQ8_A_ALL_T_VERSIONS.md). Il fit confronta le eq. (1)–(2) e (8) usando l'efficienza delle eq. (9), (13), i proxy delle eq. (5), (15)–(16) e il tempo di memoria delle eq. (2), (4), (17). L'inferenza di τ è condizionata alla forma dinamica.

## Risultati

Il BIC nominale dei modelli M0, M1, M2 privilegia M0 in tutti i 30 confronti. In M2, il supporto relativo R(τ) è exp[−ΔBIC(τ)/2], con riferimento al minimo sul profilo; in 14 profili tutti i nodi sono a pari merito. Il passo A integra le verosimiglianze rispetto ai prior dei parametri. Con prior dei modelli equiprobabili, P(M2 | y, M1 o M2) = BF21/(1+BF21) e P(M2 | y) = Z2/(Z0+Z1+Z2) sono i risultati dei due confronti. La densità marginale di log10 τ è calcolata sotto M2, integrando sul calo di ampiezza c.

Con i prior primari, il Bφ pilota ha P(M2 | y) 59,6% R1 e 49,8% C2, e P(M2 | y, M1 o M2) 73,8% e 64,6%. I fattori di Bayes 2,82 e 1,83 esprimono un sostegno descrittivo modesto alla dinamica su quel disegno. Le mediane di τ sono 0,99 [0,16; 3,23] e 1,13 [0,14; 4,13] anni (intervalli credibili centrali al 90%). Il criterio di orientazione magnetica del pilota fallisce nel ciclo 24 (0/20 centri validi). Nei restanti quattordici proxy P(M2 | y) è 19,2–36,0% e P(M2 | y, M1 o M2) è 40,3–55,9%. HMI R1 e C2 condividono osservazioni. La nuova estensione non ha calibrazioni specifiche per proxy.

## Riproduzione e file

Dalla radice BL, con i prodotti del secondo tentativo di `scripts/eq8_a_all_T.py` già salvati e con la `.venv` del progetto:

```bash
.venv/bin/python reviews/AUTONOMA_20261221/eq8_a_all_T_recount.py --root . --output /tmp/eq8_all_T_recount
```

Il controllo integra le griglie indipendentemente dal runner e confronta tutti i 360 risultati (15 proxy × 2 livelli × 12 combinazioni di prior). Le differenze assolute massime sono 4,29×10⁻¹³ sulle probabilità dei modelli, 9,94×10⁻¹³ sui log10 BF e 1,09×10⁻¹² su quantili e probabilità di τ. `results/EQ8_A_ALL_T/ALL_T_CONVERGENZA_CODEX.json` contiene i controlli di quadratura su Bφ e aree con griglia raddoppiata. L'impronta degli input e dei prodotti è in `results/EQ8_A_ALL_T/RECOUNT_CODEX_SHA256SUMS` (verifica con `sha256sum -c`).

- `results/EQ8_A_ALL_T/A_ALL_T_RECOUNT_PROBABILITIES.csv` — tutti i prior, tutte le probabilità dei modelli e statistiche di τ.
- `results/EQ8_A_ALL_T/A_ALL_T_POSTERIOR_DENSITIES.csv` — densità normalizzate di log10 τ e densità a priori, tutte le combinazioni.
- `figures/EQ8_NOTA/tau_probabilita/T4_posteriore_tau_tutti_T.png` e `T5_probabilita_forma_dinamica_tutti_T.png` — posteriori e probabilità della forma dinamica per ogni T (i T1–T3 sono i prodotti di Claude).
- `reports/RESOCONTO_EQ8_20261223/RESOCONTO_BL_COMPLETO.pdf` — resoconto di 27 pagine con i §§ 6.4–6.6, più quattro pagine di appendice con la tabella completa e T4–T5. La review Codex R9 del resoconto è ACCETTO; le due figure aggiuntive e le relative tabelle sono state controllate direttamente da Codex e depositate per il riscontro di Claude.

Riconteggio e revisione: `reviews/AUTONOMA_20261221/REVISIONE_CODEX_EQ8_A_ALL_T_R1.md`, `..._R2.md`, `RISPOSTA_CODEX_RESOCONTO_R8.txt`, `RISPOSTA_CODEX_RESOCONTO_R9.txt`.
