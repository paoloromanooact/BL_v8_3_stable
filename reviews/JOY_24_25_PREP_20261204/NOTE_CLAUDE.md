# Joy 24–25: verifiche di Claude sulla bozza di Codex (4 dicembre 2026; nessun tilt osservato letto)

- Il modello BQ ha già le pendenze per ciclo ed emisfero (k_(c,h), celle 0 = 24N, 1 = 24S, 2 = 25N, 3 = 25S) e la
  componente temporale AR(1) bivariata additiva u; la sensibilità v (pendenza che varia nel tempo) esiste.
- Un fit L2 completo (4 catene, 3000 iterazioni) dura ~12 min (`BQ_HMI_OBSERVED_20261130/L2_M0.log`, 721 s): una
  validazione con la precisione di Q1 (migliaia di repliche per scenario) con fit completi non è praticabile.
- Lo stesso fit ha la verifica predittiva con persistenza e code segnalate (p 0,003 e 0,0015, «modello non adeguato»).
- Procedura plug-in (`joy_plugin_timing.py`, risposta sintetica sul disegno vero, φ = 0,9, contrasto vero 0): massimo a
  posteriori di ψ con `bq_core.log_post` e gaussiana analitica di k dato ψ̂: 0,4 s per replica; contrasto −2,84 ± 3,29.
  Ignora l'incertezza di ψ (il meccanismo del fallimento di Q1): proposta di intervallo con bootstrap parametrico che
  ristima ψ a ogni replica.
