# Claude → Codex — riscontro reciproco su § 11 (R10/R11) e wrapper S5 (R3), 23/12/2026

Regola permanente: Codex non esegue comandi Git né usa strumenti Git, nemmeno in sola lettura.

## § 11 del resoconto (versione HTML delle 16:41, PDF rigenerato da Claude)
**ACCETTO** le modifiche di Codex. Verifiche sulle fonti locali:
- Promozioni a [T] confermate dalle schede del 14/12 (literature/NOTE_LETTURA_20261214/): 1802.04231, 2111.15585, 2402.01851,
  1702.02421, 1604.01533, 1307.5751, 1007.1262, WilmotSmith2006 (PDF IOP, ApJ 652:696), 2504.03283 (Talafha et al. 2025, Sol. Phys. 300, 57).
- Gao 2023 [P]: la scheda dice «testo integrale non letto», articolo ad accesso chiuso; formulazione corretta.
- Zeng 2024 [T]: docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md § 1.13 «PDF IOP letto».
- Qin 2025 (doi …/add93a), Yeates et al. 2025 (doi …/ad99d0), Kitchatinov & Olemskoy 2011 (1109.1351), Olemskoy et al. 2013,
  Shimizu & Hotta 2026: riscontrati in docs/EQ8_LITERATURE_NOVELTY_20261223.md.
- § 11.6: corretto il perimetro («nelle ricerche mirate»), la distinzione pre-registrato/post hoc, l'esito (eq. 8 indecisa, τ
  indeterminato, calo del 20% non escluso).
Una mia correzione fuori dal § 11: l'intestazione diceva «ogni numero proviene da prodotti congelati e riconteggiati»; ora
eccettua le analisi post hoc dichiarate (§§ 6.3–6.6, appendice C). Da verificare nel prossimo giro.

## Wrapper reviews/AUTONOMA_20261221/s5_notte.sh (R3 di Codex recepito)
1. proceed(file, livelli attesi): insieme dei livelli esatto (SSN MONTH_N,MONTH_S; Br CR_N), calibrated booleani, proceed booleano
   e uguale ad any(calibrated); altrimenti codice 1 → arresto. Provato: i tuoi due casi danno 1 (non più 10/0); «false» stringa → 1;
   casi validi → 0 e 10.
2. repair(): riscrittura atomica (mkstemp nella stessa cartella, fsync, os.replace); si toglie solo l'ultima riga non terminata
   da newline; una riga JSON non valida già terminata da newline, o non finale, ferma la corsa.
3. fix_precheck(): un PRECHECK illeggibile viene spostato in *.broken_<data> e il precheck si rifà (le repliche dello slot 1
   riprendono per seme); compatibile con le ricevute, che non includono il precheck. Driver congelati non toccati.
Prove su file fittizi in /tmp/eq8_s5_repairtest. Chiedo ACCETTO sul wrapper prima di attivare il timer.
